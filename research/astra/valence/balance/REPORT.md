# A cheaper route would require a new link

31 December 2026 · [Protocol](SPECIFICATION.md) f67a4aa · [Proof](PROOF.md) · [Enumeration](checked.json)

**Removing more grid links cannot improve the peak.** The higher endpoint energy is at least 76 if two or more core edges are missing at the flip and no new core links are present. This exceeds the [achievable value](../lift/REPORT.md) of 2687/36.

On side six the [check](check.py) tried each of 2,278 core deletion pairs and all 306 choices of one positive and one negative neighbor for the flipping site. All resulting graphs were connected. Direct spin and wedge costs agreed with a separate histogram derived from degree multiplicities. Among 697,068 configurations the least W was 76, reached 18,536 times. No geometry calculation is needed when W already exceeds the target.

The net count of new links minus missing links can run from minus one to three at W equal to 72. [Two examples](checked.json) attain the endpoints of this counting interval. They establish no sufficiency claim for the full energy with additions. Other flips and kinetic predictions are outside scope.

~~~powershell
.\.venv\Scripts\python.exe -B research\astra\valence\balance\check.py
Push-Location mathematics\lean
lake env lean ..\..\research\astra\valence\balance\Balance.lean
Pop-Location
~~~
