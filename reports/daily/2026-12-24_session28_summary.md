# Session 28 | Can one brief pulse leave a permanent change?

24 December 2026 | [Technical report](2026-12-24_session28_technical.md) | [Independent review](../negative_results/adversarial_review_session28.md)

**Yes, in one selected network with fixed measurements.** In the previous search, four of 3,840 interventions changed a mutual neighbor. All four led to the same switch. This time we applied each intervention for just one step, then removed it.

Vertex 47 replaced neighbor 14 with 41. When we kept the old curvature values, vertex 47 returned to 14 on step three. When we let curvature respond to the new links, the replacement persisted. In both cases we checked that the weights would keep the selected neighbors on every future step under the specified arithmetic.

Only one network from the six earlier runs supplied this example. The four pulses give four ways to reach the same state of the links. They do not tell us how common such switches are, or whether the effect persists when the network receives new observations.

The evidence ledger remains at 12/28. The next question is whether updating curvature on just the two exchanged links suffices, since the calculation changed 33 link coefficients in total.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
