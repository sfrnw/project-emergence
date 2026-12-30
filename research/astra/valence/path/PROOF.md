# A local path attaining the single-spin endpoint bound

Aleksandr Safronov, in collaboration with AI

**Abstract.** We consider a binary spin system on connected simple graphs, allowing single-spin reversals and local edge changes. At every even order at least eight, the minimum peak energy above the common reference level on a path between the magnetization-two and balanced minima is 18. An eight-step path realizes the minimum. Eight steps are necessary if one allows a single spin reversal and only single-edge toggles. The result is existential over both endpoint sets.

## 1. Setting and scope

Single-spin dynamics has a classical antecedent in R. J. Glauber, [Time-Dependent Statistics of the Ising Model](https://doi.org/10.1063/1.1703954), J. Math. Phys. 4 (1963), 294–307. We use only the support of elementary moves. The [single-reversal calculation](../flip/PROOF.md) concerns two adjacent states. Here we connect such a pair to minima in their respective sectors. We make no priority claim.

On a simple connected labelled graph of order $N=2n$, let $S_i=\pm1$, $M=\sum_i S_i$ and F count edges whose endpoints have the same spin. With $d_i$ the degrees, take
$$
 E=7\sum_{ij\in E(G)} S_i S_j+\sum_i\binom{d_i}2+8N
   =\tfrac12\sum_i(d_i-4)^2+14F.
$$
An edge joining the ends of a simple path of length two or three may be toggled. The path edges themselves remain in place. We also allow a single spin to reverse. All these operations have positive probability in both directions under positive proposal weights, Metropolis edge acceptance and single-site heat-bath updates at finite positive temperature. Additional graph-only moves preserving simplicity and connectivity, such as a local degree-preserving switch, are immaterial to the peak bound. Simultaneous spin and graph changes are excluded.

The reference endpoints are $A=\{M=2,E=4\}$ and $B=\{M=0,E=0\}$. Each is a set of sector minima when nonempty. Indeed, any state with $E\le4$ has $F=0$. At $M=2$ the two spin classes then have equal degree sums, giving
$$
 \sum_{S_i=+1}(4-d_i)+\sum_{S_i=-1}(d_i-4)=8 .
$$
Each signed integer deviation t satisfies $t^2\ge t$. Thus $E\ge4$, with equality requiring all positive degrees in $\{3,4\}$ and all negative degrees in $\{4,5\}$. At $M=0$ equality to zero requires proper coloring and degree four everywhere. For $n=2,3$ the balanced side size is too small to support degree four, and the negative side of an imbalanced state has fewer than three vertices. Both specified sets are empty.

## 2. Proposition

For every $n\ge4$,
$$
 \min_{\omega:A\leadsto B}\ \max_{X\in\omega} E(X)=18 .
$$
There exists a path with one reversal and seven single-edge toggles. No path using exactly one reversal and otherwise only single-edge toggles is shorter.

**Lower bound.** Magnetization is even and changes by at most two at each step. The first entry into zero from a positive starting value must reverse a positive spin v at magnetization two. The graph is fixed during this operation. Let x and y count the positive and negative neighbors of v, and z count same-spin edges away from v. With $R=\sum_{i\ne v}(d_i-4)^2$, twice the larger endpoint energy is
$$
 (x+y-4)^2+R+28(z+\max(x,y)).
$$
Connectivity gives $x+y\ge1$. Below 28 in undoubled energy we must have $z=0$ and $0\le x,y\le1$. In this case subtracting the degree sums on the two classes away from v and applying $t^2\ge t$ gives $R\ge4-x+y$. For $(x,y)=(1,0),(0,1),(1,1)$ the respective lower bounds on the higher energy are 20, 21 and 18. This argument allows arbitrarily many earlier reversals.

## 3. Construction

We display the path in reverse, starting at B. All indices are taken modulo n. Join each $P_i$ to $Q_i,Q_{i+1},Q_{i+2},Q_{i+3}$ and give P positive spins and Q negative spins. The first two offsets form a spanning cycle. Put $v=Q_0$. Every row below toggles the edge between the first and last vertices of the indicated path, except for the spin reversal. The column D gives $\sum_i(d_i-4)^2$ after the step.

| Step | Operation | Retained path | M | D | F | E |
|---:|---|---|---:|---:|---:|---:|
|0|Start| |0|0|0|0|
|1|Delete|$v,P_{-2},Q_{-2},P_{-3}$|0|2|0|1|
|2|Delete|$v,P_{-1},Q_{-1},P_{-2}$|0|6|0|3|
|3|Delete|$v,P_0,Q_1,P_{-1}$|0|12|0|6|
|4|Add|$v,P_0,Q_1$|0|8|1|18|
|5|Reverse v| |2|8|1|18|
|6|Delete|$v,Q_1,P_0$|2|14|0|7|
|7|Add|$v,Q_1,P_0,Q_2$|2|10|0|5|
|8|Add|$v,Q_1,P_0,Q_3$|2|8|0|4|

Each displayed path has distinct vertices even at $n=4$. Away from v all its edges are original edges of offsets zero through three, and the first edge at v is present when used. Every deletion therefore preserves connectivity. The retained path also certifies the reverse proposal. The site v successively loses three positive neighbors, acquires one negative neighbor, reverses spin, loses its last positive neighbor, and acquires two more negative neighbors. Each other endpoint changes degree once by one, so D is the square of the current degree deviation of v plus the number of toggles already performed. At the two highest states exactly one incident edge is frustrated. Reading the table upward proves the asserted upper bound.

**Length in the restricted class.** In a path from A to B with exactly one reversal, the reversed site is initially positive and has at least three neighbors. It ends negative with four neighbors. Both endpoints are properly colored, and no other site changes sign. Hence the old and new neighbor sets are disjoint. At least seven individual edge toggles and the reversal are necessary. This argument makes no assertion of shortest length with switches or additional spin changes.

The peak of 18 is 14 above the initial energy at A and 18 above the initial energy at B. These are differences of levels on a path between sets. They do not give a hitting time, a uniform path from every member of A or the cost at positive geometric couplings.

## 4. Formal verification

The [Lean 4 file](PathBound.lean) treats the adjacent crossing estimate as a premise of Step. PathBound.positive and PathBound.noCrossing prove the resulting obstruction for finite even-magnetization traces below 18. PathBound.peak checks the doubled energies from the displayed degrees of v, toggle counts and frustration counts. PathBound.lengthBound checks the final counting inequality. The graph-to-trace reduction, disjointness of neighbor sets and proposal legality are proved in prose. The earlier [endpoint arithmetic](../flip/Flip.lean) addresses the separate adjacent bound under its stated count hypotheses.
