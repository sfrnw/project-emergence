# Minimum endpoint energy for a single spin reversal on a connected graph

Aleksandr Safronov, in collaboration with AI

**Abstract.** We minimize the larger of the two energies at a single spin reversal from magnetization two to zero over connected simple graphs. For a degree penalty centered at four and an antiferromagnetic edge cost specified below, the least endpoint excess is 18 at every even order at least eight. Every minimizer has a degree-two reversal site and equal endpoint energies. The smaller orders four and six have minima 23 and 21.

## 1. Setting

Single-spin dynamics has a classical precedent in R. J. Glauber, [Time-Dependent Statistics of the Ising Model](https://doi.org/10.1063/1.1703954), J. Math. Phys. 4 (1963), 294–307. The calculation here is a static optimization over graphs, with no transition-rate assumption. We make no priority claim.

Let $G$ be a connected simple undirected graph of order $N=2n\ge4$ with labelled vertices, degrees $d_i$ and spins $S_i\in\{-1,+1\}$. Define the excess
$$
 E(G,S)=7\sum_{ij\in E(G)} S_iS_j+\sum_i \binom{d_i}{2}+8N
       =\tfrac12\sum_i(d_i-4)^2+14F(G,S),
$$
where F counts edges joining equal signs. The second expression follows by summing degrees and writing the interaction sum as $2F-|E(G)|$. The reference energy before the shift is $-8N$, whether or not a given order admits a state attaining it.

Fix $\sum_i S_i=2$ and $S_v=+1$. Write $S^v$ for the result of reversing only v. Let $B_N$ be the minimum over all such triples of $\max(E(G,S),E(G,S^v))$ with the same graph at both endpoints.

## 2. Proposition and lower bound

**Proposition.** We have $B_4=23$, $B_6=21$, and $B_{2n}=18$ for all $n\ge4$. For $n\ge4$ every minimizing reversal has one neighbor of each sign and no equal-sign edge away from v. In particular the two energies coincide.

**Proof.** Excluding v, there are n positive and $n-1$ negative vertices. Denote the numbers of neighbors of v in those groups by x and y, and the number of equal-sign edges within the remaining graph by z. Connectivity gives $x+y\ge1$. Write $R=\sum_{i\ne v}(d_i-4)^2$, retaining the degrees in the full graph. The larger energy is
$$
 L=\tfrac12\big[(x+y-4)^2+R\big]+14\big[z+\max(x,y)\big].
$$
Thus any candidate below 28 has $z=0$ and $(x,y)$ among $(1,0),(0,1),(1,1)$. For $z=0$ the difference between the two remaining groups' degree sums is $x-y$, since each edge away from v contributes once to each sum. Consequently
$$
 R\ \ge\ \sum_{i\ne v,\,S_i=+1}(4-d_i)+
          \sum_{i\ne v,\,S_i=-1}(d_i-4)
     =4-x+y.
$$
This uses $t^2\ge t$ for every integer t. A leaf therefore costs at least 20 for $(1,0)$ and 21 for $(0,1)$. For $(1,1)$ the lower bound is 18. Equality at 18 requires each remaining positive degree to be 3 or 4 and each remaining negative degree to be 4 or 5, with exactly four deviations in total. Conversely these conditions together with $x=y=1,z=0$ suffice.

## 3. Attainment and exceptions

For $n\ge4$ take two classes $P_i,Q_i$ indexed modulo n. Join $P_i$ to $Q_{i+j}$ for $j=0,1,2,3$. Designate $v=Q_0$. The edges for $j=0,1$ form a spanning cycle, so deleting v leaves a connected graph. Reinsert v with precisely the two edges to $P_0,Q_1$. Assign positive signs to all P and initially to v, and negative signs to the other Q. Three former positive neighbors of v have degree 3, $Q_1$ has degree 5, and v has degree 2. Thus $R=4$ and both energies are 18. This construction includes $n=4$.

For $n=2,3$ and $L<28$, the graph away from v is bipartite on the remaining classes. Completing it to $K_{n,n-1}$ minimizes the degree penalty for each fixed neighbor choice, since the largest possible degrees including the edges to v are n and $n+1$, both at most four. The completed graph with v attached is connected. Substitution gives

| n | $(1,0)$ | $(0,1)$ | $(1,1)$ |
|---:|---:|---:|---:|
| 2 | 27 | 28 | 23 |
| 3 | 24 | 25 | 21 |

Taking the smaller value in each row proves the remaining cases. $\square$

## 4. Interpretation

On an unmodified properly colored 4-regular graph, reversing a single spin changes the energy by 56 in magnitude. At the minimizing endpoints for $N\ge8$, the change is zero and the excess is 18 at each end. These statements measure different quantities. Adding nonnegative geometric terms to the same reference excess preserves the lower bound, but the construction need no longer attain it. No path to the minimizing endpoints or mixing estimate is implied.

## 5. Formal verification

The accompanying [Lean 4 file](Flip.lean) checks the integer inequalities in Section 2. In particular, Flip.endpoint and Flip.lower assume the count constraints and the residual inequality for z zero, and deduce the equality conditions on the four counts and the lower bound on twice L. The graph interpretation, the derivation of the residual inequality by summation, the construction and the small cases are proved here in prose.
