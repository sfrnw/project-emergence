# The lower peak belongs to the six by six torus

30 December 2026 · [Protocol](SPECIFICATION.md) 6f36e2a · [Proof](PROOF.md) · [Tables and paths](checks.json)

**The claim that the peak stays at 751/10 is refuted.** At side 8, 10 and 12 the least peak is 13559/180, about 75.328. The proof extends this value to every even side from eight onward. The wedge and spin peak stays at 72, as predicted.

| Side | Reversal pairs | Least full peak | Pairs attaining it |
|---:|---:|---:|---:|
| 6 | 68 | 75.10000 | 4 |
| 8 | 124 | 75.32778 | 8 |
| 10 | 196 | 75.32778 | 8 |
| 12 | 284 | 75.32778 | 8 |

The first [torus study](../torus/REPORT.md) allowed only neighbors within distance two and found 13559/180 at side six. The [next study](../star/REPORT.md) removed that limit and found a cheaper reversal. The present result shows that the cheaper reversal needs two equal paths halfway around a torus of side six. On larger tori the optimal pair again lies within distance two of the site, and the restricted answer is the correct one. The rises from the 56 starts range from 4291/90 to 4867/90, as in the first study.

The protocol recorded this explanation as a reason for doubt before any larger torus was evaluated. The direction of the outcome was therefore expected. The value and its independence of the side were not known.

## Verification

* **Control.** Side six reproduced all 68 archived pair energies.
* **Two methods.** Every pair at all four sizes and all 119 states on the archived paths were computed twice. One method uses an assignment with a dual certificate. The other rebuilds the grid with reversed numbering and solves a minimum-cost flow. Energies, curvature sums and congestion agree exactly.
* **Paths.** All 118 distinct steps were checked by listing simple paths on the rebuilt graph. The 56 paths are identical in coordinates at sides 8, 10 and 12.
* **Unseen size.** A test evaluates side 14, which is absent from the archive, and finds the predicted table and peaks.
* **Negative controls.** Tests reject an unsupported edge, the removal of an only edge, and an odd side. At side eight, a search over states with at most five neighbors, all within distance two, finds no path below the stated peak. The general lower bound rests on the proof.
* **Corrections during the work.** The first table listed (0,4) and (0,−4) separately at side eight, where they are the same site. Reducing coordinates modulo the side fixed this before archiving. The skeptical review recomputed the tables, all 56 paths at side eight and the example path with separate code. It accepted the result after correcting the curvature sum for distant pairs in Lemma 2 and a missing step in Lemma 1. Two expected counts in the first draft of the tests were wrong and were corrected against the computed values.

## Limits

Only one site changes. The rest of the torus and all other signs are fixed. The result describes a peak on allowed paths and gives no transition time, no statement about entropy and no route from a disordered network to a torus. There is no stage credit.

## Replay

~~~powershell
$env:OPENBLAS_NUM_THREADS='1'
.\.venv\Scripts\python.exe -B research\astra\valence\grids\run_grids.py
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider research\astra\valence\grids
~~~
