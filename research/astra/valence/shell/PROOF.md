# Summing local transport costs at a spin reversal

Aleksandr Safronov, in collaboration with AI

**Abstract.** We strengthen a single-reversal inequality by keeping the neighborhoods of both vertices next to the reversing site. We reduce a lower bound over graphs of arbitrary even order to a finite calculation with at most twelve binary incidences per pattern. The resulting bound is 72.3375. It need not be attained.

## 1. Statement

Use the graph, sign, and lazy transport definitions in [the first bound, Sections 1 and 2](../curvature/PROOF.md). We study the higher endpoint energy H of one positive-to-negative spin change from sum two to zero, on a fixed simple connected undirected graph of even order at least eight.

**Computational proposition.** We have
$$
 H \ge 72 + 486/1440 = 72+27/80.
$$

**Proof.** As before it suffices to study $W=72$ and $C=0$, since failure of either equality gives $H\ge74$. The reversing site v has neighbors p positive and q negative with degrees $d\in\{3,4\}$ and $e\in\{4,5\}$, respectively. All edges away from v join opposite signs. Exactly four vertices away from v have exceptional degree, either positive of degree three or negative of degree five. If p and q are adjacent, the curvature at vp is $2/d-1/4\ge1/4$ by cancellation as in the first bound. Its energy contribution alone is at least $10/16$.

Otherwise there is no triangle. Put $A=N(p)\setminus\{v\}$ and $B=N(q)\setminus\{v\}$. The two sets are disjoint by sign. Record the binary matrix of links between A and B. Each row has at most two ones, since its vertex shares those neighbors with q. Likewise each column has at most two ones. Two rows cannot have the same pair of ones, since their vertices already share p. These necessary conditions suffice for a covering enumeration. We do not assume that every matrix extends to a graph. Every pentagon passes through v and is uniquely of the form v,p,a,b,q,v for one matrix entry $ab=1$.

## 2. A local cost in integer units

For an oriented edge ij use source neighbors X and target neighbors Y excluding the opposite endpoint. Set $u=60/d_i$, $w=60/d_j$, and $f=\min(u,w)$. In units of $1/120$ the curvature before shortcuts is $2u+2w-120$. A square adds 2 per unit of mass shipped along its shortcut and a pentagon adds 1 per unit. The square pairs form a matching by $C=0$.

We may fill every square pair to f first. Indeed, increasing flow on such a pair by any available deficit displaces at most that amount at each end, each at saving at most one per unit since no other square uses either end. Reconnect the displaced flows at nonnegative saving in the complete transport table. Other filled square pairs are unaffected. This is feasible because each end has capacity at least f. After this operation only the residual capacities can earn pentagon savings.

Write $L=120\kappa$. Each contribution to $1440(H-72)$ is $L^2$. Minimize **the square** separately on each edge over all allowed integer square counts t. The following lists cover the true counts.

1. **At v.** For vu with $u=p$ or q, let D be the degree of that neighbor. Let k be the number of nonempty rows for p or nonempty columns for q. From Section 3 of the first bound,
   $L=120/D-60+\min(30,60k/D)$.
2. **From p or q.** Orient pa out of p. Let k count the ones in row a and h count those in columns of sum two. Each such shared column forces one square pair and each unshared column has no square pair at its target. No square uses v. Thus $h\le t\le\min(d-2,d_a-1-k+h)$. All pentagon shortcuts start at v, pointing to those k targets. Their total residual capacity is $kw-hf$, so
   $L=2u+2w-120+2tf+\min(u,kw-hf)$.
   Apply the same rule with rows and columns exchanged to qb, replacing d by e and $d_a$ by $d_b$.
3. **Between A and B.** Orient ab from A to B. Let r and c be its row and column sums. The sole pentagon shortcut is p to q. Source p has a square partner exactly when $c=2$. Target q has one exactly when $r=2$. These are distinct pairs since p and q are nonadjacent. Hence
   $r+c-2\le t\le\min(d_a-1-(2-c),d_b-1-(2-r))$ and
   $L=2u+2w-120+2tf+\min(u-(c-1)f,w-(r-1)f)$.

## 3. Everything else

Every other edge is free of pentagons. Dropping equal-degree edges can only lower the bound. Unequal degrees 3 and 4, 4 and 5, or 3 and 5 give respective minimum $L^2$ of 100, 36 and 64 by substituting the integer t into $L=2u+2w-120+2tf$. The last case must be charged only once.

Let x and y count exceptional threes and fives outside $\{v,p,q\}\cup A\cup B$. Write $A_5$ and $B_3$ for exceptional vertices in the named sets. The remaining ends at exceptional vertices number
$$
 T=3x+\sum_{b\in B_3}(2-c_b),\qquad
 F=5y+\sum_{a\in A_5}(4-r_a).
$$
A remaining edge from three to five must have at least one endpoint outside because all A to B links have been processed. There are at most
$$
 J=\min(T,F,xy+x|A_5|+y|B_3|)
$$
such edges by simplicity. Charge $100T+36F-72J$. This subtracts at least the required correction $100+36-64$ per shared edge. Distinct extremal choices in this bound need not be compatible.

## 4. Finite step

For each d,e take every $(d-1)$ by $(e-1)$ matrix from Section 1. Label each row by degree four or five and each column by degree three or four. Keep all nonnegative x,y satisfying
$$
 x+y+|A_5|+|B_3|+[d=3]+[e=5]=4.
$$
Add the contributions from Sections 2 and 3. The [enumeration](bound.py) and [full histograms](bounds.json) give the following integer minima.

| d | e | Cases | Minimum | Cases at minimum |
|---:|---:|---:|---:|---:|
| 3 | 4 | 2,254 | 486 | 6 |
| 3 | 5 | 3,450 | 776 | 24 |
| 4 | 4 | 31,863 | 624 | 6 |
| 4 | 5 | 102,918 | 496 | 144 |

For example the first minimum occurs with rows 100 and 010, row degrees 4,4, column degrees 3,3,4, x zero and y one. The four terms are 100, 100, 50 and 236. The [second calculation](compare.py) loops over binary masks, assigns subsets of exceptions, and solves unit mass assignments on the full support distance tables for each admissible matching. Every histogram agrees. The least entry 486 proves the stated inequality. $\square$

This is a computer-assisted bound. The integer calculation is reproducible and the covering and transport arguments are in prose. The minimizing record is a relaxed pattern. No graph attaining the bound, optimal path, or transition time is inferred.
