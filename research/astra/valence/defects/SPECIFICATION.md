# Can logarithmic cooling give exact equilibrium order?

28 December 2026. One theory cycle for SPACE on the local valence track. Use the connected labelled graph and spin ensemble of [COOLING](../COOLING.md) and its EXP-038 coefficients only. Do not silently substitute the newer Neon Hamiltonian. For n≥36 let Δ be energy above −6n. The [previous upper tail](../COOLING.md) controls defect density for inverse temperature β growing faster than log n, but its entropy loss is too large to exclude a single defect.

## Frozen target

1. **Counting prediction.** There is an absolute finite constant C with at most $n!\,n^{Cj}$ labelled graph-spin states at $j\le 2\Delta<j+1$ for every integer j≥1. Prove an explicit C or report an obstruction. Start with the one-shell problem, then test whether the bound is uniform even with disconnected good regions, nonorientability, hubs and arbitrarily many defects. Account for automorphisms, orientations, vertex labels and spins. A hidden exponential in n or an exponent superlinear in j defeats this proof.
2. **Consequence.** On any sequence with a connected zero-gap witness, including n divisible by 36, predict that some finite fixed c suffices for $P(\Delta=0)\to1$ whenever $\beta\ge c\log n$. Verify the positive gap, the witness multiplicity and all summation factors. No claim of an optimal c, geometry at a given small size, rapid mixing or macroscopic width.

## Proposed independent challenges

Encode the surviving square neighborhoods by two partial permutations of local frames. Complete them arbitrarily, bound the failures of commutation and count modulo simultaneous relabeling. Try to break reconstruction by changing the completion or losing fiber information.

- Exhaust all ordered permutation pairs up to size 5. Check the distinct-cycle-length bound, orbit and centralizer factors, and compare simultaneous conjugacy counts by explicit canonical forms with an independent orbit count. Include the identity pair to test whether unbounded component counts can be ignored.
- Exercise reconstruction on periodic grids including a thin strip, the historical EXP-036 and EXP-038 crystal classes, an extra-square grid, a flipped spin, an edge deletion, a high-degree star and a connected pair of sheets linked by a single bridge. Include a relabeling and two completions. Require exact recovery of graph edges and spins without a stored per-frame vertex lookup. Force a case with no remaining frames, multiple surviving components and nonzero commutation errors across the suite.
- Check every archived EXP-036/038 state against the local deterministic bounds, using the previously independently verified gaps in [defects.csv](../defects.csv). Use integer or rational comparisons. Record any failure. Numerical fixtures cannot prove the all-size count.
- Use the isolated project interpreter. Budget 5 minutes per verifier, 10 MB saved. Independent skeptical review required. No central changes, new stage credit or annealing inference.

Prior context, abstract-level only. [Arzhantseva and Păunescu](https://arxiv.org/abs/1410.2626) address stability of commuting permutations. [Lelièvre and Royer](https://arxiv.org/abs/math/0509205) study orbit counts for square-tiled surfaces in a fixed stratum. Neither result is used as a counting lemma here. No priority claim.
