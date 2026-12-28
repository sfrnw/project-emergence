# Session 25 | How much does a longer observation help?

24 December 2026 · EXP-008n · [Technical report](2026-12-24_session25_technical.md) · [Independent review](../negative_results/adversarial_review_session25.md)

**Ten times as many samples made the next choice of links much more repeatable.** Starting from each of six saved networks, we asked the same rule to choose links eight times using fresh observations. With 350 samples, two choices differed on roughly 28–32% of the links either one selected. With 3,500 samples, that dropped to 2–5%.

The harder question was how many links would survive through five checkpoints as the network kept evolving. All six networks improved. The average gain was **4.33 percentage points**, and even the largest gain of 7.53 points fell short of the 15 points we had required. The most successful long run joined 32 of 64 vertices through persistent links. We had required 58.

Both predictions failed under the [registered criteria](../../experiments/EXP-008n/SPECIFICATION.md). H049a required both better repeatability and a large gain in persistence. H049b also required a connected, nearly flat structure. Longer observations changed the average strength of the measured relationships as well as their variability, so the experiment cannot tell us how much of the remaining turnover comes from sampling noise.

Both H049a and H049b are [REFUTED] for this test. LOCALITY stays at 2/4 and the total at 12/28.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
