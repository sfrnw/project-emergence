# Session 39 | Most random flat tori are wide, and annealing leaves defects

24 December 2026 | [Shape law](../../mathematics/proofs/flat_torus_shape_law.md) | [Design](../../experiments/EXP-016/SPECIFICATION.md) | [Runs](../../results/EXP-016/decisions.csv) | [Role 6](../negative_results/adversarial_review_session39.md)

**H063a, H063b, H063c and H063d [OBSERVED]. Shape law [DERIVED].** No stage credit. Severity was low to moderate. The block-size threshold of H063c turned out not to separate a damaged sheet from something that is not a sheet, so that gate carries less weight than intended.

## Rule

Session 38 showed that the curvature action allows thin chains because it does not charge for a third square on an edge. Here a third square costs 1. An edge with 0, 1 or 2 squares costs 1, 1/2 or 0 as before. Graphs of energy zero are then exactly the flat tori and flat Klein bottles on N vertices.

## Counting

No energy built from neighborhoods of fixed radius can tell a wide torus from a long narrow one, once the narrow one is wider than the neighborhood. The number of graphs of each shape decides. For a random labelled flat torus on N vertices the probability that its shortest loop has at least c sqrt(N) steps tends to **1 - 6 c^2/pi^2** for c up to 1.

| Even N | c = 0.5 | c = 0.75 | c = 1 |
|---|---:|---:|---:|
| 4,000 to 4,198, exact mean | 0.852 | 0.660 | 0.393 |
| 16,000 to 16,038, exact mean | 0.850 | 0.658 | 0.387 |
| Law | 0.848 | 0.658 | 0.392 |

**H063a** required agreement within 0.015 and passed. Most random flat tori are therefore wide. For the rule used here, wide tori hold 0.41 of the zero-energy weight at N = 400 and all wide surfaces 0.71. Klein bottles have a comparable total weight but are narrow on average. A local orientation variable would exclude them. We did not run that rule.

## Sampling

**H063b** passed. In six tempering ladders at N = 36 all 202,102 visited states of energy zero were closed flat surfaces. Tori had a share of 0.438 against the exact 0.489. All six ladders were below the exact value, which looked like a bias. A [follow-up](../verification/mixing_016.json) with new seeds resolved every class. At N = 24 the torus share was 0.459 against 0.462, and at N = 36 it was 0.492 against 0.489. Slow mixing with about 200 round trips per ladder is a plausible cause of the first deviation. Widths of tori also vary strongly between ladders.

## Annealing

The block size L is the side of the largest square block of flat vertices that embeds without repeats. A tube scores at most its circumference, and a square torus scores sqrt(N).

| N | Block size, six seeds | sqrt(N) | Flat vertices, median | Flat vertices with the plain curvature action | Energy, median | Vertices within radius 8 | Square torus |
|---:|---|---:|---:|---:|---:|---:|---:|
| 100 | 2, 3, 4, 4, 5, 6 | 10 | 0.82 | 0.70 | 9 | 98 | 95 |
| 196 | 3, 3, 4, 5, 5, 8 | 14 | 0.80 | 0.54 | 20 | 156 | 135 |
| 400 | 5, 5, 5, 5, 6, 6 | 20 | 0.77 | 0.55 | 46 | 215 | 145 |

* **H063c** passed. L was at most sqrt(N)/2 in 5, 5 and 6 of 6 seeds. No run reached energy zero.
* **H063d** passed. The new rule makes more vertices flat than the plain curvature action.

The archived graphs of Sessions 35 and 37 have block sizes from 1 to 7 ([list](../../results/EXP-016/archived_blocks.csv)).

**What a small block means.** Role 6 damaged square tori with random switches until they had the same share of flat vertices as our runs, and scored them.

| N = 400 | Median block | At most 10 | Median energy |
|---|---:|---:|---:|
| Annealed runs | 5 | 6 of 6 | 46 |
| Torus damaged by nearby switches | 9 | 45 of 48 | 59.5 |
| Torus damaged by any switches | 7 | 48 of 48 | 70 |

A damaged sheet therefore passes the gate as well, and 30% of perfect random tori would pass it because they are narrow. The gate shows defects and not the absence of a sheet. An exploratory comparison is more informative. The annealed graphs have smaller blocks than damaged tori at every size (p < 0.006). They are also stuck. All six graphs at N = 400 kept exactly the same energy for 2,000 further sweeps.

## Reading

With a charge on third squares, perfect states are surfaces, and most tori among them are wide. Annealing does not reach perfect states at these sizes. It stops at about one energy unit per nine vertices at N = 400. Role 6 found that a perfect 20 by 20 torus survives heating up to beta 2.2 and melts between 1.7 and 1.5. The log-spaced schedule spends little time near that range. Whether a slower passage through it lets a sheet form is the next question.

## Verification

The [verifier](../verification/check_016.py) counted sublattices in rotated coordinates and obtained identical shares. It laid out coordinate patches with separate code and reproduced all 18 block sizes, flat shares, distances and energies.

```powershell
$env:PYTHONPATH = 'src'; $env:OPENBLAS_NUM_THREADS = '1'; $env:MKL_NUM_THREADS = '1'
python reports/verification/check_016.py
python -m pytest -q tests/test_session39.py
```

## Limits

Degree four and two squares per edge already describe a surface, so two-dimensionality is an input. The labels torus and Klein bottle in the tempering runs were not checked by the second verifier because those graphs were not stored. The zero-energy ensemble says nothing about the states that annealing reaches.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
