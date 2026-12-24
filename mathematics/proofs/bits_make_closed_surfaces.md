# Two kinds of bits whose sum selects closed flat surfaces

Status: [DERIVED]. Elementary proofs that build on [the square-counting limit](bits_count_squares.md) and [the classification](zero_action_sheets_or_chains.md). Not machine verified.

## Setting

G is a connected bipartite graph of degree 4 on N vertices in which two vertices have at most two common neighbors. Q is the number of squares and s(e) the number of squares on edge e. Two kinds of bits live on G.

* **Vertex bits.** M independent copies of an Ising model without field, coupling J, t = tanh J.
* **Edge bits.** One bit tau(e) = 1 or -1 per edge, with weight exp(h tau(e)). Every square contributes the product of the four edge bits around it.

The weight of G is the sum over all bits,

W(G) = Z_J(G)^M * sum over tau of [ product over edges exp(h tau(e)) * product over squares tau(e1) tau(e2) tau(e3) tau(e4) ].

Single terms of the second sum can be negative. The sum itself is not.

## Proposition 1 (edge bits test parity)

The second factor equals (2 cosh h)^(2N) * tanh(h)^k, where k is the number of edges that lie in an odd number of squares.

*Proof.* Each edge bit appears in the product over squares s(e) times. The sum factorizes over edges into sums of exp(h tau) tau^s(e), which is 2 cosh h for even s(e) and 2 sinh h for odd s(e). QED.

At h = 0 the weight vanishes unless every edge lies in an even number of squares. In the language of complexes, the sum of all squares must have no boundary modulo two.

## Proposition 2 (the two together)

Let J tend to 0 with M t^4 -> beta > 0, and put tanh h = exp(-c) with c > 0. For fixed N the ratio W(G)/W(G') tends to exp(beta (Q - Q') - c (k - k')). The energy per edge, counted from an edge with two squares and in units of beta/2, is 1, 1/2 + r, 0 and r - 1/2 for s = 0, 1, 2, 3, where r = 2c/beta.

*Proof.* The first factor tends to exp(beta (Q - Q')) by the square-counting limit, and the second is Proposition 1. Since the sum of s(e) is 4Q, every square adds beta/4 to each of its edges. An edge has log weight beta s/4 - c for odd s and beta s/4 for even s. Subtract the value beta/2 at s = 2 and divide by -beta/2. QED.

## Theorem

Let c > beta/4 and suppose N admits a flat torus or Klein bottle in this class. Then the graphs of largest limiting weight on N vertices are exactly the square grids on flat tori and flat Klein bottles.

*Proof.* For r > 1/2 all four energies are nonnegative and only s = 2 costs nothing. The largest weight belongs to graphs in which every edge lies in exactly two squares. Case 1 of the classification applies. That case did not need N > 24, because without an edge in three squares there are no lines. QED.

For c < beta/4 a third square lowers the energy. Without edge bits (c = 0) the maximum lies at closed pieces of 14 or 16 vertices, as shown before.

## What is and is not derived

The dynamics of the graph, its degree, the absence of odd cycles, connection and the limit of two common neighbors are assumed. In this class an edge has at most three squares, so evenness means zero or two. The reward for squares and the ban on odd edges come from summing over bits. No curvature, distance or coordinate enters the weight.

Edge bits enter with a sign. A sum of signed terms is not a classical probability for bits and graph together. It resembles an amplitude in which contributions from tau = 1 and tau = -1 cancel. After summation the weight of every graph is nonnegative and defines an ordinary probability on graphs.

## Topological energy of even states

Call a state even when every edge lies in 0 or 2 squares. Edges in no square are **long links**. Let X be the complex of all vertices, the other edges and all squares, and let chi(X) be its Euler characteristic.

**Theorem.** In an even state the number of long links is L = 2 chi(X), and Q = N - chi(X). Every component of X is a single vertex or a closed surface tiled by squares. The surfaces are spheres with 8 corners, projective planes with 4 corners, flat tori and flat Klein bottles, where a corner is a vertex with three squares around it. Every corner has exactly one long link and every other vertex of a surface has none.

*Proof.* G has 2N edges and 2N - L of them lie in two squares. Each square has four edges, so Q = (2N - L)/2 = N - L/2. Then chi(X) = N - (2N - L) + N - L/2 = L/2. For the second part consider the edges at a vertex v that are not long links. Each lies in exactly two squares, and two edges at v lie in at most one common square. So the link of v is a graph in which every node has degree 2. On at most four nodes that is empty, a triangle or a 4-cycle. A vertex with a triangle has one long link, a vertex with a 4-cycle has none, and a vertex with an empty link has four and is a component of its own. All other components are closed surfaces. In such a component S with n vertices, c corners and f squares, 4 f = 4 (n - c) + 3 c and the number of edges is 2 f. So chi(S) = n - f = c/4. Since c >= 0, chi(S) is 0, 1 or 2. QED.

**Corollary.** Let h = 0, so that only even states have weight. In the limit of Proposition 2 the bits give an even graph the weight exp(-beta chi(X)) up to a constant factor.

Every sphere costs exp(-2 beta) and every projective plane exp(-beta), whatever its size and shape. Tori and Klein bottles cost nothing. This is the two-dimensional form of a total curvature. It counts pieces and handles and sees nothing else. Handles that would make chi negative cannot occur, because a vertex would need five squares.

The theorem explains the states in which Session 40 got stuck. Energy 4 is one sphere and energy 2 is one projective plane.
