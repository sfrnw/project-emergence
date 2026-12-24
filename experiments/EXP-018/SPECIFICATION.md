# EXP-018 | Bits that select closed surfaces, and what the dynamics makes of them

Session 41, RQ02/RQ03/RQ08/RQ15. No stage credit without a separate cross-model audit.

## Why this experiment

Session 36 found that vertex bits reward every square without limit and crumple the graph. Adding one bit per edge that multiplies around each square makes every edge with an odd number of squares cancel. The [theorem](../../mathematics/proofs/bits_make_closed_surfaces.md) states that the summed weight is then largest on flat tori and Klein bottles, and that every even state consists of closed surfaces and single vertices with energy L = 2 chi, where L is the number of links in no square and chi the Euler characteristic of the rest. Unfinished runs of EXP-017 had stopped in spheres and projective planes, which suggested the identity.

The sum over edge bits is the expansion step known from [Wegner's duality (1971)](https://doi.org/10.1063/1.1665530) for models with plaquette products. Its use on a changing graph is what we test.

## Two parts

**Exact weights.** For small N sum out all bits without any limit. Vertex bits use M = beta/t^4 copies at tanh J = t. Edge bits cost c = ratio * beta for every edge in an odd number of squares. Compare all graphs of a catalog: every zero-energy surface and chain from the exact lists and 60 graphs from short anneals of three rules.

**Dynamics.** Anneal random graphs with the energy that the bits induce at ratio 1/2 (1, 3/2, 0, 1/2 for 0, 1, 2, 3 squares) at 30 values of beta spaced evenly in log from 0.3 to 12, 4,000 sweeps each. Sizes 100, 196 and 400, seeds 7000 to 7007. For comparison anneal the same starts at N = 196 with the two-square rule of EXP-016 (1, 1/2, 0, 1) on the same schedule.

## Hypotheses

- **H065a.** For N = 26, 28, 30 and 36, t = 0.2, 0.4 and 0.6 and ratios 0.3 and 1, the graph of largest weight in the catalog is a flat torus or Klein bottle in all 24 cases. With ratio 0 it is none of these in all 12 cases. Sizes 18 to 24 with ratios 0.5 and 0.75 were seen before.
- **H065b.** At least 20 of the 24 bit-rule runs end in an even state, and L = 2 chi holds in every even state.
- **H065c.** Under the bit rule the graph breaks into many small closed pieces. At N = 196 and at N = 400 the largest closed surface holds at most 15% of the vertices in at least 7 of 8 runs.
- **H065d.** At N = 196 the median size of the largest closed surface under the two-square rule is at least twice that under the bit rule.

Report for every run the pieces with size, Euler characteristic and corners, the number of single vertices and long links, and for the exact part the margin between the best surface and the best other graph.

## Controls and verification

The parity factor must equal a brute-force sum over edge bits on small sets of squares. A cube has chi 2, 8 corners and 8 long links outward when embedded in a larger graph. An independent verifier recomputes the Ising sums by a transfer over all states for N = 26 on a subset, rebuilds every surface with its own code and checks the identity.

Budget: ten processes that opt out of power throttling, 3,000 seconds, 5 MB.

## What this cannot show

Degree four, no odd cycles, connection and at most two common neighbors are imposed. The edge bits carry signs, so graph and bits together are not a classical statistical model. Annealed states are not equilibrium.
