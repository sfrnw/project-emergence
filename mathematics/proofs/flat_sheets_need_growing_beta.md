# Flat sheets do not survive at fixed temperature

Status: [DERIVED]. Proposition 1 has an elementary proof except for a standard Poisson limit. Proposition 2 uses a published formula. Not machine verified.

## Setting

Graphs are connected and bipartite of degree 4 on N labelled vertices, and two vertices share at most two neighbors. An edge in 0, 1, 2 or 3 squares has energy 1, 1/2, 0 or a positive value. The probability of a graph is proportional to exp(-beta E). By [the topological identity](bits_make_closed_surfaces.md) a graph whose edges all lie in 0 or 2 squares has E = 2 chi, so a sphere costs 4 and a flat surface nothing.

## Proposition 1 (no flat phase at fixed beta)

For every fixed beta the probability that the graph is a flat torus or Klein bottle tends to zero as N grows through multiples of 8. If beta depends on N, this still holds whenever beta(N) <= (3/4) ln N - C for a certain constant C.

*Proof.* Compare flat surfaces with graphs made of K = N/8 cubes. In such a graph every vertex is a corner of a cube and has one long link, so E = 4K. Each cube has four corners of each color.

The number of ways to split N labelled vertices into K cubes is N!/(K! 48^K), since a cube has 48 symmetries. For fixed coloring of the cubes the long links are a bijection between 4K corners of one color and 4K of the other, which gives (4K)! choices. A choice is allowed if no long link lies in a square and the graph is connected. A square with a long link must contain two of them, joining the ends of an edge of one cube to the ends of an edge of another, or it lies within one cube. For a uniformly random bijection the expected number of such squares and of links inside one cube stays bounded as K grows, and their number has a Poisson limit. So the probability that there are none tends to a positive constant. The graph of cubes joined by random links with eight links per cube is connected with probability tending to one. If no long link lies in a square, two vertices never share a third neighbor. Hence there are at least a N! (4K)!/(K! 48^K) allowed graphs, with a > 0.

Flat surfaces number W N! with W bounded by a power of ln N, because W is at most a constant times the sum of 1/d over divisors d of N. The ratio of total weights, cubes to flat, is therefore at least

a (4K)! exp(-4 beta K) / (W K! 48^K) = exp(3 K ln K - 4 beta K - O(K)).

This tends to infinity for fixed beta, and also for beta <= (3/4) ln N - C with C large enough. QED.

The entropy that wins comes from the long links. A corner can be joined to almost any other corner, so every sphere that splits off gains a factor that grows with N.

## Proposition 2 (one sphere against one sheet)

Engel and Smillie ([2018](https://doi.org/10.2140/gt.2018.22.2839)) count tilings of the sphere by n squares with at most four squares at each vertex. Weighted by the inverse order of the rotation group their number is (sigma_5(n) + 8 sigma_5(n/2)) / 73728, where sigma_5 is the sum of fifth powers of divisors. With N = n + 2 vertices this grows like N^5. The weight of all flat surfaces stays bounded up to logarithms. If a positive share of these spheres admits an allowed pairing of its corners, then the total weight of graphs with a single sphere exceeds that of flat surfaces unless

beta >= (5/4) ln N - C'.

The share is an assumption here. Exact enumeration up to N = 36 supports it. The number of allowed pairings per sphere grows with N and cannot exceed 24.

## Reading

A flat closed sheet is a ground state and not a phase of this ensemble. To keep it, the coupling has to grow with the logarithm of the size. The same is known for other models on random graphs, because the number of graphs of fixed degree grows faster than exponentially. Results at N below 100 with beta near 3 therefore do not extrapolate to large N at the same beta.
