# Open networks read as closed surfaces

1 January 2027 · [Protocol](../../research/astra/valence/handles/SPECIFICATION.md) 8bcd3c6 · [Report and data](../../research/astra/valence/handles/REPORT.md) · [Review](../negative_results/adversarial_review_session99.md)

**[DERIVED]** In a cellular drawing of a network with four links at every dot the sides of all faces beyond four add up to −4χ. A two-colorable network with one face that is not a square has χ below zero. [Proof](../../research/astra/valence/handles/PROOF.md), with a [Lean check](../../research/astra/valence/handles/Handles.lean) of the count.

**[OBSERVED]** All 140 eligible open networks of EXP-073 and EXP-074 can be read as closed surfaces with h = −χ from 1 to 20. None of 140 shuffled twins can. The rank correlation of h with the mean distance is −.63 at 144 vertices and −.54 at 100. Both registered criteria passed.

**Limits found by the review.** Perfect sheets with a few swapped links can be read too, so the first criterion detects lightly damaged square sheets. With the number of bent links held fixed the correlation with distance vanishes (+.05 and +.21). The claim that a flaw is never local was false and is withdrawn.

**[OBSERVED], exploratory.** At equal h, grown networks of 100 vertices have 2.2 large faces and 25.8 bent links on average, sheets damaged by local swaps 5.4 and 38.5 (61 pairs, Wilcoxon p = 3 × 10⁻¹¹ for both). The curvature energy favors one long rim over many short ones.

**No clear trend.** Along the 36 fixed-sign runs of EXP-075 the mean h of networks still open stays between 4.9 and 6.0 after ten million steps. A slow decline is not excluded. Closure usually follows readings of h at most 3.

The [separate check](../../research/astra/valence/handles/check.py) confirms all 140 surfaces by homology modulo two and the sets of squares by branch and bound. No stage credit.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
