# Session 38 | A complete list of perfect shapes

24 December 2026 | [Technical report](2026-12-24_session38_technical.md) | [Independent review](../negative_results/adversarial_review_session38.md) | [Proof](../../mathematics/proofs/zero_action_sheets_or_chains.md)

The curvature rule scores a network by its small neighborhoods. We asked which networks get a perfect score, and we now have the complete list for networks with four links per vertex and no odd loops.

There are only two kinds. **Either the network is a flat sheet closed up like a torus or a Klein bottle, or it is a thin chain**, usually a long tube with a cap at each end. Nothing in between is possible. We proved this, with one step checked by a computer search through every case.

Then we counted. If every possible numbering of the vertices counts as one network, as it does in our simulations, thin chains make up almost half of all perfect networks with about a thousand vertices. Wide sheets make up only 15%. If each shape counted once, tori would win easily.

So a perfect score does not mean a sheet. That explains part of our trouble. It is not the whole story, because our simulated networks never reached a perfect score at larger sizes.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
