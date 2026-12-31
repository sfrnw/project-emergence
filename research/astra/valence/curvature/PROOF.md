# A correction to the lower bound for a single spin reversal

Aleksandr Safronov, in collaboration with AI

**Abstract.** We show that curvature and common-neighbor penalties raise a static single-reversal lower bound from 72 to at least 72.025. The obstruction can occur away from the reversing vertex. On a modified periodic grid both incident edges have zero curvature and no pair has more than two common neighbors.

## 1. Definitions

We use the lazy transport convention of the [punctured grid calculation](../star/PROOF.md). On a connected simple undirected graph with unit edge lengths, write $d_i$ for degree and $N(i)$ for the open neighborhood. Put half the probability mass of $\mu_i$ at i and divide the rest equally over $N(i)$. For an edge ij let $\kappa_{ij}=1-W_1(\mu_i,\mu_j)$, with minimum mean graph distance as the transport cost. Define
$$
 K=\sum_{ij\in E}\kappa_{ij}^2,\qquad
 C=\sum_{i<j}(\max\{0,|N(i)\cap N(j)|-2\})^2.
$$
For spins of sum two on $2n\ge8$ vertices reverse a positive spin v, leaving the graph fixed. Let F be the larger number of equal-spin edges at the two endpoints and put
$$
 W=2\sum_i(d_i-4)^2+56F,\qquad H=W+10K+2C.
$$

**Proposition.** We have $H\ge 72+1/40$. No sharpness is asserted.

By the [single reversal bound, Section 2](../flip/PROOF.md), $W\ge72$. Since W is even and C is a nonnegative integer, it suffices to consider $W=72$ and $C=0$. Recall the equality conditions. The vertex v has just two neighbors, a positive p of degree 3 or 4 and a negative q of degree 4 or 5. All edges away from v join opposite signs. Among the remaining vertices exactly four have degrees different from four, each a positive of degree 3 or a negative of degree 5. Degrees here and below are in the full graph.

## 2. Transport bookkeeping

Common mass at a site may be left in place. Rerouting an incoming and an outgoing amount into a direct shipment and a stationary amount costs no more by the triangle inequality.

For an edge ij in no triangle write $d=d_i,e=d_j$, $X=N(i)\setminus\{j\}$ and $Y=N(j)\setminus\{i\}$. After cancellation, the sources are i and X and the targets j and Y. The baseline costs from i to j and Y are 1 and 2, from X to j and Y they are 2 and 3. This baseline charges 1 per unit left after cancellation, another 1 per unit from X and another 1 per unit into Y. Its total is
$$
 1-1/(2d)-1/(2e)+(d-1)/(2d)+(e-1)/(2e)=2-1/d-1/e.
$$
Only X to Y can improve it. Thus
$$
 \kappa_{ij}=1/d+1/e-1+S,
$$
where S is the maximum saving, 2 per unit across distance one and 1 across distance two. Each distance-one pair closes a square through ij. With $C=0$ these pairs form a matching. Indeed if one x sees two y's, x and j share i and both y's, and the reverse argument applies to a repeated y. For t such pairs the square saving alone is $t/\max(d,e)$, achieved by shipping the smaller of the two capacities on each matched pair and completing the residual transport arbitrarily. This gives a lower bound on S. For an upper bound add the maximum possible distance-two saving. Each distance-two pair closes a simple pentagon through ij since its intermediate vertex cannot be i or j in the absence of triangles.

## 3. Edges at the reversal

If p and q are adjacent, consider v to q with $e=d_q$. After cancellation the demand at q is $1/4$ at distance one from both sources v and p. The other $e-2$ destinations each demand $1/(2e)$ at distance two from both, since they have p's sign. Thus $\kappa_{vq}=2/e-1/4\ge3/20$. This alone suffices.

Otherwise the graph has no triangles. For an edge from v to a neighbor u of degree e, let w be the other neighbor of v and k the number of vertices in $N(u)\setminus\{v\}$ at distance two from w. There is no square through v because its two neighbors have opposite signs in the bipartite graph obtained by deleting v. All savings therefore come from w with supply $1/4$, giving
$$
 \kappa_{vu}=1/e-1/2+\min(1/4,k/(2e)).
$$
If $d_q=5$ this is at most $-1/20$. If $d_p=3$ the values for k equal to 0, 1, 2 are $-1/6,0,1/12$. In the middle case one neighbor a of p other than v lies at distance three from q. The edge pa lies on no pentagon. Indeed any pentagon must pass through v and would have to contain the segment q,v,p,a. There is at most one square on pa, since v cannot participate and only one other neighbor of p remains. Thus $\kappa_{pa}\le 1/3+2/d_a-1\le-1/6$.

In all cases just settled one edge has $|\kappa|\ge1/20$, enough for $K\ge1/400$.

## 4. Four exceptional vertices

We may now take $d_p=d_q=4$ and p,q nonadjacent. Every pentagon has the form v,p,a,b,q,v. For an edge pa at most two squares are available, and every distance-two saving uses v as a source, with capacity $1/8$. The same bounds hold for qb, oriented out of q.

* If a negative vertex a of degree 5 neighbors p, then
  $\kappa_{pa}\le1/4+1/5-1+2/5+1/8=-1/40$.
* If a positive vertex b of degree 3 neighbors q, then with at most one square
  $\kappa_{qb}\le1/4+1/3-1+1/4+1/8=-1/24$.
  With two squares the square saving alone gives $\kappa_{qb}\ge1/12$.

These give distinct edges of magnitude at least $1/40$ for all exceptional vertices neighboring p or q. Each of the remaining m exceptional vertices lies on no pentagon and is not adjacent to v. Each incident edge has unequal degrees by the sign constraints. Its curvature is exactly $1/d+1/e-1+t/\max(d,e)$. For unordered degree pairs $(3,4),(3,5),(4,5)$ the respective distances from zero are at least $1/12,1/15,1/20$, by rounding the required square counts $5/3,7/3,11/4$ to integers. There are at least $3m/2$ distinct such edges, disjoint from the previously selected edges because none touches p or q. Hence at least four distinct edges have magnitude at least $1/40$. This gives $K\ge4/40^2=1/400$, proving the proposition. $\square$

## 5. Why the two incident edges cannot suffice

Label the periodic square grid of side eight by $8x+y$, starting at zero. Delete edges from 0 to 7, 8 and 56 and the edge from 18 to 26. Add the edge from 0 to 18. Reverse 0 from positive to negative, with odd coordinate sums positive elsewhere. The remaining grid is connected, and the four vertices 7, 8, 56, 26 have degree three. We have $W=72$ and $d_1=d_{18}=4$. Two internally disjoint three-step routes from 1 to 18 are 1,2,10,18 and 1,9,17,18. Thus k is at least two on each incident edge and both curvatures vanish. The [exact check](checked.json) gives $C=0$ and $K=19/32$ elsewhere. This example refutes the incident-edge test. It gives no claim about an optimal path.

The accompanying [Lean calculation](Gap.lean) checks only the arithmetic cases and counting implication. Neighborhood structure, transport, and the reduction to those inequalities are proved above in prose.
