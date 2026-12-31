# Cold reversal height at one site of a large even square torus

Aleksandr Safronov, in collaboration with AI

**Abstract.** One vertex of a balanced periodic square grid may change its sign and its neighbors while the rest of the graph is fixed. We determine the least peak energy on the way back to the balanced torus for every even side length from eight onward. The value is $13559/180$ and does not depend on the side. Side six has the smaller value $751/10$ because two of its sites are joined by two straight paths of length three.

## 1. Setting

Definitions and the energies $W$ and $H=W+10K+2C$ are those of the [side-six study](../star/PROOF.md). Sites are pairs $(x,y)$ modulo an even $L$. Site $0=(0,0)$ has a sign and any nonempty neighbor set. All other edges and signs are fixed, positive where $x+y$ is odd. Write $O$ for the four sites next to 0 in the grid. The target gives 0 a negative sign and neighbors $O$. The 56 starts give 0 a positive sign and three of the eight sites at grid distance two.

**Proposition.** Let $L\ge8$ be even. From each of the 56 starts, the least peak over legal paths to the target is 72 for $W$ and $13559/180$ for $H$.

## 2. What an edge can see

Let $i,j$ be adjacent. Each of the two transport measures puts mass one half on its own site and shares the rest equally among the neighbors. Their supports are at mutual distance at most three through the edge $ij$. The curvature of $ij$ is therefore fixed by the degrees of $i$ and $j$ and by which pairs $a\in\{i\}\cup N(i)$, $b\in\{j\}\cup N(j)$ are equal, adjacent or have a common neighbor. Any such relation that does not hold in a tree gives a cycle of length at most five through $ij$. The congestion $C$ sums $(m-2)^2$ over pairs with $m\ge3$ common neighbors, so it is fixed by the cycles of length four.

**Lemma 1.** Let $L\ge8$ and let the neighbors of 0 have representatives whose coordinates differ pairwise by at most $L-4$, and let each have grid distance at least four from every translate of 0 other than 0 itself. Compare with the infinite grid in which the original edges at 0 are deleted and 0 is joined to the same representatives. Then $K$ and $C$ agree.

*Proof.* A cycle of length at most five that avoids 0 is a unit square, since a cycle around the torus has length at least $L\ge8$. A cycle through 0 consists of two edges $0u$, $0v$ and a path from $u$ to $v$ of at most three grid steps. Lift that path to the infinite grid. If it ended at a translate of $v$ other than the chosen representative, one coordinate would change by at least $L-(L-4)=4$. This is impossible in three steps. Conversely, a path of at most three steps in the infinite grid that avoids 0 also avoids the other translates of 0, because these are at distance at least four from its starting point. It therefore projects to a path avoiding 0 on the torus. For the same reason no neighbor of 0 is adjacent to a site next to another translate of 0, so the degrees at the two ends of every affected edge agree. Short cycles through 0 therefore agree in both graphs. Edges with two endpoints of degree four and only the usual squares nearby have zero curvature in both. $\square$

## 3. Lower bound

Every path reverses the sign of 0 at least once. Suppose that at such a step 0 has $a$ neighbors in $O$, $b$ other positive neighbors and $c$ negative ones. As computed for side six, the larger of the two wedge and spin energies is
$$2\big((a+b+c-4)^2+4-a+b+c\big)+56\max(a+b,c).$$
The formula involves no side length. The values below 76 are exhausted by $(a,b,c)=(1,0,1)$, with value 72. The [Lean statement](../star/Star.lean) `Star.screen` covers the threshold $13559/180$ for all nonnegative $b$ and $c$.

It remains to compare the pairs $\{p,q\}$ with $p\in O$ and $q$ negative. The graph is the same on both sides of the reversal and $W=72$ on both, so the peak is $72+10K+2C$. By symmetry take $p=(0,1)$.

**Lemma 2.** If $q$ has grid distance more than three from $p$, then $K=111/200$ and $C=0$.

*Proof.* Since $p$ is next to 0, $q$ has distance more than two from 0. A short cycle through 0 needs a path of at most three steps from $p$ to $q$, so there is none. The removal of the original edges at 0 changes degrees only on $O$ and removes only the four squares at 0. Every edge of those squares that remains touches $O$. The new edge changes a degree on the grid only at $q$. An edge at $q$ can touch $O$ only if $q$ is within distance two of 0. The affected edges near $q$, those near $O$ and the two edges at 0 are therefore separate, and none of their curvatures depends on the position of $q$. The value is read from any example. $\square$

For each $p$ there are 15 remaining negative sites, all with $|x|\le3$ and $-2\le y\le4$. They differ from $p$ by at most three in each coordinate and have distance at least four from every other translate of 0, with equality for $(0,4)$ at $L=8$. Lemma 1 applies and their values are the same for all even $L\ge8$. The table lists one representative with $x\ge0$ for $p=(0,1)$ and counts all four choices of $p$.

| $q$ | Peak $H$ | Pairs |
|---|---:|---:|
| (2,0) | 13559/180 | 8 |
| (2,2) | 6031/80 | 8 |
| (1,−1) | 36401/480 | 8 |
| (1,3) | 6081/80 | 8 |
| (3,1) | 12171/160 | 8 |
| (1,1) | 18281/240 | 8 |
| (0,4) | 12271/160 | 4 |
| (0,2) | 12291/160 | 4 |
| (0,−2) | 773/10 | 4 |
| all others | 1551/20 | $2L^2-64$ |

The least entry is $13559/180<76$. Every reversal outside the $W=72$ class costs at least 76. This proves the lower bound, including for paths with several reversals.

## 4. Upper bound

The [archive](checks.json) gives one legal path for each start with $W\le72$ and $H\le13559/180$ throughout. The same coordinates serve all tested sizes. Every neighbor that occurs lies in $O$ or at grid distance two, so coordinates differ by at most four and every other translate of 0 is at distance at least six. Lemma 1 applies for all even $L\ge8$. The proposed edges have a retained path through 0 and at most two grid steps, which is also independent of $L$. An example from the primary start is given below.

| Sign | Neighbors of 0 | $H$ |
|---|---|---:|
| + | (−1,1), (1,−1), (1,1) | 85/4 |
| + | (−2,0), (−1,1), (1,−1), (1,1) | 241/10 |
| + | (−2,0), (−1,−1), (−1,1), (1,−1), (1,1) | 359/12 |
| + | (−2,0), (−1,−1), (−1,1), (1,−1) | 827/30 |
| + | (−2,0), (−1,−1), (−1,1) | 527/20 |
| + | (−2,0), (−1,−1) | 1553/60 |
| + | (−2,0), (−1,−1), (0,−1) | 53159/720 |
| + | (−2,0), (0,−1) | 13559/180 |
| − | (−2,0), (0,−1) | 13559/180 |
| − | (−2,0), (0,−1), (1,0) | 8117/120 |
| − | (−2,0), (0,−1), (0,1), (1,0) | 22459/360 |
| − | (−2,0), (−1,0), (0,−1), (0,1), (1,0) | 4943/80 |
| − | (−1,0), (0,−1), (0,1), (1,0) | 0 |

This proves attainment. $\square$

## 5. Why side six differs

At $L=6$ the coordinates of $(0,1)$ and $(3,1)$ differ by three, which exceeds $L-4=2$. Two straight paths of length three join them, one in each direction around the torus. The extra cycle through 0 lowers the peak for this pair from $12171/160$ to $751/10$, below every other pair. From side eight onward the second path has length at least five and the advantage disappears.
