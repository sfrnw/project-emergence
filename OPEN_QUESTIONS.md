# Open research questions

Through [Notebook 104](docs/notebook/104.html) · 2 January 2027 · [18/28 evidence checks](assets/progress.json)

Can a single rule produce a space and moving objects that change each other's paths? **[UNKNOWN]**. In [EXP-078](reports/negative_results/adversarial_review_exp078.md), a walker wrote a trail of links that turned a later walker. We removed the first walker before launching the second. Keeping both present is the next test.

The IDs follow the [original fifteen questions](https://github.com/sfrnw/project-emergence/blob/db141b7a144a281bcafbc1701730531258e6bdf6/OPEN_QUESTIONS.md). The labels apply to the particular finding beside them. Each question remains open in its broader form. See the [roadmap](ROADMAP.md) for priorities and the [theorem map](mathematics/FOUNDATIONAL_THEOREMS_MAP.md) for proof boundaries.

## Distance, observation and prediction

| ID | Question | Reviewed evidence | What remains to test |
| --- | --- | --- | --- |
| RQ01 | Can statistical dependence define distance? | [FORMALLY VERIFIED] The [fair-bit result](mathematics/lean/EmergenceProofs/SymmetricBinaryMetric.lean) covers a common finite sample space. Two distinct bits can have zero distance if they agree up to a sign. | When does a distance estimated from noisy histories recover actual paths? [Very slow signals](reports/negative_results/adversarial_review_session19.md) still cause errors. |
| RQ06 | Can observers infer different maps of the same network? | [OBSERVED] [EXP-004](reports/negative_results/adversarial_review_session2.md) found different prediction errors at different resolutions. The targets also differed in difficulty. | Give observers different views of the same run and compare their inferred distances against one common target. |
| RQ07 | Can a hierarchy produce a geometry like hyperbolic space? | [OBSERVED] On [supplied trees](reports/negative_results/adversarial_review_session7.md) at depth six, the root information was 0.371 bits for three branches and 0.108 for two. The latter missed the 0.05 cutoff. | Can a hierarchy form on its own and explain distance better than ordinary branching? |
| RQ13 | Do limited observers find simpler laws? | [REPRODUCED] In the [reversible gas test](reports/negative_results/adversarial_review_session2.md), a detailed view allowed exact predictions. Coarser views lost information. | Compare the shortest successful predictions under equal memory budgets, horizons and scoring rules. |
| RQ14 | Can an observer inside the system reconstruct its surroundings? | [OBSERVED] The [early grid recovery](docs/notebook/004.html) used histories from every site and forced a connected map. [Later methods](reports/negative_results/adversarial_review_session13.md) could leave sites apart. | Restrict the observer to the sites and signals it can reach. Test its map on unseen links and disconnected regions. |

## Space, locality and scale

| ID | Question | Reviewed evidence | What remains to test |
| --- | --- | --- | --- |
| RQ02 | Can dimension emerge without coordinates? | [OBSERVED] [EXP-075](reports/negative_results/adversarial_review_exp075.md) closed 23/36 networks of 100 dots and 1/24 of 144. The rule favors degree four. [DERIVED] At any fixed temperature the equilibrium share of perfect sheets [goes to zero](research/astra/valence/limit/PROOF.md) with size. | How long does a large sheet last, and how fast does it close below its balance temperature? Does distance scale like a sheet across all starts, including those that fail to close? |
| RQ03 | Can interactions create lasting neighborhoods? | [OBSERVED] [EXP-066b](reports/negative_results/adversarial_review_exp066b.md) retained over half the final links from the early stage on average at both sizes. All 16 networks had defects. | Can local changes retain the early links and close a perfect sheet in the same run above 64 dots? |
| RQ08 | Does curvature track information flow? | [OBSERVED] The [transport score in EXP-005](reports/negative_results/adversarial_review_session2.md) still correlated with shared information after controlling for neighbor counts. Rewired graphs could do so too. | Can curvature predict changes beyond the effects of short loops, averaging and link counts? [Equal-weight comparison](reports/negative_results/adversarial_review_exp062e.md) |
| RQ09 | Do different microscopic rules yield the same large-scale laws? | [OBSERVED] [Three grid rules](reports/negative_results/adversarial_review_session20.md) gave similar growth exponents. [Grown networks](reports/negative_results/adversarial_review_exp073.md) gave short paths despite similar growth through 144 dots. | Compare order and path lengths together with rival structures and matched shortcuts. |
| RQ10 | Which results survive a change of representation? | [FORMALLY VERIFIED] [Counting tied shapes](mathematics/proofs/tied_shapes_weigh_inverse_symmetry.md) requires all labelings. [OBSERVED] The [surface reading](reports/negative_results/adversarial_review_session99.md) can assign a different handle count when the face rule changes. | Which measured features survive both relabeling and alternative choices of faces? |

## Time, objects and failure conditions

| ID | Question | Reviewed evidence | What remains to test |
| --- | --- | --- | --- |
| RQ04 | Can a speed limit emerge? | [OBSERVED] [Block updates](reports/negative_results/adversarial_review_session5.md) restrict how far one change can travel in a tick. The update rule supplies this limit. | Can a consistent bound in measured distance survive when the links themselves change? |
| RQ05 | Can reversible dynamics look irreversible at low resolution? | [OBSERVED] [The gas rewound exactly](reports/negative_results/adversarial_review_exp071.md). After errors, the [paired comparison](reports/negative_results/adversarial_review_exp071b.md) held on 39/40 selected draws. Both directions mix from the prepared state. | How much of the remaining contrast follows from separate particle counts on the two colors? |
| RQ11 | Can stable moving objects form? | [OBSERVED] [A pair ran straight](reports/negative_results/adversarial_review_exp076.md) on 39/39 closed sheets. We chose the rule on a grid and supplied the pair. | Can a pattern form spontaneously, survive collisions and influence another while both remain present? |
| RQ12 | Can symmetries produce conservation laws? | [FORMALLY VERIFIED] [Local collisions](mathematics/lean/EmergenceProofs/CoordinateFreeReversibility.lean) preserve particle count. [Specified link moves](mathematics/lean/EmergenceProofs/StrictlyLocalConservation.lean) preserve reachability. | Which quantities follow from symmetry across a family of rules, beyond these particular update tables? |
| RQ15 | Where does the central hypothesis fail? | [REFUTED] [Pure counting](reports/negative_results/adversarial_review_exp077.md) and [the escape-rate prediction](reports/negative_results/adversarial_review_exp079.md) failed as accounts of first shapes. At 64 dots the favorite appeared 49 times against 24.50 predicted. [Equilibrium weights](reports/negative_results/adversarial_review_session104.md) favor flawed networks at T = 0.43 from 144 dots on. | Separate equilibrium, returns after damage and first growth from disorder. At 100 dots, 19 closures leave the comparison with counting unresolved. |
