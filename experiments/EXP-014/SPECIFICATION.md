# EXP-014 | Does slower annealing make the sheet flatter or roll it up?

Session 37, RQ02/RQ08/RQ15. Attempt to break the reading of EXP-012. No stage credit.

## Why this experiment

EXP-012 passed four gates for sheet-like distances with 150 sweeps per temperature. Its final states had an action of about 0.17 per vertex, far from the minimum of zero. If a sheet is what the action selects, slower annealing should bring distances and ball sizes closer to those of a flat sheet. Exploratory runs with a faster engine suggested the opposite. With 1,000 to 4,000 sweeps the action fell and distances grew beyond those of a square torus, as in a network of tubes. Those runs used seeds 0 and 1, set the thresholds below and are not pooled.

## Design

Same graphs, constraints, action and 30 temperatures as arm T of EXP-012. The engine keeps common-neighbor counts, which is equivalent in bipartite graphs, and is tested against the audited engine. Seeds 4000 to 4005. Runs with the same N and seed share the starting graph.

| Series | N | Sweeps per temperature |
|---|---:|---|
| Time | 400 | 100, 1,000, 8,000 |
| Size | 100, 196 | 8,000 |

An infinite square grid has 41 vertices within radius 4 and 145 within radius 8. A square torus has mean distance 5.05, 7.04 and 10.03 at N = 100, 196 and 400.

## Hypotheses

- **H061a.** At N = 400 the median number of vertices within radius 8 falls from 100 to 1,000 to 8,000 sweeps. At 8,000 it is at most 125 in at least 5 of 6 seeds. A sheet would keep it near 145.
- **H061b.** At 8,000 sweeps the mean distance is at least 1.1 times that of the square torus in at least 5 of 6 seeds at N = 196 and at N = 400.
- **H061c.** At 8,000 sweeps at least 70% of edges lie in exactly two squares in at least 5 of 6 seeds at every N, and the action per vertex at N = 400 is lower than at 100 sweeps in all six pairs.

If all three hold, the graphs are locally flat and globally not a flat sheet, and the ball sizes reported in Session 35 depend on the annealing time.

Report every run, slopes of distance against N in the size series, shells, and the largest region of vertices with a flat neighborhood (four squares arranged in a ring).

## Controls and verification

Square tori at N = 100, 196 and 400 must fail H061b and give 145 at radius 8 for N = 400. A 4 by 100 torus must pass H061b and fail the sheet value. An independent verifier recomputes squares, distances, regions and constraints with separate code.

Budget: six processes, 2,400 seconds, 5 MB.

## What this cannot show

Slow annealing is still not equilibrium. Exact counting for zero-action graphs may favor other shapes than the dynamics reaches.
