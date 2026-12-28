# Session 27 | How much can link preferences change safely?

24 December 2026 · EXP-008p · [Proof and measurements](2026-12-24_session27_technical.md) · [Independent arithmetic checks](../verification/check_008p.json)

In [Session 26](2026-12-24_session26_summary.md), no network changed its selected links in the last 40 steps. We can now explain why the same links persist in a particular mathematical continuation of those six networks.

**Every vertex keeps its six preferred neighbors** even if each link's input changes by up to one part in 100 million at every step. This holds for all six saved starting states under the exact update defined in the experiment. The proof compares the weakest included choice with the strongest excluded choice. A positive gap survives the next update, so the same reasoning applies again.

A separate test applied a much larger change of 1% to one link at a time. We checked both signs on every candidate link. Only one of the six networks changed a mutually accepted link within 40 steps. Four interventions changed that network, all on the first step. In another network, individual preferences changed while every mutually accepted link stayed the same.

H051a is [DERIVED] for the stored inputs. H051b is [REFUTED] because it required changes in at least five networks. The proof starts with numbers already calculated and stored. Fresh measurements, different starting networks and future floating-point calculations fall outside its scope. The ledger remains 12/28.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
