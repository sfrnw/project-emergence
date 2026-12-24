# Session 40 skeptical review of EXP-017

**Role 6.** Specification, runner and data came in order. I used my own lattice enumeration and exact isomorphism tests.

## Hypotheses

- **H064a [OBSERVED].** 24/24 and 23/24. All 59 final two-square graphs match the exact lists. That they are surfaces is a theorem and could not fail.
- **H064b [REFUTED].** 9/24, 10 required.
- **H064c [OBSERVED].** Unfinished runs were defined in advance as longer than the limit. The ratio exceeds 12.7.
- **H064d [OBSERVED].** 9/9. The exact share would pass with probability 0.945.
- **H064e [OBSERVED].** 15/24 against 0.405, p = 0.024. The threshold was weak.

## First shapes differ from exact shares [REFUTED at N = 36 and 48]

The specification requires this comparison. The summary omits it.

| Two-square rule | Exact | First formed |
|---|---:|---:|
| N = 36, torus, width 8 | 0.085 | 11/24 |
| N = 36, Klein bottle, width 6 | 0.511 | 5/24 |
| N = 48, width 8 | 0.440 | 16/23 |

Whole-table p is below 0.0001, 0.005 and 0.33 at N = 36, 48 and 64. First arrival reflects kinetics, not counting.

## Is it trivial?

- Starts resemble uniform graphs. At N = 64 they have 19 squares (perfect: 64) and mean distance 3.25 (uniform: 3.25).
- Zero-energy graphs are about 1 in 10^20, 10^34, 10^54 and 10^76 at N = 36, 48, 64 and 80 [DERIVED, sampled constraint factor]. Blind search fails.
- At N = 48, annealing for 100,000 sweeps succeeded in 1/12, holds in 9/24 (p = 0.11). An advantage of holding is not established.

## Obstacle [OBSERVED]

All 25 unfinished runs have another closed surface as lowest state: 22 projective planes with two extra edges (energy 2), 3 spheres with four (energy 4). The slow step changes topology.

## Equilibrium and size

- Runs stop at the first zero. Continued holds at N = 64 left the perfect state 4 times in 2.04 million sweeps and returned once in 0.51 million. A two-state estimate gives perfect graphs a share of 0.07 (0.01 to 0.35). Equilibrium is [UNKNOWN].
- Million sweeps per success: 0.17, 0.44, 6.7, 9.8 (N = 80: 3.4 to 48). No scaling law follows. Zero-energy weight also varies (0.260 at 48, 0.154 at 64).

## Stage credit: vetoed

Degree, bipartition, connection, the common-neighbor limit and two squares per edge are imposed and define a flat surface locally. Only global closure and shape are found. The non-circular check fails. SPACE stays 2/4.

## Prior art

Chen and Plotkin report near-triangulations, Kelly et al. self-assembly from random graphs up to defects, Gorsky and Valba hypercubes. A short search found no defect-free case. Novelty is [UNKNOWN].

**Not shown.** Emergent dimension, equilibrium, larger N.

**Avoid.** "Space emerges", "crystallizes reliably", "typical shapes", "equilibrium", "just below melting".
