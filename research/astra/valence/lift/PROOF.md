# A uniform route from all prescribed starts on even periodic grids

Aleksandr Safronov, in collaboration with AI

**Abstract.** A local sequence of reversible edge changes and one spin flip lowers an earlier path upper bound on periodic square grids. A finite reachability calculation connects all 56 prescribed starts to a common route. The upper bound is 2687/36 for every even side from eight onward. Side six admits the same bound by separate calculation.

## 1. Domain

Use the [square grid and cold energy](../grids/PROOF.md) with signed coordinates taken modulo an even side L. The four original neighbors of 0 are the first shell. The second shell consists of the eight sites at ordinary grid distance two. Away from 0 the odd coordinate sums are positive, the even sums negative. Start with 0 positive, joined only to any three second-shell sites. Restore its negative sign and the original grid. Only 0 may change sign.

In addition to toggling an edge at 0, allow the edge from (0,1) to (1,1) to be toggled. Each toggle requires a simple path of length two or three between its endpoints in the intersection of the two states. Write H for the degree and sign cost plus ten times the sum of squared lazy transport curvatures and twice the common-neighbor cost as [defined earlier](../curvature/PROOF.md), evaluated at each state.

**Computational proposition.** From every such start one can reach the target in at most 18 moves with peak H equal to $2687/36$ for each even $L\ge8$. The least possible peak in this move set is exactly this value when $L=8$. We claim an upper bound only for larger L. For $L=6$ a separate certificate gives the same upper bound in at most 16 moves.

## 2. Finite construction

Keep 0 positive and the core unchanged during the prefix. Allow two, three or four second-shell neighbors. There are 154 choices. The [side-eight certificate](side8.json) records the costs, 352 reversible pairs of states differing in one link, and paths from all 56 triples to
$$
 U=\{(0,2),(1,1),(1,-1)\}.
$$
The longest recorded prefix uses eight moves. The largest energy among all 154 states is $47808/1440=33.2$.

Now use the [ten moves](../paired/REPORT.md) from U with all coordinates interpreted as signed offsets. In particular 7 denotes (0,-1), 15 denotes (1,-1) and 56 denotes (-1,0). Open the extra edge on move two and restore it on move seven. The two states at the flip have energy $107480/1440=2687/36$. All other energies are lower. The earlier side-eight exhaustive lower bound uses the reversal step alone, independent of which triple began the path. It allowed even a missing and an additional core edge at reversal, so it applies to the present smaller class at side eight.

## 3. Why increasing the period preserves these paths

All neighbors of 0 remain in the two shells. Work in the integer grid, using the ball of radius three in the sum of absolute coordinates, centered at 0. For $L\ge8$ the projection is injective there. Edges between its sites cannot arise from wrapping since coordinate differences are at most six. For each of our states the only modifications are at 0 and possibly the extra missing edge, whose ends lie within radius two.

A simple cycle of length at most five avoiding 0 consists of ordinary grid edges. It lifts to a unit square, since its net displacement cannot be a nonzero multiple of L. The only lost ordinary squares are those using a removed edge. All their vertices are in the ball of radius three. A simple cycle of length at most five through 0 uses two present neighbors and a path of at most three ordinary steps between them. The lift starting at the first neighbor must end at the chosen representative of the other. The representatives differ by at most four in either coordinate, so any other lift would need at least four steps. Each internal point of that path is within one step of an endpoint, hence in the ball. Avoidance of the extra missing edge and of 0 in the ordinary part is therefore identical at all these periods. This accounts for every gained or lost short cycle. For a toggle, temporarily include the toggled edge. Its legality is exactly the presence of a triangle or square through it, so each recorded move stays legal.

For clarity, the transport calculation also needs the identities of the short cycles at each edge. At an edge ij, every pair of sites in the two closed neighborhoods is at distance at most three via ij. The table of shorter distances is fixed by the incident edges and the triangles, squares and pentagons through ij. Indeed for neighbors x of i and y of j other than the opposite endpoints, equality gives a triangle, adjacency closes a square, and a two-step connection either goes through i or j by a triangle or closes a pentagon. Distances involving the centers themselves use the same triangle information. Ordinary grid neighbors can be labelled by their unit directions, and new edges by their actual offsets. The preceding lift preserves this information including which incident links each short cycle uses. Ordinary squares continuing beyond the ball obey the same unit directions at every period.

All degree changes occur within radius two. Every remaining edge touching such a vertex lies in the ball, as do the new edges and all edges on changed short cycles. Elsewhere the transport table is the ordinary grid table, with curvature zero by translation by one step and the matching lower bound from a distance function on the local supports. Explicitly, on a horizontal edge the first-coordinate projection on the lifted supports is 1-Lipschitz there, since their span is at most three and $L\ge8$. It separates the translated measures by one. The vertical case is identical. Thus the whole squared-curvature sum agrees. The degree and equal-sign costs agree as well.

Finally the grid with 0 removed has at most two common neighbors for any distinct pair. Deleting the extra edge cannot increase that count. For pairs not containing 0 an excess must therefore use 0 as an additional common neighbor. Both sites are then in the two shells and all their neighbors are in the ball. For a pair containing 0, the other site must be adjacent to some neighbor of 0 to contribute, again putting it in the ball. All possible common neighbors in this case belong to the two shells. The common-neighbor penalty is therefore unchanged. This proves the claimed extension.

## 4. Independent checks and boundary

[Enumeration by bit masks and assignment](routes.py) and [reverse numbering with dual potentials and shortest paths](compare.py) agree on each energy and legal transition at sides [8](side8.json), [10](side10.json) and [12](side12.json). The [side-six control](side6.json) instead has 392 allowed prefix transitions, at most six prefix moves and a largest prefix energy of $42792/1440$. The ten final moves still have the same energies. Side six is covered by that finite check separately. $\square$

The constructed path can be prescribed by an external choice of moves. It gives no waiting time for random updates and does not determine the barrier under unrestricted rewiring.
