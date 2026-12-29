# Weakly coupled bits induce a square-counting action

Status: [DERIVED]. Elementary proofs, checked numerically by EXP-013; Proposition 2 square-packing upper bound, exact 14-vs-16 Diophantine classification (`3a + 4b = 12, 4 | a`), and flat-sheet gap machine-verified in Lean 4.37.1 at [`mathematics/lean/EmergenceProofs/LocalityAndSquareBounds.lean`](../lean/EmergenceProofs/LocalityAndSquareBounds.lean) (zero `sorry`, zero custom axioms).

## Setting

G is a graph on N vertices, regular of degree 4 and bipartite, in which cycles of length at most five share at most one edge. Since there are no odd cycles, this says that every path of two edges lies in at most one square. Q(G) is the number of squares. Put M independent copies of an Ising model with coupling J and no field on the edges, and let t = tanh J. If the graph can change and the bits are always in equilibrium, a graph has weight Z_J(G)^M, where Z_J is the partition function of one copy.

## Proposition 1 (bits count squares)

Fix N and beta >= 0. Let J tend to 0 with M t^4 -> beta. Then for any two graphs G, G' of this kind on N vertices, (Z_J(G)/Z_J(G'))^M tends to exp(beta (Q(G) - Q(G'))).

*Proof.* The high-temperature expansion is Z = 2^N cosh(J)^(2N) times the sum of t^|H| over subgraphs H with all degrees even. The prefactor is the same for all graphs of degree 4 on N vertices. The smallest nonempty even subgraphs are squares, and all others have at least six edges. The sum is 1 + Q t^4 + O(t^6), with finitely many terms for fixed N. Its logarithm times M tends to beta Q. QED.

Without the bipartition triangles would enter at order t^3. For J > 0 the product M t^3 diverges in the same limit, so bits then favor triangles without bound.

## Proposition 2 (what the count prefers)

Q(G) <= 3N/2. Equality holds exactly when every component is a graph on 14 or 16 vertices in which any two vertices at distance two have exactly two common neighbors.

*Proof.* A vertex has six pairs of incident edges. Each pair lies in at most one square and each square uses four such pairs, so 4 Q <= 6 N. Equality means that every path of two edges lies in exactly one square, so two vertices at distance two have exactly two common neighbors.

Take a component of such a graph, a vertex v, and the sets S_i of vertices at distance i. |S_1| = 4. Each pair in S_1 has v and exactly one further vertex as common neighbors, and each vertex of S_2 has exactly two neighbors in S_1. So S_2 has six vertices, one for each pair in S_1, and there are 6 * 2 = 12 edges from S_2 to S_3.

Let u be in S_3 and let w in S_2 be a neighbor of u, with neighbors x_1 and x_2 in S_1. For each i, u and x_i have a second common neighbor w_i in S_2. If w_1 = w_2, then x_1 and x_2 would have three common neighbors v, w and w_1. So w, w_1, w_2 are distinct and u has at least three neighbors in S_2. In terms of pairs, a neighbor {1,2} of u forces neighbors containing 1 and containing 2 other than {1,2} itself. With exactly three neighbors these must be {1,2}, {1,3}, {2,3} after renaming.

Let z be in S_4 with a neighbor u in S_3. Then u has exactly three neighbors in S_2, and any two of them share a neighbor in S_1. For each of the three, z has a second common neighbor with it, in S_3. If two of these coincided, two vertices of S_2 would have three common neighbors. So z has four neighbors in S_3 and none further out.

Let a and b count the vertices of S_3 with three and four neighbors in S_2. Then 3a + 4b = 12 and |S_4| = a/4. The only solutions are a = 0, b = 3 and a = 4, b = 0. The totals are 1 + 4 + 6 + 3 = 14 and 1 + 4 + 6 + 4 + 1 = 16. QED.

The 4-cube has 16 vertices. The 14-vertex case is the incidence graph of the complement of the Fano plane. Mulder (1979) proved the general bound 2^n for degree n.

## Comparison with the curvature action

In this class the Ollivier curvature action is the sum over edges of [1 - s/2]_+, where s is the number of squares on the edge. The square count gives the sum of 1 - s/2 without the cut at zero, because the sum of s over edges is 4Q and 2N - 2Q is that sum. The two agree when no edge has three squares. They differ in one respect. Curvature gives no further reward after two squares per edge, so flat sheets, tubes and cubes all cost zero. The bits reward the third square, so closed pieces of 14 or 16 vertices win over any sheet, which has Q = N.

## Earlier work

Gorsky and Valba ([2021](https://arxiv.org/abs/2101.04072)) study the same square count under the same short-cycle condition. They report isolated hypercubes and closed chains of hypercubes. The derivation from Ising bits and the 14-vertex minimizer do not appear there, as far as a short search shows.
