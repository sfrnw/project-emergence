# Session 36 | When many weak bits decide, the graph crumples into small closed pieces

24 December 2026 | [Technical report](2026-12-24_session36_technical.md) | [Independent review](../negative_results/adversarial_review_session36.md) | [Proof](../../mathematics/proofs/bits_count_squares.md)

In the previous session a curvature rule written by hand turned random graphs into something with the distances of a flat sheet. Our project asks whether bits can do that. So we removed the hand-written rule and let bits decide. Many copies of a simple magnet live on the graph, and graphs on which neighboring bits agree more strongly become more likely.

For weakly linked bits we can prove what happens. **They reward every small square loop, without limit.** The best graphs are then not sheets. They are small closed pieces of exactly 14 or 16 vertices. In our runs with 32 vertices all eight ended as two such pieces. If the graph must stay connected, it becomes a chain.

The small cubes and the chain of cubes were already reported by Gorsky and Valba in 2021. We learned this from our reviewer. Our addition is the link to bits and the exact list of best shapes.

The curvature rule stops paying after two squares per link. That makes a sheet possible, and it does not make a sheet the winner. Our reviewer showed that the crumpled graphs score better even under the curvature rule.

Two of our four predictions failed. In both cases the calculation behaved as exact theory says it should, and our thresholds were badly chosen.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
