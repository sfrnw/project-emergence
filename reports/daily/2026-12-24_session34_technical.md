# Session 34 | What a curvature action selects among cubic graphs

24 December 2026 | [Design](../../experiments/EXP-011/SPECIFICATION.md) | [Theorem](../../mathematics/proofs/cubic_curvature_ground_states.md) | [Decisions](../../results/EXP-011/decisions.csv) | [Role 6](../negative_results/adversarial_review_session34.md)

**H058a, H058b, H058c and H058d [OBSERVED]. Ground state bounds [DERIVED].** No stage credit. The circle reported by [Kelly, Trugenberger and Biancalana (2021)](https://arxiv.org/abs/2008.11779) is recovered when odd cycles and separate components are excluded. When triangles are allowed, as in the space defined in their Section 2.1, other graphs have lower action. Among connected graphs the minimizer is a ring of small pieces, whose large-scale shape is again a circle.

## The model

A cubic graph on N vertices gets weight exp(-beta A), where A is minus the total Ollivier curvature. Cycles of length at most five may share at most one edge. The paper reports that low-action states were always prisms or Mobius ladders, both discrete circles with A = 0. For graphs of girth at least 4 it proves convergence to a circle. For the larger space it argues that the short-cycle condition suppresses triangles.

## Exact statements

* With triangles allowed A is at least -N/10. Equality needs disjoint copies of one 10-vertex tile, K4 with three vertices replaced by triangles.
* For connected graphs with N > 10, A is at least -N/15. A ring of k tiles attains it for N = 10k, k at least 2, and Role 6 showed that nothing else does.
* Joining tiles by two cuts each, like the vertices of any simple 4-regular graph, gives A = 0. That is the action of the circle.
* The prism on 2n vertices is bipartite only for even n, the Mobius ladder only for odd n. Both have 4n symmetries for n at least 5.

Complete enumeration of the 19 connected cubic graphs on 10 vertices and the 85 on 12 agrees with the bounds. Role 6 extended it to all cubic graphs with up to 16 vertices. The tile is the only one with negative action.

## Annealing results, 20 seeds per arm and size

| Arm | N | Final action | Outcome |
|---|---:|---|---|
| Triangles allowed | 60 | -6 in 18, -3 in 2 | bound -N/10 reached in 18 of 20, no ladder in any run |
| Triangles allowed, connected | 60 | -4 in 15, -2 in 5 | bound -N/15 reached in 15 of 20, no ladder in any run |
| No triangles, connected | 40 | 0 in 19 | 10 prisms, 9 Mobius ladders |
| No triangles, connected | 42 | 0 in 19 | 11 prisms, 8 Mobius ladders |
| Bipartite, connected | 40 | 0 in 20 | 20 prisms |
| Bipartite, connected | 42 | 0 in 20 | 20 Mobius ladders |
| Bipartite | 60 | 0 in 20 | one circle in 6, two or more in 14 |

All 15 connected runs at -4 are the ring of six tiles. Its diameter is 17, against 16 for the prism with 60 vertices.

At N = 120, eight extra runs per arm reached -12 in 2 (any graph) and -8 in 3 (connected). None went below a bound.

## The unexplained alternation

The paper notes that its states alternate between orientable and nonorientable as N grows by 2, and calls for an explanation. Parity gives one for bipartite graphs: N/2 even allows only the prism and N/2 odd only the Mobius ladder. Our bipartite arm shows this alternation in 40 of 40 runs. The arm without a parity constraint gives both types at each size. Parity is therefore a sufficient explanation. We cannot say that it is the actual one. Figure 4 of the paper shows triangles and pentagons in a run with 500 vertices, so that run was not bipartite. The paper does not describe its starting graphs and we have not seen the code. In Role 6's own runs with triangles allowed, ladders appeared in 3 of 320 runs at N from 20 to 50, against 100 of 100 per size in the paper. We cannot explain this difference. [Gorsky and Valba (2021)](https://arxiv.org/abs/2101.04072) also report a bipartite closed ribbon for degree 3 under the short-cycle condition.

## The action does not fix the geometry

| Graph with A = 0 | N = 120 | N = 240 | N = 480 |
|---|---:|---:|---:|
| Prism, mean distance | 15.6 | 30.6 | 60.6 |
| Random tile network, mean distance | 7.6 | 10.2 | 12.8 |
| Prism, obstruction index | 0.057 | 0.028 | 0.014 |
| Random tile network, obstruction index | 0.158 | 0.104 | 0.104 |

Distances double with N in the prism and grow by about 2.6 per doubling in the tile network. The same total curvature therefore covers a circle and a graph with logarithmic distances. Excluding triangles removes the tile networks. The paper's Figure 2(a) already contains a graph with zero action that is not a ladder.

## How many circles

Without the connectivity requirement every union of bipartite ladders has A = 0. Counting labelled graphs gives the exact share of each number of circles if all zero-action graphs are equally likely. At N = 60 the shares for one, two and three circles are 0.46, 0.42 and 0.12. We observed 6, 11 and 3 of 20 ([count](../verification/circle_counting.json), exploratory). The share of a single circle falls to 0.20 at N = 300.

## Verification

The [verifier](../verification/check_011.py) shares no code with the engine. It recomputed the action of all 156 final graphs as assignment problems (largest difference 3.4e-10), enumerated their short cycles, classified components by rails and rungs, and checked each arm's constraints. The curvature formula also matched linear programming on sampled graphs of degree 3 and 4.

```powershell
$env:PYTHONPATH = 'src'; $env:OPENBLAS_NUM_THREADS = '1'; $env:MKL_NUM_THREADS = '1'
python reports/verification/check_011.py
python -m pytest -q tests/test_session34.py
```

The primary run took 117 seconds of 600 allowed.

## Limits

Severity was low for H058a, H058b and H058d. Pilot runs on the same ensembles had already shown the outcomes, and the type in the bipartite arm is fixed by parity. H058c is the most informative test. The wording of H058a in the specification, "the low-action states are not circles", is wrong for connected graphs, because the ring of tiles is a circle at large scale.

Annealing gives low-action states and says little about equilibrium. At fixed beta and growing N random graphs outnumber ladders in every arm. Role 6 estimates the crossover near beta = 1.3 at N = 60 and 2.8 at N = 1,000. With triangles allowed, truncated cubic graphs also have zero action and at N = 60 have about 2e7 times as many labelled copies as ladders, so ladders cannot dominate that space at any beta.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
