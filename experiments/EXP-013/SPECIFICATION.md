# EXP-013 | Which action do equilibrium bits induce on a changing graph?

Session 36, RQ02/RQ03/RQ08/RQ15. Prospective test of a derived prediction. No stage credit without a separate cross-model audit.

## Why this experiment

EXP-012 obtained sheet-like distances with a curvature action that was written down by hand. The project asks whether geometry can come from bits. We therefore replace the hand-written action by the weight that bits in equilibrium give to a graph. M independent Ising copies with coupling J on the edges give weight Z_J(G)^M. Our [proof](../../mathematics/proofs/bits_count_squares.md) shows that for bipartite degree-four graphs with independent short cycles this tends to exp(beta Q), with Q the number of squares, when J tends to 0 and M tanh(J)^4 tends to beta. It also shows Q <= 3N/2, with equality only for disjoint closed pieces of 14 or 16 vertices. The curvature action agrees with the square count up to two squares per edge and gives nothing for a third.

**Prediction.** Bits do not make sheets. They crumple the graph into closed pieces, or into chains of nearly closed pieces if it must stay connected.

## Design

Moves, constraints and starts are those of EXP-012 with 30 values of beta from exp(-0.5) to exp(3.2) and 100 sweeps each. The square action is the sum over edges of 1 - s/2, which equals the curvature action when no edge has more than two squares. Seeds 3000 to 3007. Pilot runs with three low seeds set the thresholds and are not pooled.

| Arm | Action | Connected | N |
|---|---|---|---|
| S0 | squares | not required | 32, 64, 112 |
| S | squares | required | 64, 112 |
| T | curvature | required | 64, 112 |
| Z | exact Ising weight with t = 0.3 and M = round(beta/t^4) | not required | 16 |

In Z the partition function is computed by summing over all 2^16 states for every proposed swap. Beta rises over 12 values from 0.5 to 6 spaced evenly in log, with 10 sweeps each. Twelve seeds.

## Hypotheses

- **H060a.** In S0 at least 7 of 8 runs at N = 32 end as two closed pieces of 14 or 16 vertices with Q = 48. At N = 64 and at N = 112 at least 7 of 8 runs contain at least one closed piece of 14 or 16 vertices in which every edge has three squares.
- **H060b.** Edges with three squares make up at least 45% of edges in S and at most 35% in T, each in at least 7 of 8 seeds at both sizes.
- **H060c.** For 40 random allowed graphs on 16 vertices and beta = 2, the largest error |M ln(Z/Z_0) - 2(Q - Q_0)| against a fixed reference graph falls at every step of t = 0.4, 0.3, 0.2, 0.1 with M = 2/t^4, and is at most 0.25 at t = 0.1.
- **H060d.** At least 10 of 12 Z runs end at the 4-cube.

Report Q/N, distances, ball sizes and component sizes for every run. No run may exceed Q = 3N/2.

## Controls and verification

The 4-cube and the 14-vertex incidence graph must have 24 and 21 squares and no larger pieces may reach 3N/2. The square engine must differ from the audited curvature engine in the edge energy only. The Ising sum must match the even-subgraph expansion through order t^6 on small graphs. An independent verifier enumerates squares, checks constraints and components, and recomputes Z by a different summation.

Budget: six processes, 1,500 seconds, 5 MB.

## What this cannot show

Degree four, the bipartition and the short-cycle condition are imposed. The weight Z^M assumes that bits equilibrate fully before each swap. Finite M and finite J, other couplings and external fields may induce other actions. The result concerns this limit only.
