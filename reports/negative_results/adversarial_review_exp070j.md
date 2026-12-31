# Independent review of EXP-070j | Arrival counts do not measure equilibration

31 December 2026 · Approve the finite H110j result · No stage change

The [protocol](../../experiments/EXP-070j/SPECIFICATION.md) required a positive direction at each size and a one-sided pooled sign tail of at most .05. Both requirements were met. [Recorded outcomes](../../results/EXP-070j/summary.json) and the [technical report](../daily/2026-12-31_exp070j_technical.md) support a limited comparison of two complete schedules.

## Independent challenges

* The reviewer recovered the ten development counts from changes in the sets of walker identities on each side of a link plus the last recorded decision. Multiplicative interpolation reproduced the eight interior settings. Independent integer trinomial weights and exact tail thresholds reproduced all five power scenarios.
* The 192 matched starts are unique. Neither size reuses the development seeds. The [boundary checker](../verification/check_070j.py) compared matching slots through the first offer and reconstructed all decisions. A separate [replay](../verification/replay_070j.py) checked all four trajectories at index 1000 using the same local update kernel.
* A third method recovered 22,464 late decisions from changes in the set of labels left of each cut. The remaining 2,496 decisions came from the final energies and uniforms. The link touching slot zero is offered just once, in the second half of a round. Tracking target occupancy therefore captures every first visit. All 384 histories agreed.
* At 36 sites the adjusted schedule alone won 15 times and the original alone won three. Both succeeded twice and both failed 76 times. At 48 sites these counts were 9, 8, 7 and 72. The pooled fair-sign tail is .0204798 for 24 or more wins in 35 discordances. The pooled exact interval [.5071, .8315] requires a common conditional win probability.

## Vetoes

At 48 sites the direction passed by one pair and the separate fair-sign tail is .50. Do not claim a reliable benefit at both sizes. Twelve of the thirteen additional arrivals came at 36 sites. The adjusted schedule actually accepted fewer offers on the five route links overall, 2,627 against 2,641. It changed interior preparation before the first exchange. There is no isolated causal finding about one link, increased acceptance, improved sign quality, equilibrium acceleration or a new type of surface. SPACE remains 3/4 and the total remains 17/28.
