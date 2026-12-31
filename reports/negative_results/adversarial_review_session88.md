# Review of the first-neighborhood calculation

31 December 2026 · [Protocol](../../research/astra/valence/shell/SPECIFICATION.md) · [Proof](../../research/astra/valence/shell/PROOF.md)

**Pass for the lower bound 72.3375.** The reviewer independently checked the binary matrices, degree assignments and shortcut distances. A separate calculation using 185 integral Lipschitz dual problems reproduced all four histograms over 140,485 patterns. The previous estimate from the q edge alone in the triangle case would be insufficient. The proof uses the p edge, whose contribution by itself is at least 0.625.

The first independent scratch calculation incorrectly allowed an extra square at a pentagon target known to be unshared. That would change the recorded matrix. Removing that extra freedom restored agreement. Neither of the [two](../../research/astra/valence/shell/bound.py) [archived calculations](../../research/astra/valence/shell/compare.py) required correction.

The six lowest records could be impossible to complete. In particular two distinct requirements may need the same exterior vertex, creating an extra common neighbor. This is a prospective falsification test. The result gives no equality case, no mixing estimate and no stage change.
