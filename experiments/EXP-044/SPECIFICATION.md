# EXP-044 Specification — Exact-Symmetric Local $z$-Bridged 2-Switch & Balanced Single-Rule Multi-Size Closed Flat 2D Manifold Crystallization (`N = 36, 48`; `n = 12` Paired Seeds)

**Status**: `PRE-REGISTERED (FROZEN STRICTLY BEFORE CODE & PRIMARY DATA)`  
**Date**: 2026-12-28  
**Branch / Worktree**: `neon/exp044-local-zswitch-crystallization` (`project-emergence-neon`, off `5362d48`)  
**Parent Experiments**: `EXP-042` (`5362d48`: `5/12 = 41.7%` `N = 36` crystals incl. first-ever $C_6 \square C_6$ `torus-6-0-6`; `0/12` at `N = 48` diagnosed by Role 6 bit-exact 34-stage replay as Phase-0 `T >= 1.30` crossover mismatch leaving `5/12` at `|E| = 97`, `eta = 0.50` `K_{2,3}` trapping on `10/12` runs, and `~96%` global 2-switch wormhole waste; Role 6's 9-arm fresh-ER benchmark with the exact-symmetric local $z$-bridged 2-switch + focused Phase 0 + `(J=-3, gamma=10, lam=7.5, eta=3)` immediately achieved `5/12 = 41.7%` exact `N = 48` crystals across `5/5` distinct `A01` classes — `3` compact `L_sys=8, bal=16` tori + `2` intermediate Klein bottles, `0` thin surfaces — and `7/12 = 58.3%` at `N = 36`), `A01` (`658b5f2`), `Cross-Model Audit #2` (`ff09fd3`)  
**Target Ledger Stage**: Stage 2 `SPACE` — prospective multi-size finite coordinate-free flat 2D manifold crystallization targeting **`SPACE: 2/4 -> 3/4` (`13/28 -> 14/28`)** under Astra Audit #2 Section 3.3's binding promotion conditions  
**Seed Stream**: `np.random.SeedSequence([44044, 89])` (strictly disjoint from all prior experiments and benchmarks)  
**Compute & Output Budgets**: Wall-clock `<= 240 s`, total saved outputs `<= 15 MB`.

---

## 1. Exact Constant Single-Rule Hamiltonian (Zero Hard Constraints, Zero Square Counting, Zero Parameter Ramping)

On connected simple undirected graphs $G = (V, E)$ ($N \in \{36, 48\}$) coupled to a single spin field $S \in \{-1, +1\}^N$ ($q = 1$), we evaluate the exact constant Theorem 1 (`mathematics/proofs/cn2_ricci_flat_surface_theorem.md`, certified `[DERIVED]`) coordinate-free Hamiltonian:
$$H(S, G) = -J \sum_{\{i,j\} \in E(G)} S_i S_j + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^N (d_i - 4)^2 + \eta \sum_{u < v} \max\!\big(0,\; (A^2)_{uv} - 2\big)^2.$$
With $J = -3.00,\; \gamma = 10.0,\; \lambda = 7.5,\; \eta = 3.00$ ($2\lambda = 15 > |J| = 3,\; \gamma > 0,\; \eta > 0$), Theorem 1 guarantees $H(S, G) \ge -2|J|N$ on every connected simple graph with equality **if and only if** the simple 4-cycle complex $\mathcal{K}(G)$ is a compact, connected, closed flat Euclidean $2$-manifold ($T^2$ or $K^2$) **AND** $S$ is a proper $2$-coloring of $G$. Zero hard degree-4 constraints, zero hard bipartition constraints, zero explicit square counting, zero coordinates, and zero Hamiltonian parameter ramping are used.

---

## 2. Exact-Detailed-Balance 3-Move Kernel & 34-Stage Two-Regime Schedule (`340,000` MC Steps/Job)

1. **Elementary Move Kernels (Exact Detailed Balance at Fixed $(T, p_{\mathrm{add\_del}}, p_{\mathrm{local}}, p_{\mathrm{global}})$)**:
   - Single-site spin updates: **uniform-site heat-bath** (`4` picks/step) for $J < 0$; disabled for $J = 0$.
   - Cluster spin updates: **exact antiferromagnetic Wolff** at `step_idx % 10 == 0` (`wolff_every = 10`) for $J < 0$; disabled for $J = 0$.
   - Graph move 1 (probability `p_add_del`): **exact-Hastings connected edge addition / non-bridge deletion** (forced boundary probabilities $p_{\mathrm{add}} = 1$ when $b = 0$, $p_{\mathrm{del}} = 1$ when $a = 0$, `0.50/0.50` otherwise).
   - Graph move 2 (probability `p_local_sw`): **exact-symmetric coordinate-free local $z$-bridged 2-edge switch** (zero coordinates, zero spins, zero square counting):
     1. Draw uniform vertex $z \in V$ ($1/N$); if $d_z < 2$, self-loop.
     2. Draw uniform ordered distinct neighbors $(a, b)$ of $z$ ($1/[d_z(d_z - 1)]$); if $d_a < 2$ or $d_b < 2$, self-loop.
     3. Draw uniform $c \in N(a)\setminus\{z\}$ ($1/(d_a - 1)$) and uniform $d \in N(b)\setminus\{z\}$ ($1/(d_b - 1)$).
     4. If $c = b$, $d = a$, $c = d$, $(a, d) \in E$, $(b, c) \in E$, or the switched graph is disconnected, self-loop; else accept $\{(a, c), (b, d)\} \to \{(a, d), (b, c)\}$ with Metropolis $\min(1, e^{-\Delta H / T})$.
     *Exact symmetry*: Every degree $d_v$ and the unswitched edge set $E_{\mathrm{rest}}$ are identical in $G$ and $G'$, giving a weight-preserving bijection between witness tuples $(z', a', b', c', d')$ in $G$ and $(z', a', b', d', c')$ in $G'$, so $Q(G \to G') \equiv Q(G' \to G)$ identically (unit Hastings ratio).
   - Graph move 3 (probability `p_global_sw = 1 - p_add_del - p_local_sw`): **symmetric connected global 2-edge switch** from uniform distinct edge pairs with uniform orientation choice.
   - Initial state: paired rejection-sampled connected Erdős–Rényi graphs $G(N, p = 4/(N-1))$ + uniform random spins shared identically across both arms per `(N, seed)`, failing explicitly with `RuntimeError` after `1,000` misses.
   - *Scope*: Each elementary move kernel obeys exact detailed balance at fixed temperature and move weights; time-varying annealing is finite-time optimization scored strictly on the **final terminal state at step `340,000` (`T = 0.04`)** (no early stopping, no best-of-trajectory selection).
2. **34-Stage Two-Regime Schedule (`340,000` Total Steps/Job)**:
   - **Phase 0 — Focused Degree-4 & Bipartition Condensation (`80,000` steps, `(p_add_del, p_local_sw, p_global_sw) = (0.50, 0.35, 0.15)`)**: `8` stages `[4.50, 2.20, 1.30, 1.05, 0.88, 0.74, 0.64, 0.55]` (`10,000` steps/stage; `60,000` steps squarely inside the `[1.30, 0.55]` degree-5 annihilation window).
   - **Wave 1 (`90,000` steps, `(0.10, 0.70, 0.20)`)**: `[0.72, 0.62, 0.54, 0.46, 0.38, 0.32, 0.25, 0.16, 0.08]` (`10,000` steps/stage).
   - **Wave 2 (`90,000` steps, `(0.10, 0.70, 0.20)`)**: `[0.66, 0.58, 0.50, 0.42, 0.36, 0.28, 0.22, 0.14, 0.06]` (`10,000` steps/stage).
   - **Wave 3 (`80,000` steps, `(0.10, 0.70, 0.20)`)**: `[0.56, 0.48, 0.40, 0.34, 0.26, 0.18, 0.10, 0.04]` (`10,000` steps/stage).
   - Total: `34` stages, **`340,000` MC steps/job**.

---

## 3. Experimental Arms (`2` Arms x `2` Sizes x `12` Fresh Paired Seeds = `48` Runs)

1. **`local_zsw_eta30`** *(Primary Single-Rule Arm)*: $J = -3.00,\; \gamma = 10.0,\; \lambda = 7.5,\; \eta = 3.00$ (constant throughout all `340,000` steps, heat-bath + AF Wolff `wolff_every = 10`).
2. **`no_spin_zsw_null`** *(Zero-Spin Causal Ablation)*: $J = 0.00,\; \gamma = 10.0,\; \lambda = 7.5,\; \eta = 3.00$ (identical `340,000`-step 3-move schedule & paired initial graphs/spins per `(N, seed)`, no spin updates).

---

## 4. Pre-Registered Hypotheses & Pass/Fail Gates (`H082a`, `H082b`, `H082c`)

All metrics are computed strictly on the **final terminal state** at step `340,000` (`T = 0.04`), with `2,000`-resample bootstrap 95% CIs on continuous metrics, exact Clopper–Pearson 95% CIs on binary counts, exact HiGHS MILP min-bisection certificates, and `100%` `48/48` integer-LP & opposite-pair 2-manifold verification.

### `H082a` (`H082a_g1_single_rule_multi_size_crystallization`)
Passes **if and only if ALL** conditions hold simultaneously:
1. **Multi-size exact flat 2D manifold crystallization in `local_zsw_eta30`**:
   - At `N = 36`: `perfect_flat_surface_count >= 5` out of `12` (`>= 41.7%`),
   - At `N = 48`: `perfect_flat_surface_count >= 3` out of `12` (`>= 25.0%`),
   where `perfect_flat_surface` requires `spin_blind_flat_surface == True` AND `odd_cycle_free == True` AND `|H + 2|J|N| < 1e-9`.
2. **Spontaneous bipartition & degree-4 regularity in `local_zsw_eta30`** at BOTH `N = 36` and `N = 48`:
   - `bipartite_count >= 10/12`, `zero_mag_count >= 10/12`, and `mean_deg.mean in [3.98, 4.02]`.
3. **Deep exact Ricci flatness & 2-square purity in `local_zsw_eta30`**:
   - At `N = 36`: `rms_kappa.mean <= 0.060`, `frac_flat_edges.mean >= 0.90`, `frac_edges_in_2sq.mean >= 0.88`, `frac_edges_in_gt2_sq.mean <= 0.06`.
   - At `N = 48`: `rms_kappa.mean <= 0.080`, `frac_flat_edges.mean >= 0.86`, `frac_edges_in_2sq.mean >= 0.84`, `frac_edges_in_gt2_sq.mean <= 0.08`.
4. **Zero-spin null failure (`no_spin_zsw_null`)**:
   - `bipartite_count == 0/12` AND `perfect_flat_surface_count == 0/12` at BOTH `N = 36` and `N = 48`.

### `H082b` (`H082b_g2_non_pinched_2d_geometry_and_milp_cut`)
Passes **if and only if ALL** conditions hold simultaneously in `local_zsw_eta30`:
1. **Strict non-pinched 3-connectivity & exact HiGHS MILP min-bisection certificate**:
   - `n_3connected == 12/12`, `all_bal_cut_certified_3c == True`, AND `min_bal_cut_dual_lb_3c >= 8` at BOTH `N = 36` and `N = 48`.
2. **Size-growing A01-calibrated 2D spatial extension**:
   - `mean_dist.ci_lo(48) > mean_dist.ci_hi(36)`,
   - `dist_ratio_bip_3c.mean >= 1.06` at `N = 36` (calibrated for maximally compact `L_sys = 8` `torus-12-5-3` at `1.063–1.071`) AND `>= 1.12` at `N = 48`.
3. **Anti-1D / anti-tube late-time spectral dimension & discrete Urysohn 1-width at `N = 48`**:
   - `d_s_loc_15.mean >= 1.72` (vs `0.99` for $C_{24}[2K_1]$ and `1.83` for $C_6 \square C_8$),
   - `reeb_1width.mean >= 5.50` (vs `4.0` for $C_{24}[2K_1]$).

### `H082c` (`H082c_astra_spin_blind_advantage` — Astra Audit #2 Non-Circularity Safeguard)
Evaluated using `spin_blind_flat_surface` (connected, `frac_deg4 == 1.0`, `max_abs_kappa == 0` exact integer numerator `0`, `max_cn <= 2`, strict closed flat 2-manifold $\chi = 0$, every edge in `2` simple 4-cycles, every vertex link $C_4$ — **ZERO spin, energy, or bipartition filter**):
- Passes **if and only if** the paired mean advantage of `local_zsw_eta30` over `no_spin_zsw_null` on `spin_blind_flat_surface` is **strictly positive (`> 0`) at BOTH `N = 36` AND `N = 48`** (exact discordant counts `(n10, n01)`, exact one-sided paired sign-test $p$-values, and exact Clopper–Pearson 95% CIs reported).

---

## 5. Binding Stage 2 `SPACE` Promotion Criterion & Deliverables

Per Astra Cross-Model Audit #2 Section 3.3, Stage 2 `SPACE` advances **`2/4 -> 3/4` (`13/28 -> 14/28`)** for finite coordinate-free closed flat 2D manifold production (with soft valence prior and hard connectivity; reserving thermodynamic selection, thin-family exclusion, and larger-$N$ scaling) **if and only if** `H082a`, `H082b`, AND `H082c` ALL pass on fresh terminal states (`3/3` gates), `reports/verification/check_044.py` passes with `0` mismatches across all `48/48` graphs, and an independent Role 6 audit verifies all certificates, `A01` Deck classifications, and bit-exact visuals with zero defects.

- **Unit tests** (`tests/test_exp044.py`, committed before primary data): exact 34-stage 3-move schedule lock, independent `N = 5` `728`-graph $K_{2,3}$ Boltzmann test for the 3-move kernel at BOTH `(0.50, 0.35, 0.15)` AND `(0.10, 0.70, 0.20)` with `wolff_every = 10`, and Astra 36-vertex MILP bisection regression lock.
- **Complete `48/48` zero-import standalone verifier** (`reports/verification/check_044.py`): exact `2 x 2 x 12 = 48` key set, integer primal/dual HiGHS LP on all `48/48` graphs, independent status-aware HiGHS MILP bisection (`max_workers = 4`), independent opposite-pair 4-cycle + oriented boundary kernel 2-manifold check on all positives and negatives, and independent seeded bootstrap + 3-gate replay.
- **Visuals**: 4-panel figure (`visualizations/figures/exp044_local_zswitch_crystallization.png`), real-data 3D rotating GIF (`assets/exp044-local-zswitch-crystallization.gif`), and interactive HTML5 viewer (`visualizations/interactive/exp044_local_zswitch_live.html`).
