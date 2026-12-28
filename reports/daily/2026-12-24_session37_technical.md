# Session 37 | Slower annealing moves the graphs away from a square sheet

24 December 2026 | [Design](../../experiments/EXP-014/SPECIFICATION.md) | [Decisions](../../results/EXP-014/decisions.csv) | [Role 6](../negative_results/adversarial_review_session37.md)

**H061a, H061b and H061c [OBSERVED].** No stage credit. At N = 400, ball sizes near those of a square grid are a passing stage of the annealing. As the curvature action falls, more vertices have a flat immediate neighborhood. At 8,000 sweeps mean distances exceed those of a square torus.

## Design

The graphs, constraints, action and temperatures are those of Session 35. Only the annealing time changes. A new engine tracks common neighbors instead of searching for cycles. It needs about one microsecond per attempted swap, against roughly 60 before, and agrees with the audited engine on energies and constraints for degrees 3, 4 and 6.

## Results

Medians over six seeds. An infinite square grid has 41 vertices within radius 4 and 145 within radius 8.

| N | Sweeps per temperature | Action | Edges in exactly two squares | Within radius 4 | Within radius 8 | Mean distance | Square torus |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 400 | 100 | 75.0 | 0.68 | 43.3 | 209.8 | 8.28 | 10.03 |
| 400 | 1,000 | 45.5 | 0.73 | 38.2 | 149.1 | 9.57 | 10.03 |
| 400 | 8,000 | 29.3 | 0.77 | 33.6 | 99.9 | 13.16 | 10.03 |
| 196 | 8,000 | 12.3 | 0.76 | 33.1 | 87.6 | 9.61 | 7.04 |
| 100 | 8,000 | 5.5 | 0.87 | 34.5 | 75.8 | 6.28 | 5.05 |

* **H061a.** The count within radius 8 fell at every step and was at most 125 in 5 of 6 seeds at 8,000 sweeps. At 1,000 sweeps the median passes close to the grid value of 145 on its way down.
* **H061b.** Distances exceeded 1.1 times the torus value in 5 of 6 seeds at N = 196 and in 6 of 6 at N = 400.
* **H061c.** At least 70% of edges lay in exactly two squares in 5, 6 and 5 of 6 seeds at N = 100, 196 and 400. The action was lower than at 100 sweeps in all six pairs.

The share of vertices with a flat immediate neighborhood rose from 34% to 45% to 55% at N = 400. The largest flat region did not grow steadily. Its median was 37, 66.5 and 46 vertices, with 138 in the best run. The slope of log distance on log N over the three sizes was 0.55, from 0.35 to 0.66 by seed. It does not indicate one-dimensional scaling.

## Reading

Lower action did not bring the graphs closer to a square sheet. Several shapes share action zero, for example the 20 by 20 and 4 by 100 tori. The runs never reached zero, so this does not explain the trend. Its cause is unknown. Before this test the reviewer of Session 35 had found the same trend at N = 196 with an independent sampler.

Together with Sessions 34 and 36 this gives a consistent picture. The value of the total curvature under these constraints does not fix the global shape. We conjecture that selecting a two-dimensional space needs a further ingredient.

The registered gates exclude a square sheet only. Role 6 pointed out that a flat 10 by 40 torus would pass them, with 120 vertices within radius 8. The evidence against a flat surface of any shape is that 45% of the vertices are not flat. Narrow necks are present. At most 2 to 10 cut edges separate a quarter of the vertices, against 40 in a square torus. A single uniform tube is ruled out because shells keep growing up to radius 9 to 14. Whether the graphs form a network of tubes is open, since circumferences were not measured.

## Verification

The [verifier](../verification/check_014.py) recomputed squares from powers of the adjacency matrix, distances, flat regions and all decisions for the 30 graphs. The largest difference was 1.8e-15. Control tori of size 10x10, 14x14 and 20x20 fail H061b as required, and a 4x100 tube passes it.

```powershell
$env:PYTHONPATH = 'src'; $env:OPENBLAS_NUM_THREADS = '1'; $env:MKL_NUM_THREADS = '1'
python reports/verification/check_014.py
python -m pytest -q tests/test_session37.py
```

The primary run took 1,061 seconds of 2,400 allowed.

## Limits

A flat 10 by 40 torus passes the thresholds at N = 400. The runner did not check that the 4 by 100 control misses the sheet value, although the archived control table shows that it does (60 against 145). Annealing is still not equilibrium at 8,000 sweeps, since the action is not zero. Exploratory runs with seeds 0 and 1 had shown the trend before registration, so severity is moderate. Degree four, the bipartition, connection and the short-cycle condition are imposed.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
