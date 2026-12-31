# Minimum peak with a freely placed core deletion

31 December 2026 · [Protocol](../../research/astra/valence/anycut/SPECIFICATION.md) d59c86a · [Proof](../../research/astra/valence/anycut/PROOF.md) · [Review](../negative_results/adversarial_review_session94.md)

**[DERIVED]** Only site 0 can change sign. At the flip the core may lack any one original edge and must have no additions. The [existing upper bound](../../research/astra/valence/lift/REPORT.md) is sharp for all 56 starts on even sides from six.

The [degree reduction](../../research/astra/valence/anycut/scan.py) gives 10L squared minus 68 reversal states with W equal to 72 and one deletion. [Direct filtering](../../research/astra/valence/anycut/compare.py) reproduced each state and both endpoint costs on representatives. Six sizes give 7,552 labelled cases and 1,028 representatives. Side eight agrees with the prior independent archive.

For side fourteen and above, 432 cases lie close enough for short paths to matter. The remaining cases have energies 108630 or 114480 in units of 1/1440. Both exceed the minimum 107480. This conclusion requires the local transport argument, beyond the finite census.

**Separate extension [DERIVED].** [Protocol](../../research/astra/valence/balance/SPECIFICATION.md) f67a4aa covers arbitrary deletions. The [degree sum](../../research/astra/valence/balance/PROOF.md) forces at most one deletion if the peak is below 76 and no core links were added. On side six, [all 697,068 tested states](../../research/astra/valence/balance/checked.json) with two deletions and one neighbor of each sign cost at least 76 even before geometry. No optimum follows for insertions at reversal or a stochastic waiting time.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
