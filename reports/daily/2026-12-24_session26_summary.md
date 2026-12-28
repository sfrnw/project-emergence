# Session 26 | Which links change when observations stay fixed?

24 December 2026 · EXP-008o · [Technical report](2026-12-24_session26_technical.md) · [Independent review](../negative_results/adversarial_review_session26.md)

**Across 18 runs, no selected link changed in the last 40 steps.** We started from six networks saved in [Session 25](2026-12-24_session25_summary.md). This time we gave each network the same measurement at every step. We tested three ways to use curvature, a measure of local network geometry. We recalculated it after changes, kept its initial value, or switched its influence off.

Recalculating curvature did affect which links the network selected early on. In each trial, the final networks with recalculated and fixed curvature differed by 12 to 16 links. Once we reached the comparison window, every network kept all its links and stayed connected. Even the best result had only 10.4% of links near zero curvature, well below the previous target of 45%.

The controls passed (H050a [OBSERVED]). The prediction that curvature alone would keep driving large changes failed (H050b [REFUTED]). The test covers these six inputs through step 100. It leaves open why links turn over when the network receives fresh measurements. LOCALITY stays at 2/4 and the total at 12/28.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
