# Geometry and scaling

## Can a graph become a surface?

[Formation at 36 and 48 vertices](../../reports/daily/2026-12-28_exp046_technical.md) produced 15 exact surfaces across 24 attempts. [Scaling to 64](../../reports/daily/2026-12-28_exp048_technical.md) found three in twelve runs. The [independent review](../../reports/negative_results/adversarial_review_exp048.md) explains why one shape test failed.

## Which shapes are common?

The [square surface census](../astra/A01/REPORT.md) counts shapes and weights their vertex labellings. The [finite temperature study](../../reports/daily/2026-12-28_exp019_summary.md) compares sheets with competing structures under a different rule. These counts answer different questions from cooling success rates.

[Flatness criterion](../../mathematics/proofs/cn2_ricci_flat_surface_theorem.md) | [Width law](../../mathematics/proofs/flat_torus_shape_law.md) | [Entropy bound](../../mathematics/proofs/flat_sheets_need_growing_beta.md)

## How often do pieces join, and how high is the climb?

These studies are exact calculations and proofs. They describe counts and energies, and none of them earns a stage check.

- [How the largest sheet shrinks](../astra/valence/giant/REPORT.md) as the network grows, and [what an extra-piece penalty must be](../astra/valence/penalty/REPORT.md) to keep it whole.
- [The lowest pass](../astra/valence/flip/REPORT.md) for flipping one sign on any connected network, with [a legal route](../astra/valence/path/REPORT.md) that reaches it.
- [The same climb with curvature costs](../astra/valence/grids/REPORT.md) on square tori. Every even side from eight onward gives the same height. Side six is lower because it wraps around too soon.
- [One change elsewhere](../astra/valence/mobile/REPORT.md) did not lower that height in a limited search.
- [Two flat links](../astra/valence/curvature/REPORT.md) can hide a curvature cost elsewhere. The lower bound for one reversal rises to 72.025.
- [Counting the neighbors](../astra/valence/shell/REPORT.md) raises the bound again to 72.3375.
- [Compatible square counts](../astra/valence/squares/REPORT.md) rule out every cost below 72.5.
- [A temporary cut](../astra/valence/paired/REPORT.md) lowers the peak to 2687/36 for one start on the eight by eight grid.
- [All 56 starts](../astra/valence/lift/REPORT.md) reach the same peak on every even grid from side six. [The first lower bound](../astra/valence/forced/PROOF.md) uses the specified cut rule.
- [Any cut location](../astra/valence/anycut/REPORT.md) and [arbitrarily many deletions](../astra/valence/balance/REPORT.md) leave the peak unchanged without new links in the core at reversal.
- [One new core link](../astra/valence/oneadd/REPORT.md) cannot lower the side-eight minimum.
- [The flaws of unfinished sheets](../astra/valence/handles/REPORT.md) gather in few large faces. [Every flaw changes the kind of surface](../astra/valence/handles/PROOF.md).
- [How large a perfect sheet can be](../astra/valence/limit/REPORT.md) at one temperature, by exact counts and integration. [Why no fixed temperature is cold enough](../astra/valence/limit/PROOF.md).

Next, [follow an error on the resulting surfaces](../transport/).

[All research topics](../) | [Interactive notebook](https://sfrnw.github.io/project-emergence/)
