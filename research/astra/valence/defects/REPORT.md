# Can cooling eliminate every defect?

28 December 2026 · SPACE and LOCALITY · [Scope frozen in a5cad99](SPECIFICATION.md) · [Proof](PROOF.md) · [Numerical challenges](checks.json)

**Yes, in the specified connected equilibrium model and on sizes admitting a perfect state.** With the EXP-038 coefficients, inverse temperature $\beta\ge130010\log n$ suffices for the probability of any positive energy gap to tend to zero. The coefficient is a coarse counting bound. It has no demonstrated value for selecting a simulation temperature.

## What changed

The [earlier estimate](../COOLING.md) allowed a vanishing density of defects while leaving open whether even one survives. The new argument bounds all labelled graph and spin states in a given energy interval. Every unit of excess energy can pay for only a bounded number of exceptional vertices and broken local directions. Elsewhere two direction steps on oriented frames commute. Counting the two permutations up to simultaneous relabeling avoids an artificial exponential cost for choosing a direction at every vertex.

For $j\le2\Delta<j+1$, $j\ge1$, the bound is $n!\,n^{65000j}$. One perfect connected witness supplies at least $n!/(8n)$ labelled states. Their ratio turns the positive-gap tail into a geometric series. The [previous suppression result](../EXTENSION.md) gives the opposite regime when limsup β/log n is below 3/16. Together these establish a logarithmic scale on witness sizes for these sufficient regimes. The gap between coefficients remains enormous. Neither coefficient is identified as critical.

The proof assumes connected simple labelled graphs, all spins, J=−3, λ=7.5, γ=16 and η=0.5. A periodic grid provides a witness on multiples of 36. No further restriction on the defects or the maximum degree is imposed. Exact order says nothing about width. Even a strip of fixed width six can have zero gap. No result here implies fast mixing or spontaneous connectivity. The later EXP-046/048 coefficients and finite annealing schedules lie outside this comparison.

## Failure modes and independent review

- **Transport correction.** Role 6 caught a gap in the initial lower bound. Center-to-opposite-port distances can be two. Pairing diverted flows and exchanging their destinations shows why a plan saturating the center edge is optimal. [Section 1](PROOF.md) corrects the earlier sentence in SHARP and the abbreviated argument in COOLING. The costs did not change. Full assignments, directed minimum-cost flow and the reviewer's exhaustive token permutations gave 12, 10, 8 and 6 eighths for zero through three matched cross edges.
- **Disconnected frame regions.** A single bridge joining two periodic 6×6 grids leaves two good regions, 16 partial frame orbits and 32 missing steps. Completing the moves merged all 16 orbits into one in the tested cases. Omitting the missing-step marks broke the reconstruction test. Assuming transitivity in the presence of defects would leave the count unjustified.
- **Symmetry check.** [pairs.py](pairs.py) tested 15,017 ordered permutation pairs on one through five points. Explicit simultaneous conjugacy and the fixed-point count gave 1, 4, 11, 43 and 161 classes respectively. The identity pair on five points has 120 automorphisms, exceeding the bound of five that transitivity alone would give.
- **Archive challenge.** [verify.py](verify.py) used the previously checked energy gaps of 112 historical EXP-036/038 graph-spin pairs and seven controls, plus two new bridge fixtures. Each of the 121 inputs went through two numberings and two completions. [frames.py](frames.py) reconstructed the labelled edges and signs in all 484 checks. Six inputs had no frames, 39 had multiple good components and 105 had a noncommuting completion. The finite code uses arbitrary frame numbering. The proof counts conjugacy classes, without requiring the program to compress to a canonical representative.
- **Independent verdict.** The skeptical reviewer accepted both derivations after repair, reproduced the saved checks and independently randomized completions on serialized codes for all 121 inputs. Graph annotations such as a NetworkX bipartite tag are outside the reconstruction target. This is a scoped mathematical review with finite implementation checks. No machine-checked proof or shared stage promotion is claimed.

The calculation is deterministic. Counts have no sampling uncertainty. Physics fixes the ensemble, counting controls entropy, the frame code tests how much structural information is needed, and archived networks challenge reconstruction. The [handoff](../HANDOFF.md) records the historical context and next decision.

## Reproduce from the repository root

~~~powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
$d = 'research\astra\valence\defects'
.\.venv\Scripts\python.exe -B "$d\verify.py"
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider --capture=sys $d
~~~

Five scoped tests passed. Repeating the verifier checks the saved file without replacing it.
