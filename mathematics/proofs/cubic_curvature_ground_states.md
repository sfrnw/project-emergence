# Lowest curvature action of cubic graphs with independent short cycles

Status: [DERIVED]. Elementary counting proof, checked numerically by [EXP-011](../../experiments/EXP-011/SPECIFICATION.md). Not machine verified.

## Setting

G is a finite simple cubic graph on N vertices. A short cycle has length 3, 4 or 5. G satisfies the independent short cycle condition of [Kelly, Trugenberger and Biancalana (2021)](https://arxiv.org/abs/2008.11779): two distinct short cycles share at most one edge. For an edge e with t triangles, s squares and p pentagons their curvature formula is

kappa(e) = t/3 - [1-t-s]_+/3 - [1-t-s-p]_+/3, and the action is A(G) = - sum of kappa(e) over all edges.

The **tile** is K4 with three of its four vertices replaced by triangles. It has 10 vertices, 3 triangles and 3 pentagons, and A = -1.

## Theorem

1. A(G) >= -N/10. Equality holds exactly when every component of G is a tile.
2. If G is connected and N > 10, then A(G) >= -N/15. Equality is attained for N = 10k with k >= 2, by a ring of k tiles.

Prisms and Mobius ladders have A = 0. A tile next to a ladder has A = -1, so ladders are not action minimizers in this configuration space for any even N >= 18. For N = 10k >= 20 they are not minimizers among connected graphs either. The connected minimizer at these sizes is itself ring-shaped. Its diameter is within one step of the prism's at N = 60 and 480, and its rescaled limit is again a circle.

## Proof

*Triangles are disjoint.* Two triangles with a common vertex in a cubic graph share an edge uv, say uvw and uvw'. The square u-w-v-w' contains the path u-w-v, which also lies in the triangle uvw. These two short cycles share two edges, a contradiction. So t <= 1 for every edge, and an edge in a triangle has kappa = 1/3.

*Edges leaving a triangle.* Let u lie in the triangle uvw and let uu' be its third edge. By the first step uu' is in no triangle. Suppose uu' lies in a square. It has the form u'-u-v-z after possibly swapping v and w, and z is not w because uu' is in no triangle. Then u'-u-w-v-z is a pentagon sharing the path u-w-v with the triangle, a contradiction. So s = 0 on uu', and kappa(uu') is -1/3 if p >= 1 and -2/3 if p = 0. Call these edges good and bad.

*Counting.* Let T be the number of triangles and V0 the set of N - 3T vertices in no triangle. Let a be the number of edges joining two different triangles, a_g and a_b its good and bad parts, and b the number of edges between a triangle and V0. Each triangle vertex has one leaving edge, so 3T = 2a + b. All remaining edges have kappa <= 0. Hence

-A(G) <= T - (a_g + b)/3 - 2 a_b/3 = (2a+b)/3 - (a+b)/3 - a_b/3 = a_g/3.   (*)

*Good edges need a vertex outside the triangles.* Let uu' be a good edge joining triangles D and D'. A pentagon through it is v-u-u'-x-z with v in D and x in D'. If z were the third vertex of D, the pentagon would share the path u-v-z with D, which is excluded. The same holds for D'. So zv and zx both leave triangles. A triangle vertex has only one leaving edge, so z is in V0. Say that D and D' **participate** at z. The path v-z-x lies in at most one short cycle, so each pair of neighbors of z accounts for at most one good edge. Let m_z <= 3 be the number of good edges obtained at z. Then a_g is at most the sum of m_z.

*A triangle participates at no more than one vertex.* If D has one edge to V0 this is clear. If it has two or more, it has at most one leaving edge of type a. That edge may lie on two pentagons with different outside vertices z and z'. It is still one good edge, so assign it to one of them and let D participate only there.

*Conclusion.* For m = 1, 2, 3 let n_m be the number of z with m_z = m after this assignment. The neighbors of z lie in different triangles, since two neighbors in the same triangle would put z in a triangle. So one good edge involves 2 triangles, and two or three good edges at z involve 3. Therefore T >= 2 n_1 + 3 n_2 + 3 n_3 and N = 3T + |V0| >= 7 n_1 + 10 n_2 + 10 n_3, while a_g = n_1 + 2 n_2 + 3 n_3. So a_g <= 3N/10, and (*) gives part 1.

Equality needs n_1 = n_2 = 0 and N = 10 n_3, so T = 3 n_3 and every vertex of V0 has m = 3. Around such a z the three triangles each have one edge to z and one good edge to each of the other two. All leaving edges are used, so z and its triangles form a component. The construction determines it up to isomorphism as the tile.

If G is connected and N > 10, no vertex has m_z = 3, since that would make a component of 10 vertices. Then a_g = n_1 + 2 n_2 <= N/5, and (*) gives A >= -N/15.

*Attainment.* Take k >= 2 tiles in cyclic order. In each remove one edge between two triangles, and join the freed ends to the neighboring tiles. No new short cycle appears. Each tile then contributes 1 from triangles, -1 from its three edges at z, which all keep a pentagon, -2/3 from the two remaining edges between its triangles counted at -1/3 each, and -2/3 for one joining edge. With three triangles contributing 3 in total the sum is 3 - 1 - 2/3 - 2/3 = 2/3 per ten vertices. QED.

## Corollary (cost of two cuts)

Remove two of the three edges between triangles in every tile and join the 4k freed ends in any way that creates no short cycle and no double edge. The remaining good edge covers two of the edges at z. The sum per tile is 3 - (1/3+1/3+2/3) - 1/3 - 2*(2/3) = 0. Every such network has A = 0, the same as a prism. A cycle through m different tiles has length at least 2m, so the tiles can be joined like the vertices of any simple 4-regular graph. Graphs with exponential ball growth therefore reach the action of the circle.

## Parity of ladders

The prism on 2n vertices is bipartite exactly when n is even, and the Mobius ladder exactly when n is odd. Both have automorphism group of order 4n for n >= 5, so they have equally many labelled copies. A bipartite ensemble therefore contains one type only at each size and alternates with n. An ensemble that allows odd cycles gives both types equal weight.

## Relation to the published claims

The 2021 paper proves convergence to a circle for graphs of girth at least 4 (its Lemma 17 and Theorem 19). The statements above do not touch that result when the graphs are connected. Lemma 17 does not state connection, which is assumed only in its Appendix A. Two disjoint cubes satisfy its literal hypotheses and are not a ladder.

They do concern its larger configuration space, where triangles are allowed. Section 3 of the paper says that the classical configurations of that space consist overwhelmingly of ladders, and Section 3.1 argues that the short-cycle condition suppresses triangles dynamically. The tile contradicts the first statement as a statement about minimizers. Figure 2 of the paper already shows two relevant examples. The graph in Figure 2(a), a truncated tetrahedron, is an allowed graph with A = 0 that is not a ladder. The graph in Figure 2(b) has positive total curvature but breaks the short-cycle condition. The tile satisfies it.

In the connected case the minimizer changes and the large-scale shape does not. The paper's conclusion about a circle therefore survives there.

## Review

Role 6 checked every step, enumerated all cubic graphs with 10 to 16 vertices (21, 94, 540 and 4,207) and ran 440 further anneals at even N from 14 to 50 without finding a counterexample. The wording of three steps was corrected after that review. A short literature search found no earlier statement of the bounds. That is not a basis for a priority claim.
