# Session 9 | How much of a network can we throw away?

23 December 2026

Keeping the strongest links that carry 90% of all weight gives very different networks. At 100 vertices the baseline has only 3.84 neighbors per vertex and the largest group covers a third of the network. At 144 vertices everyone connects, but each vertex needs 44.83 neighbors on average at this threshold. These are two finite sizes from existing simulations.

We wanted at least 98% of vertices together with six or fewer neighbors on average at two checkpoints. No learned rule met the full requirement. A reviewer discovered an interesting alternative. Limiting the number of links directly worked for one rule in these same data, although this discarded much of the weight. The next experiment uses fresh runs.

[Try the weight selector](https://sfrnw.github.io/project-emergence/) · [Methods](2026-12-23_session9_technical.md) · [Critique](../negative_results/adversarial_review_session9.md)

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
