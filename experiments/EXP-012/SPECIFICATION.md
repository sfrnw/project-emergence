# EXP-012 | Do degree-four graphs grow two-dimensional distances under a curvature action?

Session 35, RQ02/RQ08. Replication with new scaling gates of a published claim about graphs that are locally like a square grid. No stage credit without a separate cross-model audit.

## Why this experiment

The plasticity rules of EXP-008 gave cliques or random-like graphs. [Kelly, Trugenberger and Biancalana (2019)](https://arxiv.org/abs/1901.09870) report that regular graphs of degree 2D with independent short cycles and an Ollivier curvature action settle into structures locally like a D-dimensional grid, with several separate pieces in D = 2. They leave open whether non-trivial discrete manifolds exist and report no Hausdorff dimension. We test the growth of distances from random starts with the obstruction index and distance gates of EXP-008v.

## What is known exactly

For a bipartite graph of degree 4 under the short-cycle condition an edge with s squares has curvature -[1 - s/2]_+. The action is therefore nonnegative and is zero exactly when every edge lies in at least two squares. A connected graph whose edges all lie in exactly two squares has four squares around every vertex. Gluing a disk into each square gives a closed surface with Euler characteristic N - 2N + N = 0, so it is a torus or a Klein bottle. Edges with three squares also cost nothing. The 4-cube is an example. The action therefore does not fix the shape of the surface.

## Design

Metropolis switches as in EXP-011 with degree 4, a kept bipartition and required connection. Starts are random bipartite graphs repaired to meet the short-cycle condition. Arm T uses 30 values of beta spaced evenly in log from exp(-0.5) to exp(3.2), 150 sweeps each. Arm R uses the same starts and moves at beta = 0 for 20 sweeps. Sizes N = 36, 64, 100, 144, 196 with seeds 2000 to 2005 per size and arm. Arm X repeats T at N = 64 without a bipartition and with triangles allowed, six seeds, descriptive. Three low seeds at N = 36, 64 and 100 were explored first, set the thresholds and are not pooled.

## Hypotheses

- **H059a.** Mean graph distance in T divided by the mean over the six R graphs of the same size is at least 1.2 at N = 64 and at least 1.3 at N = 100, 144 and 196, each in at least 5 of 6 seeds.
- **H059b.** The least-squares slope of log mean distance on log N over all 30 runs lies between 0.40 and 0.75 in T, and is at most 0.30 in R. A square torus has 0.5.
- **H059c.** In T at least 60% of edges lie in exactly two squares, in at least 5 of 6 seeds at every N from 64 up.
- **H059d.** The median obstruction index at N = 196 is at most 0.6 times its value at N = 36 in T and at least 0.95 times in R. A square torus gives 0.43.

Report every run, 95% percentile intervals for the slopes from 10,000 resamplings of seeds within size, final actions, edges by number of squares, diameters, and ball sizes against radius.

## Controls and verification

Tori and Klein bottles at the same sizes must have action zero and pass the gates. The random arm must fail them. An independent verifier recomputes actions as assignment problems, squares by enumeration, distances and the index with separate code, and checks degree, bipartition, connection and the short-cycle condition of every graph.

Budget: six processes, 1,500 seconds, 5 MB.

## What this cannot show

Degree four, the bipartition and the short-cycle condition are imposed. The dimension that may appear is half the imposed degree, so the number two is an input. The question is whether a local action turns a random graph into something with the distances of a surface. Annealed states are not equilibrium samples. Sizes stop at 196.
