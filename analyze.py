"""Cookie Cats A/B test: should the first progress gate move from level 30 to 40?

Run:  python analyze.py
Reads data/cookie_cats.csv, writes outputs/ (results.json, chart, Excel calculator).
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from scipy import stats

HERE = Path(__file__).parent
OUT = HERE / "outputs"
OUT.mkdir(exist_ok=True)
CONTROL, TEST = "gate_30", "gate_40"
ALPHA = 0.05


def two_proportion_test(x_c, n_c, x_t, n_t):
    """Test minus control. Pooled z-test for the p-value, unpooled SE for the CI."""
    p_c, p_t = x_c / n_c, x_t / n_t
    diff = p_t - p_c
    pooled = (x_c + x_t) / (n_c + n_t)
    se_pooled = np.sqrt(pooled * (1 - pooled) * (1 / n_c + 1 / n_t))
    se = np.sqrt(p_c * (1 - p_c) / n_c + p_t * (1 - p_t) / n_t)
    z = diff / se_pooled
    return {
        "control_rate": p_c, "test_rate": p_t, "diff_pp": diff * 100,
        "relative_change_pct": diff / p_c * 100,
        "ci95_low_pp": (diff - 1.96 * se) * 100, "ci95_high_pp": (diff + 1.96 * se) * 100,
        "z": z, "p_value": 2 * stats.norm.sf(abs(z)),
    }


def load():
    df = pd.read_csv(HERE / "data" / "cookie_cats.csv")
    assert df["userid"].is_unique, "a player appears twice"
    assert not df.isna().any().any(), "missing values"
    assert set(df["version"]) == {CONTROL, TEST}, "unexpected group name"
    return df


def analyse(df):
    c, t = df[df.version == CONTROL], df[df.version == TEST]
    n_c, n_t = len(c), len(t)
    res = {"players": len(df), "n_control": n_c, "n_test": n_t}

    # 1. Can we trust the split? (sample ratio mismatch, assuming a planned 50/50)
    srm = stats.chisquare([n_c, n_t])
    res["srm"] = {"p_value": srm.pvalue, "mismatch": bool(srm.pvalue < 0.01),
                  "missing_if_5050": n_t - n_c}

    # 2. Main metrics
    for m in ["retention_1", "retention_7"]:
        res[m] = two_proportion_test(c[m].sum(), n_c, t[m].sum(), n_t)

    # 3. Worst case for the mismatch: the control players who may be missing
    #    are added back as if NONE of them had returned.
    res["worst_case_missing_players"] = {
        m: two_proportion_test(c[m].sum(), n_t, t[m].sum(), n_t)
        for m in ["retention_1", "retention_7"]}

    # 4. Probability view, easier to explain to non-statisticians
    rng = np.random.default_rng(42)
    draw = lambda s, n: rng.beta(1 + s, 1 + n - s, 500_000)
    res["prob_test_better_day7"] = float(np.mean(
        draw(t.retention_7.sum(), n_t) > draw(c.retention_7.sum(), n_c)))

    # 5. Engagement. One control player logged 49,854 rounds, so compare
    #    ranks/medians, and show how much the mean depends on that one player.
    top = df.sum_gamerounds.idxmax()
    res["rounds"] = {
        "max": int(df.sum_gamerounds.max()),
        "median_control": float(c.sum_gamerounds.median()),
        "median_test": float(t.sum_gamerounds.median()),
        "mean_control": c.sum_gamerounds.mean(), "mean_test": t.sum_gamerounds.mean(),
        "mean_control_no_outlier": c.drop(top, errors="ignore").sum_gamerounds.mean(),
        "mannwhitney_p": stats.mannwhitneyu(c.sum_gamerounds, t.sum_gamerounds).pvalue}

    # 6. How many players even got far enough to notice?
    res["share_with_30plus_rounds"] = float((df.sum_gamerounds >= 30).mean())

    # 7. Smallest day-7 change this test could reliably detect (80% power)
    p = res["retention_7"]["control_rate"]
    res["mde_day7_pp"] = (1.96 + 0.8416) * np.sqrt(p * (1 - p) * (1 / n_c + 1 / n_t)) * 100
    res["day7_players_lost_per_100k_installs"] = -res["retention_7"]["diff_pp"] * 1000
    return res


def chart(res):
    ink, muted, grid = "#191919", "#666666", "#e4e4e4"
    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 10, "text.color": ink})
    rows = [("Day-1 retention", res["retention_1"]),
            ("Day-7 retention", res["retention_7"]),
            ("Day-7, worst case for\nmissing control players", res["worst_case_missing_players"]["retention_7"])]
    fig, ax = plt.subplots(figsize=(8.5, 3.6), dpi=150)
    for y, (_, r) in enumerate(rows):
        ax.plot([r["ci95_low_pp"], r["ci95_high_pp"]], [y, y], color="#257de0", lw=2, solid_capstyle="round")
        ax.plot(r["diff_pp"], y, "o", ms=9, color="#257de0", mec="white", mew=2)
        ax.annotate(f'{r["diff_pp"]:+.2f} pp  (p = {r["p_value"]:.3f})', (r["diff_pp"], y),
                    xytext=(0, 9), textcoords="offset points", ha="center")
    ax.axvline(0, color=muted, lw=1.5, ls=(0, (6, 4)))
    ax.text(0.03, -0.55, "No change", color=muted, va="center")
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.set_ylim(len(rows) - 0.5, -0.8)
    ax.set_xlim(-1.6, 0.6)
    ax.set_xlabel("Change from moving the gate to level 40, percentage points (95% interval)", color=muted)
    ax.grid(axis="x", color=grid, lw=1); ax.set_axisbelow(True)
    ax.tick_params(length=0, colors=muted)
    for s in ax.spines.values(): s.set_visible(False)
    fig.suptitle("Moving the gate to level 40 did not help retention, and probably hurt day 7",
                 x=0.02, ha="left", fontsize=12.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(OUT / "retention_effect.png")
    plt.close(fig)


def calculator(df):
    """A reusable A/B calculator with live Excel formulas: change the blue cells."""
    g = df.groupby("version")
    wb = Workbook(); ws = wb.active; ws.title = "AB calculator"
    bold, blue = Font(bold=True), Font(color="0000FF")
    ws["A1"] = "A/B test calculator (change the blue cells)"; ws["A1"].font = Font(bold=True, size=14)
    ws.append([]); ws.append(["Input", "Control (gate 30)", "Test (gate 40)"])
    for label, vals in [("Players", g.size()), ("Returned on day 1", g.retention_1.sum()),
                        ("Returned on day 7", g.retention_7.sum())]:
        ws.append([label, int(vals[CONTROL]), int(vals[TEST])])
    for row in ws["B4:C6"]:
        for cell in row: cell.font = blue; cell.number_format = "#,##0"
    ws["A8"], ws["B8"], ws["C8"] = "Result", "Day 1", "Day 7"
    formulas = [
        ("Control rate", "={r}/$B$4", "0.00%"),
        ("Test rate", "={t}/$C$4", "0.00%"),
        ("Difference (test - control)", "={c}10-{c}9", "0.00%"),
        ("Relative change", "={c}11/{c}9", "0.0%"),
        ("Pooled rate", "=({r}+{t})/($B$4+$C$4)", "0.00%"),
        ("z score", "={c}11/SQRT({c}13*(1-{c}13)*(1/$B$4+1/$C$4))", "0.00"),
        ("p-value (two-sided)", "=2*(1-NORMSDIST(ABS({c}14)))", "0.0000"),
        ("95% CI low", "={c}11-1.96*SQRT({c}9*(1-{c}9)/$B$4+{c}10*(1-{c}10)/$C$4)", "0.00%"),
        ("95% CI high", "={c}11+1.96*SQRT({c}9*(1-{c}9)/$B$4+{c}10*(1-{c}10)/$C$4)", "0.00%"),
        ("Significant at 5%?", '=IF({c}15<0.05,"Yes","No")', "General")]
    for i, (label, f, fmt) in enumerate(formulas, start=9):
        ws.cell(i, 1, label)
        for col, row in (("B", 5), ("C", 6)):
            cell = ws[f"{col}{i}"]
            cell.value = f.format(c=col, r=f"$B${row}", t=f"$C${row}"); cell.number_format = fmt
    ws["A20"], ws["B20"] = "Split check p-value (50/50)", "=CHIDIST((B4-C4)^2/(B4+C4),1)"
    ws["A21"], ws["B21"] = "Split looks healthy?", '=IF(B20<0.01,"No - investigate","Yes")'
    ws["B20"].number_format = "0.0000"
    for r in (3, 8):
        for cell in ws[r]: cell.font = bold; cell.fill = PatternFill("solid", fgColor="DCE9FA")
    ws.column_dimensions["A"].width = 32
    for col in "BC": ws.column_dimensions[col].width = 20
    wb.save(OUT / "ab_test_calculator.xlsx")


if __name__ == "__main__":
    data = load()
    results = analyse(data)
    (OUT / "results.json").write_text(json.dumps(results, indent=2, default=float))
    chart(results)
    calculator(data)
    print(json.dumps(results, indent=2, default=float))
