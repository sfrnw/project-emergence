# Independent review of EXP-070e

30 December 2026 · [Protocol](../../experiments/EXP-070e/SPECIFICATION.md) at `9879060` · [Runner](../../experiments/EXP-070e/run_exp070e.py) · [Archive](../../results/EXP-070e/) at `5a644bf`

**Accept H107b [OBSERVED] for the late exchange contrast averaged across both early schedules. Reject H107a [REFUTED] under the registered directional rule. Keep SPACE at 3/4.** Nearly all the net late advantage came after early exchanges had been disabled. The two early schedules left different starting conditions for the final ten rounds.

## Attempts to break the comparison

I reran the [independent verifier](../verification/check_070e.py) against all 96 archives. It checked the initial graphs, signs, slot seeds, edge uniforms, graph costs, exchange decisions and walker labels. Counting one representative per start across EXP-070c through EXP-070e gave 64 distinct initial graphs and 36,000 distinct slot seeds. No earlier outcomes entered this test.

The [runner](../../experiments/EXP-070e/run_exp070e.py) deep-copies both branches from the same complete state and continues the round index. Round 66 starts on the odd edges. The recorded histories agreed byte for byte within each shared prefix through round 65 and through the local updates of round 66. Across the four schedules the archive contains 54,000 slot snapshots and 46,800 offer records. These counts include duplicate prefix records. The [unbranched replays](../verification/replay_070e.py) matched all 13 arrays on all eight index-20 paths. Four extra AA and OO runs using the unchanged predecessor also matched. These replays check more than the saved graphs alone can establish about unrecorded cache order and generator state.

I separately decoded the packed adjacency matrices. Equal counts of positive and negative signs establish balance. A directed-edge sum of spin products equal to minus twice the edge count establishes zero same-sign edges. I tracked slot zero through the next row of walker identities, using the final first-edge decision for round 75. All 960 post-exchange indicators agreed with the [reported sequences](../../results/EXP-070e/summary.json).

## Direction and magnitude

Each of the 24 starts contributed one contrast to each test. A enables exchange and O disables it. The first letter covers rounds 1–65 and the second covers 66–75. Each contrast compares the sum of two ten-round counts with another such sum, so its occupancy scale divides by 20.

| Contrast | Wins / losses / ties at 36 | At 48 | Pooled | Exact upper tail | Mean difference |
|---|---:|---:|---:|---:|---:|
| Early | 5 / 7 / 0 | 7 / 2 / 3 | 12 / 9 / 3 | 0.331812 | +18.125 points |
| Late | 8 / 1 / 3 | 6 / 2 / 4 | 14 / 3 / 7 | 0.006363 | +16.875 points |

The positive early contrasts contributed 145 count units and the negative ones removed 58. Large gains can raise the average even when favorable signs are uncommon. Early exchange lost more often than it won at 36 vertices and missed the pooled 0.025 cutoff. That failure leaves the effect size uncertain.

The late tail is 834/131072, computed from 14 wins in 17 discordant starts. Both sizes favored late exchange directionally. The 48-vertex tail alone was 0.1445. Pooled individual 95% intervals for the conditional win probability are 0.340–0.782 early and 0.566–0.962 late, under the common-probability assumption. The two contrasts share starts. The Bonferroni threshold permits this dependence.

## Why the early schedule matters

| Early schedule | Late on | Late off | Difference | Wins / losses / ties |
|---|---:|---:|---:|---:|
| A | 112/240 | 110/240 | +0.83 points | 5 / 5 / 14 |
| O | 107/240 | 28/240 | +32.92 points | 12 / 1 / 11 |

Only two of the net 81 additional qualifying rounds came after early exchanges. The difference between the two conditional effects was −32.08 percentage points. The protocol treats the interaction and the separate comparisons as descriptive. There is no registered test of a difference between the two effects or evidence of equivalence after early exchange.

An exploratory check just before the first late offer suggests a reason for this asymmetry. After early A, ten target slots already qualified and only three starts had any qualifying copy elsewhere. In all three, the target already qualified too. After early O, two targets qualified and fourteen starts had a qualifying copy elsewhere. In twelve of those starts the target failed. Those twelve contributed 81 qualifying rounds in OA versus eight in OO, accounting for 73 of the 79 extra rounds after early O.

This pattern could reflect available replacements, different local dynamics after earlier trades, or less room for improvement in an already qualifying slot. It does not show that the initially qualifying copies themselves reached slot zero. A fresh test could predefine the subgroup before the first late offer and follow the identities of those copies.

None of the 357 qualifying observations across all four schedules had degree four at every vertex. The result concerns the sign criterion in two finite systems. It establishes no general flat geometry, mixing or equilibrium result.
