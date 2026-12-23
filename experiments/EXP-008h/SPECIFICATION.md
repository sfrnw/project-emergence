# EXP-008h | H033 | Weight concentration and connected coverage

**23 December 2026 · Session 9 · RQ01, RQ02, RQ15**

## Scope and estimand

This is a predeclared retrospective analysis. Session 8 already exposed fixed-threshold outcomes. No learned system is retrained. The hypothesis concerns the existing trajectories only. No new out-of-sample claim or stage promotion is possible.

Can thresholding by retained mass instead of a fixed fraction of a row budget reveal a sparse connected graph that persists at both late checkpoints? H033 predicts at least one of the four learned modes will meet the coverage, sparsity and budget checks together. The null is that every learned arm fails on at least one primary size.

## Frozen design

Use all 144 EXP-008g archives with sizes 36, 64, 100 and 144, seeds 0 through 5, four learned modes and two fixed controls. Use the same fixed matrix at all three checkpoints. Analyze 40 descriptively. Require both 80 and 120 for each passing trajectory. Report 144 separately. Do not mix or interpolate sizes.

1. Symmetrize only within 1e-10 numerical tolerance. Reject nonfinite, negative and nonzero-diagonal inputs beyond tolerance. Rank undirected positive weights by descending value, grouping ties by nearest 1e-12 absolute weight. Include a whole group or none. Use original weights for mass. Retain the smallest prefix carrying at least 90% of total weight, allowing a relative 1e-12 summation tolerance. Record actual retained mass, cutoff weight, LCC fraction, number of components, mean degree and isolated fraction.
2. Find the first prefix reaching at least 98% of vertices in one component. Record its mass and mean degree. Record missing if unreachable. Also measure 50%, 75%, 95% and 99% as descriptive sensitivity only. Reconstruct the old strict 8% threshold. Record the largest absolute deviation of row sums from 0.85.
3. Primary per-epoch gate at 90% mass requires LCC fraction at least .98, mean degree at most 6 (50% above supplied four-regular references), and maximum row error at most .0085 (1% of the budget). A mode passes when at least five of the six seeds pass at both late epochs at each primary size. Report pass counts without the budget gate separately. This tests persistent coverage at two times, not persistence of individual edges.
4. Supplied torus and random 4-regular graphs must pass. Five disjoint K5s must fail. A cycle of at least five K5s, with one weak link per neighboring pair, must disconnect at 90% yet reach coverage after its whole weak tie group. A uniform complete graph must fail sparsity despite full coverage. These constructed diagnostics test rank and ties independently of row budgets.
5. For each learned matrix shuffle its upper triangle including zeros 10 times, mirroring exactly, with NumPy SeedSequence keyed by [809, arm index in sorted learned names, N, seed, epoch, replicate]. Compare paired LCC differences at 90% against the average shuffle. This null preserves the weight multiset and edge counts, not degrees or capacities. Never apply the row gate to these shuffles. Report means, ranges and paired values across the six original seeds. Matched seeds, repeated epochs and reused streams preclude independent-sample inference. No p-values or fitted dimension.
6. Budget one CPU process, single BLAS thread, under 30 minutes and 100 MB output. Save raw summaries, provenance, control diagnostics and automated checks. Independent Role 6 reviews implementation and conclusions.
