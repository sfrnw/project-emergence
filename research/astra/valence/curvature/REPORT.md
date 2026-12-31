# A spin can flip between flat links while other links pay the cost

31 December 2026. [Frozen questions](SPECIFICATION.md) at 02408ce. [Proof and definitions](PROOF.md). [Independent review](../../../../reports/negative_results/adversarial_review_session87.md).

**Incident edges [REFUTED].** The two edges can both be flat, even with no common-neighbor penalty. On the modified 8 by 8 grid, edges 0–1 and 0–18 have zero curvature. Nineteen other edges contribute a total squared curvature of 19/32. The larger endpoint energy is 1247/16.

**Whole graph [DERIVED].** Every single reversal from magnetization two to zero has larger endpoint energy at least 72 + 1/40 on a connected simple undirected graph of even order at least eight. At the old lower bound for the spin and degree terms, four vertices besides the reversing site have an exceptional degree. The transport constraints force a nonzero cost even when both incident edges are flat. This improves the lower bound by 0.025. The [known route](../grids/REPORT.md) at even side lengths from eight has peak 13559/180. The gap stays open.

## Exact checks

| Order | Labelled graphs | Flat incident pairs | C = 0 | Edge comparisons | Smallest H within W = 72 |
|---:|---:|---:|---:|---:|---:|
| 8 | 2 | 0 | 0 | 27 | 2275/24 |
| 10 | 812 | 136 | 0 | 14,723 | 2745/32 |

Hold v, p, q and the sign classes fixed. Relabelling brings any equality case to this form. These counts retain permutations of the other vertices. No inference about typical graphs follows. Neither small order tests the difficult zero-congestion case.

Run the following from the repository root with assertions enabled.

~~~powershell
.\.venv\Scripts\python.exe -B research\astra\valence\curvature\verify.py
Push-Location mathematics\lean
lake env lean ..\..\research\astra\valence\curvature\Gap.lean
Pop-Location
~~~

[The checker](verify.py) compares row neighborhoods with column deletions, then integral flow after cancellation with assignment of all mass units before cancellation. It compares common-neighbor sets with squared adjacency and checks [the saved numbers](checked.json), including all 125 edges of the larger example. [Lean](Gap.lean) checks five arithmetic implications in units of 1/120 for curvature. The transport and graph arguments are in prose. No claim about relaxation time, temperature, or a new stage check.
