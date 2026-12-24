# EXP-019 | Exact numbers of sheets, projective planes and spheres

Session 42, RQ02/RQ08/RQ15. No stage credit.

## Why this experiment

Runs of EXP-017 that missed a flat surface had ended in a projective plane (energy 2) or a sphere (energy 4). Whether a flat sheet is the usual state depends on how many graphs of each kind exist. The [note](../../mathematics/proofs/flat_sheets_need_growing_beta.md) proves that flat sheets lose at every fixed temperature once N is large. Here we count exactly at small N and compare with sampling.

## Exact part

A search starting from a corner lists all closed square surfaces with corners up to 36 vertices. Spheres with n squares correspond to 4-regular plane graphs with triangular and quadrangular faces on n vertices, [OEIS A111361](https://oeis.org/A111361). Our condition of at most two common neighbors removes one of them when n = 2 modulo 4. For each surface we count the allowed ways to pair its corners by long links. The sum over classes of pairings divided by symmetry order is Omega, the number of labelled graphs divided by N!. Known before this specification:

| N | Omega(projective)/Omega(flat) | Omega(sphere)/Omega(flat) |
|---:|---:|---:|
| 32 | 5.57 | 3,801 |
| 34 | 74.8 | 14,350 |
| 36 | 27.6 | 5,176 |

## Sampling

Parallel tempering with the two-square rule, ten temperatures from beta 0.8 to 4 evenly spaced in log, 10 sweeps per round, 60,000 rounds, first tenth discarded. Six ladders per size at N = 32, 34 and 36. Three start from random graphs and three have all replicas at a flat surface. Seeds 8000 to 8005. A pilot with random starts, three ladders of 20,000 rounds per size, gave ratios up to 1.6 times the exact ones and suggested that flat states are found late. It is not pooled.

For each ladder and state X the estimate of Omega(X)/Omega(flat) is the sum over the four coldest replicas of visits to X divided by the sum of visits to flat states times exp(-beta E).

## Hypotheses

- **H066a.** At each of N = 32, 34 and 36 the geometric mean over the six ladders of the sphere estimate lies within a factor 1.35 of the exact value.
- **H066b.** The same holds for the projective plane.
- **H066c.** At N = 36 and beta = 1.96 a sphere is visited more often than a flat surface in at least 5 of 6 ladders, and at beta = 4 the flat surface is visited more often in all six. The exact ratios are 2.0 and 0.0006.

Report every ladder, round trips, two-plane states, and separate means for both kinds of start.

## Controls and verification

The enumeration must match A111361 for 8 to 34 squares after the stated correction. An independent verifier checks every listed surface at five sizes from scratch, tests that no two are isomorphic, recounts pairings by brute force, checks a sample of symmetry orders with general graph tools and recomputes the estimates from the stored counts. Completeness rests on the match with the published sequence.

Budget: ten processes that opt out of power throttling, 4,800 seconds, 10 MB.

## What this cannot show

The sizes are far too small for the large-N statement, which rests on the proof. Tempering at these sizes may still mix slowly.
