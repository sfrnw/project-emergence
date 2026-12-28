# Session 24 | Connected at every checkpoint, fragile over time

24 December 2026 · EXP-008m · [Technical report](2026-12-24_session24_technical.md) · [Independent review](../negative_results/adversarial_review_session24.md)

**Every one of the 90 saved networks was connected.** Yet when each vertex could keep a link only with the other endpoint's agreement, the links present at all five late checkpoints connected at most 14 of the 64 vertices in a single component. We had set a target of 58.

The distinction matters because a network can keep changing its routes while still connecting everyone at any one moment. Across six trials of the local rule, only 41 to 47 links survived all five checks. Even arranged as efficiently as possible, those links could never join the required 58 vertices.

We also tested whether this rule brought the network closer to zero curvature, a measure of local geometry. Compared with a global ranking that kept the same number of links, the local rule scored slightly better in four trials. **None reached the required five percentage point advantage.**

The local update passed its checks when the input histories were held fixed (H048a [OBSERVED]). The proposed combination of stable connections and near-zero curvature failed (H048b [REFUTED]). This pilot supplied each vertex with ten possible neighbors in advance. It leaves open how such a network might arise. LOCALITY stays at 2/4 and the total at 12/28.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
