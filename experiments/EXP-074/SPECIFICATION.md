# EXP-074 · Does patience heal the sheet?

31 December 2026 · Aleksandr Safronov, in collaboration with AI

Frozen before any evaluation network is grown. [EXP-048](../EXP-048/SPECIFICATION.md) grew flat closed surfaces of 64 dots in 3 of 12 runs. [EXP-071](../../reports/daily/2026-12-30_exp071_technical.md) got 6 of 48 and [EXP-073](../../reports/daily/2026-12-30_exp073_technical.md) 3 of 36. None of these runs says whether size or haste is to blame. The [review of EXP-073](../../reports/negative_results/adversarial_review_exp073.md) asked for longer cooling at each size. This experiment tests cooling time alone.

## Design

The rule `local_zsw_b8w_eta20` of EXP-048 stays unchanged in energy, moves and temperatures. The steps of every stage are multiplied by m · N/64 and rounded down. We call m the patience. EXP-073 used m = 1.

| Arm | Dots | Patience | Networks |
|---|---:|---:|---:|
| short | 64 | 1 | 24 |
| long | 64 | 8 | 24, same starts as short |
| control | 64 | 8 | 24, same starts, rule `edge_reward_j0_ctrl` |
| large short | 100 | 1 | 36 |
| large long | 100 | 16 | 36, same starts as large short |

The control of EXP-048 pays for links directly and switches the signs off. Its energy on a flat two-colorable surface is the same. It asks whether patience alone makes a sheet.

Seeds come from SeedSequence([74074, 337]). Arms with the same starts share the starting links and signs and use separate random numbers afterwards. Every network is kept. No draw is replaced.

A network counts as **closed** if the strict classifier of EXP-048 accepts it as a connected closed flat surface: four links per dot, no triangles, one square on each side of every link, a single ring of four squares around every dot. The classifier reads links only and never steers the growth. A link is flat if its curvature is zero.

## Criteria

* **H115a, patience at 64 dots.** At least 12 of 24 long runs close. Among pairs in which exactly one of short and long closes, long wins with one-sided exact sign test p ≤ 0.01.
* **H115b, patience is not enough.** The control closes in at most 2 of 24 runs, and long beats it in the same test with p ≤ 0.01.
* **H115c, 100 dots.** At least one large long network closes. The number of links that are not flat is lower in large long than in large short in the paired comparison, one-sided exact sign test p ≤ 0.01 with ties dropped.

Report without gates the exact 95% interval of every share, the distinct shapes, the mean distances, two-colorability, and the size and number of connected groups of links that are not flat. State whether each closed surface is a torus or a Klein bottle.

## Pilot and power

Ten runs per cell with other seeds. At 64 dots 8 of 10 closed at m = 8 and 6 of 10 at m = 16. The control closed 0 of 10 at m = 8. At 100 dots 0 of 10 closed at m = 8 and 1 of 10 at m = 16. The share of flat links there was .891 and .918, and .82 in six runs at m = 1. At 144 dots 0 of 10 closed at m = 8.

With a true share of 0.7 the chance of 12 or more in 24 is .99. With the uncertainty of 14 successes in 20 (uniform prior) it is .92. With 1 success in 10 the predictive chance of at least one closed network among 36 is .95. The pilot cell at m = 16 was not better than m = 8 at 64 dots, so patience may saturate below one.

## Limits fixed in advance

A pass at 64 dots means that cooling time limited the earlier yield. A closed network at 100 dots shows that the rule can make one. It gives no rate for larger sizes. The rule still favors four links per dot, forbids moves that disconnect the network, and mixes local with global moves. **SPACE 4/4 is not at stake here.** Budget 90 minutes and 5 MB.
