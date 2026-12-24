# EXP-008n | Can longer histories stabilize the same local update?

Session 25, RQ02/RQ03. Prospective, conditional on the six archived EXP-008m L states at epoch 80. Never replace or pool seeds. No stage credit.

## Motivation and hypotheses

Every archived instantaneous graph was connected in EXP-008m. The five-way intersections were small. The endpoint choice may be sensitive to variation in the empirical mutual information (MI) of short histories. A competing explanation is persistent turnover induced by the local update itself. Longer histories change both sampling variance and estimator bias. This is a joint intervention on observation length.

- H049a requires both a reduction in proposal variability and a downstream gain in persistence. In at least five of the six paired states, the long-history one-step disagreement must be at most half the short-history disagreement, with positive short-history disagreement, AND the fraction of persistent edges must increase by at least 0.15.
- H049b requires actual geometric rescue in at least five long runs under all four EXP-008m thresholds (persistent largest component >= .90 of 64 nodes, retained edges >= .50 of final, final fraction with absolute curvature <= .15 at least .45, population SD <= .35). Nulls are the respective complements. No tuning. A failed gate refutes the operational claim only.

## Design

For each seed s=0,...,5 use W80 and priorities from results/EXP-008m/L_s.npz and the same L selector, corrected regularized curvature and endpoint update as frozen in EXP-008m. Use independent fresh streams, first uint32 of SeedSequence([825,64,s,slot]), check no collisions. All histories start independently by slot under the EXP-008k kernel, burn 50, thin 2. Compare short (350 samples) vs long (3500). Carry paired randomness via the same seed. At identical W, short must equal the first 350 long draws. Check this directly for all probe draws. No claim of identical histories after weights diverge.

1. At W80 generate 8 independent histories per length (slots 41 to 48), update once from the same W80 under each, and record each selected mask. For each length, disagreement is mean Jaccard distance (one minus intersection over union) across the 28 unordered mask pairs. These are repeated measurements within a seed. Zero-distance control with identical masks, unit-distance control with disjoint nonempty masks. Exclude empty masks by aborting on any.
2. Run two new trajectories from W80 over epochs 81 through 120 (slots 1 to 40). Preserve weights and selected masks at 80, 90, 100, 110, 120 and final K. Use the same intersection definition as EXP-008m. For an independent check save W80, MI and K for each probe and the first trajectory step, and both arms' W81. Verify common initialization and positivity on candidates, symmetry, zeros elsewhere, max row sum <= .85 + 1e-12, maximum selected degree six at every step. Counterfactual negative control at W80 with constant MI=.01 for every probe must have zero variation. This does not substitute for the stochastic short arm.
3. Report all paired values, mean and sample SD of paired changes in disagreement, retention, component and flat fraction, exact 95% binomial intervals for the two success counts under independent identically sampled starts. Conditional on the original six supports and histories, use intervals descriptively only. Report short-arm success as a reference. Validate by independent rank counts, update replay and intersection metrics. Missing or invalid controls invalidate interpretation. No rescue by shifting windows or excluding isolates.

Single process, single-thread BLAS, 360 s wall budget for primary run including compilation, 20 MB outputs. Preserve partial outputs on failure. Retain all negative outcomes and separate follow-ups.
