# Session 32 | With good measurements the strong links last, but they form small islands

24 December 2026 | [Technical report](2026-12-24_session32_technical.md) | [Independent review](../negative_results/adversarial_review_session32.md)

Since Session 24 our networks seemed unable to keep their links. We judged them by the six best neighbors of each vertex. That list must be filled even when only one or two links are strong, so the remaining places go to links with almost no weight.

We separated the two kinds of link on 12 new networks, using 3,500 observations per step. **Strong links kept at least 95% of their identity in all 12 networks.** Every change in the list of six involved links weighing less than 0.01, against 0.21 for a strong one. That second result was close to guaranteed once so few links were strong, as our reviewer points out.

With only 350 observations the picture is different. Strong links keep 53% to 74%, and links do move between weak and strong. The earlier short runs really were unstable.

The strong links do not hold a network together. Their largest group had 12 vertices out of 64. A persistent space needs strong links that also connect. The next session tests a rule that lets each vertex keep more of them.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
