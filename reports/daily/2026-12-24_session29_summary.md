# Session 29 | Which change keeps the new neighbor?

24 December 2026 | [Technical report](2026-12-24_session29_technical.md) | [Independent review](../negative_results/adversarial_review_session29.md)

In one network, a brief pulse made vertex 47 replace neighbor 14 with 41. When we let curvature respond to the new links, 33 numerical inputs changed. We tested which of those updates could keep the new neighbor after the pulse ended.

**Updating either exchanged link alone kept the switch.** Updating the other 31 inputs together brought back the original neighbor on step two. With no updates it returned on step three. So those other inputs influence how quickly the network returns.

All four active pulses were chosen because they produced this same switch in one network. The calculation held the measurements fixed throughout. Whether the effect survives a new measurement is open.

The [dashboard](https://sfrnw.github.io/project-emergence/) lets you select each of the three groups separately. The evidence ledger remains at 12/28.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
