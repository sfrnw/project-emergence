# Session 41 | Small closed surfaces

24 December 2026 | [Technical report](2026-12-24_session41_technical.md) | [Independent review](../negative_results/adversarial_review_session41.md) | [Proof](../../mathematics/proofs/bits_make_closed_surfaces.md)

Our long-standing question is whether bits can make a space. In Session 36 bits on the vertices of a network rewarded every small square, and the network crumpled. This time we also put one bit on every link and let the bits around each square multiply. When all possibilities are added up, links with an odd number of squares cancel out.

**We proved that the best network is then a closed flat surface, provided there are very many bits and each is only weakly linked.** Then we added up every bit exactly for small networks with fewer and stronger bits. Our prediction that the flat surface always wins failed. In our own list it lost 2 of 24 comparisons. Our reviewer searched more widely and found better networks in six more cases. So the result holds in the limit and not in general.

There is a second result we did not expect. The energy of such a network is a pure count. Remove the long links that belong to no square, and what remains is a set of closed surfaces. The number of long links is always exactly twice their Euler characteristic, a number that tells a sphere from a torus. A sphere costs four long links whether it has 8 vertices or 80.

The simulations did not find the best network. They ended with many small spheres joined by long links, often plain cubes. The bits that forbid odd links also block the path to a better arrangement.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
