# Exact equilibrium order at a fixed multiple of log n

[Statement frozen at a5cad99](SPECIFICATION.md). This is a sufficient bound for a labelled Gibbs measure. Its constant is deliberately large. It gives no useful simulation schedule.

## Result

Let G run over connected simple graphs on n labelled vertices, n≥36, with one sign at each vertex. Give each pair weight $\exp(-\beta H)$, where
$$
 H=3\sum_{uv\in E}s_us_v+7.5Q+C/2+16K,\qquad
 Q=\sum_v(d_v-4)^2,\quad C=\sum_{u<v}(\mathrm{cn}(u,v)-2)_+^2,\quad
 K=\sum_{uv\in E}(1-W_1(\mu_u,\mu_v))^2.
$$
Here cn counts common neighbors, distance is edge distance, and $\mu_v$ holds half its mass at v with the rest uniform on its neighbors. Write $\Delta=H+6n$ and I for the number of edges joining equal signs.

**Claim.** For every integer $j\ge1$ the number of labelled states with $j\le 2\Delta<j+1$ is at most
$$
 n!\,n^{65000j}.
$$
If a zero-gap graph with proper spins exists at each size under consideration, then for $\beta\ge130010\log n$,
$$
 P(\Delta>0)\le 8n\,\frac{n^{-5}}{1-n^{-5}}.
$$
In particular exact order occurs with probability tending to one along these sizes. No claim is made at a size lacking a witness, for a different reference measure, or for finite-time optimization.

## 1. Paying for exceptions

By integrality and the degree sum,
$$
 \Delta=7.5Q-1.5\sum_v(d_v-4)+6I+C/2+16K
 \ \ge\ 6Q+6I+C/2+16K.
$$
If Q, I or C is positive, $\Delta\ge1/2$. Otherwise the graph is bipartite, four-regular and has cn≤2. The following local calculation also covers this case.

Make a core B of degree exceptions, endpoints of equal-spin edges, both members of excess pairs and both ends of degree-four to degree-four edges with absolute curvature at least 1/4. The estimates
$$
 |B|\le Q+2I+2C+32K\le4\Delta,\qquad
 \sum_{v\in B}d_v\le4|B|+Q\le16\Delta
$$
follow by comparing coefficients in the lower bound above.

At any x outside the closed two-neighborhood of B, each incident edge xy has two regular ends and no triangle or pentagon through it. Such an odd cycle would force an improper edge within two hops. The other three neighbors of x and the other three of y are disjoint. Edges between these triples are a matching, since two sharing a port would give at least three common neighbors for a pair within two hops. All unmatched cross distances are three, since a two-step shortcut would make an odd closed walk of length five through the local neighborhood and hence a triangle or pentagon. More directly, a shortcut's intermediate vertex is within distance two of x and all five edges would have proper spins.

With s cross edges, cancel one unit of common mass at each center in units of 1/8. Cancellation is allowed by the metric triangle inequality. Three units remain at x and three are needed at y. Any amount diverted from x to an opposite port equals the amount diverted from a source port to y. Both distances are two, by absence of triangles. Pair up these shipments and reroute each pair from x to y and from port to port. The cost is at most $1+3=2+2$, so an optimum exists sending all three units from x to y. The remaining assignment can use at most s distance-one cross pairs and achieves that bound since they are disjoint. The remaining $3-s$ units cost three each. Thus $W_1=(12-2s)/8$ and $\kappa=(s-2)/4$. Since x is outside B, s=2. When Q=I=C=0 this same computation applies everywhere without a restriction on curvature, using bipartiteness instead of distance from B. It proves that a nonzero K then costs at least one unit of energy. Hence every positive gap belongs to a stated shell. Zero gap means exactly degree four, proper spins, cn≤2 and two squares at every edge.

**Correction to the earlier comparison.** This rerouting argument supersedes the distance assertion in [SHARP §3](../SHARP.md). Only the cross-port distances are confined to one and three. The intermediate distance-two routes leave both previously quoted cube optima unchanged. The same correction applies to the residual-assignment shortcut in [EXTENSION](../EXTENSION.md) and [COOLING](../COOLING.md).

Call a vertex good if it has degree four and its link is a simple four-cycle. The link has its four incident edges as vertices, with one link edge per simple graph square through the center, counting multiplicities. At x as above every incident edge belongs to two squares. Two neighbors of x cannot have two other common neighbors, so no link edge repeats. A simple two-regular link of size four is a four-cycle. Thus the set U of vertices that are not good lies within two hops of B. Beyond B degrees are four. Counting first and second neighbors gives
$$
 b=|U|\le4\Delta+16\Delta(1+3)=68\Delta,\quad
 D=\sum_{v\in U}d_v\le4b+Q\le273\Delta.
$$
For shell j we use $\Delta< (j+1)/2\le j$. No bound on maximum degree was imposed.

## 2. A partial square grid on frames

Each good vertex has eight frames assigning the directions east, north, west, south around its link, both orientations allowed. On the $M=8(n-b)$ frames define one partial step per direction. A move is defined precisely when the chosen neighbor is good. At the destination point the reverse direction back along the edge. Continue the two transverse directions using the unique incident squares on their respective sides. The remaining edge points forward. The two destination transverse directions are distinct because its link is simple. These moves are mutually inverse for opposite directions. A square used in transport may touch a deleted vertex.

Write X,Y for the partial east and north steps. Their directed edges and inverses give all four steps. Each good-to-bad incidence removes two east and two north moves, so the total number h of missing sources is at most $4D\le1100j$. The graph on good vertices has at most $1+D$ components by connectedness of G. A frame orbit under partial steps projects onto its entire good component by path lifting, since one can choose any available direction at each step. The number of partial orbits is at most $8(1+D)\le2200j$.

Complete X and Y independently to permutations by matching missing sources to missing targets. The number of joint orbits cannot increase. At any frame for which both two-step orders use only genuine moves, the east and north directions specify one square. The orders reach its same opposite vertex and agree on the west and south directions there. Two adjacent directions determine the frame. The permutations therefore fail to commute at at most $2h\le2200j$ points, by taking the missing source sets and their preimages under the other permutation. No global orientation or choice of coordinates is needed.

## 3. Counting permutation pairs up to simultaneous conjugation

For M≥1 let c bound the number of joint orbits and k bound the number of points where XY and YX differ. The number of pair classes is at most
$$
 (M+1)^{3(k+c)}.
$$

First, X has at most $k+c$ distinct cycle lengths. At most k cycles contain a commutation failure. For any length with no such cycle, Y carries each X-cycle of that length bijectively to another of the same length, by commutation at every point of the source cycle and injectivity. Their union is invariant under X and Y and contains at least one whole orbit. The number of X types is at most $(M+1)^{2(k+c)}$ by recording length-multiplicity pairs with zero padding.

For one X type, let z count the permutations commuting with X. There are $M!/z$ choices of X. The permutation $YXY^{-1}$ differs from X on at most k points, so there are at most $(M+1)^k$ possibilities for it. Indeed for each support size i there are at most $\binom Mi i!\le M^i$ corrections and the sum through k is at most $(M+1)^k$. Each attainable conjugate has exactly z transporters Y. This gives a labelled upper bound before imposing the orbit restriction. For the qualifying pairs only, an automorphism commuting with both generators is determined by the images of one point per joint orbit. Its size is at most $M^c$. Each simultaneous conjugacy class thus uses at least $M!/M^c$ labellings. Dividing proves the claim. The cancellation of z avoids paying for arbitrary frame labels.

## 4. Recovering the state and bounding the code count

For each pair class fix one representative on numbered frames. Record the two missing-source sets, which recover the partial maps and their inverses. The frame labels do not yet identify base vertices. To recover these, use the eight signed permutations g of the two axes. Reindexing a frame f gives fg, where direction v now refers to the previous gv. For every genuine step $T_v$,
$$
 (T_v f)g=T_{g^{-1}v}(fg).
$$
This follows directly from transport by the same two squares, including after reflection. The domains match because they depend on the same neighbor. Choose a deterministic root of each partial orbit. For each of its eight reindexings give the index of the resulting frame. Propagate these images by the displayed identity along partial paths. For a code from a real graph the images are consistent and yield exactly the eight frames over every vertex. Thus collapsing each fiber and reading the surviving step adjacencies recovers the good induced graph up to isomorphism. The missing-source marks are essential because an artificial completion need not respect reindexing.

Order the recovered vertices by least frame index. Append b new slots in an arbitrary order and record all edges touching U as pairs of slots. Then record the improper edges and the spin of slot one. Along a spanning tree these data determine every spin. Finally allow n! ways of assigning the actual labels. All counts overestimate because invalid descriptions can be discarded. When M=0 the frame code is empty and the appended slots and edge list suffice.

For clarity, count in symbols from an alphabet of size $n^2$, which accommodates $M+1$, two tagged frame source sets ($2M+1$), or a padded unordered edge. Bound each list by its fixed capacity for shell j, with zero padding.

| Information | Exponent in base $n^2$ |
|---|---:|
| b and one initial spin | 2 |
| Completed pair class, k=c=2200j | 13200j |
| Tagged missing sources | 1100j |
| Eight reindexings per partial orbit | 17600j |
| Edges meeting U | 273j |
| Improper edges, using $I\le\Delta/6$ | j |

The sum is at most $32176j$, giving a power below $65000j$ in base n. No per-vertex orientation, labeling or spin entropy remains beyond the single n! factor.

## 5. Gibbs probability

For any zero-gap witness all vertices are good. An automorphism is determined by the image of one chosen frame, since transport along paths then specifies all other vertices. Its order is at most 8n. At least $n!/(8n)$ labelled states therefore contribute unit relative weight. For example a 6 by n/6 periodic grid with alternating spins supplies a witness when n is divisible by 36. Using the count and dividing by the witness contribution,
$$
 P(\Delta>0)\le 8n\sum_{j\ge1}(n^{65000} e^{-\beta/2})^j.
$$
This proves the claim. Combined with the separate [suppression result](../EXTENSION.md), it gives sufficient regimes of opposite behavior at the logarithmic scale on witness sizes. It locates no critical coefficient. A strip six vertices wide can be perfect. No annealing timescale or large-scale dimension follows.
