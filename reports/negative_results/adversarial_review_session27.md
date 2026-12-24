# Session 27 skeptical review of EXP-008p

**Role 6 decision.** Accept H051a as [DERIVED] for the exact continuation from the six archived coefficient arrays. H051b is [REFUTED] under the registered finite census, with one successful seed out of six. No stage credit. This is a mathematical argument supported by two exact arithmetic implementations. No formal proof assistant was used.

## Arithmetic and scope

I checked [the statement frozen at 2d3faea](../../experiments/EXP-008p/SPECIFICATION.md), [implementation](../../experiments/EXP-008p/run_exp008p.py), [decision rows](../../results/EXP-008p/decisions.csv) and [intervention census](../../results/EXP-008p/perturbations.csv). The exact inputs are binary64 weights and drives saved after computing empirical MI and regularized curvature. Conversion by Fraction of a Python float retains the exact binary value. From this point the budget, cap and update coefficients are rational. Decimal summaries are display values. This boundary leaves earlier estimation, transport and floating-point errors outside the certificate.

For an edge e let d be its unperturbed drive and S the larger of the two incident drive sums including d. A symmetric edge multiplier gives the same numerator at both endpoints. With positive drives and radius r below one the edge's normalized proposal increases in its own multiplier and decreases in each competitor's multiplier. Therefore a lower bound on the capped minimum is

~~~text
L = min(17/80, (17/20) d(1-r) / [d(1-r) + (S-d)(1+r)]).
~~~

Replacing r by -r gives the upper bound U. The larger total remains the relevant one at these simultaneous competitor extremes. Joint attainability of the lower and upper extrema for different edges is unnecessary.

At every vertex compare each initially included edge e with every excluded edge f. Let g be the minimum over their starting weight differences and all L(e) minus U(f). For g positive, while the initial mutual graph applies the next difference is at least (13/20)g + (7/20)g = g. This preserves all directed memberships and hence the mutual graph, so the same archived curvature remains applicable at the next step. Induction closes the argument even with adversarial time variation inside the box. It certifies membership, allowing reordering within each group. For r = 0 the target B is constant, and W(t) = B + (13/20)^t (W(0)-B) converges geometrically. Membership invariance at positive radius does not by itself imply convergence of the weights.

All six gaps are positive at 1e-8, the smallest about 1.29109e-7 in weight units. Largest passing grid radii in seed order are 0.01, 0.0001, 0.001, 0.001, 0.0001 and 0.001. These are lower bounds. Negative margins at larger radii indicate an inconclusive sufficient test. There is no claim of a sharp instability boundary, an exact real-valued entropy calculation, or future behavior under fresh spin sampling.

## Controls and independent checks

The [integer verifier](../verification/check_008p.py) reconstructs the source arrays and scales the binary coefficients to integer lattices. It uses direct superior counts and cross-products. Its [record](../verification/check_008p.json) confirms all 78 grid margins and all 3,840 pairs of intervention ticks. Its agreement verifies the rational computations conditional on the same initial NumPy drive evaluation. The primary run took 5.59 seconds.

The eight-vertex swap control has six drives of 1 and one of 1/4 at each vertex. The target gap is 51/500, and after the matching changes the original gap 3/4 contracts against a reversed target. The first strict crossing occurs at t = 5, as recorded. This synthetic control probes the rank and interpolation logic. It is not a training state. In the primary all-equal control both the initial gap and target gap vanish. To isolate the initial guard, I also used the original separated matching as the drive, put its four edges last in priority, and lowered the initial weight of (0,2) from 1 to 1/4. The top-six memberships still exclude the matching by priority. The code returned initial gap 0, target gap 51/500 and certificate 0, correctly rejecting the tie. This additional control is post hoc.

## What the interventions actually changed

For a single perturbed drive the exact target is fixed up to the first mutual change. Changing the drive affects the normalizations at both endpoints. Strict starting and target membership gaps certify an unchanged row on the entire convex segment. Every other row requires exact ranking at integer ticks, including carried priorities. A directed change alone does not invalidate the current curvature.

As an additional check I directly iterated the two endpoint proposals and convex update with rational arithmetic for the ten interventions with a recorded directed change, stopping at first mutual change or step 40. The following table reports the first affected choices.

| Seed | Perturbed edge and sign | Directed change | Mutual effect |
|---|---|---|---|
| 1 | (3,28) minus, (3,34) plus, (7,28) plus, (31,34) minus | Vertex 3 replaces 28 by 34 at tick 1 except the last case at tick 2 | None through 40 |
| 4 | (41,47) minus, (41,58) plus | Vertex 41 replaces 47 by 58 at tick 1 | None through 40 |
| 4 | (14,27) plus, (14,47) minus, (22,41) minus, (41,47) plus | Vertex 47 replaces 14 by 41 at tick 1 | Lose (14,47), gain (41,47) |

All four positive mutual interventions produce the same transition on the same start. The registered five-seed threshold fails. The two-sided exact 95% binomial reference interval is [0.00421, 0.64123], descriptive for the conditional starts. The negative census entries are scoped to one edge at a time, exactly plus or minus one percent, through step 40. No conclusion about larger perturbations, simultaneous changes beyond the certified boxes, or later graph evolution follows from those entries.
