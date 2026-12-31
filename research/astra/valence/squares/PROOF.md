# Consistent square counts raise the single-reversal bound to 72.5

Aleksandr Safronov, in collaboration with AI

**Abstract.** We strengthen a local transport bound by requiring both endpoints of each link to agree on the number of squares through it. Three families of local assignments survive an initial test. Parity and a count of shared edges exclude all three.

## 1. Statement and reduction

**Computational proposition.** Under the [single-reversal assumptions](../curvature/PROOF.md), the higher endpoint cost H is at least $72+1/2$.

**Proof.** Suppose $H<72.5$. The [neighborhood calculation](../shell/PROOF.md) reduces this to $W=72$, $C=0$ and nonadjacent p,q. Its integral score is a lower bound for $1440(H-72)$ and is at least 486. We need only the 816 labelled records below 720 in the [archived histograms](../shell/bounds.json).

Recall that v has neighbors p and q. A and B are their respective other neighbors. The central links are vp, vq, p to A, q to B, and all links from A to B. Call all other links exterior and vertices beyond this neighborhood outside. Write t for the number of squares through a link.

On an exterior link the contribution is the square of $120/d_i+120/d_j-120+120t/\max(d_i,d_j)$. Enumerating t from zero through $\min(d_i,d_j)-1$ gives

| Degrees | Minimizing t | Least cost | Next cost |
|---|---:|---:|---:|
| 3,4 | 2 | 100 | 400 |
| 3,5 | 2 | 64 | 1024 |
| 4,4 | 2 | 0 | 900 |
| 4,5 | 3 | 36 | 324 |

These are all possibilities by the bipartite sign constraints away from v. Even one nonminimal exterior choice adds at least 288 to the prior lower bound. That bound already allows the largest possible discount for shared exceptional edges. Thus every exterior link must have the minimizing t, since $486+288>720$.

## 2. Compatibility at each vertex

At vertex i form a graph on its incident links. Two are joined when they lie together on a square through i. It is simple because a pair of neighbors already shares i and can share at most one more vertex by $C=0$. Consequently the degree of each link in this graph is exactly its t, and the sum of all t at i is even.

At p and q the link to v is isolated. Any two other links whose far endpoints share a recorded neighbor must be joined. Permit all additional pairs among those other links. At a vertex of A the known links are the link to p and the links to B. Every pair of links to B lies on a square through q. A link to B forms a square with the link to p exactly when its column has a second one. This describes all pairs among known links because the neighbors of p have all been listed. Exchange p with q and rows with columns at B.

Allow arbitrary remaining adjacencies in each of these local graphs subject to the following necessary exterior degrees. At a degree-three vertex or a degree-four vertex of A all exterior links require two. At a degree-five vertex or a degree-four vertex of B allow two or three. This deliberately relaxes which outside vertices exist.

Enumerate the central t values using the [previous ranges and costs](../shell/PROOF.md), fixing zero on vp,vq. Keep scores below 720 with the same conservative exterior cost. At every vertex require some compatible local graph with those t values, using the same t at both ends of a central link. [Direct enumeration](screen.py) and [independent degree-sequence recursion with transport assignment](verify.py) agree on every labelled input and retained tuple. Of the 816 records, 168 survive with one tuple each. Up to separate permutations of A and B these are the following [three cases](checked.json). Each ordered pair lists degree and t on the link to p or q. The matrix lists t on links from A to B, with a dash for no link. The last column counts outside threes and fives.

| Score | Copies | A | B | Matrix rows | Outside |
|---:|---:|---|---|---|---|
| 486 | 6 | (4,1) (4,1) | (3,1) (3,1) (4,2) | –1– / 1–– | 0,1 |
| 631 | 144 | (4,2) (5,2) (5,2) | (3,2) (4,2) (4,3) (4,3) | –––– / –2–– / 2––3 | 0,0 |
| 714 | 18 | (4,2) (5,2) (5,2) | (4,2) (4,2) (4,2) | ––– / –33 / 3–3 | 1,1 |

## 3. Excluding the remaining tuples

**486.** There is only one degree-five vertex, outside. It needs five distinct positive neighbors. Neither v nor p can be adjacent to it. Only two threes remain available. Yet it cannot touch any available positive four. Such a four is either outside or the final column of B. All its other links would have t equal to two, including the recorded link to q if present. Its link to the unique five would have t equal to three. The sum would be odd.

**631.** The second row has degree five and two central links with t equal to two. All three of its exterior links go to fours, since there is no outside three. Their t values must all be three. The sum is thirteen.

**714.** The exterior discount in the previous bound allows three links between threes and fives. Each missing one adds 72, exceeding the remaining budget of less than six. Hence the sole outside three must be adjacent to all three fives. The second row then has t values two, three and three on its central links. Its two exterior links go to that three and to a four, with t equal to two and three respectively. Again the sum is thirteen.

Every case contradicts consistency. This proves the proposition. $\square$

The result is a computer-assisted lower bound on the endpoints of a single flip. No attainment or path upper bound follows from the enumeration.
