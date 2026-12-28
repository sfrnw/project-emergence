# Session 40 | Random graphs that close into perfect flat surfaces

24 December 2026 | [Design](../../experiments/EXP-017/SPECIFICATION.md) | [Runs](../../results/EXP-017/decisions.csv) | [Role 6](../negative_results/adversarial_review_session40.md)

**H064a, H064c, H064d and H064e [OBSERVED]. H064b [REFUTED]**, 9 of 24 where 10 were required. No stage credit. Role 6 vetoed a change, and SPACE stays at 2/4. Two-dimensionality is built into the local rule. What the runs find without coordinates is a globally closed surface.

## Design

Random bipartite graphs with four links per vertex and at most two common neighbors per pair were held at beta = 3.2 with random edge switches. An edge in 0, 1, 2 or 3 squares costs 1, 1/2, 0 or 1. A run stops at the first moment when the total energy is exactly zero. By the [classification](../../mathematics/proofs/zero_action_sheets_or_chains.md) such a graph is a square grid on a flat torus or Klein bottle, without any defect.

The starts are close to uniformly random. At N = 64 they have 19 squares on average, against 64 in a perfect surface.

## Results

| Rule | N | Reached energy zero | Exact 95% interval | Median sweeps |
|---|---:|---:|---|---:|
| two-square | 36 | 24 of 24 | 0.86 to 1.00 | 94,000 |
| two-square | 48 | 23 of 24 | 0.79 to 1.00 | 236,000 |
| two-square | 64 | 9 of 24 | 0.19 to 0.59 | above 3,000,000 |
| two-square | 80 | 3 of 12 | 0.05 to 0.57 | above 3,000,000 |
| curvature | 48 | 24 of 24 | 0.86 to 1.00 | |

* **H064a** passed. All 59 final graphs of the two-square rule are perfect surfaces. That they are surfaces follows from the theorem. The number of successes is the empirical part.
* **H064b** failed by one run.
* **H064c** passed. The time ratio between N = 64 and 48 is above 12.7. The specification had fixed that unfinished runs count as longer than the limit.
* **H064d** passed. All nine surfaces at N = 64 have width 8 or more. This was a weak test, since the exact share is 0.899.
* **H064e** passed. Under the plain curvature rule 15 of 24 runs ended in a chain.

Zero-energy graphs are extremely rare. Role 6 estimates one in 10^20 allowed graphs at N = 36 and one in 10^54 at N = 64. Runs without the energy never came close.

## First shapes do not follow the exact counts

The specification asked for this comparison and the first summary left it out. The review caught that ([table](../verification/first_shapes_017.json)).

| N | Shape | Exact share | First formed |
|---:|---|---:|---:|
| 36 | torus, width 8 | 0.085 | 11 of 24 |
| 36 | Klein bottle, width 6 | 0.511 | 5 of 24 |
| 48 | width 8, either kind | 0.440 | 16 of 23 |
| 48, curvature rule | chain | 0.405 | 15 of 24 |

At N = 36 and 48 wide surfaces form first more often than counting predicts. Arrival is a matter of dynamics and not of equilibrium.

## What stops the other runs

All 25 unfinished runs have a different closed surface as their lowest state. In 22 it is a projective plane plus two extra links (energy 2), in 3 a sphere plus four extra links (energy 4). The slow step is a change of topology. Session 41 explains these energies.

## Limits

Runs stop at first arrival. Role 6 continued some of them. Surfaces at N = 36 and 48 stayed perfect for 150,000 sweeps. At N = 64 they left the perfect state 4 times in 2 million sweeps, so the equilibrium share there is unknown. An advantage of holding over slow annealing is not established (1 of 12 against 9 of 24 at N = 48 within 100,000 sweeps, p = 0.11). Degree, bipartition, connection, the limit on common neighbors and the preference for two squares are imposed. No scaling law can be fitted from four sizes.

## Earlier work

[Chen and Plotkin (2013)](https://doi.org/10.1103/PhysRevD.87.084011) report near-triangulations of surfaces from a graph energy, with handles. [Kelly, Trugenberger and Biancalana (2019)](https://arxiv.org/abs/1901.09870) report grid-like graphs up to defects. A short search found no defect-free closed case. That does not establish priority.

## Verification

The [verifier](../verification/check_017.py) rebuilt 308 graphs from their squares. It computed the Euler characteristic, the first homology modulo two, orientability by gluing squares and the shortest loop with a nonzero class, and agreed on every run. Role 6 matched all 59 surfaces with the exact lists by isomorphism.

```powershell
$env:PYTHONPATH = 'src'; $env:OPENBLAS_NUM_THREADS = '1'; $env:MKL_NUM_THREADS = '1'
python reports/verification/check_017.py
python -m pytest -q tests/test_session40.py
```

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
