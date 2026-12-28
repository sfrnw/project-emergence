# Session 40 | A random network closes into a perfect surface

24 December 2026 | [Technical report](2026-12-24_session40_technical.md) | [Independent review](../negative_results/adversarial_review_session40.md)

We start with a random tangle in which every vertex has four links. Links are swapped at random, and swaps that give every link exactly two small squares are favored. There are no positions, no grid and no hint about the final shape.

**The tangle closes into a perfect surface.** With 36 vertices this happened in all 24 runs, with 48 in 23 of 24, with 64 in 9 of 24 and with 80 in 3 of 12. Perfect means that not one link is out of place. The result is a sheet of squared paper glued into a torus or a Klein bottle. A blind search would have no chance. At 64 vertices only about one graph in 10^54 is perfect.

We had asked for 10 successes at 64 vertices and got 9, so that prediction failed.

Two cautions. The rule already asks for two squares per link, which is what a surface looks like up close. So being two-dimensional is put in by hand, and only the closing up is found. And larger networks take much longer. The runs that did not finish were not in disorder. They had closed into the wrong surface, a sphere or a projective plane. The next session looks at those.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
