# EXP-070j | Does redistributing the gaps between replicas increase arrivals?

30 December 2026 · SPACE · RQ02, RQ03, RQ05, RQ15

## Scope and pre-run sensitivity

H110j predicts more arrivals from slot five at both sizes and a pooled one-sided
exact paired sign tail at most .05 among discordant starts. The reference null
is independent fair signs conditional on discordance in each size. A tie in
direction at either size or failure of the pooled test fails the prediction.
All ties give tail 1. No claim of equivalence or stage credit.

Computed before freezing. Use 96 independent pairs per size. For each size,
enumerate K discordant pairs from Binomial(96,d), then W wins from Binomial(K,q).
Keep W > K/2 and convolve the joint masses in (K,W) across sizes. Sum where
the upper fair binomial tail on the pooled counts is at most .05. With common
(d,q) = (.25,.70), a ten percentage point gain in visits, power is .840759.
At (.20,.75), also a ten point gain, it is .912982. At (.20,.625) it is
.393670, at (.10,.75) it is .638909 and at (.20,.50) the pass rate is .034902.
These are scenarios, not a forecast of the actual gain.

## Development only

Use only the 16 EXP-070h FIX starts per size (indices 48–63), rounds 66–75,
for spacing. Counts over the five route links are 26,43,53,40,49 at 36 and
39,33,55,39,43 at 48. Assign each gap cost -log((count+0.5)/161).
Place the four interior log couplings at equally spaced cumulative cost
quantiles by piecewise linear interpolation. Exponentiate and round to six
decimals. This heuristic does not assume independent offers in the test.

* 36 OLD = 1, .65, .42, .27, .175, .115, .072
* 36 NEW = 1, .723628, .480498, .286755, .184915, .115, .072
* 48 OLD = 1, .70, .48, .33, .22, .148, .098, .066
* 48 NEW = 1, .709726, .512608, .328835, .222689, .148, .098, .066

## Evaluation

Use unmodified EXP-070h initialization and random streams with new indices
1000 through 1095 at each size, common initial graph, spins, per-slot seeds
and uniforms within each pair. The two schedules differ only in slots 1–4
throughout all 75 rounds. No exchanges in rounds 1–65. Fixed odd-first offers
in each of rounds 66–75, ordinary energy acceptance. Count the walker occupying
slot five immediately before the first late exchange, once if ever reaching
slot zero, including half sweeps. Same local attempts, slots, temperatures
and endpoint couplings. Equal budgets concern attempted updates only.

Use all pairs. Report wins, losses, ties, rates, pooled tail, exact conditional
win interval and paired differences by size. Report per-link acceptance on
the five links and post-exchange target sign quality descriptively. No other
confirmatory test. No pooling development with evaluation, retuning, optional
stopping, inference to size 64, mixing-time inference or equilibrium claim.

## Checks and budget

Check certain passage and blocked passage, null ties and a reversed stratum,
the development calculation, and unchanged couplings outside the four slots.
Archive all boundaries, decisions and starts. Independently reconstruct every
offer and walker, verify matching streams and starting states, compare gates,
and replay a complete pair per size. A mismatch blocks interpretation.
Use at most six workers, 45 minutes for production, 40 MB of primary data.
Resume only the same locked indices after interruption. Preserve any failure.
