# Session 37 | The longer we wait, the less it looks like a square sheet

24 December 2026 | [Technical report](2026-12-24_session37_technical.md) | [Independent review](../negative_results/adversarial_review_session37.md)

If the curvature rule really wants a flat sheet, giving it more time should make the sheet better. We gave it 10 and then 80 times more time.

**The opposite happened.** With 400 vertices, a flat sheet has 145 vertices within eight steps, counting the starting one. The networks went from 210 to 149 to 100. The middle value looks like a sheet only because the process was passing by. More vertices ended up with a tidy grid right around them, yet the whole network grew longer than a flat square of the same size. A long flat strip could give similar numbers. But almost half of the vertices still sit at some defect, so the networks are not flat strips either.

The rule sees only what happens around each link. A square sheet and a long thin tube both look perfect to it. We do not know yet why the networks grow long. What decides the overall shape is now the open question.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
