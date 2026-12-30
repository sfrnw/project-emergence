# Single-site communication height on a punctured square torus

Aleksandr Safronov, in collaboration with AI

**Abstract.** We compute the minimum peak energy on paths to a balanced square torus when one vertex may change its spin and incident edges. With a fixed complementary graph, a count of the possible neighbors reduces the lower-bound calculation from more than 34 billion subsets to 68 transport problems. A route through a site with two neighbors attains the resulting bound for each of 56 prescribed starts.

## 1. Domain

Label the vertices of the periodic square grid of side six by $6x+y$, with $0\le x,y<6$. Delete vertex 0 to form a connected core. Give the remaining vertices positive signs at odd $x+y$ and negative signs elsewhere. Restore 0 with either sign and any nonempty subset of the other 35 vertices as neighbors. A step reverses the sign at 0 or toggles one incident edge whose endpoints are also joined by a retained simple path of length two or three. Hence every authorized step is reversible. At positive temperature both families of toggles and single-site reversals are assumed to have positive support.

The target has negative spin at 0 and the original neighbors $O=\{1,5,6,30\}$. Initial states have positive spin at 0 and any three of $\{2,4,7,11,12,24,31,35\}$ as neighbors. These eight sites have original grid distance two. The [earlier calculation](../torus/REPORT.md) restricted all intermediate neighbors to the original first and second shells. Here that restriction is removed.

Let F count equal-sign edges and $d_i$ denote current degrees. The two excess energies are
$$
 W=2\sum_i(d_i-4)^2+56F,\qquad
 H=W+10K+2C .
$$
Here $K=\sum_{ij\in E}(1-W_1(\mu_i,\mu_j))^2$ uses shortest-path distance and measures with mass one half at the site and the rest uniformly divided among neighbors. With A the adjacency matrix, $C=\sum_{i<j}[(A^2)_{ij}-2]_+^2$. Both contributions are nonnegative. Expanding the square gives the equivalent expression $W=28\sum_{ij\in E}S_iS_j+4\sum_i\binom{d_i}2+32N$.

## 2. Finite proposition

For every prescribed initial state the least peak over paths to the target is 72 for W and $751/10$ for H.

**Proof.** Each path must reverse the spin at 0 at least once. At that step write a for the number of retained neighbors in O, b for the number of other positive neighbors, and c for the number of negative neighbors. Let $d=a+b+c$. Apart from 0, the squared degree deviations sum to $4-a+b+c$. The number of equal-sign edges is $a+b$ before a positive-to-negative flip and c immediately after. The larger W at the two endpoints is
$$
 L=2\big((d-4)^2+4-a+b+c\big)+56\max(a+b,c).
$$
If $d\ge3$, then $L\ge112$. A leaf costs at least 80. For $d=2$, only one neighbor of each sign can give $L<112$, and the positive neighbor must belong to O to cost less than 76. Thus the only possible reversals below 76 have $(a,b,c)=(1,0,1)$, with $L=72$. The four positive and seventeen negative choices give 68 pairs. The [arithmetic check](Star.lean) also implements this implication at the previous threshold $13559/180<76$.

For each pair the graph is unchanged by the reversal, so its H peak is $72+10K+2C$. The following exhaustive table groups the [individual rational evaluations](checks.json) by the original distance of the negative neighbor and peak. The positive neighbor always has distance one.

| Distance | Peak H | Count |
|---:|---:|---:|
|2|13559/180|8|
|2|36401/480|8|
|2|18281/240|8|
|2|12231/160|4|
|2|12291/160|4|
|4|751/10|4|
|4|6031/80|8|
|4|6081/80|8|
|4|1551/20|12|
|6|1551/20|4|

The minimum occurs at $\{1,19\},\{5,23\},\{6,9\},\{30,33\}$. In each case $K=31/100$ and $C=0$. Since all other reversals excluded by the count cost at least 76, this gives the lower bound even on paths with multiple reversals.

For the upper bound we give [56 explicit paths](routes.json). Each positive prefix reaches the singleton neighbor set $\{7\}$ using only the eight second-shell sites. The common continuation is shown below. The third column lists the intermediate vertices of a retained path in order from 0 to the toggled endpoint. The starting singleton row has no toggle.

| Sign | Neighbors of 0 | Intermediate vertices | H |
|---|---|---|---:|
| + | 7 | — | 1933/60 |
| + | 7,19 | 7,13 | 1471/60 |
| + | 1,7,19 | 7 | 51749/720 |
| + | 1,19 | 1 | 751/10 |
| − | 1,19 | spin reversal | 751/10 |
| − | 1,13,19 | 19 | 640/9 |
| − | 1,13 | 13 | 193/10 |
| − | 1,6,13 | 1,7 | 232/15 |
| − | 1,6 | 1,7 | 29/2 |
| − | 1,6,30 | 1,31 | 13/2 |
| − | 1,5,6,30 | 6,11 | 0 |

All prefixes and this continuation have $W\le72$, $H\le751/10$. Every retained path exists before and after the toggle. This proves attainment. In particular, the edge to 19 can be created through $0,7,13,19$ even though 19 had grid distance four. The relevant distance is measured on the graph just before the move. $\square$

## 3. Verification boundary

The enumeration uses integer transport with a matching and dual certificate, checked separately by minimum-cost flow on a grid rebuilt with reversed labels. The [screen](star_check.py) and [path checks](routes.py) verify the finite certificates. The Lean declarations Star.screen and Star.candidate check the arithmetic reduction and comparison, conditional on the displayed formula and input geometry. They do not formalize transport, connectivity or path reachability. This is a fixed-core finite calculation, with no assertion of a general transition time or a global minimum under changes elsewhere in the graph.
