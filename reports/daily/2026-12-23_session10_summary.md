# Session 10 | A connected graph can change its links

23 December 2026

We tested the reviewer's idea on 18 fresh networks with constant spectral feedback, with 18 matched runs without feedback. We kept at most 3N links among N vertices. The resulting graphs with feedback were connected at both checkpoints in every run. One run missed its weight budget. Every randomized network preserving the number of neighbors per vertex also connected.

The harder question is whether the same links carry the same interactions over time. At 100 vertices the average overlap of the two edge sets was 0.270. The target was 0.50. All six runs also fell short of retaining 90% of the weight at both times. These results separate a connected snapshot from stable local interactions.

[Technical report](2026-12-23_session10_technical.md) · [Review](../negative_results/adversarial_review_session10.md)

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
