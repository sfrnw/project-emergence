# Can local moves attain the single-flip lower bound?

30 December 2026. One path question following [the endpoint calculation](../flip/PROOF.md) at f3e877b. Use the elementary move support of Theorem 20 at 17f5812. Connected labelled simple graphs on even N, unit wedge cost, coupling magnitude seven, zero geometric costs. The shifted energy is
$$
 E=7\sum_{ij\in E(G)} S_i S_j+\sum_i \binom{d_i}2+8N.
$$
Assume positive weights for L2 and L3, optionally LS, and positive single-site heat-bath opportunity at finite positive temperature. An elementary step is one graph move or one spin update. No swaps, bundled updates or restrictions on intermediate magnetizations.

**Prediction.** For every even $N\ge8$, the minimum over legal paths from some state with $M=+2,E=4$ to some state with $M=0,E=0$ of the highest E visited is exactly 18. Test whether a path of at most eight elementary moves suffices using exactly one reversal and only L2/L3 graph moves. Test sharpness of the move count within this restricted class. Account separately for N=4,6 if the specified endpoint sets are empty. No claim for all starting states, kinetic times, positive geometric penalties or stage credit.

**Verification.** Require a general construction with explicit proposal witnesses and energy at every state. Verify every forward and reverse move, local support, simplicity, connectivity, spin sums, both energy formulas and complete relabelling rebuilds for every even size 8 through 128. Independently reconstruct the graph transitions by enumerating the proposal choices for the affected pair and compare exact rational probabilities conditional on the move type. At N=8,10,18 independently search a restricted family of single-site incident-edge changes by minimax traversal, reporting failures as such. Include a prohibited move and a broken energy certificate as negative controls. Check the arithmetic core locally in Lean and seek independent skeptical review. No sampling. Budget five minutes per verifier, 5 MB archived. No shared changes.
