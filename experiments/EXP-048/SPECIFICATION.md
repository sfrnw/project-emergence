# EXP-048 Specification — Burgers-Sector-Resetting Multi-Size Crystallization Scaling to `N = 64` & Matched `J = 0` Linear Edge-Reward (`-3|E|`) Causal Control (`N = 48, 64`; `n = 12` Paired Seeds)

**Status**: `PRE-REGISTERED (FROZEN STRICTLY BEFORE CODE & PRIMARY DATA)`  
**Date**: 2026-12-28  
**Branch / Worktree**: `neon/exp048-n64-scaling-and-edge-reward-ablation` (`project-emergence-neon`)  
**Parent Experiments**: `EXP-046` (`d6ac539`, `3/3` gates `H083a/b/c [OBSERVED]`, Role 6 certified **Stage 2 `SPACE: 2/4 -> 3/4`**, `8/12` `N = 36` + `7/12` `N = 48` exact flat surfaces vs `0/24` zero-spin null, `0/15` thin), `A01` (`658b5f2`), `Cross-Model Audit #2` (`ff09fd3`)  
**Target Ledger Stage**: Stage 2 `SPACE` — prospective single-rule scaling to **`N = 64`** (where `A01`'s thin bipartite bin is non-empty: `15` compact classes with $L_{\mathrm{sys}} \in \{8, 10\}$ + `2` thin classes with $L_{\mathrm{sys}} = 6$) AND decisive causal isolation against a **matched `J = 0` linear edge-reward `-3|E|` control** (`SPACE` stays conservatively at **`3/4` (`14/28`)** regardless of outcome, reserving equilibrium selection, valence-prior/connectivity removal, asymptotic thin-family mass, and rival cross-model audit for `SPACE: 4/4`).  
**Seed Stream**: `np.random.SeedSequence([48048, 101])` (strictly disjoint from all prior experiments `EXP-001e..046` and all calibration diagnostics `[99048, 1..10]`).  
**Compute & Output Budgets**: Wall-clock `<= 240 s`, total saved outputs `<= 15 MB`.

---

## 1. Exact Constant Single-Rule Hamiltonian & Matched Edge-Reward Causal Control

On connected simple undirected graphs $G = (V, E)$ ($N \in \{48, 64\}$) coupled to a single spin field $S \in \{-1, +1\}^N$ ($q = 1$), we compare two constant coordinate-free Hamiltonians (ZERO hard degree-4 constraints, ZERO hard bipartition constraints, ZERO explicit square counting, ZERO coordinates, ZERO parameter ramping):

$$H(S, G) = -J \sum_{\{i,j\} \in E(G)} S_i S_j - \mu |E(G)| + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^N (d_i - 4)^2 + \eta \sum_{u < v} \max\!\big(0,\; (A^2)_{uv} - 2\big)^2.$$

1. **Primary Arm (`local_zsw_b8w_eta20`)**:
   $$J = -3.00,\quad \mu = 0.00,\quad \gamma = 10.0,\quad \lambda = 7.5,\quad \eta = 2.00.$$
   Identical constant Theorem 1 Hamiltonian (`mathematics/proofs/cn2_ricci_flat_surface_theorem.md`, certified `[DERIVED]`) as `EXP-044` and `EXP-046` ($2\lambda = 15 > |J| = 3,\; \gamma > 0,\; \eta > 0$). Ground-state minimum is $H^* = -2|J|N = -6N$ achieved **if and only if** $\mathcal{K}(G)$ is a compact connected closed flat Euclidean 2-manifold ($T^2$ or $K^2$) AND $S$ is a proper 2-coloring of $G$.
2. **Matched Linear Edge-Reward Causal Control (`edge_reward_j0_ctrl`)**:
   $$J = 0.00,\quad \mu = 3.00,\quad \gamma = 10.0,\quad \lambda = 7.5,\quad \eta = 2.00.$$
   Directly answers Cross-Model Audit #2 Section 3.3 and Role 6's `EXP-046` Section 8.2 reservation: replaces the antiferromagnetic spin coupling $-J \sum S_i S_j$ with an **exact matched linear edge reward $-\mu |E| = -3|E|$** and **disables all spin updates**. Every 4-regular flat 2-manifold (BOTH bipartite and non-bipartite!) has the **exact same ground-state energy** $H_{\mathrm{edge}}^* = -3(2N) = -6N$ and the exact same edge-addition slope $-3$ per edge as perfectly staggered AF spins, **without** any spin-mediated odd-cycle frustration penalty.

---

## 2. Exact-Detailed-Balance 3-Move Kernel & 66-Stage Burgers-Resetting Glide Schedule (`2,016,000` MC Steps/Job)

### 2.1 Elementary Move Kernels (Exact Detailed Balance + Exact Equal-Degree Birkhoff Fast Path)
- **Exact $\alpha = 1/2$ Ollivier–Ricci curvature**: Computed identically to `EXP-046` (`_exact_orc_edge_int_mcf`), accelerated on equal-degree edges $d_u = d_v \le 4$ by the exact zero-allocation Birkhoff–von Neumann reduction over $L' = N(u) \setminus (N(v) \cup \{v\})$ and $R' = N(v) \setminus (N(u) \cup \{u\})$ ($|L'| = |R'| = k \le 3$, at most $3! = 6$ permutations, since $d(x, y) \le 3 = d(x, v) + d(u, y) - d(u, v)$ holds identically on every simple graph). Verified to **`0.0` exact difference** against full integer MCF and HiGHS LP in `tests/test_exp048.py`.
- **Single-site spin updates**: Uniform-site heat-bath (`4` picks/step) for $J < 0$; disabled for $J = 0$.
- **Cluster spin updates**: Exact antiferromagnetic Wolff at `step_idx % 80 == 0` (`wolff_every = 80`) for $J < 0$; disabled for $J = 0$.
- **Graph move 1 (`p_add_del`)**: Exact-Hastings connected edge addition ($\Delta H_{\mathrm{edge}} = -\mu$) / non-bridge deletion ($\Delta H_{\mathrm{edge}} = +\mu$) with exact boundary probabilities ($p_{\mathrm{add}} = 1$ when $b = 0$, $p_{\mathrm{del}} = 1$ when $a = 0$, `0.50/0.50` otherwise).
- **Graph move 2 (`p_local_sw`)**: Exact-symmetric coordinate-free local $z$-bridged 2-edge switch ($Q(G \to G') \equiv Q(G' \to G)$ identically on every simple graph; edge count $|E|$ invariant so $\Delta H_{\mathrm{edge}} = 0$).
- **Graph move 3 (`p_global_sw = 1 - p_add_del - p_local_sw`)**: Symmetric connected global 2-edge switch (edge count $|E|$ invariant so $\Delta H_{\mathrm{edge}} = 0$).
- **Initial state**: Paired rejection-sampled connected Erdős–Rényi graphs $G(N, p = 4/(N-1))$ + uniform random spins shared identically across both arms per `(N, seed)`, failing explicitly with `RuntimeError` after `1,000` misses.
- *Scope*: Each elementary move kernel obeys exact detailed balance at fixed $(T, p_{\mathrm{add\_del}}, p_{\mathrm{local}}, p_{\mathrm{global}})$; the 66-stage schedule is finite-time optimization scored strictly on the **final terminal state at step `2,016,000` (`T = 0.04`)** (zero early stopping, zero best-of-trajectory selection).

### 2.2 66-Stage Burgers-Sector-Resetting Glide Schedule (`2,016,000` Total MC Steps/Job)
Motivated by the calibration discovery (`[99048, 5..10]`) of an isolated $6$-cycle topological dislocation ($\gamma \sum \kappa^2 = 3.75$, four `dH = 0.0` local glide moves) that is topologically locked in nonzero-Burgers sectors below $T \approx 0.50$, while perfect crystals ($H = -6N$) remain nucleatively stable below $T \approx 0.68$:
- **Phase 0 (`7` stages $\times$ `14,000` = `98,000` steps, `(p_add_del, p_local_sw, p_global_sw) = (0.50, 0.35, 0.15)`)**:
  `T = [4.50, 2.00, 1.25, 1.00, 0.84, 0.70, 0.56]`
- **Waves 1–8 (`8` waves $\times$ `7` stages = `56` stages, `1,888,000` steps)** with wave peaks `peaks = [0.68, 0.65, 0.62, 0.60, 0.58, 0.56, 0.54, 0.50]`:
  - `w{i}_h1`: `T = hi`, `18,000` steps, `(0.02, 0.88, 0.10)` *(sector-resetting hot pulse)*
  - `w{i}_h2`: `T = round(hi * 0.86, 3)`, `18,000` steps, `(0.01, 0.92, 0.07)` *(warm transition)*
  - `w{i}_g1..g5`: `T = [0.46, 0.41, 0.36, 0.31, 0.26]`, `40,000` steps each, `(0.005, 0.960, 0.035)` *(200k-step sub-melting dislocation-glide descent)*
- **Terminal Quench (`3` stages $\times$ `10,000` = `30,000` steps, `(0.002, 0.968, 0.030)`)**:
  `T = [0.18, 0.10, 0.04]`
- **Total**: `66` stages, **`2,016,000` MC steps/job**.

---

## 3. Experimental Arms (`2` Arms x `2` Sizes x `12` Fresh Paired Seeds = `48` Runs)

1. **`local_zsw_b8w_eta20`** *(Primary Single-Rule Arm)*: $J = -3.00,\; \mu = 0.00,\; \gamma = 10.0,\; \lambda = 7.5,\; \eta = 2.00$ (`spin_picks = 4, wolff_every = 80`).
2. **`edge_reward_j0_ctrl`** *(Matched Linear Edge-Reward Causal Control)*: $J = 0.00,\; \mu = 3.00,\; \gamma = 10.0,\; \lambda = 7.5,\; \eta = 2.00$ (identical `2,016,000`-step 3-move schedule & paired initial graphs/spins per `(N, seed)`, zero spin updates).

---

## 4. Pre-Registered Hypotheses & Pass/Fail Gates (`H084a`, `H084b`, `H084c`)

All metrics are computed strictly on the **final terminal state** at step `2,016,000` (`T = 0.04`), with `2,000`-resample bootstrap 95% CIs on continuous metrics, exact Clopper–Pearson 95% CIs on binary counts, exact HiGHS MILP min-bisection certificates, exact `A01` Deck classification (`research/astra/A01/surface.py:classify()`), and `100%` `48/48` integer-LP & opposite-pair 2-manifold standalone verification.

### `H084a` (`H084a_g1_n64_single_rule_crystallization_and_edge_reward_null`)
Passes **if and only if ALL** conditions hold simultaneously:
1. **Multi-size exact flat 2D manifold crystallization in `local_zsw_b8w_eta20`**:
   - At `N = 48`: **`perfect_flat_surface_count >= 5`** out of `12` (`>= 41.7%`),
   - At `N = 64`: **`perfect_flat_surface_count >= 3`** out of `12` (`>= 25.0%`) **AND** **`compact_crystal_count >= 2`** (`A01` Deck `shape == "compact"`, i.e., homological systole $L_{\mathrm{sys}} \ge 8$, guarding explicitly against thin-only collapse where `A01`'s thin bin is non-empty!),
   where `perfect_flat_surface` requires `spin_blind_flat_surface == True` AND `odd_cycle_free == True` AND `|H + 6N| < 1e-9`.
2. **Spontaneous bipartition & degree-4 regularity in `local_zsw_b8w_eta20`** at BOTH `N = 48` and `N = 64`:
   - `bipartite_count >= 10/12`, `zero_mag_count >= 10/12`, and `mean_deg.mean in [3.98, 4.02]`.
3. **Deep exact Ricci flatness & 2-square purity in `local_zsw_b8w_eta20`**:
   - At `N = 48`: `rms_kappa.mean <= 0.065`, `frac_flat_edges.mean >= 0.90`, `frac_edges_in_2sq.mean >= 0.88`, `frac_edges_in_gt2_sq.mean <= 0.06`.
   - At `N = 64`: `rms_kappa.mean <= 0.080`, `frac_flat_edges.mean >= 0.88`, `frac_edges_in_2sq.mean >= 0.86`, `frac_edges_in_gt2_sq.mean <= 0.07`.
4. **Matched `-3|E|` linear edge-reward causal control failure (`edge_reward_j0_ctrl`)**:
   - `bipartite_count == 0/12` AND `perfect_flat_surface_count == 0/12` AND `spin_blind_flat_surface_count == 0/12` at BOTH `N = 48` and `N = 64`.

### `H084b` (`H084b_g2_non_pinched_n64_2d_geometry_and_milp_cut`)
Passes **if and only if ALL** conditions hold simultaneously in `local_zsw_b8w_eta20`:
1. **Strict non-pinched 3-connectivity & exact HiGHS MILP min-bisection certificate**:
   - `n_3connected == 12/12` AND `all_bal_cut_certified_3c == True` at BOTH `N = 48` and `N = 64`,
   - `min_bal_cut_dual_lb_3c >= 8` at `N = 48` AND **`min_bal_cut_dual_lb_3c >= 10`** at `N = 64`.
2. **Size-growing 2D spatial extension (`N = 48 -> 64`)**:
   - `mean_dist.ci_lo(64) > mean_dist.ci_hi(48)`,
   - `dist_ratio_bip_3c.mean >= 1.12` at `N = 48` AND `>= 1.18` at `N = 64`.
3. **Anti-1D / anti-tube 2D intrinsic geometry at `N = 64`** (exact reference values: $C_8 \square C_8$ `d_s_loc_15 = 1.993, rw = 8`; `diagonal-8-8-0` `d_s_loc_15 = 1.901, rw = 8`; `torus-64-15-1` `d_s_loc_15 = 1.797, rw = 8`; `torus-64-5-1` thin `d_s_loc_15 = 1.604, rw = 8`; 1D tube $C_{32}[2K_1]$ `d_s_loc_15 = 0.988, rw = 4`):
   - `d_s_loc_15.mean >= 1.78` at `N = 64`,
   - `reeb_1width.mean >= 6.50` at `N = 64`.

### `H084c` (`H084c_spin_blind_advantage_over_matched_edge_reward` — Non-Circular Causal Safeguard)
Evaluated strictly using `spin_blind_flat_surface` (**ZERO spin, energy, or bipartition filter**):
- Passes **if and only if** the paired mean advantage of `local_zsw_b8w_eta20` over matched `edge_reward_j0_ctrl` (`J = 0, mu = 3.0`) on `spin_blind_flat_surface` is **strictly positive (`> 0`) at BOTH `N = 48` AND `N = 64`**, AND the exact one-sided paired sign-test satisfies `p < 0.05` at `N = 48` AND pooled `p < 0.005` (exact discordant counts `(n10, n01)`, exact one-sided sign-test $p$-values at each size & pooled, and exact Clopper–Pearson 95% CIs reported).

---

## 5. Ledger Policy, Unit Tests, Standalone Verifier & Visual Deliverables

- **Ledger Policy**: Conservative — Stage 2 `SPACE` remains **`3/4` (`14/28`)** regardless of outcome (`SPACE: 4/4` explicitly reserves equilibrium selection vs finite-time annealing, valence-prior/hard-connectivity removal, asymptotic thin-family mass, and rival cross-model audit).
- **Unit tests** (`tests/test_exp048.py`, committed strictly before primary data):
  1. Exact 66-stage (`2,016,000`-step) Burgers-resetting schedule lock.
  2. Exact `0.0` agreement of our equal-degree Birkhoff ORC fast path against full integer MCF and HiGHS LP across 50 diverse graphs (`N = 5..64`, mixed degrees and 4-regular).
  3. Exact `N = 5` `728`-graph ($K_{2,3}$-inclusive) Boltzmann marginal convergence for BOTH **`J = -3.0, mu = 0.0`** (at `wolff_every = 80`) AND **`J = 0.0, mu = 3.0`** (the matched `-3|E|` linear edge-reward arm!) across both `(0.50, 0.35, 0.15)` and `(0.005, 0.960, 0.035)` move mixes.
  4. Astra 36-vertex MILP min-bisection counterexample regression lock (`exact_cut = dual_lb = 6 < 8`).
- **Complete `48/48` zero-import standalone verifier** (`reports/verification/check_048.py`): exact `2 x 2 x 12 = 48` key set, exact integer primal/dual HiGHS LP on all `48/48` graphs, independent status-aware HiGHS MILP min-bisection (`threshold = 8` at `N = 48`, `10` at `N = 64`), independent opposite-pair 4-cycle + oriented boundary kernel 2-manifold check + `A01` Deck classification cross-check on all `48/48` graphs, and independent seeded bootstrap + 3-gate replay.
- **Visuals**: 4-panel figure (`visualizations/figures/exp048_n64_burgers_scaling.png`), real-data 3D rotating `N = 64` GIF (`assets/exp048-n64-burgers-scaling.gif`), and interactive HTML5 viewer (`visualizations/interactive/exp048_n64_burgers_scaling_live.html`) bit-verified against archived runs.
