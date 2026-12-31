# Can geometry leave the minimum single reversal unchanged?

31 December 2026. Scope fixed before implementation, enumeration and proof. This follows the [endpoint calculation](../flip/PROOF.md) and [mobile-core search](../mobile/REPORT.md). The design already anticipates a possible flat pair of incident edges on a modified square torus and a possible obstruction from unequal degrees elsewhere.

For connected simple undirected graphs on even N at least eight, take one positive spin to negative, changing the sum from two to zero on a fixed graph. Let W be four times the larger endpoint excess in the endpoint calculation. Write K for the sum over unordered edges of squared Ollivier curvature at idleness one half, with unit graph distances. Let C sum the squared positive parts of common-neighbor counts minus two over unordered distinct pairs.

1. Does W = 72 force positive curvature cost on the two edges incident to the reversed vertex, taken together? A single verified graph refutes this.
2. Is W + 10 K + 2 C at least 72 + 1/40 on every graph in scope? Try to prove it or give a counterexample. Record any weaker conclusion separately. No tightness, path, mixing, or stage claim.

Power before freeze. These are universal statements. No sampled test or significance level applies. An exhaustive check detects any violation in its finite domain with certainty conditional on correct arithmetic and coverage. It cannot certify larger orders. The second question needs a general proof for acceptance.

Enumerate every equality graph at N = 8 and 10 with fixed sign classes and distinguished neighbors, keeping connectivity. Compare row and column constructions and exact min-cost flow against an independent transport assignment on replicated masses. Test also the proposed side-eight witness with the same two methods. Check numerical inequalities used by the proof separately. Save failures, including the first claim if false, and obtain skeptical review before release.
