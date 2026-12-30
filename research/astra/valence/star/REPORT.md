# A longer edge lowers the cold peak

30 December 2026 · [Protocol](SPECIFICATION.md) ba5b750 · [Proof and tables](PROOF.md) · [Reversal screen](checks.json) f49f957 · [Paths](routes.json)

**The full-energy prediction failed.** Allowing all 35 other vertices as possible neighbors of site 0 lowers the minimum peak from $13559/180$ to $751/10$ for all 56 prescribed starts. The decrease is $41/180$ in cold energy units. The wedge and spin prediction survived at 72. This sharpens the [earlier result](../torus/REPORT.md) by removing its distance-two cutoff. The core graph and all other spins remain fixed.

| Quantity | Old domain | All incident choices |
|---|---:|---:|
| Minimum full peak | 75.32778 | 75.10000 |
| Rise from the primary start | 54.07778 | 53.85000 |
| Smallest rise over 56 starts | 47.67778 | 47.45000 |
| Largest rise over 56 starts | 54.07778 | 53.85000 |

The primary start has neighbors 7, 11, 31 and full excess 21.25. The rise subtracts the starting excess from the minimum peak. No sampling error is involved. These are counts of labelled choices, with no assertion of statistical independence.

### Why the improvement is possible

The previous minimum reversal curvature sum was $599/1800$. The new value is $31/100$ at zero congestion. Both have the same wedge and spin peak. At the new optimum a retained neighbor and a distant neighbor have opposite signs. One legal route first retains only neighbor 7, then adds the edge to 19 through a path of length three. The saturation of an endpoint bound alone would have been insufficient. Every start now has an explicit route, including both sides of the reversal. The set of minimizing neighbor pairs is reported in the proof. The certificates all use the same pair 1,19. We make no shortest-path claim.

### Verification

* The counting argument accounts for all $2^{35}-1=34,359,738,367$ nonempty subsets. Of these only 68 can improve or tie the previous full peak. Four beat it, eight tie and 56 exceed it. The next excluded wedge level is 76. The [screen](star_check.py) checks multiplicities and replays the restricted upper bounds using the earlier verified algorithms.
* For every surviving reversal and every route graph, the [route verifier](routes.py) and screen use the two transport implementations from the torus study. The first certifies the expanded assignment with feasible integer dual potentials tight on each match. The other reconstructs a periodic grid with reversed labels and solves a flow after cancelling shared mass. The per-edge curvature values, congestion and both signed energies agree. Every toggle has a simple retained two- or three-edge path in each direction. The reversal has equal endpoint energies.
* All five [tests](test_star.py) passed. The direct original-energy check independently screened every singleton and pair. Negative controls rejected an attempted unsupported deletion and a combined spin and edge change. Both proof tables matched the stored data. Independent skeptical review accepted the proof, methods and archive by static inspection. [Lean 4.37.1](Star.lean) checked only the arithmetic screen and candidate comparison. No shared Lean suite or experiment files were changed.
* The endpoint sets are inherited from the earlier study. This result gives no transition rate or explanation of the trajectory statistics in the exchange experiments. It makes no claim that the starting states are full-energy sector minima or that the torus emerges. The reviewed total at 931a39c is 16/28.

### Replay

In PowerShell at the repository root with the default installation of Lean 4.37.1, run the following. Stored results are compared on replay.

~~~powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
.\.venv\Scripts\python.exe -B research\astra\valence\star\star_check.py
.\.venv\Scripts\python.exe -B research\astra\valence\star\routes.py
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider --capture=sys research\astra\valence\star
~~~
