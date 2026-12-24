# Session 41 skeptical review of EXP-018

**Role 6.** Specification, runner and data came in order. I used my own cell counts and Ising elimination.

## Proofs

- **Parity factor, limit, topological identity [DERIVED].** No error found. The identity held in 176 of 176 new even states, 91 of them without any square.
- **Largest weight [REFUTED as written].** The 4-cube is a 4 x 4 torus grid in this class, but every edge has three squares. At N = 16 and r = 1 its energy is 16, and another graph has 8. The theorem must require that the shortest non-contractible closed path has at least six steps.
- The corollary omits single vertices, which also cost exp(-beta).

## Hypotheses

- **H065a [REFUTED], more strongly than recorded.** The recorded score is 22/24. A wider search beat the flat surface in six more cases, so at most 16/24 hold:

| N, t | Cost ratio | Flat minus rival |
|---|---:|---:|
| 28, 0.2 | 0.3 | -2.581 |
| 30, 0.4 | 0.3 | -1.422 |
| 36, 0.2 | 0.3 | -0.177 |
| 36, 0.4 | 1 | -2.126 |
| 36, 0.6 | 0.3 and 1 | -0.056 |

At N = 36, t = 0.4 and 0.6 the rival is a sphere plus a projective plane, 18 vertices each. It has no odd edge, so no edge-bit cost removes it.

- The recorded misses have 39 squares and 236 hexagons against 30 and 160 (N = 30), and 43 and 217 against 36 and 192 (N = 36).
- **H065b [REFUTED].** 17/24. All seven failures contain two cubes sharing a square. In two runs the defect survived 32,000 more sweeps.
- **H065c, H065d [OBSERVED].** Pilot code tested the same setting for small pieces. The specification does not mention it.

## Kinetics or equilibrium?

The sampler's beta is half the theorem's. Counting ways to join the final pieces puts the break-even with tori at sampler beta 1.9 to 2.3 [DERIVED, rough]. Two replayed runs froze near 1.4 to 1.8. At the final value 12 the cost exceeds the entropy five to six times, so the spheres are trapped. At N = 64 a torus and a random start never met in 72,000 sweeps. Equilibrium is [UNKNOWN]. Largest weight does not mean most probable.

## Interpretation

Degree four forbids negative chi. exp(-beta chi) penalizes spheres, opposite to weakly coupled strings and to gravity with positive G. Mention the analogy only with both caveats.

## Prior art

Wegner covers the edge sum. Trugenberger's 2016 title is "Geometry from Random Bits". Surfaces weighted by Euler characteristic are known. Novelty is [UNKNOWN].

**Not shown.** Selection at finite coupling, equilibrium, emergent dimension. No stage credit.

**Avoid.** "Bits select flat surfaces" without "in the weak-coupling limit", "12 of 12" without "in the catalog", "geometry from bits", "string-like", "worlds".
