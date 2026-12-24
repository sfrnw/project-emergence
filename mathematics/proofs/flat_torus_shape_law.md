# What a two-square rule leaves open: the shape of a random flat torus

Status: [DERIVED]. Proposition 1 is elementary. Proposition 2 uses equidistribution of sublattices of large index and Siegel's mean value formula, which we cite and do not re-prove.

## Setting

Graphs are connected and bipartite of degree 4, and two vertices share at most two neighbors. The two-square rule gives an edge with s squares the energy 1, 1/2, 0 for s = 0, 1, 2 and a positive energy for s = 3. Energy zero means that every edge lies in exactly two squares. By [the classification](zero_action_sheets_or_chains.md) these graphs are flat tori and flat Klein bottles. The width of a surface is the length of its shortest closed path that cannot be contracted.

## Proposition 1 (local energies are blind to width)

Let an energy be a sum over vertices of a function of the ball of radius R around the vertex, with all edges among its vertices. All flat tori and Klein bottles on N vertices with width greater than 2R + 1 have the same energy.

*Proof.* If two vertices of the ball are joined by an edge that is not already an edge of the unrolled ball, or are the same vertex, this produces a closed path of at most 2R + 1 steps that cannot be contracted. For larger width every ball is therefore a copy of the ball in the infinite square grid. QED.

No rule of this kind can prefer a wide sheet to a long tube once the tube is wider than 2R + 1. What decides is the number of graphs of each shape and the dynamics.

## Proposition 2 (width of a random torus)

Take all labelled flat tori on N vertices with equal weight, N even. As N grows, the probability that the width is at least c sqrt(N) tends to 1 - 6 c^2 / pi^2 for every 0 < c <= 1.

*Proof.* Tori correspond to sublattices L of index N in the square lattice inside the even vectors, and each has weight 1/(8N) after identifying graphs that differ by a symmetry of the square. The width is the smallest value of |x| + |y| on nonzero vectors of L. Rescaled to area one, these lattices become equidistributed in the space of all lattices of area one as N grows. By Siegel's formula the expected number of primitive vectors of a random lattice in a region of area A is A/zeta(2). The region |x| + |y| < c has area 2 c^2, so the expected number of pairs of opposite primitive vectors in it is c^2/zeta(2) = 6 c^2/pi^2. Two independent vectors in this region span an area less than c^2 <= 1, which is impossible in a lattice of area one. So there is at most one pair, and the expected number equals the probability that the width is below c sqrt(N). QED.

A random flat torus therefore has width at least sqrt(N)/2 with probability 0.848 for large N. The widest possible torus has width sqrt(2N), reached when the shortest loops run along diagonals. Equidistribution holds along every sequence of even N. A single N near 4,000 can still deviate from the law by up to 0.05.

## Klein bottles and chains

Averaged over even N the total weight of tori tends to pi^2/96 = 0.103. Klein bottles have a weight of comparable size (about 0.078 near N = 10,000), but it sits on narrow ones, because a narrow Klein bottle has few symmetries. Averaged over N, the weight of Klein bottles with width at least c sqrt(N) tends to zero. For special N all Klein bottles can be wide.

A local orientation variable removes them. Give every vertex and every square a sense of rotation and ask that neighbors agree. A Klein bottle has no consistent choice, while every torus has two, so the relative weights of tori do not change. This takes one bit per vertex and per square. No run in this repository uses it.

With all constraints in place (degree four, no odd cycles, connection, at most two common neighbors, at most two squares per edge, consistent orientation) a wide torus is the usual state of energy zero in the labelled measure. The local constraints already describe a surface, so two-dimensionality is an input. Only the global shape is a result. This is a statement about counting. It does not say that a local dynamics reaches such states.
