# EXP-040 Specification — Constant Single-Rule Coordinate-Free Multi-Size Crystallization via 80/20 Switch-Weighted Kernel & Damped 3-Wave Cyclic Warm Annealing (`N = 36, 48`)

**Status**: `PRE-REGISTERED (FROZEN BEFORE CODE & DATA)`  
**Date**: 2026-12-27  
**Branch / Worktree**: `neon/exp040-cyclic-warm-crystallization` (`project-emergence-neon`)  
**Parent Experiments**: `EXP-036` (first `2/8` `N = 36` single-rule flat 2D manifolds at `eta = 0`; Theorem 1 certified `[DERIVED]`), `EXP-038` (13th theorem certified `[DERIVED]`; prospective `2/8` `N = 36` replication; Role 6 forensic proof that `EXP-038` froze at `T = 0.34` with `110k` dead steps and that cyclic warm annealing + 2-switch moves under constant `eta = 0.5` crystallizes `3/8` archived `N = 48` defect graphs to exact `H = -288.0` flat 2D manifolds)  
**Target Ledger Stage**: Stage 2 `SPACE` (prospective evidence toward `2/4 -> 3/4` if `H080a` and `H080b` pass cleanly and survive independent Role 6 audit)  
**Seed Stream**: `np.random.SeedSequence([40040, 79])` (strictly disjoint from all prior experiments)  
**Compute & Output Budgets**: Wall-clock `<= 240 s`, total saved outputs `<= 15 MB`.

---

## 1. Scientific Motivation & Exact Constant Single-Rule Hamiltonian

Theorem 1 (`mathematics/proofs/cn2_ricci_flat_surface_theorem.md`, Role 6 certified `[DERIVED]`) proves that for the single coordinate-free, zero-square-counting Hamiltonian on connected simple graphs $G = (V, E)$ coupled to a single spin field $S \in \{-1, +1\}^N$ ($q = 1$),
$$H(S, G) = -J \sum_{\{i,j\} \in E(G)} S_i S_j + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^N (d_i - 4)^2 + \eta \sum_{u < v} \max\!\big(0,\; (A^2)_{uv} - 2\big)^2,$$
whenever $2\lambda > |J|$ and $\gamma, \eta > 0$, every connected state satisfies $H(S, G) \ge -2|J|N$ with equality **if and only if** the 4-cycle complex $\mathcal{K}(G)$ is a compact, connected, closed flat Euclidean $2$-manifold (flat 2-torus $T^2$ or flat Klein bottle $K^2$). Zero hard degree-4 constraints, zero hard bipartition constraints, zero explicit square counting, zero coordinates, and **zero Hamiltonian parameter ramping** are used.

In `EXP-038`, `gentle_cn2_eta05` ($\eta = 0.50$) achieved `16/16` spontaneous bipartition, `16/16` 4-connectivity, and `N = 48` `d_s_loc_15 = 1.801`, `reeb_1width = 6.00`, yet produced `0/16` defect-free surfaces. Role 6's forensic diagnosis (`reports/negative_results/adversarial_review_exp038.md`) proved this failure was purely kinetic:
1. Geometric cooling spent only `19%` of its budget inside the active defect-healing saddle window $T \in [0.35, 0.90]$ and froze solid at `T = 0.343` (`110,000` dead steps including the entire `T = 0.22 -> 0.04` cold polish).
2. A `50/50` switch vs add/delete proposal split wasted `50%` of all cold steps on add/delete proposals that have `0%` acceptance once 4-regular below $T = 0.5$.
3. Directly replaying **cyclic warm annealing** ($T = 0.80 \to 0.55 \to 0.35 \to 0.08 \times 2$) with 2-edge switch moves under the **exact same constant single-rule `eta = 0.5` Hamiltonian** on the archived `EXP-038` `N = 48` defect graphs crystallized **`3/8` (`37.5%`)** to exact `H = -288.0, rms_kappa = 0.000, max_cn = 2` closed flat 2D manifolds.

`EXP-040` tests this kinetic cure **prospectively from scratch on fresh random Erdős–Rényi initial graphs** (`G(N, p = 4/(N-1))`, conditioned on connectedness, random spins) at BOTH `N = 36` and `N = 48`, strictly evaluating the **final terminal state** (no early stopping, no best-of-trajectory cherry-picking).

---

## 2. Exact Detailed-Balance Proposal Kernel & Damped 3-Wave Cyclic Warm Schedule

1. **Constant Exact Detailed-Balance Proposal Mix (`p_switch = 0.80`, `p_add_del = 0.20`)**:
   - At every MC graph step, with probability `0.80` propose a symmetric connected 2-edge switch (uniform unordered pair of disjoint edges, uniform wiring choice, rejecting disconnected/multi-edge proposals; Hastings ratio `= 1`), and with probability `0.20` propose an exact-Hastings connected single-edge add (`0.50`) or non-bridge delete (`0.50`) using the exact proposal ratio $q(G' \to G) / q(G \to G')$.
   - Every graph step is interleaved with `4` single-spin Metropolis updates, and every `10` graph steps an exact antiferromagnetic Wolff cluster flip is executed (for $J < 0$ arms).
   - **Unit-test requirement (frozen before primary data)**: Exact `N = 4` Boltzmann distribution test verifying `p_switch = 0.80` + `p_add_del = 0.20` + AF Wolff reproduces exact analytic $\exp(-H(S, G)/T)/Z$ at both $\eta = 0.50$ and $\eta = 1.00$ to `< 0.012` TVD.
2. **Damped 3-Wave Cyclic Warm Annealing Schedule (`280,000` MC steps/job)**:
   - **Phase 0 — Initial Condensation (`30,000` steps)**: `6` geometric stages from `T = 6.50` to `T = 0.85` (`5,000` steps/stage).
   - **Wave 1 (`80,000` steps)**: `[0.80, 0.72, 0.64, 0.56, 0.48, 0.40, 0.32, 0.14]` (`10,000` steps/stage).
   - **Wave 2 (`80,000` steps)**: `[0.66, 0.58, 0.50, 0.44, 0.38, 0.32, 0.24, 0.10]` (`10,000` steps/stage).
   - **Wave 3 (`90,000` steps)**: `[0.54, 0.48, 0.42, 0.37, 0.32, 0.26, 0.18, 0.10, 0.04]` (`10,000` steps/stage).
   - Total: `31` stages, **`280,000` MC steps/job**, concentrating **`200,000` steps (`71.4%` of budget)** inside the active saddle-healing window $T \in [0.28, 0.80]$ (`~160,000` active-window 2-switch proposals, `6.4x` `EXP-038`), while progressive wave damping (`0.80 -> 0.66 -> 0.54`) protects already-crystallized flat manifolds against re-melting on Wave 3.

---

## 3. Experimental Arms (`3` Arms x `2` Sizes x `8` Fresh Seeds = `48` Runs)

All `48` runs start from fresh connected Erdős–Rényi random graphs (`N in {36, 48}`, `8` seeds/cell, identical initial graphs & spins across arms per `(N, seed)`):

1. **`cyclic_warm_eta05`** *(Primary Single-Rule Arm)*: $J = -3.00,\; \gamma = 16.0,\; \lambda = 7.5,\; \eta = 0.50$ (constant throughout all `280,000` steps; `p_switch = 0.80`, AF Wolff active).
2. **`cyclic_warm_eta10`** *(Single-Quantum $\eta = 1.0$ Comparison Arm)*: $J = -3.00,\; \gamma = 16.0,\; \lambda = 7.5,\; \eta = 1.00$ (constant throughout; exact single-edge Ricci quantum $\gamma(1/4)^2 = 1.00$, testing whether $\eta = 1.0$ removes residual $K_{2,3}$ pockets while retaining multi-size crystallization).
3. **`no_spin_cyclic_null`** *(Zero-Spin Causal Ablation)*: $J = 0.00,\; \gamma = 16.0,\; \lambda = 7.5,\; \eta = 0.50$ (identical `280,000`-step damped 3-wave schedule and `p_switch = 0.80`, no Wolff).

---

## 4. Pre-Registered Hypotheses & Pass/Fail Gates (`H080a`, `H080b`)

All metrics are computed strictly on the **final terminal state** at step `280,000` (`T = 0.04`), with `2,000`-resample bootstrap 95% CIs across the `8` independent seeds per cell and `100%` exact SciPy HiGHS LP verification.

### `H080a` (`H080a_g1_single_rule_multi_size_crystallization`)
Passes **if and only if ALL** conditions hold simultaneously:
1. **Multi-size exact flat 2D manifold crystallization in `cyclic_warm_eta05`**:
   - At `N = 36`: `perfect_flat_surface_count >= 4` out of `8` (`>= 50%`),
   - At `N = 48`: `perfect_flat_surface_count >= 2` out of `8` (`>= 25%`),
   where `perfect_flat_surface` requires exact global ground-state energy $H = -2|J|N$ (`|H + 2|J|N| < 1e-9`), `4`-regularity (`frac_deg4 == 1.0`), bipartition, `max |kappa_OR| == 0`, `max_cn <= 2`, every edge in exactly `2` 4-cycles, every vertex link isomorphic to $C_4$, and Euler characteristic $\chi = V - E + F = 0$ (verified flat torus $T^2$ or flat Klein bottle $K^2$).
2. **Spontaneous bipartition & degree-4 regularity in `cyclic_warm_eta05`** at BOTH `N = 36` and `N = 48`:
   - `bipartite_count >= 7/8`, `zero_mag_count >= 7/8`, and `mean_deg.mean in [3.98, 4.02]`.
3. **Deep exact Ricci flatness & pure 2-square purity in `cyclic_warm_eta05`**:
   - At `N = 36`: `rms_kappa.mean <= 0.055`, `frac_flat_edges.mean >= 0.92`, `frac_edges_in_2sq.mean >= 0.90`, `frac_edges_in_gt2_sq.mean <= 0.05`.
   - At `N = 48`: `rms_kappa.mean <= 0.075`, `frac_flat_edges.mean >= 0.88`, `frac_edges_in_2sq.mean >= 0.85`, `frac_edges_in_gt2_sq.mean <= 0.05`.
4. **Causal necessity of spin coupling (`no_spin_cyclic_null`)**:
   - `bipartite_count == 0/8` AND `perfect_flat_surface_count == 0/8` at BOTH `N = 36` and `N = 48`.

### `H080b` (`H080b_g2_non_pinched_2d_geometry_and_eta_comparison`)
Passes **if and only if ALL** conditions hold simultaneously:
1. **Strict non-pinched 3-connectivity in `cyclic_warm_eta05`**: `n_3connected == 8/8` AND `min_bal_cut_3c >= 8` at BOTH `N = 36` and `N = 48`.
2. **Size-growing non-small-world 2D spatial extension in `cyclic_warm_eta05`**:
   - `mean_dist.ci_lo(48) > mean_dist.ci_hi(36)`,
   - `dist_ratio_bip_3c.mean >= 1.10` at `N = 36` AND `>= 1.14` at `N = 48` (benchmark: ideal $C_6 \square C_6 = 1.120$, ideal $C_6 \square C_8 = 1.189$).
3. **Anti-1D / anti-tube 2D spectral dimension & discrete Urysohn 1-width at `N = 48` in `cyclic_warm_eta05`**:
   - `d_s_loc_15.mean >= 1.72` (vs `0.99` for exact Ricci-flat 1D blow-up $C_{24}[2K_1]$ and `1.83` for ideal $C_6 \square C_8$),
   - `reeb_1width.mean >= 5.50` (vs `4.0` for $C_{24}[2K_1]$).
4. **Single-quantum `eta = 1.0` robustness (`cyclic_warm_eta10`)**:
   - At least `1` crystallized `perfect_flat_surface` across `N in {36, 48}` (`perf_36 + perf_48 >= 1`), AND `frac_edges_in_gt2_sq.mean <= 0.05` at BOTH `N = 36` and `N = 48`.

---

## 5. Verification & Visualization Deliverables

- **Unit tests** (`tests/test_exp040.py`, committed before primary data): exact `N = 4` Boltzmann detailed balance for `p_switch = 0.80 / p_add_del = 0.20` + AF Wolff at BOTH `eta = 0.50` and `eta = 1.00`, plus damped 3-wave schedule invariants (`280,000` steps, `>70%` in `[0.28, 0.80]`).
- **Standalone zero-import SciPy HiGHS LP verifier** (`reports/verification/check_040.py`): independently verifies all `48/48` graphs, every crystallized flat 2D manifold (Euler $\chi = 0$, $C_4$ link check, orientability), `summary.json` aggregation, and `H080a/b` gates.
- **Visuals**: 4-panel summary PNG (`visualizations/figures/exp040_cyclic_warm_crystallization.png`), real-data 3D rotating GIF (`assets/exp040-cyclic-warm-crystallization.gif`, `N = 48` trajectory showing cyclic defect annihilation into an exact flat 2D manifold!), and interactive HTML5 viewer (`visualizations/interactive/exp040_cyclic_warm_live.html`).
- **Independent Role 6 Audit** (`reports/negative_results/adversarial_review_exp040.md`): 100% zero-import HiGHS LP verification, topological & isomorphism classification of every crystallized `N = 36` and `N = 48` flat 2D manifold, bit-exact visual check, and binding Stage 2 `SPACE` ledger ruling (`2/4` vs `3/4`).
