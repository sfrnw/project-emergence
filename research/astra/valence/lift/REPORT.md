# All 56 starts can use the same detour

31 December 2026 · [Protocol](SPECIFICATION.md) 471b7a0 · [Proof](PROOF.md)

**Upper bound met.** All prescribed triples on every even square torus from side eight can reach the same entry state in at most eight moves, then follow the [ten-step route](../paired/REPORT.md). The peak is 2687/36. The previous census makes this exact at side eight. Side six admits the same upper bound with at most sixteen total moves.

The prefix list contains 154 states. All 56 triples reach the common entry. This does not imply the entire list is connected. On side eight the four axial sites together have no legal removal within this prefix family. Side six changes the transition count from 352 to 392. Treat it separately.

The records encode membership by bit positions in clockwise order from (0,2) through (1,1), (2,0), (1,-1), (0,-2), (-1,-1), (-2,0) and (-1,1). A cost row is W, 14400 times K, and C. Its energy in units of 1/1440 is 1440(W + 2C) plus the middle number. The second program reconstructs the moves from retained paths and reprices every configuration using reversed labels. A separate reviewer reproduced all prices with integer network flow and checked side sixteen as well. The [Lean file](Period.lean) covers the coordinate inequalities only. No timing or evidence credit follows.

~~~powershell
.\.venv\Scripts\python.exe -B research\astra\valence\lift\routes.py
.\.venv\Scripts\python.exe -B research\astra\valence\lift\compare.py
Push-Location mathematics\lean
lake env lean ..\..\research\astra\valence\lift\Period.lean
Pop-Location
~~~
