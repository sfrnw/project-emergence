# EXP-070d · Time spent balanced without like-sign edges

30 December 2026 · Aleksandr Safronov, in collaboration with AI

Freeze before code or new trajectories. The [EXP-070c review](../../reports/negative_results/adversarial_review_exp070c.md) found that ending at round 72 would have changed the round-75 decision. Does alternating exchange improve the fraction of the **whole final stage** spent meeting both sign criteria on fresh pairs?

## Design

Reuse the unchanged [EXP-070c trajectory function](../EXP-070c/run_exp070c.py) at `7fd4bd5` for ALT versus OFF, N = 36 and 48, indices **8 through 19 inclusive** per size. All draws use the same [70072,153] family with new indices (previous study used 0 through 7). Pair initial ER networks, signs, slot seeds and edge uniforms. Same local attempts, ladder, temperatures and 75 rounds. Archive every original array. No fixed-order arm, quench, best-copy search, seed substitution or pooling with previous data.

## One primary criterion

H106a. For each run count rounds **66 through 75 inclusive**, observed after swaps, with signed sum M = 0 and zero same-sign edges F = 0 in slot zero. Divide by ten for the occupancy fraction. The ten rounds are the entire pre-existing deep stage, including the temperature change after round 70. Compare the number of qualifying rounds in each matched pair. H0 is no directional advantage for ALT on discordant pairs at either size. Require more wins than losses at each size and a pooled one-sided exact sign tail <= 0.05, omitting ties (all ties give 1). Otherwise reject this success criterion. Report counts and individual two-sided 95% Clopper–Pearson intervals for conditional win probability per size and pooled (common probability assumption, [0,1] if no discordance). Report mean fractions and paired differences. Each independent pair counts once. No test on individual rounds.

## Descriptive checks only

For the same ten rounds report pre-swap and post-swap qualification, longest consecutive post-swap streak, final consecutive streak and round-75 success. Count entries and losses of qualification in the interleaved sequence, starting with the post-swap state at round 65. Distinguish the local block from the exchange step. Classify each successful endpoint by its last gain within the window, or as carried through if continuously qualified since round 65. These are boundary observations, not continuous-time survival or proof of causation. No stage change, geometry, mixing or larger-size claim.

## Validation

Test indexing, odd-round two-hop arrivals, carried states, interrupted streaks, local versus exchange transitions and sign gates on synthetic inputs. Independently validate the full archives, reconstruct the ten-round statistics from packed signs and graphs plus label histories, check disjoint starts, and replay j = 8 in each arm and size byte for byte. Halt interpretation on mismatch. Use a single 48-trajectory pass, at most three single-thread workers. Target 25 minutes and 300 MB. Report overruns.
