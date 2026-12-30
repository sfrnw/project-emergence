# Does one connected sheet still contain most vertices?

28 December 2026 · SPACE and LOCALITY · [Frozen question](SPECIFICATION.md) · [Proof](PROOF.md) · [Exact fractions](checks.json)

**In the uniform labelled ground-state ensemble, the largest component occupies a vanishing fraction of the vertices.** Its typical size is of order $\sqrt{N}\log N$. The finite graphs tell a more nuanced story. At 120 vertices only 24.50% of states are connected, yet 75.92% have a component with more than half the vertices. At 960 vertices this latter probability falls to 1.69%.

## Scope and prediction

EXP-052 established that the probability of complete connectivity tends to zero. That alone would allow one large component alongside a tiny detached one. We therefore ask about the largest component, with no connectivity constraint. Take N even and weight every labelled graph with its spins equally among states attaining zero excess energy in Theorem 18. A connected component allows two alternating spin assignments. No annealed samples enter these probabilities.

The [derivation](PROOF.md) gives a Gumbel limit for the normalized maximum. Let $N=2m$, let $L_m$ be the largest component size in vertex pairs, and take $A=5\pi^2/48-385/576\approx0.359681014$, $t=\sqrt{A/m}$. Then
$$
 \Pr(t L_m-\log(A/t)\le x)\longrightarrow \exp(-e^{-x}).
$$
The arithmetic connected weights fluctuate by size. The proof uses their mean with logarithmic cumulative error, plus a lower bound at every sufficiently large pair count. It conditions independent component counts on the exact total using Fourier inversion. The limiting prediction is supported as a scoped derivation. No stage credit is requested.

## Exact finite checks

The last column is the probability that the largest component has at most the cutoff in the preceding column. This is the cumulative probability at zero in the normalization above. The strict majority column excludes ties, even when two components each have half the vertices.

| N | Connected | Strict majority | Cutoff in vertices | Cumulative probability at zero |
|---:|---:|---:|---:|---:|
| 48 | 0.853410 | 0.939906 | 16 | 0 |
| 64 | 0.621400 | 0.961360 | 22 | 0.000052 |
| 96 | 0.360769 | 0.821190 | 32 | 0.002692 |
| 120 | 0.245045 | 0.759230 | 38 | 0.006120 |
| 240 | 0.025858 | 0.386847 | 68 | 0.040907 |
| 480 | 0.000453 | 0.111530 | 114 | 0.101360 |
| 960 | 0.000000788 | 0.016880 | 188 | 0.151805 |

**Finite-size limitation.** The limiting cumulative probability at zero is $e^{-1}\approx0.367879$. At 960 vertices the exact value is still about 0.216 below that limit. The strict majority probability also increases between 48 and 64. Neither monotonicity nor rapid convergence follows. Prefer exact counts for these sizes. No claim concerns positive-temperature equilibrium, kinetic trapping, or the topology produced by a particular cooling schedule.

## Reproduction and review

- The [counter](giant_check.py) derives connected weights using A01's classification at 658b5f2. All 52 even sizes from 18 to 120 agree with the exact connected fractions in the archived EXP-052 table at 63f1681. The published total masses and connected probabilities agree within absolute tolerance $10^{-10}$.
- The principal recurrence selects the component containing the smallest vertex label. An independent sum over unordered integer partitions with repeated-size factorials reproduces the complete maximum distribution through 120 vertices. For all seven reported sizes, [a regression test](test_giant.py) separately marks the unique strict majority component and verifies its exact probability.
- Independent Role 6 review accepted the counting factors and local limit argument, and reproduced all seven probabilities for each observable and all seven cutoffs by scaled integer series recurrences. Three targeted tests passed. These checks are deterministic and have no sample error.
- This analysis combines the physical choice of ensemble, counting proof, exact implementation, information about component sizes, finite network comparison, skeptical review, archive provenance and research handoff. The mathematical background source and its reading depth are recorded in the protocol.

From the project root, with the local Git object for 63f1681 available, run

~~~powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
$d = 'research\astra\valence\giant'
.\.venv\Scripts\python.exe -B "$d\giant_check.py"
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider --capture=sys $d
~~~

The counter verifies the existing JSON without replacing it. The [handoff](../HANDOFF.md) sets out the next question.
