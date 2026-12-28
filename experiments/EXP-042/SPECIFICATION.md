# EXP-042 Specification — Constant Single-Rule Multi-Size Closed Flat 2D Manifold Crystallization (`N = 36, 48`, `n = 12` Seeds) via Two-Regime Phase-0 Degree-4 Condensation & Damped 3-Wave Cyclic Warm Annealing

**Status**: `PRE-REGISTERED (FROZEN STRICTLY BEFORE CODE & PRIMARY DATA)`  
**Date**: 2026-12-28  
**Branch / Worktree**: `neon/exp042-phase0-cyclic-warm-n48` (`project-emergence-neon`)  
**Parent Experiments**: `EXP-040` (`f168093`: `10/16 = 62.5%` exact `N = 36` single-rule flat 2D manifolds across `5` `A01` classes; `0/16` at `N = 48` diagnosed by Role 6 as Phase-0 add/del starvation locking `7/16` runs at `|E| = 97` + Wave 3 peak `0.54` too cold for `N = 48` `>= 3`-switch dislocation loops; Role 6 from-scratch benchmark with `60k–100k` Phase 0 at `p_add_del = 0.50` + `3` warm waves at `90/10` crystallized `6/32 = 18.8%` fresh `N = 48` ER graphs across `4` distinct classes), `A01` (`658b5f2`: `1,048`-class intrinsic flat-surface classifier & exact `N = 36, 48` class calibration), `Cross-Model Audit #2` (`ff09fd3`: Astra's binding `SPACE: 2/4 -> 3/4` promotion rubric)  
**Target Ledger Stage**: Stage 2 `SPACE` — prospective multi-size finite coordinate-free flat 2D manifold crystallization targeting **`SPACE: 2/4 -> 3/4` (`13/28 -> 14/28`)** under Astra Audit #2 Section 3.3's binding promotion conditions  
**Seed Stream**: `np.random.SeedSequence([42042, 83])` (strictly disjoint from all prior experiments)  
**Compute & Output Budgets**: Wall-clock `<= 240 s`, total saved outputs `<= 15 MB`.

---

## 1. Exact Constant Single-Rule Hamiltonian (Zero Hard Constraints, Zero Square Counting, Zero Parameter Ramping)

On connected simple undirected graphs $G = (V, E)$ ($N \in \{36, 48\}$) coupled to a single spin field $S \in \{-1, +1\}^N$ ($q = 1$), we evaluate the exact constant Theorem 1 (`mathematics/proofs/cn2_ricci_flat_surface_theorem.md`, certified `[DERIVED]`) coordinate-free Hamiltonian:
$$H(S, G) = -J \sum_{\{i,j\} \in E(G)} S_i S_j + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^N (d_i - 4)^2 + \eta \sum_{u < v} \max\!\big(0,\; (A^2)_{uv} - 2\big)^2.$$
By Theorem 1 ($2\lambda > |J|, \gamma > 0, \eta > 0$), every connected state satisfies $H(S, G) \ge -2|J|N$ with equality **if and only if** the simple 4-cycle complex $\mathcal{K}(G)$ is a compact, connected, closed flat Euclidean $2$-manifold ($T^2$ or $K^2$) **AND** $S$ is a proper $2$-coloring of $G$. Zero hard degree-4 constraints, zero hard bipartition constraints, zero explicit square counting, zero coordinates, and zero Hamiltonian parameter ramping are used.

---

## 2. Exact Elementary Kernels & Two-Regime 34-Stage Schedule (`340,000` MC Steps/Job)

1. **Elementary Move Kernels (Exact Detailed Balance at Fixed $T$ and Fixed `p_add_del`)**:
   - Single-site spin updates: **uniform-site heat-bath** (`4` picks per graph step, `p_plus = 1 / (1 + exp(-2 J h / T))`) for $J < 0$; disabled for $J = 0$ (where spin columns record frozen initial spins).
   - Cluster spin updates: **exact antiferromagnetic Wolff** at `step_idx % 10 == 0` (`wolff_every = 10`) for $J < 0$; disabled for $J = 0$.
   - Graph moves: with stage-constant probability `p_add_del`, propose an exact-Hastings connected edge addition or non-bridge deletion (forced tree/clique boundary probabilities $p_{\mathrm{add}} = 1$ when $b = 0$, $p_{\mathrm{del}} = 1$ when $a = 0$, `0.50/0.50` otherwise); with probability `1 - p_add_del`, propose a symmetric connected 2-edge switch from uniform distinct edge pairs with uniform orientation choice (overlap/duplicate/disconnect treated as self-loops).
   - Initial state: paired rejection-sampled connected Erdős–Rényi graphs $G(N, p = 4/(N-1))$ + uniform random spins shared identically across both arms per `(N, seed)`, failing explicitly with `RuntimeError` after `1,000` misses (no silent stitching).
   - *Scope*: Each elementary move kernel obeys exact detailed balance at fixed $(T, p_{\mathrm{add\_del}})$; ordered composition preserves the stationary Boltzmann measure at fixed $T$, while time-varying annealing is finite-time optimization scored strictly on the **final terminal state at step `340,000` (`T = 0.04`)** (no early stopping, no best-of-trajectory selection).
2. **Two-Regime 34-Stage Schedule (`340,000` Total Steps/Job)**:
   - **Phase 0 — Degree-4 & Bipartition Condensation (`80,000` steps at `p_add_del = 0.50`, `40,000` add/del draws)**: `8` geometric stages from `T = 6.50` down to `T = 0.68` (`10,000` steps/stage), covering the `[0.85, 0.68]` degree-5 monopole annihilation window.
   - **Wave 1 (`90,000` steps at `p_add_del = 0.10`, `81,000` 2-switch draws)**: `[0.84, 0.74, 0.64, 0.54, 0.44, 0.36, 0.28, 0.18, 0.10]` (`10,000` steps/stage).
   - **Wave 2 (`90,000` steps at `p_add_del = 0.10`, `81,000` 2-switch draws)**: `[0.78, 0.68, 0.58, 0.48, 0.40, 0.32, 0.24, 0.16, 0.08]` (`10,000` steps/stage).
   - **Wave 3 (`80,000` steps at `p_add_del = 0.10`, `72,000` 2-switch draws)**: `[0.58, 0.50, 0.42, 0.36, 0.30, 0.22, 0.12, 0.04]` (`10,000` steps/stage).
   - Total: `34` stages, **`340,000` MC steps/job** (`274,000` 2-switch draws + `66,000` add/del draws).

---

## 3. Experimental Arms (`2` Arms x `2` Sizes x `12` Fresh Paired Seeds = `48` Runs)

1. **`phase0_cyclic_eta05`** *(Primary Single-Rule Arm)*: $J = -3.00,\; \gamma = 16.0,\; \lambda = 7.5,\; \eta = 0.50$ (constant throughout all `340,000` steps, heat-bath + AF Wolff `wolff_every = 10`).
2. **`no_spin_phase0_null`** *(Zero-Spin Causal Ablation)*: $J = 0.00,\; \gamma = 16.0,\; \lambda = 7.5,\; \eta = 0.50$ (identical `340,000`-step two-regime schedule & paired initial graphs/spins per `(N, seed)`, no spin updates).

---

## 4. Pre-Registered Hypotheses & Pass/Fail Gates (`H081a`, `H081b`, `H081c`)

All metrics are computed strictly on the **final terminal state** at step `340,000` (`T = 0.04`), with `2,000`-resample bootstrap 95% CIs on continuous metrics, exact Clopper–Pearson 95% CIs on binary counts, exact HiGHS MILP min-bisection certificates, and `100%` `48/48` integer-LP & opposite-pair 2-manifold verification.

### `H081a` (`H081a_g1_single_rule_multi_size_crystallization`)
Passes **if and only if ALL** conditions hold simultaneously:
1. **Multi-size exact flat 2D manifold crystallization in `phase0_cyclic_eta05`**:
   - At `N = 36`: `perfect_flat_surface_count >= 5` out of `12` (`>= 41.7%`),
   - At `N = 48`: `perfect_flat_surface_count >= 3` out of `12` (`>= 25.0%`),
   where `perfect_flat_surface` requires `spin_blind_flat_surface == True` AND `odd_cycle_free == True` AND `|H + 2|J|N| < 1e-9`.
2. **Spontaneous bipartition & degree-4 regularity in `phase0_cyclic_eta05`** at BOTH `N = 36` and `N = 48`:
   - `bipartite_count >= 10/12`, `zero_mag_count >= 10/12`, and `mean_deg.mean in [3.98, 4.02]` (joint `bipartite & zero_mag & deg4` count also reported).
3. **Deep exact Ricci flatness & 2-square purity in `phase0_cyclic_eta05`**:
   - At `N = 36`: `rms_kappa.mean <= 0.060`, `frac_flat_edges.mean >= 0.90`, `frac_edges_in_2sq.mean >= 0.88`, `frac_edges_in_gt2_sq.mean <= 0.06`.
   - At `N = 48`: `rms_kappa.mean <= 0.080`, `frac_flat_edges.mean >= 0.86`, `frac_edges_in_2sq.mean >= 0.84`, `frac_edges_in_gt2_sq.mean <= 0.08`.
4. **Zero-spin null failure (`no_spin_phase0_null`)**:
   - `bipartite_count == 0/12` AND `perfect_flat_surface_count == 0/12` at BOTH `N = 36` and `N = 48`.

### `H081b` (`H081b_g2_non_pinched_2d_geometry_and_milp_cut`)
Passes **if and only if ALL** conditions hold simultaneously in `phase0_cyclic_eta05`:
1. **Strict non-pinched 3-connectivity & exact HiGHS MILP min-bisection certificate**:
   - `n_3connected == 12/12`, `all_bal_cut_certified_3c == True`, AND `min_bal_cut_dual_lb_3c >= 8` at BOTH `N = 36` and `N = 48`.
2. **Size-growing A01-calibrated 2D spatial extension**:
   - `mean_dist.ci_lo(48) > mean_dist.ci_hi(36)`,
   - `dist_ratio_bip_3c.mean >= 1.08` at `N = 36` AND `>= 1.12` at `N = 48` (with conditional denominators published).
3. **Anti-1D / anti-tube late-time spectral dimension & discrete Urysohn 1-width at `N = 48`**:
   - `d_s_loc_15.mean >= 1.72` (vs `0.99` for $C_{24}[2K_1]$ and `1.83` for $C_6 \square C_8$),
   - `reeb_1width.mean >= 5.50` (vs `4.0` for $C_{24}[2K_1]$).

### `H081c` (`H081c_astra_spin_blind_advantage` — Astra Audit #2 Non-Circularity Safeguard)
Evaluated using `spin_blind_flat_surface` (connected, `frac_deg4 == 1.0`, `max_abs_kappa == 0` exact integer numerator `0`, `max_cn <= 2`, strict closed flat 2-manifold $\chi = 0$, every edge in `2` simple 4-cycles, every vertex link $C_4$ — **ZERO spin, energy, or bipartition filter**):
- Passes **if and only if** the paired mean advantage of `phase0_cyclic_eta05` over `no_spin_phase0_null` on `spin_blind_flat_surface` is **strictly positive (`> 0`) at BOTH `N = 36` AND `N = 48`** (exact discordant counts `(n10, n01)`, exact one-sided paired sign-test $p$-values, and exact Clopper–Pearson 95% CIs reported).

---

## 5. Binding Stage 2 `SPACE` Promotion Criterion & Deliverables

Per Astra Cross-Model Audit #2 Section 3.3, Stage 2 `SPACE` advances **`2/4 -> 3/4` (`13/28 -> 14/28`)** for finite coordinate-free closed flat 2D manifold production (with soft valence prior and hard connectivity; reserving thermodynamic selection, thin-family exclusion, and larger-$N$ scaling) **if and only if** `H081a`, `H081b`, AND `H081c` ALL pass on fresh terminal states, `reports/verification/check_042.py` passes with `0` mismatches across all `48/48` graphs, and an independent Role 6 audit verifies all certificates, `A01` Deck classifications, and bit-exact visuals with zero defects.

- **Unit tests** (`tests/test_exp042.py`, committed before primary data): exact 34-stage schedule lock (`80k @ 0.50` + `260k @ 0.10`), independent `N = 5` `728`-graph $K_{2,3}$ `eta`-sensitive Boltzmann test at BOTH `p_add_del = 0.50` AND `p_add_del = 0.10` (`wolff_every = 10`), and Astra 36-vertex MILP bisection regression lock.
- **Complete `48/48` zero-import standalone verifier** (`reports/verification/check_042.py`): exact `2 x 2 x 12 = 48` key set, integer primal/dual HiGHS LP on all `48/48` graphs, independent status-aware HiGHS MILP bisection (`max_workers = 4`), independent opposite-pair 4-cycle + oriented boundary kernel 2-manifold check on all positives and negatives, and independent seeded bootstrap + 3-gate replay.
- **Visuals**: 4-panel figure (`visualizations/figures/exp042_phase0_cyclic_warm_n48.png`), real-data 3D rotating GIF (`assets/exp042-phase0-cyclic-warm-n48.gif`), and interactive HTML5 viewer (`visualizations/interactive/exp042_phase0_cyclic_warm_live.html`).
