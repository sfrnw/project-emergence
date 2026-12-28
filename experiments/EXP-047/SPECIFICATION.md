# EXP-047 Specification — Unified Coordinate-Free Emergence (`METRIC + SCALE + REVERSIBLE CAUSALITY`) on Single-Rule Self-Crystallized `EXP-046` Flat 2D Manifolds

**Status**: `PRE-REGISTERED (FROZEN STRICTLY BEFORE CODE & PRIMARY DATA; GOLDEN LIBRARY RULE #1)`  
**Date**: 2026-12-28  
**Branch**: `antigravity/exp047-single-rule-unified-probes`  
**Primary RQs**: `RQ01`, `RQ04`, `RQ05`, `RQ09`, `RQ14`, `RQ15`  
**Direct Predecessors**: `EXP-022b` (which tested frozen hard-constrained `EXP-017` square-counting surfaces), `EXP-046` (which achieved Stage 2 `SPACE: 3/4` by crystallizing `15` closed flat 2D manifolds under one constant coordinate-free single-rule Hamiltonian with zero hard degree-4, bipartition, or square counting), and Astra Cross-Model Audit #2 Section 2.5 (*"Do not transfer the [EXP-022b] result to single-rule substrates without testing them"*).  
**Fresh Disjoint Seed Stream**: `np.random.SeedSequence([47047, 101])` (strictly disjoint from all prior experiments).  
**Compute & Output Budgets**: Wall-clock `<= 180 s`, total saved outputs `<= 15 MB`.

---

## 1. Scientific Question & Substrate Groups (`72` Total Graphs, `N in {36, 48}`)

Do the **single-rule, coordinate-free, self-crystallized closed flat 2D manifolds** produced by `EXP-046` (zero hard degree-4, zero hard bipartition, zero square counting, zero coordinates) simultaneously support (A) blind antiferromagnetic spin-correlation metric recovery, (B) 2D Ising vs. Bethe RRG-4 finite-size critical crossover, and (C) exact coordinate-free bijective causal light cones & Loschmidt-echo chaos — separating them cleanly from paired `EXP-046` zero-spin null graphs (`no_spin_8w_null`) and matched bipartite 4-regular random graphs (`matched_bip_rrg4`)?

All `48` archived terminal graphs from `results/EXP-046/final_graphs.npz` (indexed by `results/EXP-046/runs.csv`) plus `24` freshly generated matched bipartite 4-regular random graphs form `4` non-overlapping groups:

1. **`exp046_crystal`** (`15` graphs: `8` at `N = 36`, `7` at `N = 48`): all `local_zsw_8w_eta20` runs with `perfect_flat_surface == True` (exact 4-regular bipartite closed flat $T^2 / K^2$ manifolds).
2. **`exp046_defect`** (`9` graphs: `4` at `N = 36`, `5` at `N = 48`): all `local_zsw_8w_eta20` runs with `perfect_flat_surface == False` (spontaneously bipartite 4-regular defect-bearing graphs; diagnostic comparator to test whether exact crystallization sharpens physical observables relative to near-flat defects).
3. **`exp046_null_j0`** (`24` graphs: `12` at `N = 36`, `12` at `N = 48`): all paired `no_spin_8w_null` (`J = 0`) graphs from `EXP-046` (variable degree, `0/24` bipartite).
4. **`matched_bip_rrg4`** (`24` graphs: `12` at `N = 36`, `12` at `N = 48`): freshly generated simple connected bipartite 4-regular random graphs by uniform configuration-model rejection sampling from `SeedSequence([47047, 101])` (matching exact degree 4 and bipartition without 2D geometry).

---

## 2. Three Coordinate-Free Physical Probes

### Part A — Blind Local Antiferromagnetic Spin-Correlation Metric Recovery (`H084a`, all `72` graphs)
- **Same spin sign as `EXP-046` crystallization (`J = -1`)**: On every graph (after applying a secret random vertex permutation `perm` hidden from the observer, rebuilt in true numeric vertex order), run strictly local **uniform-site Antiferromagnetic Heat-Bath MCMC** at subcritical coupling $\beta = 0.28$: `n_burn = 400` full sweeps (`400 * N` random single-site updates), `T = 16,000` recorded samples, `thin = 6` full sweeps (`6 * N` updates) between recorded samples.
- **Blind observer estimator**: Given ONLY the `T x N` spin matrix (zero graph, zero coordinates, zero bipartition), standardize each column, compute exact lag-1 Bartlett effective sample size $T_{\mathrm{eff}}$ (note: `thin = 6` full sweeps drives lag-1 autocorrelation near zero, fixing `EXP-022b`'s `thin = 2` Wolff lag-1 under-correction), invert the sample correlation matrix to obtain partial correlations $p_{ij}$, apply exact Bonferroni threshold $\alpha = 0.05$ on $z_{ij} = \sqrt{T_{\mathrm{eff}} - N - 1}\operatorname{atanh}(|p_{ij}|)$ across all $\binom{N}{2}$ pairs, and un-permute via `adj_hat = adj_hat_perm[np.ix_(perm, perm)]`.
- Evaluate exact edge-recovery `F1`, recall (`fn`), precision (`fp`), graph connectivity, geodesic Spearman correlation `rho_S` vs. true shortest-path distances, and blindly inferred mean geodesic distance $\bar{d}(\hat{G})$.

### Part B — Double Critical Crossover: 2D Ising vs. Bethe RRG-4 (`H084b`, all `72` graphs $\times$ `2` couplings = `144` chains)
- Run exact **general-degree Ferromagnetic Wolff single-cluster MCMC** (`n_burn = 400`, `n_samples = 10,000`, `thin = 3`) on all `72` graphs at BOTH $\beta_c^{2D} = \frac{1}{2}\ln(1 + \sqrt{2}) \approx 0.440687$ and $\beta_c^{\text{Bethe}} = \operatorname{atanh}(1/3) \approx 0.346574$.
- *Exact gauge equivalence note*: On all `48` bipartite graphs (`exp046_crystal`, `exp046_defect`, `matched_bip_rrg4`), ferromagnetic Wolff is strictly isomorphic to antiferromagnetic Wolff under the bipartite sign flip $S_i \mapsto (-1)^{c(i)} S_i$ (`|m|`, `U4`, `chi_conn`, and `T_eff` are mathematically identical). Running ferromagnetic Wolff uniformly across all `72` graphs keeps the non-bipartite `exp046_null_j0` comparator unfrustrated so any difference in `U4` or `chi_conn` reflects pure graph topology rather than spin-glass frustration.
- Compute conservative first-zero Sokal $T_{\mathrm{eff}}(|m|)$ (truncated at lag `<= 400`), Binder cumulant $U_4 = 1 - \langle m^4 \rangle / (3 \langle m^2 \rangle^2)$, and connected susceptibility $\chi_{\mathrm{conn}} = N \beta (\langle m^2 \rangle - \langle |m| \rangle^2)$.

### Part C — Coordinate-Free Bijective Bipartite Graph Cellular Automaton (`H084c`, all `48` bipartite graphs $\times$ `16` seeds = `768` runs)
- On every bipartite 4-regular graph (`15` `exp046_crystal`, `9` `exp046_defect`, `24` `matched_bip_rrg4`), compute the intrinsic BFS 2-coloring `c(v) in {0, 1}` purely from adjacency and run the exact nonlinear bijective coordinate-free involution half-steps:
  $$s_v' = s_v \oplus \mathbf{1}\!\left[\sum_{u \in N(v)} s_u \in \{1, 2\}\right] \quad \text{on } c(v) = t \bmod 2.$$
- Across `16` fresh uniform random initial configurations per graph (`768` total runs):
  1. Exact time-reversibility check: $F^{-40} F^{+40}(s_0) = s_0$ and $F^{+40} F^{-40}(s_0) = s_0$.
  2. Single-bit causal light-cone check: flip one random vertex $x_0$ at $t = 0$, evolve $t = 0..16$, check `max d_G(x_0, diff_t) <= t` at every step, and measure early damage fraction $f_{\mathrm{dmg}}(t = 3)$ and arrival time $t_{25}$ (first $t \in [0, 16]$ with damage fraction $\ge 0.25$, or `17` if unreached).
  3. Coordinate-free Loschmidt echo at horizon $t = 24$: evolve a localized geodesic ball ($d_G(x_0, v) \le 2$ set to `1`, exterior `0`) forward `24` steps, test BOTH unperturbed exact rewind (`exact_out_density == 0.0`) AND a 1-bit flip at $t = 24$ followed by `24`-step rewind, recording Hamming fraction $H_{\mathrm{echo}}$ and bounded exterior bit density $\rho_{\mathrm{out}} = \mathrm{mean}(s_{\mathrm{echo}}[\text{exterior}]) \in [0, 1]$.

---

## 3. Pre-Registered Hypotheses & Pass/Fail Gates (`3/3` Gates; `2,000`-Resample Bootstrap 95% CIs)

### `H084a` — Blind AF Spin-Correlation Metric Recovery on Single-Rule `EXP-046` Crystals
Passes **if and only if ALL** hold:
1. **`H084a_g1_blind_recovery`**: On vertex-permuted `exp046_crystal`, per-size mean `F1 >= 0.97` AND per-size mean geodesic Spearman `rho_S >= 0.97` at BOTH `N = 36` (`8` graphs) and `N = 48` (`7` graphs), with `15/15` recovered graphs connected and overall `exp046_crystal` recall `>= 0.995`.
2. **`H084a_g2_blind_geometric_separation`**: Purely from blindly inferred $\hat{G}$:
   - `mean_dist_hat(exp046_crystal).ci_lo > mean_dist_hat(matched_bip_rrg4).ci_hi` at BOTH `N = 36` and `N = 48`,
   - `mean_dist_hat(exp046_crystal).ci_lo > mean_dist_hat(exp046_null_j0).ci_hi` at BOTH `N = 36` and `N = 48`,
   - `mean_dist_hat(exp046_crystal, N=48).ci_lo > mean_dist_hat(exp046_crystal, N=36).ci_hi`.

### `H084b` — Double Critical Crossover (`2D Ising` vs. `Bethe RRG-4`) on Single-Rule `EXP-046` Crystals
Passes **if and only if ALL** hold:
1. **`H084b_g3_equilibration`**: `100%` of all `144/144` Wolff chains clear conservative first-zero Sokal $T_{\mathrm{eff}}(|m|) \ge 100$.
2. **`H084b_g4_double_crossover`**:
   - At $\beta_c^{2D} = 0.4407$: `exp046_crystal` sits in $\overline{U_4} \in [0.57, 0.635]$ at BOTH `N = 36` and `N = 48`; `exp046_crystal` has strictly lower $\overline{U_4}$ than `matched_bip_rrg4` at BOTH sizes (with non-overlapping 95% CIs `crystal.ci_hi < rrg4.ci_lo` at `N = 48`); `exp046_crystal` $\overline{\chi_{\mathrm{conn}}}$ grows strictly from `N = 36 -> N = 48` (`ci_lo(48) > ci_hi(36)`); and `exp046_crystal` $\overline{\chi_{\mathrm{conn}}}$ exceeds BOTH `matched_bip_rrg4` AND `exp046_null_j0` with non-overlapping 95% CIs at BOTH `N = 36` and `N = 48` (with `crystal / rrg4 >= 1.35×` at `N = 48`).
   - At $\beta_c^{\text{Bethe}} = 0.3466$: `exp046_crystal` drops disordered ($\overline{U_4}(\beta_c^{2D}) - \overline{U_4}(\beta_c^{\text{Bethe}}) \ge 0.16$ at `N = 36` and `>= 0.20` at `N = 48`), and sits strictly below `matched_bip_rrg4` $\overline{U_4}$ with non-overlapping 95% CI at `N = 48`.

### `H084c` — Exact Reversible Causal Light Cones & Loschmidt Echo on Single-Rule `EXP-046` Crystals
Passes **if and only if ALL** hold:
1. **`H084c_g5_exact_reversibility_and_lightcone`**: Across all `48` bipartite graphs $\times$ `16` seeds (`768` runs), strictly `0` bit-reversal errors (`F^{-40}F^{+40}`, `F^{+40}F^{-40}`) AND strictly `0` geodesic light-cone violations (`max d_G <= t` for `t = 0..16`).
2. **`H084c_g6_causal_cone_separation`**: On `exp046_crystal` vs. `matched_bip_rrg4`:
   - `f_dmg_t3(crystal).ci_hi < f_dmg_t3(rrg4).ci_lo` AND `t_25(crystal).ci_lo > t_25(rrg4).ci_hi` at `N = 48`,
   - strictly smaller mean `f_dmg_t3` and strictly larger mean `t_25` on `exp046_crystal` than `matched_bip_rrg4` at `N = 36`,
   - `t_25(crystal, N=48).ci_lo > t_25(crystal, N=36).ci_hi`.
3. **`H084c_g7_loschmidt_echo`**: Across all `15` `exp046_crystal` graphs, exact unperturbed rewind has `max_exact_out_density == 0.0`, while a 1-bit flip at `t = 24` produces $\overline{H_{\mathrm{echo}}} \ge 0.35$ AND $\overline{\rho_{\mathrm{out}}} \ge 0.35$ at BOTH `N = 36` and `N = 48`.

---

## 4. Scope, Verification & Honest Stage-Credit Policy

- **No silent stage promotion**: Because Parts A, B, and C run on **frozen** `EXP-046` terminal substrates rather than a single simultaneous co-evolving spacetime + matter + reversible-causality rule, Stage 7 `REALITY` remains **`0/4`** and `METRIC`/`SCALE`/`TIME` caps remain unchanged (confirming substrate transfer without overclaiming unification).
- **Unit tests (`tests/test_exp047.py`, committed BEFORE primary data)**: exact un-permutation recovery (`F1 >= 0.97`, `rho_S >= 0.97` under random relabeling on a 36-vertex torus), exact general-degree Wolff & AF heat-bath detailed balance on a 5-vertex graph (`K_{2,3}` + triangle graph), and exact bijective bipartite CA reversibility + light-cone invariance.
- **Standalone zero-import verifier (`reports/verification/check_047.py`, committed BEFORE primary data)**: independently checks all `72` graph keys/adjacencies against `results/EXP-046/final_graphs.npz`, independently replays Part C CA reversibility + light-cone + echo on all `48` bipartite graphs, independently verifies Part B Wolff equilibration & observables on a deterministic subset of graphs across all 4 groups, and independently recomputes all bootstrap CIs and all 7 pre-registered sub-gates (`0` mismatches required).
- **Real-data visuals**: 4-panel editorial figure (`visualizations/figures/exp047_single_rule_unified_probes.png`), real-data 3D rotating causal wave GIF (`assets/exp047-single-rule-causal-wave.gif`) + HTML5 interactive viewer comparing an `EXP-046` `N = 48` compact crystal (`s5`: `torus-48-7-1`) vs. a matched bipartite RRG-4!
