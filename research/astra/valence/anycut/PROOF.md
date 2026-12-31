# The position of a single missing grid edge at a reversal

Aleksandr Safronov, in collaboration with AI

**Abstract.** We allow one missing core edge at any position on an even periodic square grid. The least peak over paths balancing the signs is unchanged from the case of one specified cut. We reduce the large-grid calculation to 432 nearby labelled cases and two costs for distant cuts.

## 1. Statement

Use the [56 starts and target](../lift/PROOF.md) on an even periodic square grid of side $L\ge6$. Only sign 0 may reverse. An edge toggle needs a simple path of length two or three retained through the step. The core consists of the vertices other than 0. At a reversal, require the original core with at most one edge missing, anywhere, and no new core links. The neighbors of 0 are unrestricted subject to simplicity and connectivity.

**Computational proposition.** For every prescribed start, the least possible peak is $2687/36$. The same minimum holds if the restriction on the core applies at every step.

**Proof.** The [known path](../lift/PROOF.md) meets the stronger restriction. For the lower bound consider the first reversal. We use units of 1/1440, with target 107480. The [intact-core bounds](../forced/PROOF.md) give at least 108144. The [degree and sign inequality](../flip/PROOF.md) and divisibility by four reduce the other cases to W equal to 72, since W at least 76 exceeds the target.

Write O for the four original neighbors of 0. Let a be the positive endpoint of the deleted core edge, and b its negative endpoint. In the core b now has degree three, so the negative neighbor of 0 must be b to reach degree four. If a belongs to O, it has degree two and must be the positive neighbor p. Otherwise a has degree three, and p may be a or any member of O. All these cases meet the degree and sign conditions. Connectivity holds because the punctured grid is connected and every remaining edge lies on an ordinary square avoiding 0 before the cut. The 12 core edges touching O give one choice each. Each of the remaining $2L^2-16$ edges gives five. This yields $10L^2-68$ labelled possibilities.

## 2. Finite comparison

[The first solver](scan.py) prices one representative under the eight rotations and reflections fixing 0 by assignment of replicated masses. [The other](compare.py) tries every opposite-sign pair for every deleted edge, selects by the sum of squared deviations, expands the orbits and checks the labelled set. It reverses vertex labels and prices both endpoints of every representative by integral Lipschitz potentials. The stored rows give a, b, p in row-major numbering, orbit size, 14400 times the squared-curvature sum, and common-neighbor cost. All comparisons agree.

| Side | States | Representatives | Minimum in units | Labelled ties |
|---:|---:|---:|---:|---:|
| [6](side6.json) | 292 | 43 | 107480 | 8 |
| [8](side8.json) | 572 | 81 | 107480 | 8 |
| [10](side10.json) | 932 | 129 | 107480 | 8 |
| [12](side12.json) | 1372 | 187 | 107480 | 8 |
| [14](side14.json) | 1892 | 255 | 107480 | 8 |
| [16](side16.json) | 2492 | 333 | 107480 | 8 |

## 3. Reduction for every even side from fourteen

All distances in this classification refer to the unmodified grid. The transport table of an edge is fixed by endpoint degrees and the incident triangles, squares and pentagons with their identifications, as shown in the [uniform route calculation](../lift/PROOF.md). Every ordinary grid edge is flat before modification. There are no squares through 0 in a reversal graph since b and p have opposite signs in the bipartite core. Indeed two steps between them would preserve sign. Thus the common-neighbor cost vanishes. An increase above two common neighbors would require a square through 0. The grid outside 0 has only deletions.

Only the following links can carry curvature costs. Include the two new links at 0, links touching a vertex of changed degree, surviving links of lost ordinary squares, and links of new cycles of length at most five through 0. Other links have the ordinary degree and short-cycle data. The local table uses the directions of ordinary edges, so surviving unit squares that continue beyond a region of changed links are still counted.

**Nearby.** Suppose b has distance at most four from 0. Lift b to its unique offset of norm at most four in the sum of absolute coordinates, and a to its adjacent lift of norm at most five. Then p is either a or in O. All changed degrees and all links of lost squares lie in the ball of radius six. Any new short cycle through 0 uses a path from p to b of at most three ordinary steps. Their chosen lifts are at distance at most five, so a path reaching another translate would need at least $L-5>3$ steps. Internal points of such a path are at most one step from one of its endpoints and stay within the same ball. The ball projects injectively and has no extra adjacencies because displacement in either coordinate is at most twelve, less than $L-1$. Thus the positions of all changed short cycles and the degrees give identical transport tables in these cases for every such L. There are eight b at distance two and sixteen at distance four. The 96 possible deleted edges include the 12 touching O. Hence $12+84\cdot5=432$ cases, all present on side fourteen.

**Distant.** Otherwise b has distance at least six by parity, and a at least five. The affected ordinary edges near the puncture lie within distance two of 0. The edges affected by the distant deletion have endpoints within one step of a or b, thus at distance at least four from 0. These regions are disjoint. They have the same ordinary unit-square data up to translations, rotations and reflections at each location.

* When $p\in O$, it is at least five steps from b in the grid. No short cycle can use 0. The new edges therefore have only their tree transport tables with fixed endpoint degrees. All ordinary affected edges have only their local changes at one region or the other. The total is independent of the separation and relative direction.
* When $p=a$, site 0 subdivides the deleted edge. Every short cycle through 0 comes from a path from a to b of length at most three avoiding the deleted edge. Exactly two such paths exist, the other three edges of each unit square at that edge. Neither meets the puncture region. The two pentagons and the remaining local data are identical at every location up to grid symmetry.

One can check the distant costs directly with the [local square and pentagon savings](../shell/PROOF.md). In either case four degree-three vertices each contribute $400+400+100$ on their incident links. Two of their links retain one square and the third retains two. For $p=a$, six surviving sides of the subdivided squares each have one square and one pentagon, costing 225 apiece. Both links at 0 are flat. This gives $4\cdot900+6\cdot225=4950$ above the base 103680. For $p\in O$, six links joining fours lose one square each, two at p, two at b and two opposite the cut. Each costs 900, as do the two links at 0. This gives $4\cdot900+8\cdot900=10800$ above the base.

Thus each distant category has a single cost. Both occur on side fourteen. Their costs in order are 114480 and 108630, above 107480. The 432 nearby records have minimum 107480, reached by the eight images of the link from (0,1) to (1,1) with p equal to a. Together with the smaller sides and the attainable path this proves the proposition. $\square$

The result permits a choice of missing edge at the reversal. It leaves out insertions at that step, two missing edges, flips away from 0 and random waiting times.
