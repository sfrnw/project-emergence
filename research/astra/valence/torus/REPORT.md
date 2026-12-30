# Geometry raises the peak but lowers the rise from the starting state

30 December 2026 · [Protocol](SPECIFICATION.md) 345a3ad · [Exact data](checks.json) · [Independent checks](verification.json) 933b1d4

**Finite result.** On the square torus with 36 vertices the least attainable peak rises from 72 to 75.3278 when the cold geometric terms are restored. From the specified starting configuration the required increase in energy falls from 56 to 54.0778. The same direction holds for all 56 prescribed starts. Geometry costs more at these starts than it adds to the optimized peak.

| Energy on the primary route comparison | Without geometry | With geometry |
|---|---:|---:|
| Starting excess | 16 | 85/4 |
| Minimum peak | 72 | 13559/180 |
| Rise from start | 56 | 4867/90 |
| Final excess | 0 | 0 |

**Predictions.** The first two held at the primary start and all 55 additional starts. The predicted increase in the rise was **refuted** at all 56, with zero ties. These are exhaustive labelled triples in the specified set, with symmetries and a shared graph. They are not independent samples. Full starting excesses range from 85/4 to 553/20. Full rises range from 4291/90 to 4867/90, or approximately 47.678 to 54.078. All 56 have the same optimal peak under each objective.

## Scope and normalization

At 9b4f861, experiments/EXP-070/run_exp070.py specifies the cold spin arm with coupling $J=-28$, wedge coefficient 4, zero edge chemical potential, curvature coefficient 10 and congestion coefficient 2. The excess adds $32N$ to the Hamiltonian. This multiplies the [previous wedge and spin scale](../path/PROOF.md) by four. The complete geometry is recomputed for the current graph using half-lazy measures, as defined in experiments/EXP-050/run_exp050.py. Each edge contributes the square of one minus its unit-distance Wasserstein transport cost. Congestion sums the square of the positive excess above two common neighbors over unordered distinct vertex pairs.

Vertex $6x+y$ represents $(x,y)$ modulo six. Vertex 0 changes spin and adjacency. All other signs and edges remain fixed. The target has neighbors 1, 5, 6, 30 and spin minus. Each start has spin plus and three of the eight original second neighbors. It minimizes the wedge and spin energy in its signed sector. Full-energy sector minimality is unknown. Moving from one allowed nonempty neighbor set to another requires an L2 or L3 toggle with a retained simple path. The spin may reverse at any nonempty neighbor set. Positive family weights and finite positive temperature make these moves possible in either direction.

The primary full-energy witness, in order from the specified start, has the following neighbor sets. Consecutive sets differing by one vertex correspond to one edge toggle. The repeated set changes the sign.

| Site sign | Neighbors | Wedge and spin excess | Full excess |
|---|---|---:|---:|
| + | 7, 11, 31 | 16 | 85/4 |
| + | 7, 11 | 20 | 24 |
| + | 7 | 28 | 1933/60 |
| + | 2, 7 | 20 | 1553/60 |
| + | 2, 6, 7 | 68 | 53159/720 |
| + | 2, 6 | 72 | 13559/180 |
| − | 2, 6 | 72 | 13559/180 |
| − | 2, 5, 6 | 64 | 10719/160 |
| − | 2, 5, 6, 30 | 60 | 89503/1440 |
| − | 1, 2, 5, 6, 30 | 60 | 308/5 |
| − | 1, 5, 6, 30 | 0 | 0 |

This witness establishes attainability. No minimal length is claimed. Its highest states incur zero congestion and squared-curvature sum 599/1800. The primary start has zero congestion and squared-curvature sum 21/40. Thus the absolute peak increases by 599/180 while the start increases by 21/4. The difference in rises is $-173/90$.

## How the computation was checked

1. [Primary implementation](torus_check.py). All 4095 nonempty neighbor subsets and two signs give 8190 states with 51,455 undirected transitions. Adjacency powers count length-two paths and length-three walks. For adjacent endpoints u and v, subtract $d_u+d_v-1$ repeated-vertex walks of length three. The remaining count tests legality of a simple detour. The minimum peak from each start is computed by propagating the smaller of candidate path maxima out from the target.
2. **Exact transport.** Expand endpoint masses at degrees a and b into $2\,\mathrm{lcm}(a,b)$ equal units. The assignment routine proposes a matching. Integer potentials are then constructed on the original support by relaxing difference constraints from matched pairs. For each matched $(i,j)$, impose $u_k-u_i\le c_{kj}-c_{ij}$ for all k and set $v_j=\min_k(c_{kj}-u_k)$. Feasibility on every pair and equality on every matched unit certify optimality, independently of floating-point solver tolerances. Shortest distances between the two edge-centered supports are at most three. All energy comparisons use rational arithmetic.
3. [Independent implementation](verify.py). A periodic grid rebuilt in reverse label order gives a connected fixed core. Cancel coincident masses and transport integral surpluses by network simplex with full shortest-path distances. Cancellation is valid by the triangle inequality. Every individual curvature matched on 45,664 edges across 617 rotation and reflection orbits. Independent squared-degree and frustration counts, common-neighbor counts and orbit expansion recovered the complete energy arrays. The series uses no saved trajectory as an input.
4. **Reachability.** A toggle of neighbor u is possible exactly when some other retained neighbor is within one or two steps of u in the core. This independently reproduced every state adjacency. Flooding from the target with energy strictly below the proposed peak reached 103 states under each objective and none of the 56 starts. Including the peak reached 1038 states without geometry and 589 with it, including every start. The two floods certify the lower and upper bounds, respectively.
5. **Additional diagnostic after the primary run.** Comparing the higher energy of the two signs for each neighbor subset gives 32 subsets at the smallest reversal level for the wedge and spin costs, and eight for full costs. The two smallest levels equal the corresponding optimized peaks. This does not show that each minimizing reversal occurs on an optimal route.

[Six tests](test_torus.py) passed. Two deliberately altered peak values and an invalid shortcut were rejected. The independent skeptical reviewer accepted the calculation by static inspection. The initial local Lean proof used an unavailable tactic and then needed explicit contradiction elimination. The corrected [Lean file](TorusCut.lean) checks a general cut argument and the comparison of the measured endpoints and peaks using only standard kernel axioms. For the strict cut, integer costs may be taken as $\lfloor180H\rfloor$ with integer threshold 13559. Intermediate energies need not be multiples of 1/180. Python verifies this specific graph, its threshold sets and transport. No central Lean count was changed.

## Interpretation and replay

The restricted optimum gives an upper bound for a less restricted family with the same endpoints. The rise is measured from the selected state. Neither it nor the size of the reachable set supplies a transition time or a causal explanation for exchange outcomes. The torus is imposed and the result earns no stage credit. The reviewed total at 9b4f861 is 16/28 with SPACE at 3/4.

From the repository root in PowerShell, with Lean 4.37.1 installed in the default elan directory, the following commands compare existing archives without overwriting them.

~~~powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
.\.venv\Scripts\python.exe -B research\astra\valence\torus\torus_check.py
.\.venv\Scripts\python.exe -B research\astra\valence\torus\verify.py
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider --capture=sys research\astra\valence\torus
~~~
