# Session 31 skeptical review of EXP-008t

**Role 6 verdict.** H055a [OBSERVED]. H055b [REFUTED]: 26 of 32 long pairs kept the focal contrast at x=0.01, and the [registered](../../experiments/EXP-008t/SPECIFICATION.md) prediction allowed at most 8. No stage credit.

**Replay.** Separate code (entropies from integer counts, explicit ranks) reproduced all 2,048 masks, every CSV decision and all 64 event records. Maximum errors were 6.4e-15 (MI) and 2.9e-14 (endpoint weights). The primary 95% interval is [0.636, 0.928]. Short minus long at 0.01 is -0.25, sample SD 0.672. The smallest rank gap is 1.6e-9 overall and 1.8e-8 among primary conditions, so rounding does not decide the result. The specification is unchanged since d7abe42.

**Weak checks.** The x=1 byte comparison repeats the parent function on identical inputs, so it tests determinism only. The 128 x=0 rows contain two distinct computations. Symmetry, row sums and degree follow from the update and selector.

**Nonmonotone series.** Aggregate counts never increase, which hides four returns: focal short streams 5 (lost 0.3, back 0.5), 7 and 31 (lost 0.1, back 0.3), and whole-mask long stream 2 (lost 0.1, back 0.3).

**Exploratory, not registered**

- Every loss at 0.01 is in the sham arm. Pulse kept its pattern in 32/32 at both lengths, sham in 26 (long) and 18 (short). At x=0 the sham separates the two edges at node 47 by 3.8e-7, the pulse by 1.3e-4.
- Mean fresh-minus-original MI on the 320 candidate edges is +0.00189 bits (short) and -0.00002 (long). The short-long difference, 0.00191, matches the plug-in bias prediction of 0.00185.
- Offset, edge-persistent and stream-scatter shares of the mean square are 7/20/73% (short) and 0/75/25% (long).
- Subtracting the offset, with negative MI clipped to zero, changes the 0.01 count from 18 to 9 (short) and leaves 26 (long). Bias therefore protected the short contrast.
- Using stream-averaged fresh MI gives 32/32 through x=0.3 at both lengths, so losses at 0.01 need stream-specific scatter.
- Ten disjoint 350-sample blocks give 17 to 26 successes (mean 19.5). Discordant short/long pairs are 4 against 12 (exact p=0.077).

**What this does not show.** The original MI came from an earlier weight state (W80), so fresh minus original mixes sampling error with state change. The sham W1 is already a fixed point of the original-MI map, and the update keeps 65% of W1. Both focal edges have original MI near the estimator's noise floor. The pair was selected for a near-tie in one network. Retention over repeated updates, a critical fraction and other networks remain [UNKNOWN].

**Wording to avoid.** "Robust to 1% noise", "tolerates measurement renewal", "threshold near 1%", "longer windows stabilize the contrast", "pulse memory persists". Report the arms separately, and state that the full-replacement failure (1/32) stands.
