# Which particle pairs have the lowest energy?

Two particles on a fixed graph can prefer neighboring sites even when the energy has no direct pair term. Each particle selects a site with high curvature. The two best sites could also be far apart.

We used all 36 stored two-particle networks from EXP-062b and EXP-062c, retaining the spins and recomputing the same bulk energy for both archives. This is a new comparison of old states. It has no new random samples. For each model we tried all 30,648 placements. A positive margin means the lowest separated energy exceeds the lowest adjacent energy. The two minima at each size can come from different graphs.

## Three tests, frozen in sequence

1. [Two fixed models](SPECIFICATION.md) at 6f437f2. Adding twice the neighbor mean at coupling 4.2 reproduced the predicted advantage of 0.85 at 36 vertices. At 48 it favored separation by 1.05. On graph b/48/5 the best separated pairs were six and seven edges apart. Both strong predictions failed. [Exact results](results.json) · [Independent check](REVIEW.md)
2. [Variable multiplier](envelope/SPECIFICATION.md) at cdf1d3d. With local coefficient 4.2 the strict interval for both sizes was (4, 1471/140). Restricting to unfrustrated bipartite four-regular graphs gave (4, ∞). Both predictions of an empty intersection failed. The sum of the coefficients varies here. [Certificates](envelope/results.json) · [Independent check](envelope/REVIEW.md)
3. [Constant total weight](normalized/SPECIFICATION.md) at 6951b8a. A fraction t of the weight multiplies the neighbor mean and the rest multiplies local curvature. At total weight 4.75 no fraction worked at both sizes, confirming N1 and N2. At 12.6 the full and restricted collections both gave the open interval (4/5, 1). The test at t = 4/5 detects an isolated tie that a sign-change search could miss. [Certificates](normalized/results.json) · [Independent check](normalized/REVIEW.md)

At t = 6/7, the 36-vertex margin changes from −19/112 to +11/20 between the two weights. In each case 28 graphs favor contact, three tie and five favor separation. Positive rescaling cannot reorder placements on a single graph. It can change which graph attains each pooled minimum because the bulk energy varies.

## Reproduction and limits

Run check.py in each of the three directories from the project environment. The independent scripts certify integer transport costs with linear programming and solve line feasibility inequalities. The primary scripts use equal-mass assignments and lower envelopes. They refuse to overwrite results. To reproduce them use a disposable copy without the three generated results.json files, then run screen.py, envelope/analyze.py and normalized/analyze.py in order. The three primary calculations took under one, four and seven seconds respectively.

The physics question concerns contact, the mathematics concerns exact finite minima and the computational control checks every pair. A field sum is insufficient to identify a force or a mixing time. The stored networks are a selected subset of possible outcomes. Independent review changed the research direction from selecting a coefficient on two examples to controlling the total weight and testing on fresh, preregistered runs. None of these comparisons changes the evidence ledger.
