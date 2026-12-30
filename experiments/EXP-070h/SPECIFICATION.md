# EXP-070h · Offer order at fixed initial position under network-dependent exchange

30 December 2026 · Aleksandr Safronov, in collaboration with AI

Freeze before code or new draws. [EXP-070g](../../reports/negative_results/adversarial_review_exp070g.md) favored a fixed odd-first order for arrival from slot 5 when every offer had the same acceptance chance. Does that direction persist in the physical model? Test the label from slot 5 on **all** starts to avoid conditioning on a rare state. This is a label-transport question, separate from the [selected sign comparison](../../reports/negative_results/adversarial_review_exp070f.md).

## Design

Use 32 new matched starts under [70072,153], N = 36 and 48 with indices 48–63 inclusive at each size. Use the same initialization, ladder, local dynamics, temperatures, slot seeds and edge-indexed uniforms as [EXP-070e](../EXP-070e/run_exp070e.py) at `5a644bf`. Disable exchanges through the end of round 65. Branch the entire cached state and generator as before. In rounds 66–75 apply ordinary energy-based acceptance to all adjacent offers with one of two schedules.

- ALT uses odd edges then even in round 66 and reverses the order each subsequent round.
- FIX uses odd then even every round. This differs from the earlier even-first FIX in EXP-070c.

The first offer order is identical. Through all exchanges in round 66 and local updates in round 67 the two paths must match. Follow identities after each half sweep. Mark the walker in slot 5 immediately after round 66 local updates, before exchanges. Do not select by magnetization, graph or outcome. Score whether the marked walker visits slot zero at least once by the end of round 75, including any transit inside a round. A label persists even when its graph and signs change.

## Primary comparison

H110a. FIX increases the probability of a visit by the slot-5 walker. Null is no directional advantage on discordant pairs at either size. Require wins greater than losses at each size and pooled one-sided exact fair-binomial upper tail <= 0.05, excluding ties (all ties give 1). Otherwise reject the operational success criterion. Report counts and individual two-sided 95% Clopper–Pearson intervals for conditional win probability per size and pooled (common probability assumption, [0,1] if empty). Each paired start counts once. No equivalence conclusion from failure.

Descriptively record first round of arrival for every initial nonzero position (null if absent), closest slot reached by the slot-5 walker, and fraction of the ten post-exchange target observations meeting both sign criteria (M = F = 0). No test on other positions, individual rounds, or sign quality. No pooling with previous data or stage, equilibrium, larger-size or geometry claim.

## Validation

Test half-sweep parity, first-passage accounting, arrival followed by departure, empty discordances and gates on synthetic inputs. Independently validate the full 13-array traces, new draws and branch equality, exchange decisions and histories. Compare both schedules at index 48 for each size against unbranched replay and compare ALT against the unmodified OA implementation. Halt interpretation on mismatch. Single pass, no replacement, at most three single-thread workers. Targets 25 minutes and 300 MB. Report overruns.
