# Session 9 | Independent Role 6 review

23 December 2026 · Routine within-session review

**H033 fails the [registered test](../../experiments/EXP-008h/SPECIFICATION.md). Withhold promotion.** The result concerns the 90% retained-weight criterion on these trajectories. A different edge budget gives a counterexample to the stronger claim that no sparse connected backbone exists.

## Independent checks

I read all 144 [weight archives](../../results/EXP-008g/weights) directly. I used NetworkX components on threshold masks and a descending union-find sweep to locate the first 98% coverage, taking the entire rounded weight group at each boundary. All 432 [checkpoint rows](../../results/EXP-008h/trials.csv), 2,160 [mass-level rows](../../results/EXP-008h/sensitivity.csv) and original 8% coverage values agreed within 2 × 10⁻¹¹. The two fixed controls retain 100% of their weight because all positive edges tie. Both pass every checkpoint. The five disconnected cliques never reach coverage. The ring reaches it only after adding all five weak links. The complete graph fails at degree 24.

I explicitly permuted full upper triangles, placing each original weight in its seeded destination, then recomputed the 90% threshold. All 2,880 [shuffle outcomes](../../results/EXP-008h/shuffles.csv) and paired differences agreed. At N = 100 and epoch 120 the baseline's mean largest component fraction was 0.3317 versus 0.9767 shuffled. The shuffle preserves edge count and weight distribution but changes degrees and row budgets. This contrast alone cannot identify a mechanism.

## Decision and limits

At 90%, only constant Fiedler at N = 36 passed both late checkpoints in any learned runs (seeds 0, 2 and 4). The requirement was at least five of six at **every** primary size. Dropping the row-error check changes no paired count. At N = 64 all six constant-Fiedler runs miss coverage at epoch 120. At N = 100 all six reach full coverage but mean degrees span 10.46–16.76. Across the four secondary mass levels the best paired count was 4/6, again at N = 36.

**Exploratory countercheck.** On constant Fiedler, I kept the largest whole-group prefix with at most 3N edges, using the same rounding. All 36 primary late matrices attained degree six and full connectivity with original row errors below 0.0085. Retained mass varied from 99.11–99.98% at N = 36 to 55.59–83.36% at N = 100. At stress size 144 coverage stayed at least 143/144 while retained mass fell to 25.38–26.76%. This imposed sparsity after seeing the results. It cannot rescue H033. Test a frozen edge budget against degree-matched controls and fresh seeds before interpreting this as useful structure. Two snapshots cannot establish edge persistence or convergence.
