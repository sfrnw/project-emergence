# EXP-008v | A connected persistent backbone from all-to-all couplings. Is it a space?

Session 33, RQ02/RQ03/RQ15. Prospective test on unused seeds. Any stage change needs a separate cross-model audit.

## Motivation

EXP-008u found persistent saturated edges in small fragments. The cap q = B/K limits a vertex to at most K-1 edges at the cap ([lemma](../../mathematics/proofs/saturation_capacity_and_dimension_obstruction.md)). Exploratory runs ([sparse](pilot_sparse.py), [all-to-all](pilot_complete.py), [curvature on live links](pilot_curvature.py), [sizes](pilot_scale.py)) suggested that a larger K gives a connected backbone even when every pair starts coupled. They also suggested that the backbone looks like a random graph. These runs set the thresholds below and are never pooled with this test.

## Rule

N agents, zero-field Ising sampling with weights w. Start with every pair coupled, w = 0.85/(N-1) times (1 + 0.03 u), u uniform on [-1,1] and independent. No coordinates or candidate list. Each step computes pair information with the conditional estimator of EXP-008u (3,500 configurations, burn 50, thinning 2), then drive d = (MI + 1e-6)^1.5 exp(-eta k), proposals P_ij = 0.85 d_ij / sum_k d_ik, and w <- 0.65 w + 0.35 min(q, P_ij, P_ji) with q = 0.85/K. Curvature k is the EXP-008m transport curvature on the live graph, meaning mutual top-six edges with w >= 0.05 q. It is zero elsewhere. Run 120 steps.

| Arm | N | K | eta | Seeds | Role |
|---|---:|---:|---:|---:|---|
| A | 64 | 16 | 1.6 | 12 | primary |
| B | 128 | 16 | 1.6 | 6 | size |
| C | 256 | 16 | 1.6 | 4 | size |
| D | 64 | 4 | 1.6 | 12 | low-capacity control |
| E | 64 | 16 | 0 | 12 | no-curvature control |
| F | 64 | 16 | 1.6 | 6 | exactly equal starting weights, descriptive |

A, D and E share starts and first-step streams by seed. Starts use SeedSequence([833, N, seed]), sampling uses the first uint32 of SeedSequence([834, N, seed, t]). F uses seeds 100 to 105.

An edge is **saturated** when w >= q/2. The **backbone** is the saturated graph at epoch 120. C is its largest component divided by N. R is the size of the intersection of saturated sets at epochs 80, 90, 100, 110 and 120 divided by the final size.

## Hypotheses

- **H057a.** Arm A has C >= 0.90, R >= 0.90 and mean saturated degree at most 6 in at least 11 of 12 seeds, and arm D has a largest component of at most 16 vertices in at least 11 of 12.
- **H057b.** The arm A conditions hold in at least 5 of 6 seeds in B and in all 4 in C.
- **H057c.** Without curvature (arm E) the largest component has at most K+1 = 17 vertices in at least 11 of 12 seeds.
- **H057d.** The backbone is not a finite-dimensional space at these sizes. Two conditions must hold. (i) Mean graph distance on the two-core of the largest component is at most 1.05 times its average over 20 connected degree-preserving rewirings of that component, in at least 11 of 12 seeds in A, 5 of 6 in B and 4 of 4 in C. (ii) The median obstruction index in C is at least 0.85 times the median in A. For large tori of dimension D the index scales as N^(-1/D), so a fourfold size increase leaves 0.50 for D = 2, 0.63 for D = 3 and 0.84 for D = 8.

The obstruction index is the spectral gap of the simple random walk on the two-core times the stationary mean distance. It bounds from below the squared average distortion of the square-root metric in Hilbert space. A family with unbounded index cannot stay within bounded distortion of normed spaces of bounded dimension, for any choice of norms.

Each hypothesis is decided separately. Report exact 95% binomial intervals over seeds, all seed values, the EXP-008m curvature gates (share with absolute curvature at most 0.15, SD) for reference, triangles and squares against the rewirings, and sensitivity to saturation cutoffs 0.25q and 0.75q.

## Controls and verification

Positive controls for H057d are square tori with 64, 144 and 256 vertices, cubic tori with 64 and 216, and random 4-regular graphs with 64, 128 and 256. The distance ratio must exceed 1.05 on every torus of 64 or more vertices except the 4x4x4 case, which is reported only. Every state must be finite, symmetric and nonnegative with row sums at most 0.8755. An independent verifier replays the updates at steps 0, 5 and 119 for selected seeds of every arm from raw generator words, recomputes components, retention and distances with separate code and checks the capacity lemma on every final state.

Budget: eight processes, single-thread BLAS, 900 seconds wall, 40 MB. Failures are kept separately.

## What this cannot show

The conditional estimator removes nearly all sampling noise. Agents that only see 3,500 binary samples may not reproduce the backbone. A positive H057a or H057b shows a sparse connected persistent graph. It does not show geometry, and H057d predicts that geometry is absent.

## Amendment 1, before any result

The first launch was stopped after 6.5 minutes with an empty results folder and an empty log. Other work on the machine left about two processor cores, so the 900-second limit could not be met. The pair loop was then vectorized, with a test against the original estimator to 1e-12, and the wall limit is raised to 2,400 seconds. Seeds, streams, rule, arms, hypotheses and thresholds are unchanged.
