# A/B test and launch decision: Cookie Cats

**Problem.** Should a mobile game move its first progress gate from level 30 to level 40?

**Answer.** No. Day-7 retention fell from 19.02% to 18.20% (-0.82 pp, p = 0.002) and day-1 did not improve. Read the one-page [decision memo](MEMO.md).

![Effect on retention](outputs/retention_effect.png)

## Method
1. Checked the data: 90,189 players, no missing values, no duplicate players.
2. Checked the split. It failed (44,700 vs 45,489, p = 0.009), so I measured how much the gap could change the answer.
3. Compared day-1 and day-7 retention with two-proportion z-tests and 95% intervals.
4. Compared rounds played by rank, not mean, because one player logged 49,854 rounds. The result was borderline (p = 0.050; medians 17 vs 16).

## Limits
- The planned split is not documented; 50/50 is my assumption.
- There is no revenue data and no retention after day 7.

## Files
| File | What it is |
|---|---|
| `MEMO.md` | The ship / don't ship decision for a manager |
| `analyze.py` | The full analysis |
| `outputs/ab_test_calculator.xlsx` | Excel calculator with live formulas: change the blue cells to test any experiment |
| `outputs/results.json` | Every number used in the memo |

## Run it
Download `cookie_cats.csv` from [Kaggle](https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing) into `data/`, then:
```
pip install -r requirements.txt
python analyze.py
```

## Data source
[Mobile Games: A/B Testing](https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing) on Kaggle (Cookie Cats game data). The raw file is not stored in this repository.
