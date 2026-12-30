# Endpoint energy of a single magnetization-changing flip

29 December 2026. Branch astra/valence-flip from 0e9e166. The cold wedge and spin Hamiltonian of Theorem 25 at 7d4a951 has $\alpha=1,\ J=-7,\ \gamma=\eta=0$. Define
$$
 E(G,S)=7\sum_{ij\in E(G)} S_i S_j +\sum_i\binom{d_i}2 +8N.
$$
For each even $N\ge4$ minimize $\max(E(G,S),E(G,S^v))$ over all connected labelled simple undirected graphs on N vertices and all $S\in\{-1,+1\}^N$ of sum +2, where v is positive and $S^v$ flips only v. No constraints on degree or frustration. No changes to the graph between endpoints.

**Hypotheses.** For every even $N\ge8$ the minimum is 18 and is attainable with equal endpoint energies. Test necessity of a degree-two flipped vertex with one neighbor of each sign and no frustration away from it. Compare against the alternatives of a leaf or arbitrary pre-existing defects achieving a lower level. Determine the small exceptions at N=4,6. Exclude claims on paths to these endpoints, escape rates, exchange performance or mixing. No stage promotion.

**Falsification and verification.** Require a general lower bound and matching simple connected construction, checking exact forward and reverse energies from the original definition. Also require an independent numerical minimization over the common graph at N=4,6,8,10,18 with zero reported relative MIP gap and integer feasibility and objective residual below 1e-7, and direct enumeration for N=4,6. Enumerate direct witness energies and relabel by rebuilding in numeric order at all even N from 8 through 128. Include the balanced degree-four flip control. Record deviations and failures. Check the algebraic core locally in Lean 4 and review the mathematical and numerical arguments independently. Deterministic work. Five minutes per verifier, 5 MB archived. No changes outside this research subtree, including central Lean or manuscript files.
