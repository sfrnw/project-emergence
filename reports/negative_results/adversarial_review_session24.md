# Session 24 skeptical review of EXP-008m

## Scope and implementation review

I checked [the prospective design](../../experiments/EXP-008m/SPECIFICATION.md) in commit 149a71a against [the runner](../../experiments/EXP-008m/run_exp008m.py), the inherited Glauber and transport kernels, and [the primary results](../../results/EXP-008m/decisions.csv). The 122.73 s primary run preserved all 18 trajectories at the requested checkpoints. The runner checks weight support, symmetry, nonnegativity, row bounds, arm constraints and nonempty selection every epoch. Intermediate weights between snapshots are unavailable for separate inspection. The local run precedes both comparators. M depends on the L counts in one direction, so the unit is a paired seed. A fixed count of 192 for G does not fix its edge identities.

The history generator samples the whole weighted candidate network. Candidate pairs use empirical binary MI in bits. Dense intermediate arrays include other pairs whose drive is zeroed before normalization. A vertex proposes at most 0.85 in total, so taking the minimum with its neighbor's proposal and a cap cannot violate the convex row bound. There is no redistribution. Global means returned by the inherited curvature routine never enter L. The numerical reversal check uses reversed weights, priorities and MI, rebuilding the selected graph in numeric order. Across eight reversals the largest recorded update error was below 1.2e-14. In the disjoint-clique control global selection moved from 55 to 11 A edges and the local A update was invariant.

## Radius and non-vacuity

For fixed histories, an incident curvature needed by the endpoint denominator uses a pair of selected neighbor sets within two candidate hops of the target endpoints. The direct path through the selected edge has length at most three. A strictly shorter path between those neighbors needs at most one intermediate vertex, within three candidate hops. Deciding membership of these edges adds one hop for ranking, giving radius four. The implementation uses full matrices, including an adjacency square. The bound concerns dependency of an individual output. It does not bound runtime, imply a distributed implementation, or apply to propagation through the sampled histories.

All six candidate graphs have diameter three. A radius-four ball contains the whole training graph. A separate larger-diameter control matters because cropping these six examples would test nothing. The supplied support and tie priorities also preclude any claim that a geometry emerged without prior structure.

## Adversarial archive checks, post hoc

- All 90 selected snapshots were connected. Each of the 18 runs had five distinct late masks. In L the union covered 297 to 304 of 320 candidates while only 41 to 47 survived the intersection. A component containing at least 90% of 64 vertices needs 58 vertices and at least 57 edges. Even arranging every surviving L edge optimally cannot meet this gate. This is a failure of persistence despite instantaneous connectivity.
- For L the final mean row sums ranged from 0.3357 to 0.3602, about 39.5% to 42.4% of 0.85. The smallest individual L row was 0.1521. The updates have not collapsed to zero, but substantial unspent budget makes extrapolation to a normalized model unsafe. Matching counts cannot match total coupling or degree distribution.
- All arms passed the curvature dispersion threshold throughout the final panel. L's mean K across selected edges ranged from -0.576 to -0.479 across seeds. In each L graph 156 to 167 edges were below -0.15 and at most two were above +0.15. A narrow distribution centered far below zero explains failure of the near-zero fraction gate. The quantity is a regularized graph proxy. A low dispersion alone says little about flatness.

Reproduce the supplemental diagnostics from the repository root with this read-only check.

~~~python
import networkx as nx
import numpy as np
for arm in "LGM":
    for seed in range(6):
        with np.load(f"results/EXP-008m/{arm}_{seed}.npz") as z:
            masks = z["selected"]
            assert all(nx.is_connected(nx.from_numpy_array(a)) for a in masks)
            assert len(np.unique(masks, axis=0)) == 5
            assert nx.diameter(nx.from_numpy_array(z["priority"])) == 3
            k = z["K"][np.triu(masks[-1], 1)]
            b = z["W"][-1].sum(axis=1)
            print(arm, seed, masks.all(0).sum()//2, masks.any(0).sum()//2,
                  b.min(), b.mean(), k.mean(), sum(k < -.15), sum(k > .15))
~~~

## Operational decision

Each arm passed jointly on 0/6 seeds, with exact two-sided 95% interval [0, 0.4593]. None of the six L minus M differences reached 0.05. Four were positive, so describing M as uniformly superior would be wrong. The paired mean and sample SD are -0.01692 and 0.04953 against M, and -0.07036 and 0.01879 against G. The small panel cannot distinguish universal impossibility from failure in this regime. No stage credit.

## Independent comparator and Role 6 ruling

The [independent verifier](../verification/check_008m.py) checked all 90 selected sets against rank counts and all 18 final curvature matrices using shortest paths and joint log-dual Levenberg-Marquardt solves. Its first formulation omitted one redundant equation and failed a marginal check. That solve was rejected. Including every log marginal while keeping the gauge fixed gave maximum marginal error 2.276e-15 and maximum K difference 2.676e-13 in the [accepted replay](../verification/check_008m.json). The original tolerance and primary data remained unchanged. In a separate circulant graph the focal conditional update agreed exactly after truncation to 42 of 64 vertices. This control probes the independent formulation. The link to the production routine also relies on code inspection and the numerical comparisons above.

**H048a [OBSERVED]** within the stated conditional scope. **H048b [REFUTED]** for the predeclared operational rescue. Hold the evidence ledger unchanged.
