# EXP-070e · Early and late exchange in a paired two-by-two design

30 December 2026 · Aleksandr Safronov, in collaboration with AI

Freeze in Git before code or new observations. [EXP-070d](../../reports/negative_results/adversarial_review_exp070d.md) found an occupancy advantage with a round-65 imbalance. Can exchange in rounds 1–65 or 66–75 improve final-stage occupancy when each is varied independently?

## Intervention and measurements

Use 24 new matched starts, N = 36 and 48 with indices 20 through 31 inclusive per size. Follow the [EXP-070c kernel](../EXP-070c/run_exp070c.py) at `7fd4bd5`, including seed sequences [70072,153,1,N,j] and [70072,153,2,N,j]. Use the same slot seeds and edge-indexed uniforms across all four schedules, always consuming draws. A enables alternating order with even edges first on odd-numbered rounds. O disables exchanges, retaining all local work. For each start run both prefixes, A and O, through the end of round 65. At that boundary branch each full state twice. Preserve all replicas, adjacency order, cached arrays, scalar costs, walker identities and generator state. Apply A or O independently in rounds 66–75, without resetting parity. The four schedules are AA, AO, OA, OO (early then late).

Archive the 13 original arrays for each trajectory. Score the number C from 0 to 10 of rounds 66–75 with signed sum M = 0 and no same-sign links F = 0 in slot zero after exchange. No best-copy selection or extra cooling. Each paired start contributes once per comparison.

## Two pre-specified one-sided sign tests

- H107a, early effect. Test positive direction of (C_AA + C_AO) − (C_OA + C_OO).
- H107b, late effect. Test positive direction of (C_AA + C_OA) − (C_AO + C_OO).

For each test the null is no directional advantage among discordant starts at either size. Require wins greater than losses at each size and pooled exact fair-binomial upper tail <= 0.025 (Bonferroni, family 0.05). Exclude ties, assigning p = 1 for all ties. Otherwise reject that success criterion. Report wins, losses, ties, means per schedule and mean paired differences in occupancy fraction (contrast divided by 20), plus individual 95% Clopper–Pearson intervals for conditional win probability at each size and pooled (common probability assumption, [0,1] if empty). Describe AA−AO and OA−OO separately and report their difference divided by ten as an interaction, without testing it. Failure cannot establish equivalence.

## Checks and budget

Before data, test synthetic branch isolation including cached order and generator independence, schedule switching at 65/66, sign thresholds and factorial contrasts. Check exact within-prefix equality through the local block of round 66. Independently validate all snapshots, initial draws, slot seeds, offers, waypoint labels and criteria. Replay all four arms of index 20 at both sizes without shared prefix execution and compare every array byte for byte. Verify that AA and OO replays also match the unmodified predecessor. Halt interpretation on mismatch. Use a single 24-start pass, no replacement, at most three single-thread workers and targets of 35 minutes and 500 MB. No pooled observations from earlier experiments, no stage, scaling, geometry or equilibrium claim.
