# EXP-070g · Can the schedule alone limit first arrival?

30 December 2026 · Aleksandr Safronov, in collaboration with AI

Freeze before code or calculations. The [marked-copy review](../../reports/negative_results/adversarial_review_exp070f.md) found arrivals for 13 of 13 labels initially in slots 1–3 and one of five initially in slot 5. Their weights, graph states and slot positions differed. Remove the energy and geometry entirely in a finite scheduling control. No fit to these observations and no inference about the original dynamics.

## Exact control

Use K = 7 and 8 slots numbered from zero. Place a single marked label in each starting slot s = 1,...,K−1 separately. For ten rounds, each adjacent edge gets one offer per round. Odd edges have odd left endpoint. ALT uses odd edges then even edges in round one, matching the first late round 66. Reverse both half sweeps every subsequent round. FIX always uses odd then even. Each offer independently succeeds with the same probability p in {0, 1/5, 1/2, 4/5, 1}. On success swap the occupants. No local dynamics. Score the probability of a first visit to zero by each round, including visits inside a round. A first visit is absorbing for this calculation.

## Two finite predictions

- H109a. At each interior p, for both K and both orders, the mean probability by round ten over s = 1, 2, 3 exceeds the probability from s = 5. Null is at least one nonpositive difference.
- H109b. At each interior p and both K, FIX gives strictly higher probability from s = 5 by round ten than ALT. Null is at least one tie or reversal.

One counterexample rejects a universal grid claim. Record all probabilities as exact fractions including p = 0 and 1 controls. Report the first failing cell per rejected prediction in ascending K then p, and ALT before FIX when needed. No interpolation beyond the enumerated grid. This is a deterministic calculation with no seed uncertainty, significance test or fitted acceptance probability.

## Checks and scope

Before evaluation, test disjoint-pair order, an exact two-hop example, endpoint absorption and zero-acceptance control on smaller systems. Independently validate the full table using backwards first-hit recursion or exhaustive branching, and check unit-acceptance paths by explicit permutations. Halt interpretation on mismatch. Use one process, under one minute and 10 MB on disk. Archive once. No theorem, stage, distance-only explanation of measured arrivals, or equilibrium claim.
