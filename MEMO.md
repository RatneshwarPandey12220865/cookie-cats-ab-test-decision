# Decision memo: do not move the gate to level 40

**Recommendation:** Keep the first gate at level 30.

**The question.** Cookie Cats makes players wait or pay at a "gate". We tested moving the first gate from level 30 to level 40, hoping that fewer early interruptions would keep more players.

**What happened** (90,189 new players)

| | Gate 30 (today) | Gate 40 (test) | Change | 95% interval | p-value |
|---|---|---|---|---|---|
| Came back after 1 day | 44.82% | 44.23% | -0.59 pp | -1.24 to +0.06 | 0.074 |
| Came back after 7 days | 19.02% | 18.20% | **-0.82 pp** | -1.33 to -0.31 | **0.002** |

The later gate did not improve either measure. Day-7 retention fell by 4.3% in relative terms, about 820 fewer returning players for every 100,000 installs.

**How sure are we?** Fairly sure it does not help; less sure of the exact size of the harm.

- **The split was uneven.** Gate 40 has 789 more players. If the plan was 50/50, a gap this big happens by chance less than 1% of the time (p = 0.009), so some players may have been lost or logged wrongly.
- **We tested how much that could matter.** Suppose 789 gate-30 players are missing and none of them came back. The day-7 drop shrinks to 0.49 pp and is no longer significant (p = 0.057). Even then there is no sign that gate 40 is better on day 7.
- **The data has no revenue.** We cannot say how the gate affects purchases.

**Why not ship anyway?** A change needs evidence that it helps. This one shows none, and a likely cost.

**Next steps**

1. Engineering: find out why the groups are uneven before running another test on this system.
2. Product: if the gate still feels too harsh, test a *softer* gate at level 30 (a shorter wait), not a later one.
3. Analytics: include revenue per player and day-14 retention in the next test. With about 45,000 players per group, a test can reliably detect day-7 changes of about 0.73 pp or more.
