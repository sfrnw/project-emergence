# Independent review of the ten-round scheduling control

30 December 2026 | [Frozen protocol](../../experiments/EXP-070g/SPECIFICATION.md) at `2e82f45` | [Runner](../../experiments/EXP-070g/run_exp070g.py) | [Archive](../../results/EXP-070g/summary.json) at `a9a1c12`

**Accept H109a and H109b [DERIVED] on the specified grid. Keep SPACE at 3/4.** In all twelve interior comparisons, the average probability of reaching zero from slots 1, 2 and 3 exceeded the probability from slot 5. All six slot-5 comparisons favored the fixed order. A closer label can still have a smaller chance of arrival.

## Independent reconstruction

The [verifier](../verification/check_070g.py) imports no experiment code. For each horizon separately I counted weighted paths that avoid zero, working backwards from a terminal weight of one on every nonzero slot. Slot zero has zero survival weight throughout. Each half sweep offers the label at most one exchange. For probability a/b, the integer weights for staying and moving are b-a and a. An idle slot receives weight b. Subtracting the normalized survival probability from one gives the probability of at least one visit. This integrates out independent offers that cannot move the tracked label.

All 1,300 rational values agreed across 130 rows. The [pre-data tests](../../tests/test_exp070g.py) cover parity, two-hop arrivals, absorption and zero acceptance. In memory I tried a missing row, a duplicate, an off-grid probability, an altered intermediate fraction, a flipped verdict, a false counterexample and an invented slot-1 arrival at unit acceptance. The independent audit rejected all seven.

The narrowest H109a margin was 22605102744184/286102294921875, about 7.901 percentage points, for seven slots, fixed order and p = 4/5. The narrowest H109b margin was 379957212601/95367431640625, about 0.398 percentage points, for eight slots at p = 1/5. The inequalities were checked before rounding. This is a finite enumeration with no sampling error.

## Attempts to generalize the result

**Distance alone fails to order the starting positions.** At p = 4/5 the alternating schedule gives about 57.47% from slot 1 and 88.79% from slot 2 at both sizes. At p = 1/2 these two starts tie. For seven slots at p = 4/5 the fixed schedule gives about 71.21% from slot 5, close to 71.68% from slot 3.

**Universal acceptance can trap a nearby label.** I also applied every successful transposition to a full list of labels, recording visits without keeping the first arrival physically at zero. Under ALT, slot 1 follows 1, 2, 3, 2, 1 over four half sweeps. Slot 2 follows 2, 1, 0, 1, 2. These two rounds repeat, so only the label from slot 2 ever visits zero among the nonzero starts. A first visit remains counted after departure. Under FIX the label from slot 2 arrives in round 1 and the label from slot 1 in round 6 for seven slots or round 7 for eight. All nonzero starts arrive within ten rounds under FIX at p = 1. This endpoint lies outside both registered interior tests.

## Limits

Here FIX always offers odd edges first, matching the first late exchange round of the [marked-copy experiment](adversarial_review_exp070f.md). The [EXP-070c protocol](../../experiments/EXP-070c/SPECIFICATION.md) always offered even edges first under FIX and measured complete trips. The two comparisons differ in both timing and outcome.

The present calculation assigns every offer the same independent chance of acceptance. In the network experiment the acceptance rule depends on neighboring energies and previous exchanges, and a label can change its signs and links. Arrival in the scheduling control says nothing about whether an arriving network still qualifies. Neither grid result quantifies how much of the earlier slot-5 observation the schedule explains. No continuous range of probabilities, performance guarantee, or geometric inference follows.
