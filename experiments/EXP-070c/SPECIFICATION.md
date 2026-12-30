# EXP-070c · Exchange order and balanced endpoints without like-sign edges

30 December 2026 · Aleksandr Safronov, in collaboration with AI

Freeze in Git before code or new data. The [preceding review](../../reports/negative_results/adversarial_review_exp070b.md) identified two questions after inspecting its archive. Can a constant swap order improve complete trips? Does ordinary alternating exchange improve the joint endpoint on fresh starts? No stage, equilibrium, crystallization or scaling claim.

## Protocol

Retain the [EXP-070b spin protocol](../EXP-070b/SPECIFICATION.md), ladders, 75 rounds, local effort and complete trace format at `7704b18`. Use N in {36,48}, j = 0,...,7, fresh seed sequences [70072,153,1,N,j] for connected ER and signs and [70072,153,2,N,j] for the run. Use the same initial conditions, per-round slot seeds and per-edge uniforms for all three arms. In each round draw K local seeds first, then K−1 uniforms assigned in ascending left-edge index regardless of order. Always consume all draws. The joint endpoint is signed spin sum M = 0 and zero same-sign edges F = 0 at slot zero after the last exchange. No degree threshold, terminal quench or best-copy selection.

- ALT alternates even-then-odd and odd-then-even adjacent swaps, starting even.
- FIX always applies even-then-odd. Every edge gets one offer per round.
- OFF uses ALT order and refuses all swaps.

Track actual walker visits at both half rounds, including the initial cold visit. A full trip requires one walker to go from zero to the last slot and back, counting the return as the next possible start. Track qualifying entries to slot zero (M = F = 0) and repairs (an incoming qualifying state replacing a nonqualifying state) separately. Report runs with a repair and total repairs descriptively. A repair can be temporary. Do not treat repeated arrivals as independent.

## Two pre-specified one-sided comparisons

For each hypothesis the null is no directional advantage at either size on discordant pairs. Use the pooled exact fair-binomial upper tail on wins, excluding ties (all ties give p = 1). Require more wins than losses at **each** size and p <= 0.025 for each claim separately (Bonferroni, family 0.05). Otherwise reject the operational success criterion. Give wins, losses, ties and two-sided 95% Clopper–Pearson intervals for conditional win probability by size and pooled (common probability assumption, [0,1] if no discordance). No equivalence conclusion from failure.

- H105a. FIX beats ALT in total complete trips per run. Compare counts, including zeros.
- H105b. ALT beats OFF in joint endpoint success. This is the fresh test of the post hoc 7/16 versus 2/16 observation. FIX endpoints and balance alone are descriptive.

## Validation and resources

Pre-data controls must include the always-accept order permutations, a synthetic failed exchange, repeated qualifying arrivals versus repairs, the four endpoint truth cases and the exact sign threshold. Independently rebuild all metrics, seeds, decisions, walker paths and verdicts from raw packed states. Replay all three arms of j = 0 at each size byte for byte. Halt interpretation on mismatch. One pass, 48 trajectories, no replacement, no interim selection, at most three single-thread workers. Target 25 minutes and 300 MB. Report overruns. No pooling with EXP-070b.
