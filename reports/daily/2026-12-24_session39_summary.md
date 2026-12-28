# Session 39 | A random torus is usually wide. Our simulations still get stuck

24 December 2026 | [Technical report](2026-12-24_session39_technical.md) | [Independent review](../negative_results/adversarial_review_session39.md) | [Proof](../../mathematics/proofs/flat_torus_shape_law.md)

Session 38 found that the curvature rule accepts thin chains as perfect. We added one penalty, against links that lie in three squares. Now the only perfect networks are closed flat surfaces.

Some of these are wide sheets and some are long narrow tubes. No rule that looks only at small neighborhoods can prefer one over the other. So we counted them. **For large networks about 85% of all flat tori are at least half as wide as a square one.** The exact formula has pi in it, and it matches the exact counts to within one percentage point.

Simulations are another matter. Slow cooling got more vertices into flat surroundings than before, and still froze with many small defects. None of 18 runs reached a perfect surface.

One of our tests was weaker than we thought. We measured the largest perfect square patch in each network. Our reviewer showed that a true sheet with the same number of scratches would also score low. The networks are damaged. Whether they are damaged sheets is not settled by that number.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
