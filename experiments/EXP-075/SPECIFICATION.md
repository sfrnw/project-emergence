# EXP-075 · Does a perfect sheet of 100 dots appear if we simply wait?

31 December 2026 · Aleksandr Safronov, in collaboration with AI

Frozen before any evaluation network is grown. In [EXP-074](../../reports/daily/2026-12-31_exp074_technical.md) none of 36 networks with 100 dots closed under sixteen times longer cooling in waves. The [review](../../reports/negative_results/adversarial_review_exp074.md) found that cold steps do the work, that signs may stay fixed, and that open networks of 64 dots close when held at one temperature. It asked for closure times at fixed temperature. This experiment tests the simplest schedule: a hot start, then one temperature.

## Design

Energy and moves are those of `local_zsw_b8w_eta20` in EXP-048. Each run starts from a random connected graph with random signs. The seven opening stages of EXP-048 follow, with N/64 times their usual steps. Then the temperature stays at **T = 0.43** with the usual move shares of the cold stages (0.005, 0.96, 0.035). There are no waves and no final cooling.

| Arm | Dots | Networks | Limit at T = 0.43 | Signs |
|---|---:|---:|---:|---|
| moving | 100 | 36 | 120 million steps | updated as in EXP-048 |
| fixed | 100 | 36, same starting links | 120 million steps | a random half plus, the other half minus, never updated |
| large | 144 | 24 | 200 million steps | updated as in EXP-048 |

Every 50,000 steps the links are tested. The first time the network is a connected closed flat surface counts as **closure**. The test is the strict surface test of EXP-071's comparator, which reads links only. It decides when a run stops and never steers it. After closure the run continues for 5 million steps at the same temperature. A run without closure ends at its limit and counts as open. No run is replaced. Seeds come from SeedSequence([75075, 347]).

## Criteria

* **H116a, 100 dots.** At least 4 of the 36 moving networks close.
* **H116b, fixed signs suffice.** At least 4 of the 36 fixed networks close.
* **H116c, 144 dots.** At least 1 of the 24 large networks closes.
* **H116d, the sheet is stable.** Over all closed networks of the three arms, at least 90% have a mean share of links that are not flat of at most 0.02 during the 5 million steps after closure. This needs at least five closed networks.

Report without gates the closure times and the number of closures per million steps with exact 95% Poisson intervals, treating open runs as censored. Report the distinct shapes, tori and Klein bottles, shortest closed loops, and the degree and two-colorability of the open networks. Compare moving with fixed by the log-rank test. No scaling law with size is claimed from two sizes.

## Pilot and power

The pilot used other seeds. With this hot start 3 of 24 networks of 100 dots closed within 60 million steps at T = 0.40, 0.43 and 0.46, one at each. That is 0.0022 closures per million steps. Starting at the cold temperature directly gave 6 of 24 at 0.43, 0.46 and 0.49, and also left some runs in a disordered state. At 144 dots 1 of 5 closed at 0.43 after 102 million steps and 0 of 5 at 0.46, with a limit of 120 million. Fixed signs were tried at 64 dots only.

With a constant rate and the uncertainty of these counts, the chance to pass is 0.89 for H116a and 0.92 for H116c. A perfect torus of 100 dots kept a mean share below 0.003 at T = 0.46 for 4 million steps.

## Limits fixed in advance

A pass shows that this law can make perfect sheets of 100 and 144 dots and that EXP-074 failed because of its schedule. It says nothing about sizes beyond 144 or about equilibrium. The law still favors four links per dot, forbids moves that disconnect the network and mixes local with global moves. A single sheet at 144 dots gives no rate. **SPACE 4/4 is not at stake.** The closed sheets may later serve as a bank for a new test of SCALE under its own protocol. Budget 4 hours and 5 MB.
