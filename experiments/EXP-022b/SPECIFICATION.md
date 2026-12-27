# EXP-022b Specification — Repaired Un-Permutation & Prospective Confirmation of Unified Coordinate-Free Emergence (`METRIC + SCALE + REVERSIBLE CAUSALITY`) on Archived `EXP-017` Crystallized Surfaces

**Status**: PRE-REGISTERED (Frozen strictly before code or results; Golden Library Rule #1)  
**Date**: 2026-12-27  
**Track**: Parallel Neon track (`branch: neon/exp022-reality`, isolated worktree `project-emergence-neon`)  
**Primary RQs**: `RQ01`, `RQ04`/`RQ06`, `RQ09`, `RQ15`  
**Hypotheses**: `H071a` (Repaired blind spin-correlation adjacency & metric recovery separating emergent surfaces, RRGs, and chains), `H071b` (Double critical crossover: 2D Ising criticality at $\beta_c^{2D}$ vs Bethe/Mean-Field criticality at $\beta_c^{\text{RRG-4}}$ on coordinate-free crystallized surfaces vs matched RRG-4 controls), `H071c` (Coordinate-free bijective bipartite graph CA: exact `0`-error reversibility, exact geodesic light cones, 3-way causal-arrival hierarchy, and 1-bit geodesic-ball Loschmidt echo)  
**Fresh Disjoint Seed Stream**: `np.random.SeedSequence([22023, 46])` (strictly disjoint from `EXP-022`'s `[22022, 45]`)  
**Direct Predecessor**: `EXP-022` (`results/EXP-022/` preserved untouched).

---

## 1. Transparent Fixes from `EXP-022` (Zero Goalpost Moving; Archived `EXP-022` Preserved)

In `EXP-022` (`results/EXP-022/summary.json`, preserved intact as `H070a/b/c [REFUTED]`):
1. **Un-permutation index bug in Part A**: `permute_nb` mapped original vertex `u` to new index `perm[u]`, so recovering original-label adjacency required `adj_hat_perm[np.ix_(perm, perm)]`, NOT `adj_hat_perm[np.ix_(inv_perm, inv_perm)]`. Because of that bug, `d_hat` (label-invariant!) passed `g2` cleanly (`2.94, 3.45, 4.00, 4.71` matching true distances `2.99, 3.46, 4.05, 4.83`), while scrambled `F1` dropped to `0.05–0.11`. `EXP-022b` fixes this single line AND enforces a unit test checking `F1 >= 0.98` and `rho_S >= 0.98` under random vertex permutation.
2. **Finite-size `N = 64` RRG-4 crossover calibration in Part B**: `EXP-022` proved exact equilibration (`min T_eff = 4647.3` across `236/236` chains) and clean double-crossover separation, with finite-size `N = 64` RRG-4 reaching `U4 = 0.636` (not yet `0.650`) and `chi_conn` ratio `2.02×` (reaching `3.19×` at `N = 80`). `EXP-022b` pre-registers realistic finite-size thresholds (`RRG-4 U4 > Surface U4` with non-overlapping 95% CIs at `N = 36, 48, 64` and `>= 0.630` at `N = 64, 80`; `chi_conn` ratio `>= 1.8×` at `N = 64` and `>= 2.5×` at `N = 80`).
3. **Causal arrival time & bounded echo exterior density in Part C**: `EXP-022` achieved `0/2,128` reversal errors and `0/2,128` light-cone violations, with clean three-way separation on `t_25` (`RRG 5.23 < Surface 6.01 < Chain 6.65` at `N = 48`; `RRG 5.76 < Surface 6.64` at `N = 64`; `RRG 6.08 < Surface 7.71` at `N = 80`). `EXP-022b` evaluates the three-way `N = 48` hierarchy on `t_25` (rather than noisy early `t = 3`) and replaces unbounded `s_ec[~ball_mask].sum() / n_ball` with exact bounded exterior bit density `echo_out_density = mean(s_ec[~ball_mask]) in [0, 1]` (compared against exact `0.000` on unperturbed rewind).

---

## 2. Pre-Registered Hypotheses & Pass/Fail Gates (7/7 Required)

All 95% CIs use `2,000` deterministic bootstrap resamples over graphs.

### `H071a` — Blind Spin-Correlation Adjacency & Geodesic Metric Recovery
- **`H071a_g1_blind_graph_and_geodesic_recovery`**: On all `59` vertex-permuted crystallized surfaces, per-size mean `F1 >= 0.97` AND per-size mean geodesic Spearman `rho_S >= 0.96` at every `N in {36, 48, 64, 80}` (overall mean `F1 >= 0.98`, `rho_S >= 0.97`).
- **`H071a_g2_blind_geometric_hierarchy`**: Purely from blindly inferred graphs $\hat{G}$, crystallized surfaces have strictly larger $\bar{d}(\hat{G})$ than matched RRG-4 at every `N in {36, 48, 64, 80}` (non-overlapping 95% CIs at `N = 36, 48, 64`, `min(surf) > max(rrg)` at `N = 80`), AND at `N = 48` satisfy $\bar{d}(\text{RRG-4}) < \bar{d}(\text{Surface}) < \bar{d}(\text{Chain})$ with non-overlapping 95% CIs.

### `H071b` — Double Critical Crossover Without a Supplied Lattice (`2D Ising` vs `Bethe RRG-4`)
- **`H071b_g3_equilibration_certificate`**: `100%` of all `236` Wolff Ising chains clear first-zero Sokal $T_{\mathrm{eff}}(|m|) \ge 100$.
- **`H071b_g4_double_critical_crossover`**:
  - At $\beta_c^{2D} = 0.4407$: crystallized surfaces (`N = 64, 80`) sit in $\overline{U_4} \in [0.55, 0.625]$ while matched RRG-4 sits strictly higher ($\overline{U_4} \ge 0.630$ at `N = 64, 80`; non-overlapping 95% CIs `surf < rrg4` at `N = 36, 48, 64`); crystallized surface $\overline{\chi_{\mathrm{conn}}}$ increases monotonically from `N = 36 -> 48 -> 64 -> 80` and beats frozen RRG-4 by `>= 1.8×` at `N = 64` (non-overlapping 95% CI) and `>= 2.5×` at `N = 80` (`min(surf) > max(rrg)`).
  - At $\beta_c^{\text{RRG-4}} = 0.3466$: crystallized surfaces drop into the disordered regime ($\overline{U_4}(\beta_c^{2D}) - \overline{U_4}(\beta_c^{\text{RRG-4}}) \ge 0.25$ at `N = 64, 80`, and strictly below RRG-4 $\overline{U_4}$ with non-overlapping 95% CIs at `N = 36, 48, 64`), while RRG-4 stays in the Bethe critical range $\overline{U_4} \in [0.22, 0.46]$ at `N = 64, 80`.

### `H071c` — Coordinate-Free Bijective Bipartite Automaton Light Cones & Loschmidt Echo
- **`H071c_g5_exact_graph_reversibility_and_lightcone`**: Across all `133` graphs × `16` seeds (`2,128` runs), strictly `0` bit reversal errors (`F^{-40}F^{+40}`, `F^{+40}F^{-40}`, exact echo rewind) and `0` geodesic superluminal light-cone violations (`max d_G <= t` for `t = 0..16`).
- **`H071c_g6_three_way_causal_cone_hierarchy`**:
  - At `N = 64`: crystallized surfaces have strictly smaller $f_{\mathrm{dmg}}(t = 3)$ AND strictly longer $t_{25}$ than matched RRG-4 (both with non-overlapping 95% CIs).
  - At `N = 80`: `max(surf f_dmg(3)) < min(rrg f_dmg(3))` AND `min(surf t_25) > max(rrg t_25)`.
  - At `N = 48`: strict three-way half-scrambling arrival hierarchy $t_{25}(\text{RRG-4}) < t_{25}(\text{Surface}) < t_{25}(\text{Chain})$ with non-overlapping 95% CIs.
- **`H071c_g7_coordinate_free_loschmidt_echo`**: Across all `59` crystallized surfaces, exact unperturbed rewind has `0` bit errors (`exact_out_density == 0.0`) while a 1-bit flip at `t = 24` produces $\overline{H_{\mathrm{echo}}} \ge 0.35$ and bounded exterior bit density $\overline{\rho_{\mathrm{out}}} \ge 0.35$ at every `N in {36, 48, 64, 80}`.

---

## 3. Scope, Budget & Stage-Credit Policy

- **Compute Budget**: `<= 180 s`, `<= 15 MB`.
- **Independent Verification & Role 6 Audit**: Standalone pure-NumPy verifier (`reports/verification/check_022b.py`) + independent Role 6 audit (`reports/negative_results/adversarial_review_exp022b.md`) with binding conservative ruling on Stage 7 `REALITY` (`0/4` vs `1/4` `found` — explicitly acknowledging `EXP-017` input constraints and frozen-graph coupling!).
