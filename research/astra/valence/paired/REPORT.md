# A temporary cut lowers the cost of balancing the signs

31 December 2026 · [Protocol](SPECIFICATION.md) 921eea9 · [Ten moves](route.json) · [Independent review](../../../../reports/negative_results/adversarial_review_session91.md)

**A cheaper path exists.** On the periodic square grid of side eight, give site 0 a positive sign and three neighbors 2, 9 and 15. Restore the balanced grid by changing links and reversing only site 0. If the rest of the grid stays fixed, the [least possible peak](../grids/PROOF.md) is 13559/180. Allow a temporary cut of the link from 1 to 9, with the same short-path support requirement applied to that link. The peak falls to **2687/36**, a reduction of 31/45.

## Precise domain and lower bound

Label the vertices by 8x+y, with 0 through 7 for each coordinate. Odd coordinate sums have positive signs away from 0. Use the [two endpoint energies](../curvature/PROOF.md), with H evaluated separately at each step. The core is the grid with site 0 removed. At a reversal permit at most one original core edge missing and at most one originally absent opposite-sign core edge added. The graph must be simple and connected. This extends the fixed-core move set. It also differs from the [one-move study](../mobile/REPORT.md), whose slides and exchanges preserve the edge count.

Every path changing only this sign must reverse it at least once. The degree and sign cost W is at least 72 across that step. It is divisible by four because the sum of squared deviations has the parity of the sum of degrees. Hence W above 72 already exceeds the old bound. At equality the two neighbors at the reversal must have opposite signs and the other degrees satisfy the [single-flip conditions](../flip/PROOF.md).

There are 32 positive and 31 negative choices for the two neighbors, 124 existing core edges, and 868 missing opposite-sign edges. Including omissions gives 107,756,000 combinations. The [first enumeration](scan.py) applies edits and then determines which endpoints can accept a link from site 0. The [second](check.py) fixes the pair first and checks the resulting degree moment for every edit pair. It reverses all vertex labels. The labelled sets agree after expanding rotations and reflections fixing the origin.

| Core edits | Labelled states | Symmetry classes | Least H | Ties | Below old peak |
|---|---:|---:|---:|---:|---:|
| [None](original.json) | 124 | 19 | 13559/180 | 8 | 0 |
| [Delete one](delete.json) | 572 | 81 | 2687/36 | 8 | 8 |
| [Insert one](insert.json) | 10,080 | 1,278 | 18139/240 | 8 | 0 |
| [Delete and insert](both.json) | 115,864 | 14,663 | 6041/80 | 8 | 0 |

All 126,640 states fall into 16,041 classes. Each JSON row gives the positive and negative neighbors, deleted edge, inserted edge, multiplicity, 14400 times the squared-curvature sum K, and the common-neighbor penalty C. An absent edit is encoded by two zeros. At a reversal H in units of 1/1440 is 103680 plus the stored curvature number plus 2880 C.

The primary calculation matches replicated probability masses by minimum assignment. The independent dual solver sets the potential at the source center to zero and ranges over minus one, zero and one on its neighbors. This suffices because the unit Lipschitz difference constraints with an anchored potential have integral vertices. Equivalently, at an extremum the graph of tight differences must connect each variable to the anchor, since otherwise one component can shift slightly either way. The minimal Lipschitz extension onto the targets maximizes the source minus target expectation. Both methods agree on each representative. An unrelated deletion at 3–4 breaks equality in the control. No confidence interval is involved.

## Attainment

The [path search](route.py) connected both sides of the cheapest reversal to a start and the target. For every toggle the last column gives a short path present before and after the change. It also certifies the reverse move. All energies in the table are in units of 1/1440.

| Step | Sign at 0 | Neighbors of 0 | 1–9 | Energy units | Retained path |
|---:|:---:|---|---|---:|---|
| 0 | + | 2,9,15 | present | 32544 | start |
| 1 | + | 2,9 | present | 37272 | 15–8–9–0 |
| 2 | + | 2,9 | absent | 38520 | 9–0–2–1 |
| 3 | + | 1,2,9 | absent | 102882 | 1–2–0 |
| 4 | + | 1,9 | absent | 107480 | 2–1–0 |
| 5 | − | 1,9 | absent | 107480 | flip |
| 6 | − | 1,8,9 | absent | 96585 | 8–9–0 |
| 7 | − | 1,8,9 | present | 97234 | 9–0–1 |
| 8 | − | 1,7,8,9 | present | 91044 | 7–15–8–0 |
| 9 | − | 1,7,8,9,56 | present | 87300 | 56–63–7–0 |
| 10 | − | 1,7,8,56 | present | 0 | 9–8–0 |

At the flip, site 0 sits between sites 1 and 9 in place of their former direct edge. W is 72 at both ends, K is 19/72 and C is zero. This realizes the lower bound within the stated class for this particular start. The minimum over unrestricted cores, the other starts, and the time for a random process to find this path remain open. No stage credit.

## Reproduction

Run from the repository root with assertions enabled. The programs compare existing outputs without overwriting them.

~~~powershell
.\.venv\Scripts\python.exe -B research\astra\valence\paired\scan.py
.\.venv\Scripts\python.exe -B research\astra\valence\paired\route.py
.\.venv\Scripts\python.exe -B research\astra\valence\paired\check.py
~~~
