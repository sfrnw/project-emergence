# Session 34 | A published circle, and what else the same rule prefers

24 December 2026 | [Technical report](2026-12-24_session34_technical.md) | [Independent review](../negative_results/adversarial_review_session34.md) | [Proof](../../mathematics/proofs/cubic_curvature_ground_states.md)

Our own rules keep producing random-looking networks, so we tested a published rule that is reported to grow a circle. It starts from a random network in which every vertex has three links and favors swaps that raise a certain curvature.

**We can reproduce the circle, but only after forbidding triangles or all odd loops.** The published starting rules allow triangles and argue that they disappear by themselves. We proved that they do not have to. The best possible network under those rules is a collection of small 10-vertex pieces with triangles, and 18 of 20 runs found exactly that. If the network must stay in one piece, the best state is a ring made of such pieces. From far away that is a circle again, so the main published conclusion survives for connected networks.

The paper also reports a puzzle. As the network grows by two vertices, the result alternates between a cylinder and a Mobius strip. If no odd loops are allowed, simple parity is enough to explain it. We cannot tell whether that is what happened in the published runs. In our runs the alternation was perfect in 40 of 40 cases. When odd loops were allowed, both shapes appeared at every size.

One more lesson for our project. A circle and a tangled network can have exactly the same total curvature. The curvature total alone does not make a space.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
