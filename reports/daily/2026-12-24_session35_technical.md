# Session 35 | Longer distances from random graphs of degree four, and why they are not a sheet

24 December 2026 | [Design](../../experiments/EXP-012/SPECIFICATION.md) | [Decisions](../../results/EXP-012/decisions.csv) | [Role 6](../negative_results/adversarial_review_session35.md)

**H059a, H059b, H059c and H059d [OBSERVED].** The gates passed, but they do not show a two-dimensional space. Role 6 vetoed stage credit and SPACE stays at 2/4. At N up to 196 the action gives longer distances than a matched random control. The states are patches with many defects, joined by tubes and handles, and their distances and ball sizes depend on the annealing schedule. [Session 37](2026-12-24_session37_technical.md) tests that dependence.

## Design

Every vertex has four links. The graph is bipartite and connected, and short cycles share at most one edge. Random swaps are accepted with a Metropolis rule that favors high total Ollivier curvature. No coordinates, distances or target size enter the rule. For these graphs the action is the sum over edges of [1 - s/2]_+, where s is the number of squares on the edge. The control arm R makes the same moves with the action switched off. Five sizes, six seeds each, 30 temperatures with 150 sweeps.

## Results

Medians over six seeds.

| N | Mean distance, action on | Action off | Square torus | Edges in exactly two squares, on | Off | Index, on | Off |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 36 | 3.02 | 2.71 | 3.09 | 0.82 | 0.21 | 0.510 | 0.620 |
| 64 | 4.75 | 3.24 | 4.06 | 0.74 | 0.08 | 0.083 | 0.643 |
| 100 | 5.98 | 3.67 | 5.05 | 0.75 | 0.04 | 0.064 | 0.600 |
| 144 | 6.11 | 4.00 | 6.04 | 0.75 | 0.01 | 0.104 | 0.645 |
| 196 | 6.82 | 4.28 | 7.04 | 0.71 | 0.01 | 0.084 | 0.650 |

* **H059a.** The distance ratio to the control passed its floor in 6, 5, 6 and 6 of 6 seeds at N = 64, 100, 144 and 196. Median ratios were 1.46, 1.63, 1.53 and 1.59.
* **H059b.** The registered slope of log distance on log N was **0.476**, 95% bootstrap interval [0.446, 0.507], and 0.268 [0.264, 0.271] in the control. A square torus has 0.5. The value depends on the smallest size. Without N = 36 the slope is 0.329 [0.249, 0.406].
* **H059c.** At least 60% of edges lay in exactly two squares in all 24 runs from N = 64 up.
* **H059d.** The obstruction index at N = 196 was 0.165 times its value at N = 36 with the action and 1.049 times without it.

Mean ball sizes at N = 196:

| Radius | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| Action on | 5 | 13.0 | 25.0 | 41.0 | 62.0 | 87.8 |
| Infinite square grid | 5 | 13 | 25 | 41 | 61 | 85 |
| Action off | 5 | 16.6 | 47.0 | 106.3 | 168.1 | 194.2 |

## Why this is not a sheet

We first read the ball sizes as a match with the square grid. The review showed otherwise.

* The value 13.0 at radius 2 is an identity. It equals 17 minus twice the mean number of squares per edge, so it repeats that the action reached about one square per vertex.
* The mean hides a wide spread. At N = 196 only 54 of 1,176 vertices match the grid through radius 4, and balls of radius 4 range from 19 to 67 vertices.
* No graph is a closed surface. The largest flat patch at N = 196 has 24 to 55 vertices. There are 8 to 13 independent loops that cannot be contracted, against 2 on a torus.
* A family of thin tubes, which is one-dimensional, passes all four gates. Their severity was low.
* With 1,500 sweeps instead of 150 the action falls and the balls of radius 3 to 5 shrink to 23.2, 35.3 and 49.8 vertices. The agreement with the grid disappears.

## What is known exactly

The action is zero when every edge lies in at least two squares. A connected graph with exactly two squares on every edge is a torus or a Klein bottle, since the numbers of vertices, edges and squares give Euler characteristic zero. No run reached such a state. Median action was 2.5 at N = 36 and 32.5 at N = 196, and 5% to 15% of edges had fewer than two squares.

## What is imposed

Degree four, no odd cycles, connection and the short-cycle condition are part of the setup. In a flat sheet of squares the dimension is half the degree, so the number two is an input. The control arm keeps all of these conditions and stays random-like. The longer distances are therefore due to the action.

The original authors describe their degree-four states as locally like a square grid. They report separate pieces for a mean-field form of the action and say that the exact action excludes them. The specification of this experiment states that incorrectly. They also forbid edges with more than two squares in the transition runs, which we allow, and they give no distance scaling. This session is therefore an extension and not a replication. A run of six seeds without the bipartition gave a lower share of flat edges (median 0.64) and shorter distances (3.93 at N = 64).

## Verification

The [verifier](../verification/check_012.py) recomputed actions as assignment problems, enumerated squares, and recomputed distances, index, slopes and counts for all 66 graphs with separate code. The largest difference was 3.2e-14.

```powershell
$env:PYTHONPATH = 'src'; $env:OPENBLAS_NUM_THREADS = '1'; $env:MKL_NUM_THREADS = '1'
python reports/verification/check_012.py
python -m pytest -q tests/test_session35.py
```

The primary run took 380 seconds of 1,500 allowed.

## Limits

Annealing had not converged. The action per vertex rises from 0.07 at N = 36 to 0.17 at N = 196, and four of the six largest runs were still improving at the last temperature. Equilibrium behavior and sizes above 196 are unknown from this experiment. The torus index ratio quoted in the specification (0.43) should read 0.46.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
