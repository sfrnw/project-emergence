# Session 33 | The network holds together at last. It is not a space

24 December 2026 | [Technical report](2026-12-24_session33_technical.md) | [Independent review](../negative_results/adversarial_review_session33.md)

We started 64 agents with every pair weakly linked, small random differences between the links, and no map or list of neighbors. Each agent has a fixed budget to spend on links. When one agent could keep up to 15 strong links, the network settled into about four per agent, and **in all 12 runs at least 62 of 64 agents stayed in one connected piece. Not one strong link changed during the last 40 steps.** It worked with 128 and 256 agents as well. When an agent could keep only three, the network fell into pieces of 11 or fewer.

Then we asked whether the result looks like a space. In a flat grid, distances grow quickly as the grid gets larger. Here they are slightly shorter than in a random network with the same number of links. So it is a stable network without geometry.

Three results went against us. Most surviving links were already slightly favored by the random start, so the rule amplifies chance. We had predicted how a certain measure of dimension would behave as the network grows, and it fell a little too far, so that prediction failed. We also found that the measured information does almost nothing here. Replace it with the strength of the link itself and nearly the same network appears. Competition for a limited budget does the work.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
