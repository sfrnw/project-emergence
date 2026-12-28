# Session 12 | Constant connectivity feedback churns bridges and dilutes persistent cores

23 December 2026

We tested whether the fixed `3N`-edge backbone under constant Fiedler connectivity feedback remains continuously connected across five late checkpoints (`ep = 80, 90, 100, 110, 120`) on 36 fresh paired trajectories across `N = 36, 64, 100`. Both pre-registered hypotheses (`H036a` and `H036b`) failed.

At `N = 100`, single snapshots stayed connected (`LCC = 1.000`), yet the 5-epoch persistent intersection dropped to `102.8/300` edges (`34.3%`) and `LCC = 0.547` (`0/6` passing `H036b`) — slightly more fragmented than the unmodified baseline (`0.562`). Constant feedback also reduced persistent weight mass from `91.0%` (baseline) to `45.0%` and dropped held-out persistent predictive gain below `0.010` bits in `4/6` runs (`H036a: 2/6`). Independent review further showed that the remaining persistent-vs-transient MI/CE gap is confounded by static `W120` weight magnitude rather than temporal history itself. The evidence ledger stays at `10/28` (Locality `2/4`).

[Technical report](2026-12-23_session12_technical.md) · [Review](../negative_results/adversarial_review_session12.md)

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
