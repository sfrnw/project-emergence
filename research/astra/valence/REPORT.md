# Can cooling keep the network locally flat?

28 December 2026 · Astra theory and verification · Baseline ff09fd3 · SPACE 2/4, LOCALITY 2/4, total 13/28 unchanged

**A penalty favoring four neighbors eventually loses to the number of possible links at fixed temperature. Even fixing the mean degree at four ($m=2n$) does not make an equilibrium square sheet typical.** Sufficiently fast cooling does suppress local defects under the conditions below. A strip six vertices wide can pass every local check.

These are reviewed mathematical derivations about a specified labelled Gibbs measure. No claim concerns relaxation times, the success probability of annealing, or a temperature transition at the historical sizes. The results are local to this research track pending integration. No shared proof count or experiment archive changed.

## What was established

| Question and frozen statement | Result and boundary |
|---|---|
| [Soft degree](SPECIFICATION.md) | [Derivation](PROOF.md). For fixed coefficients with λ>0, nonnegative curvature and congestion weights and β bounded below by a positive constant but growing more slowly than log n, typical mean degree is asymptotic to log(n)/(4βλ). Relative mean-square variation about that scale vanishes. |
| [Fix the number of links](SPECIFICATION.md) | [Packing bound](PROOF.md). For bounded mean degree and β=o(log n), a positive density of disjoint bounded-length cycles incurs an entropy loss of order n log n, uniformly in the edge count. A sheet has at least ceil(n/13) disjoint squares. The first numeric upper bound at both 36 and 48 is just one. |
| [Sharper comparison](SHARP_SPEC.md) and [extension](EXTENSION_SPEC.md) | [Frames and cubes](SHARP.md) and [all sizes](EXTENSION.md). Under EXP-038 coefficients J=−3, λ=7.5, γ=16 and η=0.5, exact sheet probability tends to zero if limsup β/log n < 3/16. This survives arbitrary weights by edge count positive at 2n. It includes spin-blind sheets. |
| [Cooling](COOLING_SPEC.md) | [Local-order bound](COOLING.md). With no additional tilt and a connected zero-gap witness, e.g. n divisible by 36, β/log n → ∞ suffices for the fraction of vertices within any fixed distance of a local failure to tend to zero in probability. A finite inequality is given for β=c log n. |

Here β is inverse temperature. Exact sheet mass and local defect density measure different events. The results leave open whether any fixed c in β=c log n ensures exact sheets. The cube argument counts labelled connected alternatives at the same edge count. They beat a polynomial list of sheet shapes by a log multiplicity of at least $(3/8)n\log n-O(n)$ at energy cost at most $2n+O(1)$. The ratio of these leading coefficients gives the sufficient suppression condition.

## Independent challenges and failures

- [First checks](checks.json). Exhaustive counts covered 27,475 connected labelled graphs of orders two through six. Ordered spanning paths were counted by subset dynamic programming. Both degree moments agreed with the chord construction. Two high-precision evaluations agreed on 33 bounds. A positive log upper bound per vertex is uninformative. At β=1 it was +56.6961 at 36 and +56.3314 at 48.
- [Frame and cube checks](sharp_checks.json). Cube assemblies at 72, 144 and 216 vertices gave total curvature costs 144, 288 and 432. Integer assignment checked every edge and a relabeling. A frame code recovered each of the four historical crystals and a periodic grid with their edges intact. The first negative log bound on the grid n=72×2^b occurred at b=10, 20 and 500 for β=0, 1 and 25. These are certificate sizes only.
- **Reviewer veto repaired.** A periodic 4×6 grid has 24 edges in three squares. Counting cyclic traversals of a link alone let it through because an extra diagonal can leave the number of traversals unchanged. The verifier now checks link degrees separately. The independent reviewer confirmed rejection and the original four reconstructions still pass. The reviewer also required the finite packing formula to exclude triangles explicitly. The repaired notation is $F_\square$.
- [Extension checks](residues.csv). Each size from 80 through 151 passed inversion, energy, connectivity and degree checks. For four sizes, a separate directed flow computation reproduced all 924 edge transport costs. The all-size statement follows from the injection proof.
- [Cooling checks](defects.csv). Seven controls and 112 archived terminal states used one common energy for comparison even when the generating arm had other coefficients. An independent reviewer used matrix powers, Boolean expansion and integer flow on all 9,417 archived edges (5,382 and 4,035). All energy gaps, sums of squared curvature and defect counts at radii 0, 1 and 2 agreed. Exactly two states per archive were defect-free. These samples are adversarial fixtures, with no sampling inference.

| Control | Energy above the bound | Failing vertices | Within one hop | Within two hops |
|---|---:|---:|---:|---:|
| 6×48 periodic grid | 0 | 0 | 0 | 0 |
| One spin flipped | 24 | 5 | 13 | 24 |
| One edge deleted | 22 | 6 | 16 | 28 |
| 4×6 grid, extra squares | 24 | 24 | 24 | 24 |
| Degree-four graph of girth six | 208 | 26 | 26 | 26 |

**Role 6 disposition.** A separate skeptical reviewer accepted the scoped proofs, reran the counts, identified the two corrections above and signed off on the independent archive replay. This was an ordinary research review. No weekly cross-model audit was initiated. The investigation covered physical ensemble choice, counting proofs, numerical verification, entropy versus energy, finite network structure, independent critique, historical comparisons and the next research decision.

## Reproduction

Use the project root and the isolated interpreter. Files are immutable on repeat execution. Each script checks its existing data instead of replacing it.

~~~powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:PYTHONPATH = 'src;.'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
$d = 'research\astra\valence'
$py = '.\.venv\Scripts\python.exe'
& $py -B "$d\check.py"
& $py -B "$d\verify_sharp.py"
& $py -B "$d\extension.py"
& $py -B "$d\cooling.py"
& $py -B -m pytest -q -p no:cacheprovider --capture=sys $d tests\test_exp036.py tests\test_exp038.py
~~~

Ten targeted tests passed. The [handoff](HANDOFF.md) separates the remaining global-shape question from this local result.
