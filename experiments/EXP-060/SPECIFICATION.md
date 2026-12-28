# EXP-060 Pre-Registered Specification — Emergent Spatial 2D Locality Directly From Dense Noisy All-to-All Continuous Weights (`N = 36, 48`; `n = 8` Paired Seeds)

**Status**: `PRE-REGISTERED (FROZEN STRICTLY BEFORE CODE & PRIMARY DATA)`  
**Date**: 2026-12-28  
**Companion Proposed Theorem**: [`mathematics/proofs/all_to_all_emergent_locality_theorem.md`](../../mathematics/proofs/all_to_all_emergent_locality_theorem.md)  
**Target Frontier**: Stage 3 **`LOCALITY: 2/4 -> 3/4`** (reversing `EXP-008v`'s negative result where dense all-to-all couplings yielded a sparse connected random web with `mean_dist / shuffled in [0.956, 0.979]` and expander cuts; pending independent Role 6 audit and central integration).  
**Seed Stream**: `np.random.SeedSequence([60060, 127])` (strictly disjoint from all prior experiments `EXP-001..054` and all calibration runs `[99060, 1..8]`).  
**Hard Compute & Output Budgets**: Wall-clock `<= 210 s` (with `ProcessPoolExecutor(max_workers=4)`), total archived outputs `<= 15 MB`.

---

## 1. Scientific Mission & Exact Unified Continuous-to-Discrete Dynamics

In `EXP-008v`, starting from noisy all-to-all continuous weights on $K_N$ produced a sparse connected backbone in `22/22` runs, but its shortest-path metric matched or underperformed degree-matched shuffled random webs (`mean_dist / shuffled = 0.956–0.979`) with high expansion and zero spatial geometry. `EXP-060` tests whether combining **antiferromagnetic (AF) spin information-cost** ($J < 0$, penalizing odd cycles / redundant triangles) with **multilinear 1-hop wedge capacity + 2-hop congestion + binary-channel collapse + lazy Ollivier–Ricci flatness** drives **dense noisy all-to-all continuous weights** $W_{ij}(0) \sim \mathrm{Uniform}(0.4, 0.6)$ (**100% of $\binom{N}{2}$ pairs active, ZERO initial sparsity, ZERO coordinates, ZERO pre-seeded lattice, ZERO target-4 integer, ZERO hard connectivity guard, ZERO tie-breaking priority list**) directly into sparse flat 2D spatial manifolds that decisively beat **paired degree-matched shuffled random webs** and **paired Hebbian-positive all-to-all controls** on every intrinsic locality and 2D-geometry metric.

### Unified Coordinate-Free, $S_N$-Equivariant Continuous-to-Discrete Functional
On $(S, W) \in \{-1, +1\}^N \times \mathcal{W}_N$ ($\mathcal{W}_N = \{W \in [0, 1]^{N \times N} : W = W^T, W_{ii} = 0\}$):
$$H_{\mathrm{cont}}(S, W) = \underbrace{-J \sum_{i < j} W_{ij} S_i S_j + \alpha \sum_{i=1}^N \sum_{\substack{j < k \\ j, k \neq i}} W_{ij} W_{ik} + \eta \sum_{u < v} \max\!\big(0,\; (W^2)_{uv} - 2\big)^2 + \tau \sum_{i < j} W_{ij}(1 - W_{ij})}_{E_{\mathrm{phase1}}(S, W)} + \gamma \sum_{e \in E(A(W))} \kappa_{\mathrm{OR}}^{(1/2)}\big(e;\, A(W)\big)^2.$$
By the companion Proposed Theorem (Part 1), $H_{\mathrm{cont}}$ is strictly $S_N$ permutation-equivariant, every local minimum of $E_{\mathrm{phase1}}(S, \cdot)$ in the concavity region lies strictly on the discrete binary hypercube $\{0, 1\}^{\binom{N}{2}}$ where $\tau \sum W_{ij}(1 - W_{ij}) \equiv 0$, and on $\{0, 1\}^{\binom{N}{2}}$ the functional reduces identically to the discrete zero-target-degree Hamiltonian of Theorem 19.

### Two Seamless Phases Starting Strictly From $W_{ij}(0) \sim \mathrm{Uniform}(0.4, 0.6)$
1. **Phase 1 — Continuous All-to-All Self-Pruning (`80` continuous gradient + spin sweeps + up to `60` binary-polish sweeps)**:
   - Initialize $W_{ij}(0) \sim \mathrm{Uniform}(0.4, 0.6)$ independently for all $i < j$ ($W_{ji} = W_{ij}, W_{ii} = 0$) and $S(0) \sim \mathrm{Uniform}(\{-1, +1\}^N)$.
   - At sweep $s \in \{0, \dots, 79\}$:
     - Cool spin bath geometrically $T_s = 8.0 \cdot (0.35 / 8.0)^{s / 79}$; perform `3` random-order continuous-$W$ heat-bath sweeps over $S_i$ (using exact local field $h_i = \sum_j W_{ij} S_j$).
     - Perform `5` projected gradient descent steps on $W \in \mathcal{W}_N$ using the exact analytical gradient $\nabla_W E_{\mathrm{phase1}}(S, W)$ with step size $\mathrm{lr}_s = 0.012(1 - 0.55 s/79)$ clipped so $\max|\Delta W_{ij}| \le 0.10$, projected to $[0, 1]$ and symmetrized.
   - Follow with up to `60` synchronous fractional-entry projected gradient polish steps ($\mathrm{lr} = 0.015$, clipped to $0.06$) until $\max_{i<j}\min(W_{ij}, 1 - W_{ij}) < 10^{-12}$, driving the continuous weight matrix cleanly onto the exact binary hypercube boundary $W^{(1)} \in \{0, 1\}^{\binom{N}{2}}$ with zero arbitrary top-$K$ cap or manual thresholding.
2. **Phase 2 — Exact-Detailed-Balance Unconstrained Self-Wiring on $H_{\mathrm{cont}}|_{\{0, 1\}}$**:
   - Starting directly from the Phase 1 emergent binary state $(S^{(1)}, W^{(1)})$ (ZERO reset, ZERO re-seeding), run the exact-detailed-balance unconstrained 3-move kernel (edge add/delete with exact boundary Hastings factor + symmetric local $z$-switch + symmetric global 2-switch; heat-bath `4` picks/step + AF Wolff `wolff_every = 80` for $J < 0$, `wolff_every = 0` for $J > 0$; ZERO connectivity guard, ZERO target-4 integer) using exact zero-approximation lazy-curvature lower-bound short-circuiting and the Theorem 19 Part 1 exact $O(d_u d_v)$ curvature fast path:
   - **Warm equilibration (`5` stages, `26,000` steps)**:
     `(10.0, 3000, 0.55, 0.30)`, `(4.50, 4000, 0.55, 0.30)`, `(2.00, 5000, 0.50, 0.35)`, `(1.10, 6000, 0.35, 0.50)`, `(0.72, 8000, 0.20, 0.70)`.
   - **Waves (`N = 36`: `6` waves, `360,000` total steps; `N = 48`: `7` waves, `470,000` total steps)**:
     - `N = 36` peaks `[0.66, 0.62, 0.58, 0.54, 0.51, 0.48]`: each wave runs `(hi, 6000, 0.02, 0.88)` then `[0.46, 0.38, 0.30, 0.24]` for `12,000` steps each at `(0.005, 0.960)`.
     - `N = 48` peaks `[0.66, 0.63, 0.60, 0.57, 0.54, 0.51, 0.48]`: each wave runs `(hi, 6000, 0.02, 0.88)` then `[0.46, 0.38, 0.30, 0.24]` for `14,000` steps each at `(0.005, 0.960)`.
   - **Terminal quench (`2` stages, `10,000` steps)**:
     `(0.12, 6000, 0.002, 0.968)`, `(0.04, 4000, 0.002, 0.968)`.
   - All final metrics are scored strictly on the terminal state at the final step (`T = 0.04`, zero early stopping).

---

## 2. Experimental Arms (`3` Arms $\times$ `2` Sizes $\times$ `8` Paired Dense All-to-All Seeds = `48` Runs)

All three arms at each `(N, seed)` share the **exact same** dense noisy all-to-all continuous initial matrix $W_{ij}(0) \sim \mathrm{Uniform}(0.4, 0.6)$ and initial spins $S(0) \in \{-1, +1\}^N$ generated from `np.random.SeedSequence([60060, 127])`:

| Arm | $N$ | Seeds | $J$ | $\alpha$ | $r = |J|/\alpha$ | $\gamma$ | $\eta$ | $\tau$ | Role |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `af_info_ricci` | 36, 48 | 8 + 8 | `-98.0` | `14.0` | `7.0` | `10.0` | `2.0` | `20.0` | Primary: AF spin info-cost + wedge + congestion + Ricci flatness |
| `hebb_pos_ricci` | 36, 48 | 8 + 8 | `+98.0` | `14.0` | `7.0` | `10.0` | `2.0` | `20.0` | Spin-sign causal control: Hebbian-positive ($J > 0$) with identical Ricci |
| `hebb_pos_pure` | 36, 48 | 8 + 8 | `+98.0` | `14.0` | `7.0` | `0.0` | `2.0` | `20.0` | Expander control: pure Hebbian-positive all-to-all pruning ($\gamma = 0$) |

**Paired Degree-Matched Configuration-Model Shuffled Webs**: For every terminal graph $G$, we generate `10` independent connected degree-preserving double-edge-swap rewirings (`12 |E|` attempted swaps each) to compute paired `diam_shuf`, `mean_dist_shuf`, and `squares_shuf`, and solve exact HiGHS MILP min-bisection (`exact_min_bisection_opt`, returning `(primal_ub, dual_lb, is_optimal)` in that exact order!) on the emergent graph (`time_limit = 8.0 s`) and on `2` paired shuffled webs per `af_info_ricci` run (`time_limit = 6.0 s` each; `1` shuffled web per control run).

---

## 3. Pre-Registered Falsifiable Pass/Fail Gates (`H092a`, `H092b`, `H092c`)

### `H092a` (`H092a_all_to_all_continuous_to_2d_manifold_emergence`)
Passes **if and only if ALL** hold simultaneously in `af_info_ricci`:
1. **All-to-all dense start & exact continuous-to-discrete hypercube collapse**:
   - `16/16` runs initialize with `100%` of $\binom{N}{2}$ weights in $[0.4, 0.6]$, reach Phase-1 `max_nonbin <= 1e-9` (exact $\{0, 1\}$ collapse), and achieve Phase-1 `p1_bipartite == True`.
2. **Spontaneous single-component connectivity, bipartition & degree-4 regularity** at BOTH `N = 36` and `N = 48`:
   - `single_component_count == 8/8`, `bipartite_count == 8/8`, `triangles_total == 0`, `deg4_exact_count >= 7/8`, `mean_deg in [3.98, 4.02]`.
3. **Exact Ricci flatness, square-plaquette density & `A01` closed flat 2D manifold yield** directly from noisy all-to-all weights:
   - At `N = 36`: `perfect_flat_surface_count >= 4/8` (`>= 50.0%`), `rms_kappa.mean <= 0.055`, `squares.mean >= 34.0`.
   - At `N = 48`: `perfect_flat_surface_count >= 2/8` (`>= 25.0%`), `rms_kappa.mean <= 0.075`, `squares.mean >= 44.0`.

### `H092b` (`H092b_spatial_locality_separation_vs_shuffled_webs`)
Passes **if and only if ALL** hold simultaneously in `af_info_ricci`:
1. **Strict Diameter & Mean Shortest-Path Distance Separation vs Paired Degree-Matched Shuffled Webs**:
   - `8/8` runs at `N = 36` AND `8/8` runs at `N = 48` satisfy `mean_dist > mean_dist_shuf` AND `diam > diam_shuf` (exact one-sided paired sign test `p = 0.00390625 < 0.01` at each size).
   - `dist_ratio.mean >= 1.10` at `N = 36` AND `>= 1.16` at `N = 48`, with strictly growing size scaling `dist_ratio.mean(48) > dist_ratio.mean(36)` AND `mean_dist.mean(48) > mean_dist.mean(36)`.
2. **Exact HiGHS MILP Min-Bisection Separation (Goldilocks 2D Locality Window $O(\sqrt{N})$)**:
   - **Non-pinched lower bound (anti-1D)**: `n_3connected == 8/8` at BOTH sizes; `8/8` runs at `N = 36` have `bal_cut_dual_lb >= 6` and `bal_cut_primal_ub >= 10`; `8/8` runs at `N = 48` have `bal_cut_dual_lb >= 8` and `bal_cut_primal_ub >= 10`.
   - **Sub-expander upper bound (spatial locality vs shuffled expanders)**: `bal_cut_primal_ub.mean < bal_cut_shuf_ub.mean` at BOTH `N = 36` AND `N = 48`, AND across all `16` paired runs (`N = 36, 48` pooled), `>= 12/16` satisfy `bal_cut_primal_ub < bal_cut_shuf_ub` (exact one-sided sign test `p < 0.05`).
3. **Intrinsic 2D Geometry (Anti-1D / Anti-Tube at `N = 48`)**:
   - `d_s_loc_15.mean >= 1.72` AND `reeb_1width.mean >= 5.50` at `N = 48` (vs `4.0` for 1D tube $C_{24}[2K_1]$).

### `H092c` (`H092c_causal_necessity_vs_hebbian_positive_controls`)
Passes **if and only if ALL** hold simultaneously on the paired all-to-all starts:
1. **Spin-sign causal control (`hebb_pos_ricci`, $J = +98, \gamma = 10$)**:
   - `0/16` exact flat 2D manifolds (`0/8` at `N = 36`, `0/8` at `N = 48`), `0/16` bipartite (`triangles > 0` in `16/16` runs).
   - Strictly positive paired advantage of `af_info_ricci` over `hebb_pos_ricci` on `spin_blind_flat_surface` at BOTH `N = 36` and `N = 48`, with pooled exact one-sided paired sign-test `p < 0.01`.
   - `af_info_ricci` has strictly lower mean `rms_kappa` and strictly higher mean `squares` than `hebb_pos_ricci` at BOTH `N = 36` and `N = 48`.
2. **Pure Hebbian expander control (`hebb_pos_pure`, $J = +98, \gamma = 0$)**:
   - `0/16` flat 2D manifolds, `0/16` bipartite, and `dist_ratio.mean <= 1.04` at BOTH `N = 36` and `N = 48`.
   - `8/8` paired wins of `af_info_ricci` over `hebb_pos_pure` on `mean_dist` and `squares` at BOTH `N = 36` and `N = 48` (`p < 0.01` at each size).

---

## 4. Pre-Data Unit Tests, Standalone Verifier & Warm-Paper Visual Deliverables

- **Pre-data unit tests (`tests/test_exp060.py`, committed strictly before primary data)**:
  1. **Exact $S_N$ permutation equivariance lock**: Random permutation $\pi \in S_{16}$ applied to $(W(0), S(0))$ yields bit-identical permuted energy $E_{\mathrm{phase1}}$, analytical gradient $\nabla_W E_{\mathrm{phase1}}$ (verified against finite differences to `< 1e-8`), and deterministic Phase-1 continuous trajectory $W(t)$ (`max_diff < 1e-12`).
  2. **Exact continuous-to-discrete hypercube collapse & Lyapunov monotonicity lock**: On fixed $S$, projected gradient descent of $E_{\mathrm{phase1}}(S, W)$ is strictly non-increasing ($E(W^{(t+1)}) \le E(W^{(t)})$) and collapses dense $W(0) \sim \mathrm{Uniform}(0.4, 0.6)$ to exact $\{0, 1\}^{\binom{N}{2}}$ (`max_nonbin < 1e-12`), where $H_{\mathrm{cont}}(S, W) \equiv H_{\mathrm{disc}}(S, A)$ identically (`|diff| < 1e-12`).
  3. **All-to-all initial-condition & zero-target-4 lock**: Verifies `100%` of $\binom{N}{2}$ entries of $W(0)$ lie strictly inside $[0.4, 0.6]$ (zero initial sparsity) and asserts `(d - 4)` does not appear in the Phase-2 kernel.
  4. **Exact all-1,024-graph $N = 5$ Boltzmann detailed-balance lock** for `_run_stage_exact_shortcircuit` (verifying that exact lazy-curvature short-circuiting + Theorem 19 $O(d_u d_v)$ fast path reproduces exact all-1,024-graph partition-function expectations `E[|E|]`, `E[sum_cong]`, and `P(connected)` within `3.5 SE` for BOTH AF $J < 0$ and Hebbian-positive $J > 0$!).
  5. **Proposed Theorem Part 3 mathematical locks**: Verifies $b(G_N) \le 2\sqrt{2N} + 2$ and exact sphere-packing lower bounds on flat tori and axial/diagonal Klein bottles (`N = 36, 48`).
- **Standalone verifier (`reports/verification/check_060.py`)**: Independently recomputes HiGHS LP curvature, `sum_cong`, bipartiteness, triangles, squares, `A01` Deck classification, `d_s_loc_15`, exact Reeb 1-width, exact HiGHS MILP min-bisection `(primal_ub, dual_lb, is_opt)`, and all `H092a/b/c` gates across all `48/48` archived graphs, plus bit-exact from-scratch replay verification on `2` trajectories from `SeedSequence([60060, 127])` (`0` mismatches).
- **Warm-paper (`#FAF7F0`) visuals**:
  - 4-panel publication summary PNG: `assets/exp060-emergent-locality.png` (`src/emergence/visualize_exp060.py`)
  - Real-data all-to-all continuous-to-2D self-wiring GIF: `assets/exp060-all-to-all-self-wiring.gif` (`assets/render_exp060_movie.py`, showing dense noisy $K_{48}$ all-to-all continuous weights self-pruning and crystallizing into a flat 2D manifold side-by-side with the Hebbian-positive control!).
