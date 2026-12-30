# Does one component retain a macroscopic fraction?

28 December 2026. EXP-052 at 63f1681 already established loss of complete connectivity. This distinct question concerns the largest component inside the exact zero-gap ensemble of Theorem 18 with N=2m labelled vertices, no connectivity constraint, two proper spin choices per component. Use the connected classification and multiplicities of A01 at 658b5f2. No annealing or competing experiment.

**Prediction.** Write $b_j=a_{2j}$ for the connected reduced weight and $L_m$ for the largest component measured in pairs of vertices. Prove or disprove that the Cesàro mean A of b is positive and finite and that with $t=\sqrt{A/m}$,
$$P(t L_m-\log(A/t)\le x)\to\exp(-e^{-x})$$
at each real x along all sufficiently large integers m. In particular test whether $L_m/m$ vanishes. A claim only about a single connected graph will not suffice. Address parity, periodicities, repeated components and pointwise irregular weights. Check the conditioning on total size explicitly.

**Checks.** Compute connected weights by divisor arithmetic and exact restricted assembly coefficients. Compare all 18 to 120 even sizes with the published EXP-052 table under git show. Independently enumerate integer partitions and their multiplicities for the largest-component CDF through 120 vertices. At N=48,64,96,120,240,480,960 report P(largest strictly exceeds half), and P(normalized maximum ≤0) against exp(−1). No fitted parameters, finite-size pass threshold or sampling claims. Include an independent skeptical review. Five minutes per verifier, 10 MB saved. Preserve originals. No ledger credit.

Prior context, abstract only. [Cluster Statistics in Expansive Combinatorial Structures](https://arxiv.org/abs/2208.00925) treats cluster statistics of expansive sets and multisets. Establish the limit here directly for these arithmetic weights. No novelty claim.
