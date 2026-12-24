# Zero curvature action in degree four: flat surfaces or thin chains

Status: [DERIVED], with one lemma settled by exhaustive computer search. Not machine verified.

## Setting

G is a connected bipartite graph of degree 4 on N vertices in which two vertices have at most two common neighbors. This is the short-cycle condition of EXP-012 for bipartite graphs. The curvature action is the sum over edges of [1 - s/2]_+, with s the number of squares on the edge. It is zero exactly when every edge lies in at least two squares.

## Theorem

Let G have action zero and N > 24. Then one of two cases holds.

1. Every edge lies in exactly two squares, and G is a square grid on a flat torus or a flat Klein bottle.
2. G is a chain. Its vertices fall into layers of at most 10 vertices, arranged in a line or a ring, and edges join equal or neighboring layers. For every vertex v and radius r the ball satisfies |B(v, r)| <= 16 r + 12.

A graph of action zero with a third square on any edge is therefore one-dimensional at large scale.

## Proof

**Links.** For a vertex v draw a node for each of its four edges and join two nodes when the two edges lie in a common square. Since two vertices have at most two common neighbors, two edges at v lie in at most one common square, so this link is a simple graph. The degree of a node is the number s of its edge. Action zero means that all degrees are at least 2. The link is then a 4-cycle, K4 minus an edge, or K4.

**Lemma (computer search).** If some link is K4, then N is 14 or 16. The first two shells around such a vertex are forced. The [search](../../experiments/EXP-015/closure_search.py) completes one vertex at a time and tries every admissible old vertex and one new vertex. It ends after 4,277 nodes, never holds more than 21 vertices, and returns only graphs with 14 or 16 vertices. No size limit was active in that run.

**Lines.** Let N > 16. Every link is a 4-cycle or K4 minus an edge. In the second case exactly two edges at v have s = 3. So the edges with s = 3 form disjoint cycles, called lines.

**Sheets.** Take the complex of vertices, edges and all squares, and cut it along the lines. At a line vertex the link is cut at the two nodes of degree 3. What remains are two paths with two corners each and one single corner. Each piece of the complex, called a sheet, is thus a surface tiled by squares with four squares at every interior vertex. Its boundary angles are 180 or 90 degrees, and each line vertex provides exactly one angle of 90 degrees and two of 180 degrees. If c is the number of right angles on the boundary of a sheet S, the Gauss-Bonnet formula gives c = 4 chi(S). So chi(S) >= 0. A sheet is one of the following.

* A closed flat surface. Then there are no lines, and case 1 holds.
* A disk with c = 4. It is a rectangle.
* A cylinder or Mobius band with c = 0, whose boundary circles are straight.

**No Mobius bands.** Its innermost row is either a cycle that covers the core once, or a cycle in which every vertex is joined to the opposite one. The boundary length is 4 or 8 by the next step. In the first case the core has 2 or 4 vertices. Two is impossible, and a core cycle of length 4 is a square, so its edges would have s = 3 and lie on a line. In the second case opposite vertices are 2 or 4 steps apart and have the same color, so they cannot be joined.

**Lengths of lines.** Along a line of length L three sides of sheets meet at every edge. The boundary circles of sheets that run along this line cover it three times in total. Each belongs to a rectangle with four right angles or to a cylinder with none. There is one right angle per line vertex, so L = 4 D with D the number of rectangles, and 1 <= D <= 3.

* D = 3. Every side belongs to a rectangle. The line and its three rectangles, each of perimeter 12, form the whole graph, and N <= 12 + 3 * 4 = 24.
* D = 2, L = 8. If the rectangles cover the line three times, their perimeters are 8 and 16 and the graph has at most 8 + 1 + 9 = 18 vertices. Otherwise both have perimeter 8 and one cylinder end of length 8 is attached.
* D = 1, L = 4. Either the rectangle covers the line three times and the graph has at most 8 vertices, or it leaves room for two cylinder ends of length 4, for one of length 8 that covers the line twice, or for one of length 4.

**Chains.** For N > 24 a line therefore has at most two cylinder ends, and every cylinder has two ends of length 4 or 8. The graph whose nodes are lines and whose edges are cylinders is connected with maximum degree 2, so it is a path or a cycle. Take as layers each line together with the interior vertices of its rectangles, and each straight row inside a cylinder. A line with its rectangles has at most 8 + 2 = 10 vertices. A row has at most 8. Layers with more than 8 vertices contain a line of length 8, which has one cylinder end, so there are at most two of them. A ball of radius r meets at most 2r + 1 layers, which gives 8 (2r + 1) + 4 = 16 r + 12. QED.

## Exact weights

If all labelled graphs of action zero on N vertices are equally likely, a graph with symmetry group of order S has weight 1/S. The families contribute as follows for N > 24 when the shortest closed path that is not contractible has at least six steps in the surface families.

* **Tori.** The number of sublattices of index N inside x + y even with shortest vector of at least six steps, divided by 8N.
* **Klein bottles.** Reflection along an axis gives one graph for each N = ab with b even, weight 1/(8a). Reflection along a diagonal gives one for each N = mt with m even, weight 1/(4m).
* **Chains.** 5/32 + 1/N if N is divisible by 4, 1/8 if N leaves remainder 2 on division by 8, and 1/16 if it leaves 6. These values come from complete enumeration for even N from 26 to 52. They continue to all larger N, because a row of 8 vertices can be inserted into or removed from the cylinder of a capped chain, and closed chains of 4-rings exist for every multiple of 4.

A capped chain has a symmetry group of bounded order, while a torus has at least 2N symmetries. That is why a few chains outweigh or match all tori together.

## Scope

The theorem says nothing about positive action, about graphs with odd cycles, or about what a particular dynamics reaches. Bipartiteness is used in the exclusion of Mobius bands and in the search.
