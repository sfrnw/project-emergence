# Least endpoint energy at a change of magnetization

29 December 2026 · [Protocol](SPECIFICATION.md) 3319095 · [Proof](PROOF.md) abd56bf · [Numerical archive](checks.json)

**[DERIVED]** With unit wedge cost, antiferromagnetic coupling magnitude seven and zero geometric penalties, the least possible higher endpoint of a single spin reversal from magnetization +2 to zero is **18 above the reference floor** at every even size from eight onward. Both endpoints then have excess 18. The flipped vertex has degree two and one neighbor of each sign. Every other edge joins unlike spins. The reversal exchanges which incident edge is frustrated. A leaf costs at least 20 and a further frustrated edge away from the flipped vertex raises the lower bound to 28.

This answers a static question prompted by the [sector study](../sectors/REPORT.md). The single-site change of 56 mentioned for a properly colored degree-four neighborhood measures a difference of energies. At the optimum here the difference is zero. Under the same energy convention any connected single-spin path crossing these two sectors must visit a state of excess at least 18. Neither attainment along an allowed path starting at a minimum nor the time needed to reach it has been shown. Nonnegative geometric penalties preserve the lower bound with the same reference floor. They may change attainability.

### Independent checks

| Vertices | Predicted level | Exhaustive connected graphs | Minimizing graphs | Mixed-integer optimum |
|---:|---:|---:|---:|---:|
| 4 | 23 | 38 | 2 | 23 |
| 6 | 21 | 26,704 | 6 | 21 |
| 8 | 18 | outside enumeration | outside enumeration | 18 |
| 10 | 18 | outside enumeration | outside enumeration | 18 |
| 18 | 18 | outside enumeration | outside enumeration | 18 |

Counts fix the marked site and the initial sign vector. Any allowed marked spin vector can be brought to that convention by a permutation. Permuting an arbitrary graph at the same time is a bijection on the connected labelled graphs, so this reduction preserves minimization. The small counts do not multiply by the number of possible marked spin vectors.

* The [independent optimization](flip_check.py) fixes no degree, edge count or frustration pattern. Binary edge variables define the graph. A net flow from one root to every other vertex certifies connectivity, with capacity $N-1$ on present edges only. The wedge epigraph uses $w_i\ge k d_i-k(k+1)/2$ for $1\le k\le N-2$ and $w_i\ge0$. At an integer degree the largest right side gives the exact wedge cost. Minimizing a common upper bound on the two original energies makes these inequalities sufficient. All five solves returned optimal with zero reported relative gap. The largest archived feasibility, integrality or objective discrepancy was below $6.4\times10^{-14}$. Both endpoints were recomputed directly. The mathematical bound does not depend on floating-point optimality.
* At all 61 even orders from 8 to 128, the witness gave $(18,18)$ and its unmodified degree-four control gave $(56,0)$. Rebuilding in reversed label order preserved both results. A separate cyclic relabelling test shifted the marked site. A disconnected eight-vertex control with an isolated spin gave $(10,10)$, demonstrating why connectivity matters.
* [Lean 4.37.1](Flip.lean) checked four arithmetic declarations using only propext, Classical.choice and Quot.sound. The input inequality on the residual sum of squared degrees still relies on the graph argument. This is a standalone local file outside the central Lean suite. No project theorem count or shared manuscript was changed.
* All five [tests](test_flip.py) passed. The independent reviewer confirmed the graph proof and the small-order values by hand and accepted the optimization, archived solutions and Lean scope by static inspection. The existing paper on exchange and the results of EXP-070 concern replica selection and trajectories. This calculation gives no new score for either. The reference branches 7d4a951 and 76d9a2a retain 15/28 overall and SPACE 3/4.

### Failures and corrections

The initial six-vertex draft overstated both leaf levels by one. Completing the residual bipartite graph gives 24 and 25. This correction was made before numerical runs and is covered by a test. It leaves the minimum at 21. Initial attempts to compile the Lean file used unavailable names and then an insufficient simplification of negative products. An explicit sign split and multiplication identities fixed both errors. Only the successful proof was committed. The numerical gates had no failures. The classical background reference in the proof was checked against Crossref metadata. No literature priority is asserted.

### Reproduce

From the repository root in PowerShell, with the installed Lean toolchain in the user's default elan directory, run the following. The replay verifies the stored optimum and permits different minimizing graphs. Existing data are never overwritten.

~~~powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
.\.venv\Scripts\python.exe -B research\astra\valence\flip\flip_check.py
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider --capture=sys research\astra\valence\flip
~~~
