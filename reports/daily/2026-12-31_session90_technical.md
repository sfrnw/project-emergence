# Compatibility of square counts at a balancing flip

31 December 2026 · [Protocol](../../research/astra/valence/squares/SPECIFICATION.md) f66c3bc · [Proof](../../research/astra/valence/squares/PROOF.md) · [Review](../negative_results/adversarial_review_session90.md)

**[DERIVED]** For the [same endpoint cost](../../research/astra/valence/curvature/PROOF.md) one has H at least 72.5. The [first enumeration](../../research/astra/valence/shell/REPORT.md) gave at least 486 units of 1/1440 above 72. A nonminimal square count on any exterior link adds at least 288 units. A counterexample below 720 units must therefore minimize every exterior link.

A graph on the links at each vertex records which pairs share a square. The [initial filter](../../research/astra/valence/squares/screen.py) failed to settle 168 of the 816 candidates. [Independent recursion](../../research/astra/valence/squares/verify.py) reproduced each retained tuple and reduced them to [three families](../../research/astra/valence/squares/checked.json). Parity plus the finite supply of exceptional vertices excludes each family. The six cases reaching the previous relaxed minimum are impossible. [Lean](../../research/astra/valence/squares/Parity.lean) checks only the last arithmetic implications.

This remains a computer-assisted bound. No claim of attainability, optimal trajectory or a new evidence check.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
