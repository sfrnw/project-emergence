# EXP-017 | Do random graphs crystallize into perfect closed sheets?

Session 40, RQ02/RQ03/RQ08. No stage credit without a separate cross-model audit.

## Why this experiment

Annealing froze with defects at N = 100 to 400. Exploratory holds at one temperature just below melting formed perfect surfaces at N = 48 and 64. This is a test on unused seeds of how often that happens and of what forms.

Earlier work. [Chen and Plotkin (2013)](https://doi.org/10.1103/PhysRevD.87.084011) simulated a graph model with an energy for near-constant degree and local rotational symmetry. They report low-energy states that are almost triangulations of two-dimensional manifolds, with handles and intersections, and a first-order transition. [Kelly, Trugenberger and Biancalana (2019)](https://arxiv.org/abs/1901.09870) report graphs that are locally like a square grid. We look for states without any defect and compare their shapes with the exact list of Sessions 38 and 39.

## Design

Random bipartite graphs of degree 4 with at most two common neighbors per pair, connected, edge switches as before. First 200 sweeps at beta = 1. Then a hold at beta = 3.2, checked every 500 sweeps. A run stops when the energy is zero or at its limit.

| Arm | Rule | N | Seeds | Limit in sweeps |
|---|---|---:|---:|---:|
| two-square | energy 1, 1/2, 0, 1 for 0, 1, 2, 3 squares | 36 | 24 | 1,000,000 |
| two-square | same | 48 | 24 | 3,000,000 |
| two-square | same | 64 | 24 | 3,000,000 |
| two-square | same | 80 | 12 | 3,000,000 |
| curvature | energy 1, 1/2, 0, 0 | 48 | 24 | 3,000,000 |

Seeds start at 6000. Exploratory runs used seeds 0 to 7.

## Hypotheses

- **H064a.** With the two-square rule at least 22 of 24 runs at N = 36 and 18 of 24 at N = 48 reach energy zero, and every graph that does is a closed flat torus or Klein bottle.
- **H064b.** At N = 64 at least 10 of 24 runs reach energy zero.
- **H064c.** The median time to energy zero at N = 64 is at least three times that at N = 48. Runs that do not finish count as longer than the limit.
- **H064d.** At N = 64 at least 70% of the perfect surfaces have width at least 8. The exact share is 0.899.
- **H064e.** With the plain curvature rule at N = 48 at least 25% of the first zero-energy graphs are chains. The exact share is 0.405.

Report every run, times, family and width of each surface against the exact shares, and exact 95% binomial intervals. Record the graph at every new lowest energy. N = 80 is descriptive.

## Controls and verification

Energy zero leaves no room for defects, so damaged sheets cannot pass. An independent verifier recounts squares, builds the closed surface from its squares, computes the Euler characteristic and orientability by gluing, finds the shortest non-contractible loop with its own method, and recognizes chains by edges in three squares.

Budget: ten processes that opt out of power throttling, 3,600 seconds, 10 MB.

## What this cannot show

Degree four, no odd cycles, at most two common neighbors and a preference for two squares per edge describe a surface locally. Two-dimensionality is an input. What the runs can show is that a random graph finds a globally consistent closed surface without coordinates. The sizes are small.
