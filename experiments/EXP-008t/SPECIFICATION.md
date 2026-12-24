# EXP-008t | Partial renewal of measured information

Session 31. RQ02/RQ03. Predeclare before evaluating interior points. Sensitivity study conditional on the EXP-008s archive. No stage promotion. The zero and full replacement outcomes are known. Only the interior grid is new.

## Question

How much of a fresh MI estimate can replace the original estimate before the paired pulse contrast is lost? The earlier fully refreshed condition failed on 31/32 long histories. The new prediction is that even a one-percent replacement destroys the contrast on most long pairs. A competing explanation is that substantial replacement is required. This is a one-step intervention on estimates and does not model sequential updates or averaging raw counts.

## Frozen protocol

Use all 32 paired streams, both arms, both nested observation lengths of EXP-008s. Load W1, priority, histories and MI from data.npz. Use the same fixed curvature maps as the parent (graph 1 for pulse, 0 for sham), identical support and priorities, and the same binary64 EXP-008m update and L selector. Original MI is long_4.npz MI[8] of EXP-008n. For fraction x, replace the MI input by (1-x) original + x archived fresh MI. Use fractions in increasing order 0, 0.000001, 0.000003, 0.00001, 0.00003, 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 0.5, 0.75, 1. Each condition restarts at W1. No feedback between fractions. No additional pulses or reseeding.

For each arm record membership of edges (14,47) and (41,47), both/neither indicators, whole-mask equality to the corresponding graph of EXP-008q and symmetric difference size. Record the minimum directed sixth-to-seventh weight gap. Save all selected masks and all paired decisions. Paired focal success requires the pulse to contain only (41,47) of the two edges and sham only (14,47). Paired whole success requires both masks unchanged. A whole success implies focal success.

## Decisions and uncertainty

H055a requires exact original masks at zero, byte-identical W2 values and masks to EXP-008s at one, independent replay of every rank and decision, symmetric weights supported precisely on candidates, zero diagonal, row sums <=0.85+1e-12 and selected degree <=6. All 2,048 arm conditions must exist. Any failed control blocks H055b interpretation. Independently reconstruct fresh MI from archived histories and verify interior updates within 1e-10. Report close or changed ranks under independent numerical evaluation. Resolve a discrepancy against original binary inputs explicitly before deciding.

H055b predicts at most 8 of 32 long paired focal successes at x=0.01. The null is at least 9. Use this sole primary interior threshold and report the two-sided exact 95% binomial interval conditional on these states. No pooled edges or lengths. This threshold is an operational stress criterion, not a significance test. Preserve any refutation.

Report counts for both lengths at every fraction. For each pair and endpoint (focal, whole) give the first sampled loss, or right censoring if absent, plus all sampled returns to success. Do not assume monotonicity or infer continuous thresholds between grid points. Report the paired short-minus-long difference in focal success at 0.01 with sample SD. No inference to unselected networks.

Single process, single-thread BLAS, 180 seconds, 32 MB storage. Preserve failed controls separately. No overwrite of earlier archives.
