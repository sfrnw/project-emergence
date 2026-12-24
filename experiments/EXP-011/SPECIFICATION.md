# EXP-011 | Does a curvature action on cubic graphs select a circle?

Session 34, RQ02/RQ08/RQ15. Replication and stress test of a published positive claim. No stage credit without a separate cross-model audit.

## Why this experiment

EXP-008v produced connected persistent graphs that look random. The literature contains a coordinate-free model reported to produce a circle. [Kelly, Trugenberger and Biancalana (2021)](https://arxiv.org/abs/2008.11779) sample cubic graphs with weight exp(-beta A), where A is minus the total Ollivier curvature, under the condition that cycles of length at most five share at most one edge. They report that all low-action states are prisms or Mobius ladders, 100 runs at each even N from 20 to 50 without exception, and prove the circle limit for girth at least 4. They leave unexplained why the two types alternate with N. We read Sections 2.1, 3.1 and the statements of Lemma 17 and Theorem 19 in full text and searched the rest. The paper does not describe the starting graphs. We have not seen their code.

## Predictions from theory

Our [counting proof](../../mathematics/proofs/cubic_curvature_ground_states.md) gives A >= -N/10 when triangles are allowed, attained only by disjoint 10-vertex tiles, and A >= -N/15 for connected graphs with N > 10. Ladders have A = 0. Bipartite ladders alternate in type with N/2. Without a parity constraint both types have equally many labelled copies.

## Design

Metropolis edge switches, 3N/2 attempts per sweep, 3N/2 sweeps at each of 20 values of beta spaced evenly in log from exp(-1) to exp(4). Starts are random cubic graphs repaired to meet the short-cycle condition. Exploratory runs on eight low seeds per arm set the thresholds below and are not pooled. Seeds 1000 to 1019 per arm and size.

| Arm | Triangles | Bipartition kept | Connected | N |
|---|---|---|---|---|
| U | allowed | no | not required | 60 |
| Uc | allowed | no | required | 60 |
| G | forbidden | no | required | 40, 42 |
| B | impossible | yes | required | 40, 42 |
| B0 | impossible | yes | not required | 60 |

Eight extra seeds of U and Uc at N = 120 are descriptive.

## Hypotheses

- **H058a.** With triangles allowed the low-action states are not circles. In U and in Uc at least 18 of 20 runs end with A < 0, no run ends as a union of ladders, and at least 10 of 20 reach the bound of their arm (-6 in U, -4 in Uc) within 1e-9. No visited final state lies below its bound.
- **H058b.** In B every run that ends at A = 0 is a prism at N = 40 and a Mobius ladder at N = 42, and at least 16 of 20 runs per size end at A = 0.
- **H058c.** In G both types appear at each size, each in at least 4 of the runs that end at A = 0. The null is a single type per size, as in the published alternation.
- **H058d.** Without the connectivity requirement a single circle is not typical. At least 5 of 20 runs in B0 end with more than one component.

Report all final states, exact 95% binomial intervals and acceptance rates.

## Controls and verification

The curvature formula must match exact optimal transport by linear programming within 1e-9 on every edge of sampled states with degree 3 and 4. The short-cycle condition must match complete enumeration of cycles. The tile, necklaces with 3 to 8 tiles and random tile networks must have the predicted action. An independent verifier recomputes the action of every final state by linear programming, enumerates short cycles, checks the constraints of each arm and classifies components by its own method.

For geometry, report the distance ratio and obstruction index of EXP-008v on ladders and on random tile networks of equal size and equal action.

Budget: six processes, 600 seconds, 5 MB.

## What this cannot show

Annealing gives low-action states, not equilibrium frequencies. The comparison with the published runs is indirect because their code and starting graphs are not available to us. Minimizers of the action at fixed N say nothing about the large-N phase at fixed beta, where the number of graphs also matters.
