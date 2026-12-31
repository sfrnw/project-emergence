# Completing the single-insertion comparison at side eight

31 December 2026 · [Protocol](../../research/astra/valence/oneadd/SPECIFICATION.md) 87dd566 · [Proof and data](../../research/astra/valence/oneadd/REPORT.md) · [Review](../negative_results/adversarial_review_session96.md)

**[DERIVED]** Only site 0 may reverse. At the reversal the core may contain at most one originally absent link. Missing original links are unrestricted. For the 56 prescribed starts, the least peak stays at 2687/36 on the periodic eight by eight grid.

The [degree identity](../../research/astra/valence/balance/PROOF.md) reduces a cheaper flip to at most two deletions. The [paired census](../../research/astra/valence/paired/REPORT.md) covered all other eligible classes. In the new class the [assignment solver](../../research/astra/valence/oneadd/scan.py) and [reverse-labelled dual solver](../../research/astra/valence/oneadd/check.py) compare 37,007 symmetry classes covering 293,864 labelled states. The least higher endpoint energy is 3631/48. Its gap over the old peak is 145/144. A third program [sweeps all raw choices](../../research/astra/valence/oneadd/raw.py) without the degree identity and prices every labelled graph with the same result.

The [known route](../../research/astra/valence/lift/REPORT.md) gives the upper bound without using an inserted core link. This comparison does not imply access to every reversal state, faster mixing, or a result with two insertions. No stage credit.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
