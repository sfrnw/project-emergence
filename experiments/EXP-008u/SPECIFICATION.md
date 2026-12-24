# EXP-008u | Do the persistent links and the changing links have the same strength?

Session 32, RQ03/RQ15. Prospective test on twelve unused supports. No stage credit whatever the outcome.

## Motivation

Sessions 24 to 31 judged persistence from the mutual top-six graph. Every candidate list has ten neighbors, so this graph always contains edges, whatever their strength. A [post hoc audit](../../reports/verification/weak_edge_audit.json) of those archives found that with 3,500 samples most selected edges carry weights below 0.01 while the cap is 0.2125, and that both edges of the switch studied in EXP-008p to EXP-008t weigh 0.0002. An [exploratory pilot](pilot.py) on old seeds 0 to 5 showed near-perfect retention of saturated edges and small saturated components. The pilot informed the thresholds below and is never pooled with this test.

## Design

Rule, support model, initial weights and curvature are those of EXP-008m arm L (64 vertices, random 10-regular candidate graph, exponent 1.5, curvature factor 1.6, budget 0.85, cap q = 0.2125, mixing 0.35). Fresh supports use EXP-008m initialization seeds 6 to 17, never sampled before. Run 120 updates per arm.

| Arm | Information used at each update |
|---|---|
| S | plug-in MI from 350 samples |
| L | plug-in MI from 3,500 samples |
| E | conditional estimator from the same 3,500 configurations |

The conditional estimator sums out both spins of each pair given all others and averages E[s_i s_j given the rest]. With zero field the marginals are uniform, so MI = 1 - H2((1+c)/2). It targets the exact MI of the stated Ising law. All arms at step t of support s use the first uint32 of SeedSequence([832, s, t]), burn 50, thinning 2. S uses the first 350 draws of the L stream. Histories separate once weights differ.

Definitions. A **saturated** edge has weight >= q/2. A **vanished** edge has weight < 0.01. Checkpoints are epochs 80, 90, 100, 110, 120. Retention is the size of the five-way intersection divided by the size of the final set.

## Hypotheses

- **H056a.** In at least 11 of 12 supports, in arm L and separately in arm E, retention of saturated edges is at least 0.90. Null is fewer in either arm.
- **H056b.** In at least 11 of 12 supports in arm L, at least 95% of the mutual top-six edge changes over the 40 transitions from 80 to 120 concern edges that are vanished both before and after the transition. Null is fewer. A support with no change counts as a failure.
- **H056c.** In at least 11 of 12 supports, in arm L and separately in arm E, the largest connected component of the saturated graph at epoch 120 has at most 16 of 64 vertices. Null is fewer in either arm.

Each hypothesis is decided separately. Report exact two-sided 95% binomial intervals over supports. Report S descriptively, plus top-six retention in every arm. Report sensitivity for saturation cutoffs 0.25q, 0.5q, 0.75q and vanishing cutoffs 0.002, 0.005, 0.01, 0.02. Sensitivity results never change a verdict.

## Controls and verification

The conditional estimator must match complete enumeration on three small systems within five standard errors on every pair. At step 0 all arms start from identical weights. Every state must be finite, symmetric and zero off the support, with row sums at most 0.90 decaying to 0.85 as in EXP-008m. Missing runs block interpretation. An independent verifier must regenerate histories from raw generator words, recompute both estimators, curvature and ranks for the first, middle and last update of every run, and check the correlations of every final E state against a Swendsen-Wang cluster estimator.

Budget: eight processes with single-thread BLAS, 420 seconds wall, 30 MB storage. Archive candidate-edge weights at all 121 epochs. Failures are kept in a separate file.

## What this cannot show

The result concerns one rule on supplied sparse supports of one size. Persistence of saturated edges is not locality or geometry. A fragmented saturated graph refutes a connected strong backbone for these parameters only.
