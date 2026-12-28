# Session 30 | What happens when the network measures again?

24 December 2026 | [Technical report](2026-12-24_session30_technical.md) | [Independent review](../negative_results/adversarial_review_session30.md)

The earlier switch was stable while the network used fixed measurements. We tested the first update with new observations. In the pulsed network, vertex 47 should stay with 41. Its unpulsed twin should stay with 14. We counted a success only when both outcomes held.

**Only one of 32 pairs passed with 3,500 observations.** We had required 24. With 350 observations one pair passed too, on a different random stream. The original measurements reproduced both expected networks in the control.

The result puts a clear limit on the earlier finding. A change can persist indefinitely under the fixed rule yet fail to distinguish these two networks after a single new measurement. We sampled noise on one selected network. Other networks and other pulse strengths remain open.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
