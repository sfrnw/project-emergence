# Independent review of the offer-order test in networks

30 December 2026 | [Frozen protocol](../../experiments/EXP-070h/SPECIFICATION.md) at `2019bf3` | [Runner](../../experiments/EXP-070h/run_exp070h.py) at `881f93e` | [Archive](../../results/EXP-070h/summary.json) at `ed12ab8`

**Accept H110a as [REFUTED] in the operational sense only.** The frozen success criterion was not met. The direction of any real effect remains unresolved. SPACE stays at 3/4 and the total at 16/28.

## Reconstruction

A separate reviewer used code that imports nothing from the project. All 4,160 exchange decisions in rounds 66 to 75 agreed across the 64 archived runs. The slot-five walker arrived in 4 of 32 runs under each order. One pair favored FIX, one favored ALT and 30 tied, giving a one-sided p of 0.75. Arrival rounds, acceptance counts and sign shares also matched. The protocol and code were committed before the data and have not changed since. The project [checker](../verification/check_070h.py) and the [unbranched replays](../verification/replay_070h.py) passed. The replay script was committed together with the data, as a check already required by the protocol. The reviewer did not simulate the local updates with separate code.

## The test had almost no power

The scheduling control predicts a large gap only when most offers succeed. Here 23.6% did.

| Independent-offer model | FIX, 7 slots | ALT, 7 slots | FIX, 8 slots | ALT, 8 slots | Pairs for 80% power |
|---|---:|---:|---:|---:|---:|
| One average rate | 4.15% | 3.30% | 3.94% | 3.20% | about 4,200 |
| Observed rate of each link | 5.27% | 4.03% | 5.16% | 4.00% | about 2,400 |

If either model were exact, 32 pairs would reach a pooled p of at most 0.05 less than once in a hundred attempts. EXP-070f had already shown about 24% acceptance under the same alternating schedule. The power could have been computed before the protocol was frozen. This is a design failure, and the next protocol should include that calculation.

## Corrections required before publication

- The draft said that the data could not separate the network rate from the model. The ALT predictions of the single-rate model lie just outside the interval for 4/32. The report now describes this as an unplanned hint.
- The draft gave the predicted gap as less than one percentage point. With separate link rates it is about 1.2 points.
- Some wording treated a missing detection as evidence of equality. The reports, the notebook entry and the dashboard now say that equality was not shown.
- The two paths agree through the exchanges of round 66 and the local updates of round 67. Exchange decisions in round 67 already differ in 21 of 32 pairs.
- The check for repeated starts covers EXP-070c, d, e, f and h. It does not load earlier studies.

Repeating this design with more pairs is a poor use of effort. No equivalence, mixing, larger-size or geometry claim follows.
