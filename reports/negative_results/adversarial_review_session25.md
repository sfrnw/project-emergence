# Session 25 skeptical review of EXP-008n

**Role 6 ruling.** H049a [REFUTED] and H049b [REFUTED] for the registered interventions. No stage credit. Longer histories sharply reduced variation between one-step selections on every start. The size of the persistence gain missed the registered threshold on every start.

## Design fidelity and independent reconstruction

I compared the [frozen design](../../experiments/EXP-008n/SPECIFICATION.md) at 25ab99f, [implementation](../../experiments/EXP-008n/run_exp008n.py) and [paired observations](../../results/EXP-008n/decisions.csv). The 288 distinct seed words do not overlap any of the 732 EXP-008m words. Both arms start from the first archived L checkpoint, W80, with inherited priorities. The 48 paired probes use slots 41 through 48 and never enter the 40-step trajectories. The code checks the full binary prefix for every probe, validates each weight and mask update, and reproduces the constant-MI, identical-mask and disjoint-mask controls. The 48.49 s run completed within budget.

The [independent verifier](../verification/check_008n.py) reconstructed the 48 probe draws and six first trajectory draws from MT19937 words using sparse neighbor sums and a log-odds comparison. Both lengths' archived MI agree with KL-based MI on the appropriate prefixes. The [verification record](../verification/check_008n.json) gives maximum candidate MI error 8.01e-16 bits or less, maximum W81 error 1.10e-14 or less, curvature error below 2.15e-13, and transport marginal residual below 2.28e-15. All 96 probe selections, 12 first weight updates and 60 archived masks were checked. This replay covers W80, the first update, archived ranks, final curvature and decision metrics. It does not regenerate the full paths between checkpoints.

## Attempts to overturn the verdict

- The long-history disagreement ranged from 0.0210 to 0.0469, versus 0.2820 to 0.3197 for short. All six pass the halving criterion. All six retention differences are positive, but the largest is 0.07530 against a required 0.15. Joint H049a successes are 0/6. A claim of no change would misrepresent this result.
- All six long runs also improved persistent component fraction. The highest long value is 0.50, the highest retention is 0.34524, and the highest near-zero curvature fraction is 0.05357. All three are well below their gates. The SD criterion passes in both arms. Joint H049b successes are 0/6 and short reference successes are 0/6.
- Across six paired starts, mean changes (sample SD) are -0.27072 (0.01367) in disagreement, +0.04328 (0.02561) in retained fraction, +0.16927 (0.10978) in component fraction and -0.00133 (0.01276) in near-zero fraction. For each primary success count the exact 95% binomial reference interval is [0, 0.4593]. Interpret it descriptively because the starts are fixed by the prior experiment. The 28 probe comparisons within each arm and seed share masks. They cannot serve as independent replicates.

## Supplemental archive diagnostics

All 60 instantaneous selections were connected. The five-way intersections contained 43 to 49 edges under short histories and 50 to 58 under long histories. In the long arm, mean one-step Jaccard distance to the initial selection ranged from 0.012 to 0.029, yet the initial-to-final distances ranged from 0.543 to 0.620. Agreement between repeated measurements at a fixed state gives little assurance about long-run persistence in these trajectories.

A variance-only interpretation is unsupported. Mean probe MI across the 320 candidate edges and eight probes fell in every pair, from 0.00554 to 0.00607 bits under short histories to 0.00367 to 0.00394 under long histories. Final mean row sums also fell in every pair, from a short-arm range of 0.328 to 0.366 to a long-arm range of 0.236 to 0.249. Thus changing observation length also changed the input level and realized coupling budget. This comparison cannot identify estimator bias, deterministic instability or residual sampling noise as the sole cause. The negative control with constant MI checks repeatability for one fixed input only.

These post hoc diagnostics use the original checkpoints. They contribute no new primary trials or revised thresholds. Reproduce from the repository root with the following read-only code.

~~~python
import networkx as nx
import numpy as np
def distance(a, b):
    return (a ^ b).sum() / (a | b).sum()

for seed in range(6):
    for arm in ("short", "long"):
        with np.load(f"results/EXP-008n/{arm}_{seed}.npz") as z:
            a = z["selected"]
            assert all(nx.is_connected(nx.from_numpy_array(x)) for x in a)
            support = np.triu(z["priority"] > 0, 1)
            assert support.sum() == 320
            print(seed, arm, a.all(axis=0).sum()//2,
                  np.mean([distance(x, a[0]) for x in z["probes"]]),
                  distance(a[0], a[-1]), z["MI"][:8, support].mean(),
                  z["W"][-1].sum(axis=1).mean())
~~~
