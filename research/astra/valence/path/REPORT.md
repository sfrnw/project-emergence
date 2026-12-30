# A local route between two magnetization minima

30 December 2026 · [Protocol](SPECIFICATION.md) b818cb0 · [Proof](PROOF.md) 2d69731 · [Archive](checks.json)

**[DERIVED]** The level 18 from the [single-flip study](../flip/REPORT.md) is attainable along a legal local path for every even size from eight onward. With the wedge coefficient one, coupling magnitude seven and both geometric terms zero, the minimum peak over paths from **some** connected magnetization +2 minimum to **some** connected balanced minimum is exactly 18 above the common reference. This costs 14 above the starting level. The change in energy during the spin reversal itself is zero.

### What changes along the route?

All seven edge operations touch the site to be reversed. They first reduce its degree to one. A new edge gives it one neighbor of each sign and makes the local field zero. The spin reversal exchanges the two edges' roles. Removing the newly frustrated edge and adding three edges restores degree four. Each deleted edge has a retained path between its endpoints.

| State reached | Site degree | M | Excess |
|---|---:|---:|---:|
| Initial minimum | 3 | 2 | 4 |
| Remove edge along a three-edge detour | 2 | 2 | 5 |
| Remove another | 1 | 2 | 7 |
| Add edge across two hops | 2 | 2 | 18 |
| Reverse spin | 2 | 0 | 18 |
| Remove edge across two hops | 1 | 0 | 6 |
| Add edge across three hops | 2 | 0 | 3 |
| Add another | 3 | 0 | 1 |
| Final minimum | 4 | 0 | 0 |

Eight elementary changes are necessary with exactly one reversal and single-edge toggles. The minimum peak still holds if additional reversals and graph-only local switches are allowed. The proof makes no shortest-path claim with those extra moves. At four and six vertices neither prescribed endpoint set exists.

### Verification and limitations

* [Direct checks](path_check.py) reproduced all nine states at 61 even sizes from 8 to 128, forward and backward, in the original labelling and after rebuilding in reversed order. Each state passed simplicity, connectivity, spin-sum and two energy evaluations. The probability of proposing each toggle was computed both from paths between the endpoints and from ordered choices of intermediate vertices using Theorem 20 at 17f5812. All rational comparisons were exact. An L2 witness with center degree d contributes $2/[Nd(d-1)]$ including both orientations. For an L3 witness with internal degrees a and b the contribution is $(a+b)/[Nab(a-1)(b-1)]$. The reversed proposal uses the same internal degrees.
* The archived weights condition on the chosen move family. A heat-bath opportunity flips the designated site with probability $1/(2N)$ here. Edge acceptance is positive in both directions at any finite positive temperature. Acceptance and the family weights are excluded from the recorded proposal masses. Those masses alone give no traversal or mixing time.
* [Independent search](search_check.py) held the graph away from the flipped site fixed and allowed any nonempty subset of its seven possible neighbors from the two endpoints, with either sign at that site. It explored the minimax problem on a family of 254 states per size, using shortest distances in the core for toggle legality. At 8, 10 and 18 vertices it returned a different route with energies 4, 5, 7, 18, 18, 16, 15, 15, 0. [Tests](test_path.py) replayed its transitions using the original proposal rules. Only the proof supplies the unrestricted lower bound.
* Five tests passed. A bridge deletion and a falsified peak of 17 were both rejected. An initial Lean induction used redundant constructor arguments and failed to compile. After repair [Lean 4.37.1](PathBound.lean) checked four declarations with only standard kernel axioms. The trace obstruction assumes the adjacent crossing estimate. The construction, graph legality and neighbor-count argument remain in the written proof. Independent skeptical review accepted the proof, checked the small wraparound case, and accepted the code and archive by static inspection. No numerical gate failed.
* The classical citation follows the earlier endpoint study's Crossref check. No priority claim or update to the shared Lean suite is intended. This route does not establish accessibility from every minimizer, a typical transition time or a route of the same height with geometric costs. The balanced endpoint need not be a flat surface. SPACE remains 3/4 and the reference total at 17f5812 is 15/28.

### Replay

In PowerShell at the repository root with the installed Lean toolchain in the default elan directory, run the following. Existing data are compared on replay.

~~~powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
.\.venv\Scripts\python.exe -B research\astra\valence\path\path_check.py
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider --capture=sys research\astra\valence\path
~~~
