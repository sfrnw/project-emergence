# First-neighborhood bound on the higher endpoint energy

31 December 2026 · [Protocol](../../research/astra/valence/shell/SPECIFICATION.md) eaeb3dd · [Proof](../../research/astra/valence/shell/PROOF.md) · [Review](../negative_results/adversarial_review_session88.md)

**[DERIVED]** The bound is 72 + 486/1440 under the [single-reversal assumptions](../../research/astra/valence/curvature/PROOF.md). If the two neighbors are adjacent, one edge already adds at least 0.625. Otherwise all pentagons are represented by a binary matrix of at most twelve cells. Matching square shortcuts first leaves a known capacity for pentagons. For the remaining unequal-degree edges we subtract a conservative debit for links shared by two exceptional vertices.

The [enumerator](../../research/astra/valence/shell/bound.py) found minima of 486, 776, 624 and 496 in units of 1/1440 for the degree pairs (3,4), (3,5), (4,4) and (4,5). The [assignment comparator](../../research/astra/valence/shell/compare.py) reproduced [all four histograms](../../research/astra/valence/shell/bounds.json) and checked the four contributions on the previous grid example. A reviewer independently reproduced the counts using dual potentials. The [Lean check](../../research/astra/valence/shell/Exterior.lean) covers exterior arithmetic and the conditional threshold deduction only.

The finite calculation permits independent choices on neighboring links. Six patterns reach the relaxed minimum. This does not establish an attainable configuration or a path. No new experimental suite, certified theorem or stage check.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
