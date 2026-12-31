# Review of the square compatibility calculation

31 December 2026 · [Frozen test](../../research/astra/valence/squares/SPECIFICATION.md) · [Proof](../../research/astra/valence/squares/PROOF.md)

**Accept the lower bound 72.5.** The independent reviewer swept the full binary matrices, checked 103 integral Lipschitz dual transport problems and used permutations of graphs from the NetworkX graph atlas to test local compatibility. The four previous histograms matched. There were 816 candidate records and exactly 168 survivors of the initial test, six at 486 units, 144 at 631 and 18 at 714.

The initial test by itself fails to rule out the old minimum. The reviewer checked the remaining parity argument, the slack on exterior costs and the discount for shared exceptional links. In particular p cannot link to the lone outside five in the first case, and the 714-unit case needs all three shared links.

The reviewer independently checked the computational and graph argument. The reproducible [filter](../../research/astra/valence/squares/screen.py) and [recursion](../../research/astra/valence/squares/verify.py) are archived. The additional atlas calculation was a separate review check. No sharpness, path, full formal verification or stage advance follows.
