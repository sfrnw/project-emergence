# Independent review of EXP-070c

30 December 2026 · [Protocol](../../experiments/EXP-070c/SPECIFICATION.md) at `dadf6ef` · [Runner](../../experiments/EXP-070c/run_exp070c.py) at `b9d6499` · [Archive](../../results/EXP-070c/) at `7fd4bd5`

**Accept H105b [OBSERVED] at the registered round and reject H105a [REFUTED] under the registered rule. Keep SPACE at 3/4.** Alternating exchanges produced balanced signs with no same-sign edges in 11 of 16 trials. With swaps disabled, two of 16 met that joint endpoint. The data do not establish that successful states arrived by exchange or that the effect persists across times or sizes.

## Provenance and attempts to break the reconstruction

The specification predates both the runner and archive in Git. The new implementation reuses the earlier local kernel. I checked the predecessor files against the reference revision `7704b18` and found no changes. Across the previous and current experiments, taking one arm per paired start, all 32 initial adjacency matrices and all 18,000 slot seeds were distinct. The earlier post hoc result informed the question and contributes no observations to these tests.

The [independent verifier](../verification/check_070c.py) reconstructed the initial draws, signed sums, same-sign edge counts, degree costs, energies, edge-indexed uniforms and both exchange substeps. All 27,000 snapshots were simple and connected. All 23,400 offers agreed with the independent decisions, including disabled swaps. Walker histories that had matched across arms still had identical local outputs in all 483 ALT–FIX, 243 ALT–OFF and 201 FIX–OFF comparisons.

Each schedule used 1,077,000 graph attempts and 61,424,000 spin picks. Counts of valid proposals differed. The archive checks bound feasible local edits between observations. The [six reported replays](../verification/replay_070c.py) use the original kernel and address repeatability. Neither check independently validates the distribution of every local update.

## Paired decisions

| Test | Vertices | Wins | Losses | Ties | One-sided tail | Conditional 95% interval |
|---|---|---|---|---|---|---|
| FIX trips over ALT | 36 | 1 | 0 | 7 | 0.5000 | 0.025–1 |
| FIX trips over ALT | 48 | 0 | 0 | 8 | 1 | 0–1 |
| FIX trips over ALT | Both | 1 | 0 | 15 | 0.5000 | 0.025–1 |
| ALT joint endpoint over OFF | 36 | 6 | 2 | 0 | 0.1445 | 0.349–0.968 |
| ALT joint endpoint over OFF | 48 | 5 | 0 | 3 | 0.03125 | 0.478–1 |
| ALT joint endpoint over OFF | Both | 11 | 2 | 3 | 0.01123 | 0.546–0.981 |

H105a fails both the positive-direction rule at 48 and the pooled threshold. Only [FIX at 36, seed 0](../../results/EXP-070c/36_0_fix.npz) completed a trip. Walker 1 reached zero in round 1, slot six in round 16, and zero again in round 72. That trial missed the joint endpoint. Zero trips under ALT and a single trip under FIX provide little information about comparative trip rates.

H105b passed in the pooled test with positive direction at each size. The two OFF successes were precisely the two ALT failures at 36. At 48 the three ties were joint failures. Of the 8,192 possible fair sign assignments to 13 discordant pairs, 92 give at least 11 wins. The raw tail is 0.01123046875 and twice that value is 0.0224609375. The registered comparison uses the raw tail against 0.025. Neither size alone crosses that threshold. The test assumes independent pairs with fair or less favorable win probabilities under the null. The pooled interval assumes a common conditional win probability. Intervals are pointwise, and the two-test correction applies to the decisions.

## Did exchanges directly deliver the final advantage?

I independently recovered the cold occupant from the next row of walker labels and used the final round's even-first exchanges for the last observation. This works because each endpoint link has one offer per round. I decoded the signs and packed graphs again, comparing the cold slot immediately before and after each exchange stage. This also reproduces the trip count from round-end positions alone.

| Schedule | Qualifying entries | Repairs | Runs with a repair | Successful endpoints | Last gain during a local block | Last gain by exchange |
|---|---|---|---|---|---|---|
| ALT | 22 | 7 | 4 | 11 | 7 | 4 |
| FIX | 12 | 3 | 2 | 5 | 3 | 2 |
| OFF | 0 | 0 | 0 | 2 | 2 | 0 |

The last two columns are descriptive. For each successful endpoint I located the last transition into qualification in the interleaved before-and-after series. Only five of the eleven successful ALT runs ever had a qualifying arrival. In four the last gain was a repair. In seven it occurred between the previous exchange and the next observation after local updates. Earlier exchanges could still have changed those local trajectories. Repeated entries in one trajectory are dependent. All eleven successful ALT endpoints already qualified before the final exchange.

## Sensitivity and scope

As a post hoc timing check, ending at round 72 gives nine wins, two losses and five ties, with tail 0.0327. At 48 vertices, [seed 0](../../results/EXP-070c/48_0_alt.npz) and [seed 2](../../results/EXP-070c/48_2_alt.npz) gained qualification during local updates in round 73. The registered counts then held through round 75. Changing one endpoint win to a loss would raise the final tail to 0.0461. These checks show sensitivity without changing the registered decision.

All eleven successful ALT endpoints had positive degree cost, ranging from 4 to 32. The joint criterion does not require every vertex to have four neighbors. The observation establishes no flat-surface, equilibrium or large-size claim. A fresh test could specify persistence over a fixed window before collecting data, preserving the difference between repairs and gains during local evolution.
