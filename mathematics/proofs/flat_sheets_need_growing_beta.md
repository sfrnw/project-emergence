# Flat sheets do not survive at fixed temperature

Status: Proposition 1 `[DERIVED]` (elementary proof up to standard Poisson convergence of the two bounded-expectation counts, verified by Role 6 in Session 56); Conditional Remark `[HYPOTHESIS]` / conditional scaling estimate (uses an established formula plus an unproved positive-share assumption). Not machine verified.

## Setting

Graphs are connected and bipartite of degree 4 on N labelled vertices, and two vertices share at most two neighbors. An edge in 0, 1, 2 or 3 squares has energy 1, 1/2, 0 or a positive value. The probability of a graph is proportional to exp(-beta E). By [the topological identity](bits_make_closed_surfaces.md) a graph whose edges all lie in 0 or 2 squares has E = 2 chi, so a sphere costs 4 and a flat surface nothing. *(Normalization note: `bits_make_closed_surfaces.md` writes `exp(-beta_Ising chi)`, so `beta_Ising = 2 beta` here; the sphere weight is `exp(-4 beta)` in this convention.)*

## Proposition 1 (no flat phase at fixed beta)

For every fixed beta the probability that the graph is a flat torus or Klein bottle tends to zero as N grows through multiples of 8. If beta depends on N, this still holds whenever beta(N) <= (3/4) ln N - C for a certain constant C.

*Proof.* Compare flat surfaces with graphs made of K = N/8 cubes. In such a graph every vertex is a corner of a cube and has one long link, so E = 4K. Each cube has four corners of each color.

The number of ways to split N labelled vertices into K cubes is N!/(K! 48^K), since a cube has 48 symmetries. For fixed coloring of the cubes the long links are a bijection between 4K corners of one color and 4K of the other, which gives (4K)! choices. A choice is allowed if no long link lies in a square and the graph is connected. A square with a long link must contain two of them, joining the ends of an edge of one cube to the ends of an edge of another, or it lies within one cube. For a uniformly random bijection the expected number of such squares and of links inside one cube stays bounded as K grows, and their number has a Poisson limit. So the probability that there are none tends to a positive constant. The graph of cubes joined by random links with eight links per cube is connected with probability tending to one. If no long link lies in a square, two vertices never share a third neighbor. Hence there are at least a N! (4K)!/(K! 48^K) allowed graphs, with a > 0.

Flat surfaces number W N! with W bounded by a power of ln N, because W is at most a constant times the sum of 1/d over divisors d of N. The ratio of total weights, cubes to flat, is therefore at least

a (4K)! exp(-4 beta K) / (W K! 48^K) = exp(3 K ln K - 4 beta K - O(K)).

This tends to infinity for fixed beta, and also for beta <= (3/4) ln N - C with C large enough. QED.

The entropy that wins comes from the long links. A corner can be joined to almost any other corner, so every sphere that splits off gains a factor that grows with N.

## Conditional Remark (one sphere against one sheet)

Engel and Smillie ([2018](https://doi.org/10.2140/gt.2018.22.2839)) count tilings of the sphere by n squares with at most four squares at each vertex. Weighted by the inverse order of the rotation group their number is (sigma_5(n) + 8 sigma_5(n/2)) / 73728, where sigma_5 is the sum of fifth powers of divisors (divide by 2 when merging mirror orientations). With N = n + 2 vertices this grows like Theta(N^5). The flat-surface weight W(N) grows at most like O(ln ln N). If a uniform positive share of these spheres (in our degree-{3,4}, bipartite, com <= 2 class with balanced (4,4) corner colors) admits an allowed pairing of its corners, then the total weight of graphs with a single sphere exceeds that of flat surfaces unless

beta >= (5/4) ln N - (1/4) ln W(N) - C' = (5/4) ln N - O(ln ln ln N).

The uniform positive share is an unproved assumption here (hence this remark is conditional, not unconditionally `[DERIVED]`). Exact enumeration up to N = 36 supports it (reaching 0.742 of the unoriented Engel–Smillie weight at N = 36). Only balanced (4,4) corner colorings admit pairings (up to 4! = 24 per sphere, approaching 24 on large typical spheres); unbalanced (6,2) and (8,0) spheres admit zero pairings.

## Reading

A flat closed sheet is a ground state and not a phase of this ensemble. To keep it, the coupling has to grow with the logarithm of the size. The same is known for other models on random graphs ([Conrady 2010](https://arxiv.org/abs/1009.3195), [Chen and Plotkin 2012](https://arxiv.org/abs/1210.3372)), because the number of graphs of fixed degree grows faster than exponentially. Results at N below 100 with beta near 3 therefore do not extrapolate to large N at the same beta.
