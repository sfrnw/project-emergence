# Geometric cost at the last reversal into balance

31 December 2026 · [Protocol](../../research/astra/valence/curvature/SPECIFICATION.md) 02408ce · [Full calculation](../../research/astra/valence/curvature/REPORT.md) · [Review](../negative_results/adversarial_review_session87.md)

**[DERIVED]** On any fixed connected simple undirected graph of even order at least eight, under the [specified penalties](../../research/astra/valence/curvature/PROOF.md), a positive-to-negative reversal from spin sum two has larger endpoint energy at least 2881/40. Either the degree and sign cost exceeds 72, the common-neighbor penalty is positive, or the sum of squared lazy transport curvatures is at least 1/400. In the last case the proof uses the matching of square shortcuts and the limited transport capacity available along pentagons.

**[REFUTED]** At degree and sign cost 72 the incident pair need not contribute. A modified periodic grid has curvature zero on both links, squared curvature 19/32 elsewhere and zero common-neighbor penalty. Of the 812 labelled ten-site equality graphs with both neighbors and the classes fixed, 136 also have a flat incident pair. All 812 have a positive common-neighbor penalty.

No sampling was used. [Two generators and two solvers](../../research/astra/valence/curvature/verify.py) reproduced [14,875 edge comparisons](../../research/astra/valence/curvature/checked.json) including the eight-site cases and the grid. A separate reviewer used a dual transport calculation. The five Lean checks concern arithmetic implications only. This auxiliary bound leaves the exact minimum and feasible paths open. No new experiment suite, certified theorem or stage check.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
