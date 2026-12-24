# Session 39 skeptical review of EXP-016

**Role 6.** Specification, runner and data came in order. I recounted the lattices and rescored all 18 graphs.

## Proofs

- **Propositions 1 and 2 [DERIVED].** Correct. Proposition 1 covers edges between boundary vertices, but not thermal free energy. The cited equidistribution holds for every sequence of even N.
- **"Half of the widest possible value" [REFUTED].** The widest torus has width sqrt(2N), for example 28 at N = 392. Half of that has probability 1 - 3/pi^2 = 0.696, not 0.848.
- **Klein bottles [DERIVED].** Mean weight tends to 0.0770. Wide ones vanish among all surfaces, but not among Klein bottles at every N (all are wide at N = 2 x 101 x 103).
- **Orientation [DERIVED].** Local, torus ratios unchanged. It needs a bit per vertex and per square. No run used it.

## Hypotheses

- **H063a [OBSERVED].** Exact arithmetic on a proved law, low severity.
- **H063b [OBSERVED].** All six ladders lie below 0.489 (0.404 to 0.466, t = -4.7). Bias or slow mixing is [UNKNOWN].
- **H063c [OBSERVED].** 5, 5 and 6 of 6, none at energy zero.
- **H063d [OBSERVED].** Nearly built in, since the rule charges for third squares.

## A low block size does not show "not a sheet"

I switched random edges in square tori until the flat share matched each run.

| N = 400 | Median L | L <= 10 | Within radius 8 |
|---|---:|---:|---:|
| Annealed | 5 | 6 of 6 | 202 to 253 |
| Torus, nearby switches | 9 | 45 of 48 | 157 to 174 |
| Torus, any switches | 7 | 48 of 48 | 201 to 278 |

- The threshold has no power at N = 400 [REFUTED as a sheet test]. At N = 100 only 14 and 21 of 60 damaged tori fall below it.
- Perfect random tori fall below it with probability 3/pi^2 = 0.304.
- After 2,000 sweeps at the lowest temperature 0 of 12 damaged tori reached energy zero.
- Annealed blocks are still smaller than in damaged tori at every N (p < 0.006).

## Interpretation

- Without orientation, wide tori hold 0.41 of zero-energy weight at N = 400, all wide surfaces 0.71.
- A heated 20 by 20 torus stayed intact up to beta 2.2. The N = 400 runs kept their energy for 2,000 more sweeps at beta 24.5. They are stuck and do not sample the zero-energy ensemble.
- Two-dimensionality is an input.

**Not shown.** Emergent dimension, equilibrium at N >= 100, failure of other dynamics.

**Avoid.** "The dynamics misses sheets", "a single bit", "two local ingredients are enough", "not a sheet".
