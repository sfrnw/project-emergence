# Counting squares excludes every endpoint cost below 72.5

31 December 2026 · [Protocol](SPECIFICATION.md) f66c3bc · [Proof](PROOF.md) · [Review](../../../../reports/negative_results/adversarial_review_session90.md)

**Target met.** Under the [single-reversal assumptions](../curvature/PROOF.md) the higher endpoint energy is at least 72.5. The six cases giving the [earlier relaxed bound](../shell/REPORT.md) of 72.3375 cannot occur.

The [first filter](screen.py) at bd198d9 checked consistency of square counts at the ends of each central edge. It excluded 648 of the 816 cheaper records, leaving 168. [A second implementation](verify.py) obtained exactly the same labelled cases and square counts. They reduce to [three families](checked.json), with 6, 144 and 18 assignments. Each contradicts the requirement that the numbers of squares on all the links at a vertex sum to an even number. In the first family that rule leaves too few eligible neighbors.

## Checks

~~~powershell
.\.venv\Scripts\python.exe -B research\astra\valence\squares\screen.py
.\.venv\Scripts\python.exe -B research\astra\valence\squares\verify.py
.\.venv\Scripts\python.exe -B -m pytest -q tests\test_square_compatibility.py
Push-Location mathematics\lean
lake env lean ..\..\research\astra\valence\squares\Parity.lean
Pop-Location
~~~

The [tests](../../../../tests/test_square_compatibility.py) include a periodic grid and a cube as positive controls. [Lean](Parity.lean) checks four arithmetic implications only. The finite sweep and graph reasoning remain outside Lean. We do not know whether 72.5 can occur, whether a path attains it or how much time a transition takes. No stage credit.
