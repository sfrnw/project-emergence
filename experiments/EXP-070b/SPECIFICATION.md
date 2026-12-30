# EXP-070b · Does exchange deliver balanced states at equal local effort?

30 December 2026 · Aleksandr Safronov, in collaboration with AI

Freeze in Git before code or data. This is a finite mechanism test following [EXP-070](../../reports/daily/2026-12-29_exp070_technical.md). No stage change, geometry claim, 64-vertex extrapolation or equilibrium inference.

## Design

For each N in {36,48} and j = 0,...,7 generate one connected ER start and independent random signs by the EXP-070 method with SeedSequence([70071, 151, 1, N, j]). Clone across all slots and both arms. Use the spin exchange stage of [the runner at dfe3a5b](../EXP-070/run_exp070.py) exactly through round 75, including its ladder, temperatures, move probabilities, picks, alternating parity order and two exchange substeps. No quench or best-of-ladder selection. In each arm use default_rng(SeedSequence([70071, 151, 2, N, j])) for the same sequence of slot seeds and swap uniforms, consuming even unused draws. ON applies accepted swaps. OFF computes identical rules on its own states but moves no walkers. This matches scheduled spin picks and graph attempts, not valid proposals, internal random draws or time.

Record each slot's packed graph and spins after local updates in each round. Preserve signed M = sum of spins, W = 2 sum_v (degree(v) - 4)^2, F = same-sign edge count, walker IDs at every swap (round snapshot plus ordered transitions suffices), uniforms and decisions. Check H_ws + 32N = W + 56F. Count full cold–warmest–cold visits by the same walker, including the initial cold visit, without overlapping excursions.

## Decisions

- H104a (primary). At the final post-exchange cold slot (index zero), ON increases the frequency of M = 0. Null is no directional advantage on discordant pairs at either size. Require more ON wins than losses at each size and pooled one-sided exact paired sign tail <= 0.05, omitting ties (all ties give 1). Report counts and exact 95% two-sided binomial intervals for discordant win probability by size and pooled (pooled interval assumes a common conditional probability). Failure rejects the success criterion and cannot establish equality.
- H104b (descriptive mechanism benchmark). A state qualifies if M = 0, F = 0 and W <= 8 (at most four unit degree errors in squared norm). Supply occurs when an ON walker qualifies outside slot zero after local updates. Delivery requires that walker to enter zero by exchange while qualifying continuously at recorded boundaries from such a supply observation, before any intervening visit to zero. A new qualifying observation can start a new episode. Require supply in at least 6/8 ON runs and delivery in at least 4/8 ON runs at **each** size. Otherwise reject this operational benchmark. Report counts and exact 95% binomial intervals per size. OFF must show zero deliveries. No inference about unobserved between-snapshot persistence.

## Checks and budget

Test synthetic supply, crossings, lost qualifications, sign tails, exact energies and swaps before data. Independently reconstruct all graph metrics, admissibility, labels and decisions, audit all gates and repeat both arms of seed zero at each size. Halt interpretation on mismatch. Archive once, no seed replacement or optional stopping. Target under 20 minutes for 32 trajectories, up to three single-thread workers, under 250 MB. Report overruns. No pooling with earlier data.
