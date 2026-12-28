# EXP-050 Specification — Unconstrained-Topology (Zero Hard Connectivity) Multi-Size Flat 2D Manifold Crystallization (`N = 48, 64`; `n = 12` Paired Unconstrained ER Seeds)

**Status**: `PRE-REGISTERED (FROZEN STRICTLY BEFORE CODE & PRIMARY DATA)`  
**Date**: 2026-12-28  
**Branch / Worktree**: `neon/exp050-free-topology-n64-crystallization` (`project-emergence-neon`)  
**Parent Experiments**: `EXP-048` (`c0f8487`, `H084a/c [OBSERVED]`, `H084b [REFUTED]` strictly on a bipartite-layer bug in `compute_reeb_1width`; `11/12` `N = 48` + first prospective `3/12` compact `L = 8` `N = 64` flat surfaces vs `0/24` matched `-3|E|` control, `p = 6.104e-5`), `EXP-046` (`d6ac539`, Stage 2 `SPACE: 3/4`), `A01` (`658b5f2`)  
**Target Frontier**: Eliminate **hard global graph connectivity** completely (`0` Tarjan bridge DFS, `0` `_is_connected` BFS rejections, starting from **completely unconstrained possibly-disconnected ER graphs**) under the exact same constant Theorem 1 Hamiltonian (`J = -3.00, gamma = 10.0, lam = 7.5, eta = 2.00`), while curing `EXP-048`'s `|E| = 129` interstitial trap and `compute_reeb_1width` bug (Stage 2 `SPACE` stays conservatively at **`3/4` (`14/28`)**, reserving equilibrium selection, valence-prior removal, asymptotic thin-family mass, and rival cross-model audit for `SPACE: 4/4`).  
**Seed Stream**: `np.random.SeedSequence([50050, 107])` (strictly disjoint from all prior experiments `EXP-001e..048` and all calibration runs `[99050, 1..3]`).  
**Compute & Output Budgets**: Wall-clock `<= 240 s`, total saved outputs `<= 15 MB`.

---

## 1. Exact Constant Single-Rule Hamiltonian on Unconstrained Simple Graphs $\mathcal{G}_N$

On **ALL** simple undirected graphs $G = (V, E) \in \mathcal{G}_N$ (**connected OR disconnected — ZERO global connectivity constraint!**) with $N \in \{48, 64\}$ coupled to a single spin field $S \in \{-1, +1\}^N$ ($q = 1$), we evaluate:

$$H(S, G) = -J \sum_{\{i,j\} \in E(G)} S_i S_j - \mu |E(G)| + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^N (d_i - 4)^2 + \eta \sum_{u < v} \max\!\big(0,\; (A^2)_{uv} - 2\big)^2.$$

1. **Primary Arm (`free_conn_b8w_eta20`)**: $J = -3.00,\; \mu = 0.00,\; \gamma = 10.0,\; \lambda = 7.5,\; \eta = 2.00$ (identical constant Theorem 1 Hamiltonian as `EXP-044`/`046`/`048`; zero hard connectivity, zero hard degree-4, zero hard bipartition, zero square counting, zero coordinates, zero parameter ramping). Note that on $\mathcal{G}_N$, any disjoint union of closed flat 2-manifolds (e.g., two $N = 24$ or $N = 32$ tori) has exact ground-state energy $H = -6N$ degenerate with a single connected $N$-vertex manifold, so single-component crystallization is a genuine non-trivial dynamical test.
2. **Unconstrained Matched Linear Edge-Reward Causal Control (`free_conn_edge_ctrl`)**: $J = 0.00,\; \mu = 3.00,\; \gamma = 10.0,\; \lambda = 7.5,\; \eta = 2.00$ (exact matched `-3|E|` slope & `-6N` ground-state energy across all connected/disconnected bipartite & non-bipartite flat surfaces, zero spin updates, identical unconstrained move kernel & paired initial graphs).

---

## 2. Unconstrained Exact-Detailed-Balance 3-Move Kernel & 67-Stage Monotonic Schedule (`2,066,000` MC Steps/Job)

### 2.1 Elementary Move Kernels (ZERO Global Connectivity Oracle; Exact Detailed Balance on ALL $2^{\binom{N}{2}}$ Simple Graphs)
- **Exact $\alpha = 1/2$ Ollivier–Ricci curvature**: Exact equal-degree Birkhoff–von Neumann fast path ($1 \le d_u = d_v \le 4$) + exact integer MCF fallback; well-defined identically on disconnected graphs because every edge $(x, y) \in E$ has $d_x, d_y \ge 1$ and all $a \in N(x), b \in N(y)$ lie in the same connected component at distance $\le 3$.
- **Single-site & cluster spin updates**: Uniform-site heat-bath (`4` picks/step) + AF Wolff (`wolff_every = 80`, exact on disconnected components) for $J < 0$; disabled for $J = 0$.
- **Graph move 1 (`p_add_del`)**: Unconstrained balanced `50/50` edge addition (uniform non-edge, `1/a`) / edge deletion (uniform existing edge, `1/m`) with exact $O(1)$ Hastings factor $\log\frac{p_{\mathrm{del}}' a}{p_{\mathrm{add}} m'}$ (forced boundary $p_{\mathrm{add}} = 1$ at $m = 0$, $p_{\mathrm{del}} = 1$ at $a = 0$). **ZERO Tarjan bridge DFS, ZERO connectivity check.**
- **Graph move 2 (`p_local_sw`)**: Unconstrained exact-symmetric coordinate-free local $z$-bridged 2-edge switch ($Q(G \to G') \equiv Q(G' \to G)$ on all of $\mathcal{G}_N$; **ZERO connectivity check**).
- **Graph move 3 (`p_global_sw = 1 - p_add_del - p_local_sw`)**: Unconstrained symmetric global 2-edge switch (**ZERO connectivity check**).
- **Initial state**: Paired **unconstrained** Erdős–Rényi graphs $G(N, p = 4/(N-1))$ (**NO connected rejection sampling — disconnected starts are explicitly kept!**) + uniform random spins shared identically across both arms per `(N, seed)`.

### 2.2 67-Stage Monotonic Burgers-Resetting Glide Schedule (`2,066,000` Total MC Steps/Job)
- **Cured Phase 0 (`8` stages, `148,000` steps, `(p_add_del, p_local_sw, p_global_sw) = (0.55, 0.30, 0.15)`)**:
  `[(4.50, 10000), (2.00, 12000), (1.35, 22000), (1.10, 24000), (0.92, 24000), (0.78, 22000), (0.66, 18000), (0.56, 16000)]`
- **Waves 1–8 (`8` waves $\times$ `7` stages = `56` stages, `1,888,000` steps)** with `peaks = [0.68, 0.65, 0.62, 0.60, 0.58, 0.56, 0.54, 0.50]`:
  - `w{i}_h1`: `T = hi`, `18,000` steps, `(0.02, 0.88, 0.10)`
  - `w{i}_h2`: `T = max(0.46, round(hi * 0.86, 3))`, `18,000` steps, `(0.01, 0.92, 0.07)` *(strictly monotonic into `g1 = 0.46`, eliminating `EXP-048`'s `w8_h2 = 0.43 -> 0.46` step-up)*
  - `w{i}_g1..g5`: `T = [0.46, 0.41, 0.36, 0.31, 0.26]`, `40,000` steps each, `(0.005, 0.960, 0.035)`
- **Terminal Quench (`3` stages $\times$ `10,000` = `30,000` steps, `(0.002, 0.968, 0.030)`)**:
  `T = [0.18, 0.10, 0.04]`
- **Total**: `67` stages, **`2,066,000` MC steps/job**, scored strictly on the final terminal state at step `2,066,000` (`T = 0.04`).

---

## 3. Experimental Arms (`2` Arms x `2` Sizes x `12` Fresh Paired Unconstrained ER Seeds = `48` Runs)

1. **`free_conn_b8w_eta20`**: $J = -3.00,\; \mu = 0.00,\; \gamma = 10.0,\; \lambda = 7.5,\; \eta = 2.00$, unconstrained topology.
2. **`free_conn_edge_ctrl`**: $J = 0.00,\; \mu = 3.00,\; \gamma = 10.0,\; \lambda = 7.5,\; \eta = 2.00$, unconstrained topology, zero spin updates.

---

## 4. Pre-Registered Hypotheses & Pass/Fail Gates (`H086a`, `H086b`, `H086c`)

### `H086a` (`H086a_g1_free_topology_multi_size_crystallization`)
Passes **if and only if ALL** hold simultaneously:
1. **Spontaneous global self-connectivity (with zero connectivity guard)**:
   - `single_component_count == 12/12` (`lcc_frac == 1.0`) in `free_conn_b8w_eta20` at BOTH `N = 48` and `N = 64`.
2. **Multi-size exact flat 2D manifold crystallization in `free_conn_b8w_eta20`**:
   - At `N = 48`: **`perfect_flat_surface_count >= 7/12`** (`>= 58.3%`),
   - At `N = 64`: **`perfect_flat_surface_count >= 3/12`** (`>= 25.0%`) **AND** **`compact_crystal_count >= 2`** (`A01` Deck `shape == "compact"`, $L_{\mathrm{sys}} \ge 8$).
3. **Spontaneous bipartition, zero magnetization & cured degree-4 regularity** in `free_conn_b8w_eta20` at BOTH `N = 48` and `N = 64`:
   - `bipartite_count == 12/12`, `zero_mag_count == 12/12`, `deg4_exact_count >= 11/12`, `mean_deg.mean in [3.99, 4.01]`.
4. **Deep exact Ricci flatness & 2-square purity** in `free_conn_b8w_eta20`:
   - At `N = 48`: `rms_kappa.mean <= 0.055`, `frac_flat_edges.mean >= 0.92`, `frac_edges_in_2sq.mean >= 0.90`, `frac_edges_in_gt2_sq.mean <= 0.05`.
   - At `N = 64`: `rms_kappa.mean <= 0.075`, `frac_flat_edges.mean >= 0.89`, `frac_edges_in_2sq.mean >= 0.87`, `frac_edges_in_gt2_sq.mean <= 0.06`.
5. **Unconstrained matched `-3|E|` control failure (`free_conn_edge_ctrl`)**:
   - `bipartite_count == 0/12` AND `perfect_flat_surface_count == 0/12` AND `spin_blind_flat_surface_count == 0/12` at BOTH `N = 48` and `N = 64`.

### `H086b` (`H086b_g2_free_topology_non_pinched_2d_geometry_and_exact_reeb`)
Passes **if and only if ALL** hold simultaneously in `free_conn_b8w_eta20`:
1. **Strict non-pinched 3-connectivity & exact HiGHS MILP min-bisection certificate**:
   - `n_3connected == 12/12` AND `all_bal_cut_certified_3c == True` at BOTH `N = 48` and `N = 64`,
   - `min_bal_cut_dual_lb_3c >= 8` at `N = 48` AND **`>= 10`** at `N = 64`.
2. **Size-growing 2D spatial extension (`N = 48 -> 64`)**:
   - `mean_dist.ci_lo(64) > mean_dist.ci_hi(48)`,
   - `dist_ratio_bip_3c.mean >= 1.12` at `N = 48` AND `>= 1.18` at `N = 64`.
3. **Exact anti-1D / anti-tube intrinsic 2D geometry (using unit-test-locked exact `EXP-046` distance-`<= 2` layer-component diameter `compute_reeb_1width`)**:
   - `d_s_loc_15.mean >= 1.78` at `N = 64`,
   - `reeb_1width.mean >= 5.50` at `N = 48` AND **`>= 6.00`** at `N = 64` (vs `4.00` for $C_{32}[2K_1]$ 1D tube).

### `H086c` (`H086c_spin_blind_advantage_under_free_topology`)
Evaluated strictly on `spin_blind_flat_surface` (zero spin/energy/bipartition filter):
- Strictly positive paired mean advantage of `free_conn_b8w_eta20` over `free_conn_edge_ctrl` at BOTH `N = 48` AND `N = 64`, with exact one-sided paired sign-test `p < 0.01` at `N = 48` AND pooled `p < 0.001`.

---

## 5. Ledger Policy, Unit Tests, Complete Verifier & Visuals

- **Ledger Policy**: Conservative — Stage 2 `SPACE` remains **`3/4` (`14/28`)** regardless of outcome.
- **Unit tests** (`tests/test_exp050.py`, committed strictly before primary data):
  1. Exact 67-stage (`2,066,000`-step) monotonic schedule lock (asserting zero temperature step-ups inside any wave!).
  2. Exact `compute_reeb_1width` regression lock: `C_8 x C_8 == 8`, `C_6 x C_8 == 6`, `C_32[2K_1] == 4`, `C_24[2K_1] == 4`, confirming bipartite layers work identically to `EXP-046`.
  3. Exact `N = 5` **ALL-1,024-GRAPH** (728 connected + **296 disconnected** graphs!) Boltzmann marginal verification for the unconstrained 3-move kernel across BOTH `J = -0.80, mu = 0.0` (`wolff_every = 80`) AND `J = 0.0, mu = 0.80` (`wolff_every = 0`) at BOTH `(0.55, 0.30, 0.15)` and `(0.005, 0.960, 0.035)` — verifying exact `E[|E|]`, `E[sum_cong]`, AND **`P(connected)`** against exact enumeration over all `1,024` graphs!
  4. Astra 36-vertex MILP min-bisection counterexample regression lock (`exact_cut = dual_lb = 6 < 8`).
- **Complete `48/48` zero-import standalone verifier** (`reports/verification/check_050.py`): Independently verifies ALL `48/48` graphs on HiGHS LP curvature, MILP min-bisection, opposite-pair 2-manifold + `A01` Deck classification, AND explicitly recomputes `reeb_1width`, `triangles`, `squares`, `frac_edges_in_2sq`, `frac_edges_in_gt2_sq`, `n_components`, and `lcc_frac` with `0` skipped metrics!
- **Visuals**: 4-panel figure (`visualizations/figures/exp050_free_topology_n64.png`, with explicit zero-clipping assertion on Panel D!), real-data 3D rotating `N = 64` GIF (`assets/exp050-free-topology-n64.gif`), and interactive HTML5 viewer (`visualizations/interactive/exp050_free_topology_n64_live.html`) in the repository's unified warm print-magazine palette (`#FAF7F0`, cobalt `#1B4D89`, vermilion `#C83E2B`, ochre `#C98A1E`).
