# Frozen finite comparison before the neighborhood-coupling experiment

29 December 2026. This is a new post-hoc calculation on previously inspected archives. It is separate from all primary hypotheses. The two benchmark energies and some occupancy outcomes are known from [the earlier review](../../negative_results/adversarial_review_exp062c.md). No fresh simulations enter this screen.

## Question and predictions

Does the proposed neighborhood coupling select adjacent occupied vertices across the stored geometries, or only reverse the particular comparison used to motivate it? For a fixed graph and fixed spins the two-particle term is additive. We can examine all pairs without sampling.

1. Reproduce the previously stated point-coupling energies at 36 vertices for the stored two-particle states b/0 (adjacent) and c/3 (distance four). Check the claimed neighborhood-coupling advantage of at least 0.85 for the adjacent state. A discrepancy invalidates the numerical example.
2. Strong prediction. On every stored coupled graph whose curvature field varies, the lowest neighborhood energy over adjacent pairs is strictly below that over nonadjacent pairs. A tie or reversal falsifies this statement. Compare with the point term using the same graphs.
3. Restricted prediction. Within each size, pooled over the stored four-regular bipartite coupled graphs with no frustrated edges, the minimum energy over adjacent pairs is strictly below the minimum over nonadjacent pairs for the neighborhood model. Record both minima, all winning configurations and all distance ties. A missing class is inconclusive. Report a second comparison over all stored coupled graphs, without filtering. No claim of global optimality over possible graphs is admissible.

## Inputs and operations

Use the untouched terminal graphs and spins of every coupled two-particle run from EXP-062b and EXP-062c (10 seeds at 36, 8 at 48 per archive). Keep repeated geometries as separate rows. The two interventions use (coupling, neighbor coefficient) of (19/4, 0) and (21/5, 2). For each unordered pair subtract the coupling times the sum over its two vertices of scalar curvature plus the coefficient times the neighbor mean. Retain the common spin, degree, squared-curvature and nonedge congestion terms at (J, lambda, gamma, eta) = (-13/2, 11, 5, 2). Compute lazy curvature from the graph with equal-mass transport assignments and exact rational accumulation. Check against stored scalar curvature within 1e-10. Independently validate optima by a direct pair enumeration using separate transport computations. Verify the constant-field tie on a periodic 6 by 6 grid and a synthetic field favoring opposite corners of a six-cycle.

## Reporting and resources

These are deterministic finite comparisons. Report counts and exact margins without p-values. Do not treat stored states as an independent sample, infer equilibrium probabilities, alter the score, or infer a direct two-body force. Bound this calculation to one worker, 180 seconds target, and 5 MB of output. Save the code and result beside this specification. Any later dynamics must have its own frozen specification.
