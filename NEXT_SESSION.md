# Next steps after weighing sheets against flaws

2 January 2027 · SPACE 3/4 · LOCALITY 3/4 · TIME 3/4 · OBJECTS 3/4 · SCALE 2/4 · REALITY 1/4 · Total 18/28

## Publication handoff

The [EXP-084 comparison](reports/daily/2027-01-02_exp084_technical.md) follows [notebook 106](docs/notebook/106.html). Stop before registration. First compare nearby and distant exchanges on the same grown network with matched loss of square support. Estimate joint power anew. See [notebook 108](docs/notebook/108.html) for the recovery rates.

Revise [Moving Links and Fixed Cells](reports/negative_results/adversarial_review_paper15.md) before publication. The simulator includes a three-column counterexample to the revised slip count.

Review the [daily proof decisions](reports/verification/paper_decisions.md) and the traveler manuscript. Record progress daily and review any 48-hour delay. Check the [research completion rules](.agents/skills/autoresearch/SKILL.md) after integrating new entries.

## Space that takes part

[EXP-080](reports/daily/2027-01-02_exp080_technical.md) answers the next paragraph. Two walkers change each other through links, but [a fixed sheet with one bit per link](reports/verification/bits_080.py) does so too. A new attempt needs directions read from the current links at every tick, a sheet that survives crossing pairs for 10,000 ticks, and a measurement named in advance at which the one-bit rival fails.

## Two walkers that change each other

[EXP-078](reports/daily/2027-01-01_exp078_technical.md) has walkers that move by changing links and leave links that turn others. For a second REALITY check keep both walkers present and register a change of the first by the second through links alone. Run the rival with the same bits stored in cells of a fixed grid. Prefer a rule that keeps the number of links at every dot, so that the sheet stays a sheet.

## A traveler that meets a defect

[EXP-076](reports/daily/2026-12-31_exp076_technical.md) found that bent links throw most travelers back along their path. Register scattering on fresh open networks. Predict from the local links alone whether a traveler returns, passes or grows, with swapped tori and shuffled twins as rivals. The larger goal is a traveler that also moves links, so that matter and geometry act on each other under one rule. That would address REALITY.

## Doors into a shape

[EXP-079](reports/daily/2027-01-01_exp079_technical.md) rejects the frozen exit-rate prediction at 64 dots. The twisted square appeared 49 times against 24.50 predicted. At 100 dots 19 closures leave the comparison with counting unresolved. Test whether networks with the registered number of bent links remember the last shape they left. Keep stationary occupancy, passages from disorder and first closures from a hot start separate.

## Large sheets fast enough for a test of SCALE

[EXP-085](reports/daily/2027-01-02_exp085_technical.md) ([Notebook 109](docs/notebook/109.html), [review](reports/negative_results/adversarial_review_exp085.md)) ran the unselected fixed-deadline scaling test across `64, 100, 144, 256` dots (`1× Short 20k·N` vs. `4× Long 80k·N`, `0/3` gates passed). Quadrupling cooling raised flatness uniformly (`+0.05..+0.07`) without lifting the OLS distance slope (`0.3154` vs `0.3167`, `144→256` `0.2615`), `12/12` `256`-dot networks fell below the Lean 4 universal flat-2D floor (`7.5490`), and all three spin rules collapsed to `y = 0.76–0.79` (`U* ≈ 0.50`) on `144→256`. **Next SCALE test:** replace fixed-temperature ramps with **logarithmically size-scaled parallel tempering** ($T_k(N) = c_k / \ln N$ straddling $T^*(N) \approx 2.09 / \ln N$ from [Notebook 105](docs/notebook/105.html)) or a local shortcut/odd-cycle-suppressing energy, and verify whether `flat_frac(256)` reaches `>= 0.90` and distance slope clears `0.42` on unselected starts.

[Notebook 105](docs/notebook/105.html) changes this plan. At T = 0.43 flawed networks outweigh perfect sheets from about 130 dots on, and by e²² at 256. Do not wait for 256 dots at that temperature. Hold 144 dots below 0.42 and 256 below 0.37, and measure lifetimes of finished sheets separately. Colder networks move more slowly, so measure the closing rate first. A value for 400 dots needs replica exchange that reaches equilibrium.

[EXP-075](reports/daily/2026-12-31_exp075_technical.md) closes sheets of 100 vertices by waiting at T = 0.43, and one of 24 at 144. The [review](reports/negative_results/adversarial_review_exp075.md) sets the terms for SCALE. Keep every network at a fixed time, use 64, 100, 144 and preferably 256 vertices, gate the distance slope together with the exponent, and run slabs, blocks and tori with the observed defects under the same estimator. Closed sheets alone would be circular. At 144 vertices this needs long runs. `src/emergence/fast_growth.py` follows the law with fixed signs along the identical random path, three to five times faster. In a pilot with fixed signs 6 of 14 networks of 144 vertices closed within 2,500 million steps. Temperatures between 0.38 and 0.53 did not shorten the wait at 100 vertices. Commands in the background stop after two hours, so save every finished network.

## Single spin reversal

[Notebook 90](docs/notebook/090.html) raises the general endpoint bound to 72.5. [Notebook 94](docs/notebook/094.html) gives 2687/36 for all 56 starts at every even side from six when the core has no new links at reversal. [Notebook 96](docs/notebook/096.html) rules out improvement from a single new core link on side eight. Before enumerating two insertions, look for a sharper bound or an explicit cheaper construction. See the [handoff](research/astra/valence/HANDOFF.md).

## Time and the geometry control

[EXP-071](reports/daily/2026-12-30_exp071_technical.md) passed on 40 qualifying graphs. The two opposite-color flips act independently on disjoint classes and their contrast effects add. Do not count these as separate evidence of chaos. [EXP-071b](reports/daily/2027-01-01_exp071b_technical.md) found the paired return gap robust to changing local directions on 39 of 40 sheets. [EXP-071c](reports/daily/2027-01-01_exp071c_technical.md) predicted mean residuals from two counts on 20 of 22 sheets. [EXP-071d](reports/daily/2027-01-01_exp071d_technical.md) did not reject the pooled conditional variance prediction. Next test arrangement within each color on fresh starts. Compare the number of pairs of occupied ports at the same vertex with the shuffle conditional on both totals and the near count for each color. Compute power against a stated excess of pairs before freezing. An eventual non-flat control will need a reversible port pairing that does not import a lattice. No claim that time is intrinsic to the law.

## 1. Gravity

[EXP-062e](reports/negative_results/adversarial_review_exp062e.md) earned `REALITY 1/4`. [EXP-062f](reports/negative_results/adversarial_review_exp062f.md) executed the 2×2 crossed separation of positive-curvature stiffness ($\alpha_+ \in \{0, 3\}$) and neighbor averaging ($t \in \{0, 2/3\}$) at $B = 16$ with literal same-walker round-trip logging, 40/40 snapshot energy verification, and 18-fold LOSO checks (`H104a/b PASS`, `H104c REFUTED` at `107/108` active due to `interior_a3_t12_N36_s2` freezing in the exact flat torus `T(12,0;5,3)` with `min dH = +8.50`). Neighbor averaging drove binding (`17/18`, `p = 1.53e-5`), while $\alpha_+ = 3$ suppressed positive-curvature bloat (`18/18`, `p = 7.63e-6`) and eliminated spontaneous connected $Q_4-e$ handle nucleation (`6/18 -> 0/18`). Companion [Paper XV](mathematics/papers/paper_15_connected_q4_handle_and_crossed_stabilization.pdf) (`ConnectedQ4Handle.lean`, 10 statements) closed Paper XIII's connected-sector gap, proved the tighter window $\gamma < Bt < \frac{2}{3}\gamma + 2\alpha_+$, and certified Theorem 29 (`119` Lean statements). **REALITY stays at `1/4`**. Next gravity test (if pursued): add temperature-assisted ladder or bipartite-preserving moves to cure `cell_a3_t0` zero-trip stagnation (`14/18` zero trips), flat-vacuum metastability, and `N = 48` non-bipartiteness (`7/8` in `cell_a3_t23`). Preserve the failed [EXP-062d](reports/negative_results/adversarial_review_exp062d.md) and `H104c` records.

## 2. Space

[EXP-070h](reports/daily/2026-12-30_exp070h_technical.md) found no advantage for the fixed odd-first order from slot five. Only about 24% of offers were accepted, and at that rate the [scheduling control](reports/daily/2026-12-30_exp070g_technical.md) predicts a gap of only about one percentage point. Compute the power of any follow-up before freezing it. Do not repeat the comparison with more pairs. [EXP-070i](reports/daily/2026-12-30_exp070i_technical.md) completed the link comparison. The selected contrast reversed at 36 sites. The 48-site minimum lies outside the direct route from slot 5. Avoid targeting the worst link from four starts. [EXP-070j](reports/daily/2026-12-31_exp070j_technical.md) tested the route-wide spacing change with 192 fresh pairs. It passed, but the 48-site margin was one arrival. A future study could cross early and late spacing at 36 sites to separate preparation from transport, with a new power calculation. Do not equate arrivals with equilibration. Keep identity separate from sign quality. No size 64 inference. The [gln source review](reports/verification/constantterm_gln.md) identifies a separate Lean target for reversible block updates.

## 3. Toward `LOCALITY 4/4` (`settled`) & Unified Co-Evolving Reality
[EXP-066d](reports/daily/2027-01-02_exp066d_technical.md) ([Notebook 110](docs/notebook/110.html), [review](reports/negative_results/adversarial_review_exp066d.md)) broke `EXP-066c`'s memory-erasure wall under 100% strictly-local zero-target-4 dynamics (`3/3` gates, `7/7` subchecks across `120` paired runs; `16/24` exact `rms_kappa == 0` flat 2D closures with `34.3% / 25.3%` link retention, `+0.160 / +0.093` `rho_S`, and `16/16` closed Welch `p < 1e-8` at `mu = 6.5 < 12.5` vs `0/24` closures at `mu = 22 > 12.5`, matching `SynapticInertiaFlatBarrier.lean`'s sharp ceiling `mu* = 12.5`, `134` Lean statements in `23` modules). Independent review holds `LOCALITY` at `3/4` and identifies the exact four gaps remaining for `4/4`: (i) replace the static quenched $W^{(0)}$ external field (`99.5% / 77.3% / 54.9%` field shares; `24/24` $W^{(0)}$ enrichment on newly created non-$A_1$ edges) with a genuinely evolving dynamical memory variable or near-defect-free continuous Phase 1; (ii) scale beyond `N = 64` (where closure dropped `10/12 -> 6/12` and memory fell `34.3% -> 25.3%`); (iii) strengthen the `P_3` metric advantage over `ablate_b0` at `N >= 64` (`p = 0.133` at `N = 64` alone); and (iv) complete an independent cross-model audit of the full `EXP-066/066b/066c/066d` package.
