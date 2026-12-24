# Session 26 skeptical review of EXP-008o

**Role 6 decision.** H050a [OBSERVED] for the registered controls. H050b [REFUTED] for the specified 40 late transitions on six frozen input states. There is no stage credit or asymptotic conclusion.

## Controls and independent checks

The [design](../../experiments/EXP-008o/SPECIFICATION.md) was frozen at 2b27914. I reviewed the [runner](../../experiments/EXP-008o/run_exp008o.py), the [decisions](../../results/EXP-008o/decisions.csv) and the raw arrays. Each triplet reads the actual first trajectory MI, index 8 in the long archive, separately from the eight probes. It is fixed for all 100 updates. D refreshes the curvature matrix on the current mutual selection, including its support. Reusing the matrix for an identical mask is valid because this unweighted graph functional has no additional weight or history dependence. F applies K80 even when selection departs from its initial support. Z applies zeros. All reported final curvatures were measured on the arm's own final graph. The 26.22 s run completed within budget.

The [independent replay](../verification/check_008o.py) counts superior candidates directly and computes each edge's target using the larger of the two incident normalization sums. It checks all 1,818 masks and 1,800 updates. The [verification record](../verification/check_008o.json) gives maximum one-step error 1.12e-16 or less, maximum F/Z closed-form error below 2.78e-16, and exact W81 agreement in D and F. A distinct shortest-path and joint log-dual transport solver checked 30 graph states, including all 18 final graphs. Its maximum K difference was below 2.33e-13 and maximum marginal residual below 1.95e-15. Other update checks use the saved K matrices. This is a sampled transport audit.

The primary runner checks robust mutual changes in F and Z. An endpoint could change its top-six membership without creating or removing a mutual edge. The independent replay also checks that stronger endpoint condition. I inspected the full sorted orders and the gaps of the changing pairs separately.

## Non-vacuity and floating-point effects

Early changes show the intervention was active. For seeds in numeric order the D and F masks first differ at steps 3, 5, 4, 5, 2 and 3. Their final edge-set symmetric differences are 13, 14, 12, 15, 12 and 16 edges. The last observed D mutual changes enter states 23, 24, 21, 19, 22 and 24. Consequently the zero late paired differences do not imply that refreshing curvature had no effect on *which* edges were selected.

All arms kept their directed top-six memberships from step 60 through 100. The smallest observed gap between positions six and seven across these late states was 7.83e-8 or greater. Internal ordering did change. In D, F and Z respectively, 25, 26 and 30 vertex-transitions exchanged positions one and two at the 0.2125 cap with pairwise weight differences at most 2.78e-17 at both endpoints in time. No other positions changed. These sub-tolerance exchanges have no selection effect. An assertion that every sorted order remained fixed would be false.

For each of 18 runs there was one distinct late mask, no changed or robust late transitions, retention 1 and persistent largest component fraction 1. Mean and sample SD of D minus F were zero for distance and retention. H050b successes were 0/6 with descriptive exact 95% interval [0, 0.4593]. The near-zero curvature fraction was at most 0.105, well below the earlier 0.45 target. No geometric rescue follows from persistence alone. The maximum D weight displacement from step 60 was about 4.60e-9, so a claim of exact weight stationarity over the measured interval is also unwarranted.

The scope is limited to this supplied support family, six earlier draws, the chosen fixed measurements and a finite trajectory. The result cannot attribute turnover in the coupled spin system to a single cause. Extrapolating the D masks indefinitely requires a separate prospective certificate.

## Reproduce the supplemental ordering check

Run from the repository root. This read-only diagnostic changes no primary thresholds.

~~~python
import numpy as np
for arm in "DFZ":
    changes = 0
    for s in range(6):
        with np.load(f"results/EXP-008n/long_{s}.npz") as source:
            p = source["priority"]
        with np.load(f"results/EXP-008o/{arm}_{s}.npz") as data:
            w = data["W"][60:]
            a = data["selected"]
        order = np.lexsort((np.broadcast_to(-p, w.shape), -w), axis=2)[:, :, :10]
        q = np.sort(w, axis=2)
        assert np.min(q[:, :, -6] - q[:, :, -7]) > 7.83e-8
        for t, i in np.argwhere((order[:-1] != order[1:]).any(axis=2)):
            x, y = order[t, i], order[t+1, i]
            assert list(np.flatnonzero(x != y)) == [0, 1]
            assert max(abs(w[k,i,x[0]]-w[k,i,x[1]]) for k in (t,t+1)) < 2.78e-17
            assert np.max(abs(w[t:t+2,i,x[:2]] - .2125)) < 1e-15
            changes += 1
        if arm == "D":
            with np.load(f"results/EXP-008o/F_{s}.npz") as fixed:
                f = fixed["selected"]
            print(s, np.flatnonzero((a ^ f).any((1,2)))[0],
                  (a[-1] ^ f[-1]).sum()//2,
                  np.flatnonzero((a[1:] ^ a[:-1]).any((1,2)))[-1]+1)
    print(arm, changes)
~~~
