# EXP-070f · Following eligible copies before the first exchange

30 December 2026 · Aleksandr Safronov, in collaboration with AI

Freeze before code or new trajectories. The [preceding review](../../reports/negative_results/adversarial_review_exp070e.md) found an exploratory subgroup accounting for 73 of the 79 extra observations after an early stage without exchange. Can that subgroup benefit on fresh starts? Do copies already meeting the criteria reach the target?

## Design

Use the unchanged [EXP-070e split](../EXP-070e/run_exp070e.py) at `5a644bf` with prefix O, N = 36 and 48 and indices 32–47 inclusive at each size under [70072,153]. All 32 starts use matched OA (alternating exchange only during rounds 66–75) and OO (disabled throughout). Archive the original 13 arrays per trajectory. No replacement, quench, best-slot search or pooling. Hold slot seeds, attempts and edge uniforms fixed within each pair.

A slot qualifies if its signed sum M and count F of like-sign edges are both zero. Eligibility is defined **after local updates in round 66 and before the first late exchange offer**, identical between branches. Include a pair in the primary test if slot zero fails and at least one other slot qualifies. Mark the walker identities of all qualifying copies at that boundary, once. Record their graph and signs.

## One primary criterion

H108a. In eligible pairs, OA increases the number of rounds 66–75 with slot zero qualifying after exchange. Null is no directional advantage among discordances at either size. Require at least four eligible pairs per size, more wins than losses at each size and pooled one-sided exact sign tail <= 0.05 (omit ties, all ties give 1). Fewer than four eligible at either size makes the test inconclusive. Otherwise failing the criterion rejects this success claim. Report eligible counts, mean occupancy fractions and wins, losses, ties and individual 95% Clopper–Pearson intervals for conditional win probability per size and pooled (common probability assumption, [0,1] if no discordance). Treat each start as one comparison. Report ineligible starts separately without a test. No inference about differences between subgroups.

## Descriptive tracing

At every recorded local boundary and exchange, retain walker identities. For eligible OA runs count starts with (1) any marked walker reaching zero, (2) a marked walker entering zero while qualifying, (3) such an entry with graph and signs byte-identical to that walker's marked state. Count successful target observations by marked versus unmarked occupants and split the first qualifying observation by marked versus unmarked. Track the first qualifying round and incoming identity. A matching snapshot does not imply uninterrupted persistence between observations. Report these as mechanism diagnostics only. OO cannot move a marked walker to zero.

## Controls and resources

Pre-data synthetic checks for boundary selection, two-hop visits, loss of qualification, altered graph or signs, repeated and unmarked arrivals, empty subgroups and sign cutoffs. Independently validate all snapshots, initial draws, label paths, switches, eligibility, event counts and gates. Check disjoint starts and replay both arms of index 32 at each size from scratch, without branching, byte for byte. Halt interpretation on mismatch. Single pass, up to three single-thread workers. Targets 25 minutes and 300 MB. Report overruns. No geometry, equilibrium, stage or larger-size claim.
