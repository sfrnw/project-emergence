# Session 41 | Bits on links cancel odd edges, and energy becomes topology

24 December 2026 | [Theorem](../../mathematics/proofs/bits_make_closed_surfaces.md) | [Design](../../experiments/EXP-018/SPECIFICATION.md) | [Exact weights](../../results/EXP-018/weights.csv) | [Runs](../../results/EXP-018/decisions.csv) | [Role 6](../negative_results/adversarial_review_session41.md)

**H065c and H065d [OBSERVED]. H065a and H065b [REFUTED].** Selection in the weak-coupling limit and the topological identity [DERIVED]. No stage credit. Summing over two kinds of bits gives closed flat surfaces the largest weight in the limit of many weakly coupled bits. At finite coupling this can fail. The dynamics under this weight ends in many small closed spheres.

## Two kinds of bits

Session 36 put bits on vertices. In equilibrium they reward every square and crumple the graph into closed pieces of 14 or 16 vertices. Now every edge also carries one bit tau = 1 or -1, and every square contributes the product of its four edge bits. Summing over tau leaves a factor tanh(h) for every edge that lies in an odd number of squares, with h a field on the edge bits. At h = 0 such edges cancel completely.

In the allowed class an edge has at most three squares, so a cancelled edge has one or three. Together with the reward for squares this makes flat tori and flat Klein bottles the graphs of largest weight in the weak-coupling limit, once the cost c of an odd edge exceeds a quarter of the reward beta. No curvature or distance enters.

## An energy that is a topological number

Call a link in no square a long link. If every edge lies in 0 or 2 squares, removing the long links leaves closed surfaces and single vertices, and

**number of long links = 2 x Euler characteristic of what remains.**

A sphere has eight corners and costs four long links, a projective plane four corners and two links, a torus or Klein bottle nothing. Size and shape do not matter. This explains the energies 4 and 2 at which runs of Session 40 got stuck.

## Exact weights at finite coupling

All bits were summed exactly, without any limit, for catalogs of 60 random graphs plus every exact zero-energy graph.

| Odd-edge cost c / beta | Flat surface has the largest weight within our catalog |
|---:|---:|
| 0, no edge bits | 0 of 12 |
| 0.3 | 10 of 12 |
| 1 | 12 of 12 |

* **H065a** required all 24 cases with edge bits and failed with 22.

**The failure is larger than the table shows.** Our catalog was too small to find the true maximum. Role 6 searched more widely and found graphs with a larger weight than any flat surface in six more cases, two of them at c/beta = 1. At most 16 of 24 cases hold.

| N, t | c / beta | Flat surface minus best rival |
|---|---:|---:|
| 28, 0.2 | 0.3 | -2.581 |
| 30, 0.4 | 0.3 | -1.422 |
| 36, 0.2 | 0.3 | -0.177 |
| 36, 0.4 | 1 | -2.126 |
| 36, 0.6 | 0.3 and 1 | -0.056 |

At N = 36 the rival at t = 0.4 and 0.6 is a sphere joined to a projective plane. It has no odd edge, so edge bits cannot remove it. It wins through longer cycles, which count at finite coupling. The effective threshold for c/beta is at least 0.37 and 0.55 in the two recorded misses and not 0.25.

## Dynamics

Random graphs were annealed with the energy induced at c/beta = 1/2. Medians over eight seeds.

| Rule | N | Even final states | Closed surfaces | Largest surface | Vertices outside surfaces | Long links |
|---|---:|---:|---:|---:|---:|---:|
| bits | 100 | 8 of 8 | 8 | 16 | 1 | 34 |
| bits | 196 | 2 of 8 | 19 | 13 | 29.5 | 113 |
| bits | 400 | 7 of 8 | 23 | 19 | 170.5 | 435 |
| two-square | 196 | 5 of 8 | 3.5 | 50 | 0 | 17 |

* **H065b** failed. 17 of 24 runs ended in an even state and 20 were required. In all 17 the number of long links equals twice the Euler characteristic, as the theorem demands. Role 6 confirmed the identity on 176 further even states. All seven failures contain two cubes that share a square.
* **H065c** passed. The largest closed surface held at most 15% of the vertices in 8 of 8 runs at N = 196 and at N = 400. All 394 closed pieces found under the bit rule are spheres, many of them cubes with 8 vertices.
* **H065d** passed. Under the two-square rule, which does not charge for edges in one square, the largest surface is about four times larger.

Pilot runs had already shown small pieces, which the specification does not mention, so H065c and H065d were weak tests. A likely reason for the small pieces is kinetic. An edge has to pass through one square on its way from zero to two, and the edge bits make that step expensive. A rough estimate by Role 6 puts the break-even between many small pieces and one torus near beta = 2 of the sampler, far above the final temperature, while two replayed runs froze between 1.4 and 1.8. Equilibrium was not measured.

## Verification

The [verifier](../verification/check_018.py) rebuilt all cells of the 32 final graphs from adjacency matrices, counted the Euler characteristic and corners, and confirmed the identity. For N = 26 it summed all 2^25 vertex-bit states directly and agreed with the elimination to 2e-14.

```powershell
$env:PYTHONPATH = 'src'; $env:OPENBLAS_NUM_THREADS = '1'; $env:MKL_NUM_THREADS = '1'
python reports/verification/check_018.py
python -m pytest -q tests/test_session41.py
```

## Limits

Degree four, bipartition, connection and the limit on common neighbors are imposed. Edge bits carry signs, so bits and graph together are not a classical statistical model. The sum over edge bits is the step used in [Wegner's duality (1971)](https://doi.org/10.1063/1.1665530), and weights that depend on the Euler characteristic are standard for random surfaces. Largest weight does not mean most probable. The number of ways to split a graph into pieces can outweigh the cost, which Session 42 examines.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
