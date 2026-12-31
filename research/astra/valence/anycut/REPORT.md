# Choosing any one grid edge gives the same minimum

31 December 2026 · [Protocol](SPECIFICATION.md) d59c86a · [Proof](PROOF.md) · [Review](../../../../reports/negative_results/adversarial_review_session93.md)

**The minimum stays at 2687/36.** On every even side from six, any of the 56 starts can take the previous [route](../lift/REPORT.md). Let the missing core edge at the flip be chosen anywhere. No choice gives a cheaper path. All other core links must be intact at reversal and only site 0 may change sign.

Two programs agree on 7,552 labelled states across six sizes and on the energies of all 1,028 symmetry representatives. The side-eight set exactly reproduces the [previous archive](../paired/delete.json). The shortest periodic grids were checked separately. For L at least fourteen there are 432 nearby possibilities and two costs for all distant ones. The nearby labelled tables match exactly between fourteen and sixteen when expressed in signed coordinates.

The old argument forcing a particular pair from the degree deficits fails for many choices of cut. Away from the four original neighbors, each missing edge leaves five choices. The new comparison covers all five.

## Reproduction

~~~powershell
.\.venv\Scripts\python.exe -B research\astra\valence\anycut\scan.py
.\.venv\Scripts\python.exe -B research\astra\valence\anycut\compare.py
Push-Location mathematics\lean
lake env lean ..\..\research\astra\valence\anycut\Cut.lean
Pop-Location
~~~

[Lean](Cut.lean) checks only the case counts, distance separation and integer-period inequality. The general conclusion also relies on the transport computations and the geometric proof. This gives no optimum when more than one edge can be missing at the flip, and no stochastic waiting time.
