# EXP-007g | H035 | Prospective contact calibration in Conway Life

23 December 2026 · Session 11 · RQ05, RQ11

## Motivation

EXP-007f mixed contact with endpoint selection. Can the assay discriminate a live stationary obstacle from a dying vacuum bit using a known incoming object? This is a deterministic calibration on a supplied glider and lattice, with no inference about spontaneous object production.

## Design frozen before the run

A 96 × 96 periodic board contains a canonical southeast glider with rows .#., ..#, ### at (32,32) in zero-based row-column order. Enumerate all four starting phases by advancing the isolated glider 0 to 3 steps. Enumerate all four rotations of each complete setup. The resulting 16 settings per arm are symmetry checks, not independent samples. No random seed selection, exclusions, or significance tests.

Use five conditions per setting. Sham leaves the glider untouched. Internal removes its lexicographically first live cell before rotation. Single adds one bit at (39,39). Block adds a stable two-by-two obstacle with that top-left corner. Off-path places the same block at (39,65). Require vacancy at all added sites. Compare against the same phase and orientation of the unperturbed glider. Evolve each trajectory for 48 ticks, including time zero.

Contact requires loss of at least one currently live reference cell at some tick 1 through 31. Mere proximity in a patch does not count. Record first contact and whether there is a difference anywhere in the reference bounding box expanded by two. Recovery requires exact agreement throughout that moving box every tick 32 through 48, covering four periods with the reference phase and velocity. Remote debris is allowed. Report all assignments as well as recovery conditional on contact. Do not equate damage with object identity or permanent annihilation.

H035 predicts exact recovery without contact on every sham, off-path and single assignment, contact on every internal assignment, and contact in at least 12 of 16 block assignments. Any miss rejects the joint calibration. No survival threshold is imposed. Require unperturbed period-four translation by one diagonal cell, disappearance of the isolated bit after one tick, a stationary block, and exact rotation covariance. Budget one CPU, under 5 minutes, 10 MB. Archive per-case outcomes, test correctness and submit for routine independent review before promotion.
