# A02 follow-up | Same number of currents, different routes

Frozen after the primary panel at 6222f7f. This is a separate prospective
mechanism check inspired by the observed difference in echo damage. Do not
combine it with the original votes. All classes with exactly two intrinsic
unoriented circuits in by_class.csv enter at the same eight sizes. This stratum
is populated at every size and spans several shapes. Use 48 fresh paired
replicates per class, indexed as in the main panel with seed root [20261227,1022].
Retain the same disk law, timing, toggle, metric, weights and reversal checks.

For each graph and replicate compare three fixed route maps.

1. Intrinsic.
2. Independent uniform matching at each vertex.
3. From 2 merge circuits at shared vertices in a random vertex order, choosing
   uniformly one of the two cross-pairings at each merge, until a single Euler
   circuit remains. Split it at one uniformly chosen vertex using the unique
   alternative that yields two circuits. Reject a broken construction. This is
   an explicit null distribution, not uniform over maps with two circuits.

Run all three both on the same initial disk and a common uniform permutation
of its bits. Preserve particle count exactly. This second initialization is
stationary conditional on mass by bijectivity. Record the match fraction
of routes and actual circuit counts. Keep identical maps if any. Report
mean damage per arm in bits, ratios of means and paired 95% bootstrap intervals
for intrinsic / two-circuit null, 2,000 within-class draws per size using
[1022,2026,N]. Two new finite predictions both require ratio <=.80 at every
size, one on the disk (D), one on the shuffled start (S). A failure at any
size refutes that conjunction. These comparisons test robustness of the
effect under equal dimension of the space of additive invariants. They do
not hold fixed individual invariant values, route lengths or other correlations.
Also display a non-selected trajectory by deterministic key and replicate.
Explicitly label any additional outcome-selected illustration.
