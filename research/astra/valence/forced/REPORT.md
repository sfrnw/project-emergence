# Which two neighbors must remain at the flip?

31 December 2026 · [Protocol](SPECIFICATION.md) 738af5d · [Proof](PROOF.md) · [Enumeration](checked.json)

**The specified cut forces both neighbors.** If the edge from (0,1) to (1,1) is missing at a low-cost reversal, both of its ends must connect to 0. Combined with the [all-start construction](../lift/REPORT.md), the least possible peak for any prescribed triple is 2687/36 on every even side from six. This conclusion requires that only 0 may flip and all other grid edges away from 0 remain fixed.

The [enumeration](verify.py) compares 17,720 choices of the two opposite-sign neighbors and the state of the specified cut. W above 72 already exceeds the target. For every candidate with W equal to 72, replicated transport assignment and reverse-labelled dual potentials agree at both endpoints. The table gives counts of qualifying pairs and the intact minimum in units of 1/1440.

| Side | Intact pairs | Intact minimum | Specified cut pairs | Specified minimum | Shifted cut pairs |
|---:|---:|---:|---:|---:|---:|
| 6 | 68 | 108144 | 1 | 107480 | 5 |
| 8 | 124 | 108472 | 1 | 107480 | 5 |
| 10 | 196 | 108472 | 1 | 107480 | 5 |
| 12 | 284 | 108472 | 1 | 107480 | 5 |

A generalization to every cut fails at the degree step. Moving the cut to (1,2) and (1,1) leaves five choices. This control only counts candidates. It does not show a cheaper peak. The [Lean check](Forced.lean) covers the degree implication and the final arithmetic once the energy bounds are supplied.

~~~powershell
.\.venv\Scripts\python.exe -B research\astra\valence\forced\verify.py
Push-Location mathematics\lean
lake env lean ..\..\research\astra\valence\forced\Forced.lean
Pop-Location
~~~
