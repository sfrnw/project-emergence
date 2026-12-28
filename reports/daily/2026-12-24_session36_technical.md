# Session 36 | In a weak-coupling limit bits count squares, and the count favors closed pieces

24 December 2026 | [Design](../../experiments/EXP-013/SPECIFICATION.md) | [Proof](../../mathematics/proofs/bits_count_squares.md) | [Decisions](../../results/EXP-013/decisions.csv) | [Role 6](../negative_results/adversarial_review_session36.md)

**H060a and H060b [OBSERVED]. H060c and H060d [REFUTED].** Scaling limit and minimizers [DERIVED]. No stage credit. In the limit of many weakly coupled bits in equilibrium, the action they induce on these graphs favors small closed pieces.

The graph phases are not new. [Gorsky and Valba (2021)](https://arxiv.org/abs/2101.04072) used the same uncapped square count with the short-cycle condition. They report isolated hypercubes and, when connection is required, a closed chain of weakly coupled hypercubes, including degree 4 at N from 128 to 512. We found this paper only during review. What we add is the derivation from Ising bits, the exact list of minimizers with the 14-vertex piece, and the comparison with a capped action. We searched only briefly for other prior work.

## Question

Session 35 used a curvature action chosen by hand. Here the weight of a graph comes from bits. Put M independent Ising copies with coupling J on the edges, let them equilibrate, and weigh the graph by Z^M, the partition function of all copies.

## Exact statements

For bipartite graphs of degree 4 with independent short cycles, let t = tanh J.

* When J goes to 0 and M t^4 goes to beta, the weight tends to exp(beta Q) up to a common factor. Q is the number of squares.
* Q is at most 1.5 N. Equality holds only for disjoint closed pieces with 14 or 16 vertices. The 16-vertex piece is the 4-cube.
* The curvature action equals 2N - 2Q as long as no edge has three squares. It gives nothing for a third square, while bits do. Closed pieces have zero curvature action too, so the cap makes sheets possible and does not select them.

A flat sheet has Q = N, two thirds of the maximum.

## Results

Medians over eight seeds. Distances are within the largest piece.

| Action | Connected | N | Q/N | Edges with three squares | Mean distance | Pieces |
|---|---|---:|---:|---:|---:|---|
| Squares | no | 32 | 1.50 | 100% | 2.1 | two 4-cubes in 8 of 8 |
| Squares | no | 64 | 1.36 | 76% | 3.3 | at least one closed piece in 8 of 8 |
| Squares | no | 112 | 1.42 | 86% | 3.3 | at least one closed piece in 8 of 8, median five |
| Squares | yes | 64 | 1.25 | 56% | 4.9 | one |
| Squares | yes | 112 | 1.28 | 63% | 8.0 | one |
| Curvature | yes | 64 | 1.08 | 23% | 4.6 | one |
| Curvature | yes | 112 | 1.03 | 20% | 5.7 | one |

* **H060a** passed with 8 of 8 at each size.
* **H060b** passed. Three-square edges made up at least 45% in 8 of 8 runs with the square action at both sizes, and at most 35% in 8 of 8 with curvature.
* **H060c** failed. The largest error against the limit was 5.54, 3.91, 1.85 and 0.476 at t = 0.4, 0.3, 0.2 and 0.1. It falls at every step, but the registered bound at t = 0.1 was 0.25. Role 6 computed the leading correction. It is 48 t^2 and comes from hexagons, which predicts 0.480 at t = 0.1. The registered bound was unreachable for this sample. The limit itself is not in doubt.
* **H060d** failed. With the exact Ising weight at t = 0.3 on 16 vertices, 8 of 12 runs ended at the 4-cube and 10 were required. The other four ended with 21 or 22 squares. Role 6 computed the exact chance of ending at the cube under this schedule, 0.695, so 8 of 12 is typical and the threshold was too strict. At t = 0.3 the weight is still far from its limit.

When the graph must stay connected, the square action gives elongated graphs. At N = 112 two of eight runs have Q/N = 1.3125, the value for a ring of seven 4-cubes with one link cut in each. Mean ball sizes in these two runs are 1, 5, 11.75, 18.5, 25.25, 33.9 and 42.9, a growth of about seven vertices per step. Three other seeds are wider, with 11 to 14 vertices per step at larger radius. In a sheet the step grows by four each time. Mean distance rises from 4.9 to 8.0 between N = 64 and 112 with the square action, and from 4.6 to 5.7 with curvature.

## Verification

The [verifier](../verification/check_013.py) enumerated squares and pieces in all 68 graphs with separate code. It recomputed the Ising sums by eliminating one spin at a time, on its own sample of graphs, and found the same decrease with t (1.85, 1.31, 0.62, 0.16 on graphs with 20 to 22 squares).

```powershell
$env:PYTHONPATH = 'src'; $env:OPENBLAS_NUM_THREADS = '1'; $env:MKL_NUM_THREADS = '1'
python reports/verification/check_013.py
python -m pytest -q tests/test_session36.py
```

The primary run took 201 seconds of 1,500 allowed.

## Limits

**The curvature runs were not at their minimum.** Role 6 found that at N = 112 every graph from the square action has a lower curvature action (7 to 11) than every graph from the curvature action itself (12 to 18.5). The sheet-like look of the curvature runs therefore reflects how the annealing proceeds, or the number of available graphs, and not what the action prefers. Session 37 tests this directly.

The proof covers bipartite graphs of degree 4 in one limit. At fixed beta and growing N random graphs win. The estimated crossing grows like (17/24) ln N. Role 6 also checked eleven couplings from t = 0.05 to 0.99 and found that the closed pieces outweigh an infinite sheet per vertex at each of them. Other couplings, fields and finite equilibration are open. The 40 graphs of H060c were annealed toward squares. They contain only four square counts, and 25 of them are the 4-cube.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
