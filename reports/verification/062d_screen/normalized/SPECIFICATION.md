# Does neighborhood averaging survive a fixed total field weight?

This exploratory challenge follows the [coefficient scan](../envelope/REVIEW.md). At multiplier 6 and local coefficient 4.2 the old test applied a total weight of 29.4 to a constant field. That increase might confound the comparison of different graphs. It cannot change a strict within-graph ranking at a fixed mixing fraction.

Keep exactly the [same stored pairs, graph sets, spins and bulk energies](../SPECIFICATION.md). Let the occupation term at vertex i be minus B times ((1−t) R_i + t mean_neighbor(R)_i), for real t in [0,1]. This normalization fixes the response to a constant field, without promising equal variance on irregular graphs. Primary B = 19/4 reproduces the point model at t = 0. Secondary B = 63/5 reproduces the proposed neighbor model at t = 2/3. Use B = 147/5 at t = 6/7 as a positive control for the previous scan. Include t = 1 (neighbor only) explicitly.

N1 predicts no t gives strict pooled contact preference at both sizes in the full archive at primary B. N2 predicts the same under restriction. Refute each on any qualifying point or interval. For both weights report the complete exact preference sets for the two sizes and their intersection, including boundary ties. At t = 0, 2/3, 6/7, 1 also report how many individual graphs favor contact, tie or favor separation. Verify that only pooling can change the sign when varying B at fixed t. No p-values or claims about a sampled ensemble.

Use exact rational lines and all breakpoints, checking against the full pair lists and an independent calculation. Empty sets of inputs invalidate that comparison. Target 120 seconds on one worker and under 5 MB archived. No new simulations or changes to the earlier hypotheses or score.
