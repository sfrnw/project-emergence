# Counting the links around a flip

31 December 2026 · [Protocol](SPECIFICATION.md) eaeb3dd · [Proof](PROOF.md) · [Full counts](bounds.json) · [Review](../../../../reports/negative_results/adversarial_review_session88.md)

**Target met.** The higher energy before or after a reversal from spin sum two to zero is at least **72.3375**. The target was 72.25. We use the [same graph and energy definitions](../curvature/PROOF.md). This is a computer-assisted lower bound, with no stage credit.

The increase over 72 is 486/1440. Each count unit represents the square of 120 times a curvature, or 1/1440 in energy. We considered 140,485 labelled local patterns that pass necessary conditions. Six reach the least relaxed cost. There is no reason to interpret six as a count of actual graphs. We allowed unrelated choices for different links, even when they might require incompatible neighbors. Realizing a minimizing pattern remains an open test.

For the [modified grid](../curvature/checked.json) the four lower contributions in these units are 0, 450, 0 and 1,200. The actual contributions are 0, 3,150, 0 and 5,400. The bound deliberately omits many constraints.

## Reproduce

~~~powershell
.\.venv\Scripts\python.exe -B research\astra\valence\shell\bound.py
.\.venv\Scripts\python.exe -B research\astra\valence\shell\compare.py
Push-Location mathematics\lean
lake env lean ..\..\research\astra\valence\shell\Exterior.lean
Pop-Location
~~~

[The main calculation](bound.py) uses row masks and a formula for the best allowed shipment. [The independent comparator](compare.py) scans whole matrices and uses assignment on the support of each probability measure. Both reproduce every histogram bin. [Lean](Exterior.lean) checks six arithmetic implications, including the deduction for shared exceptional edges. Graph coverage, the transport argument and the census are outside that kernel check.
