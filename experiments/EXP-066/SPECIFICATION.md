# EXP-066 Pre-Registered Specification — Genuine Continuous All-to-All Plaquette Self-Wiring & Strictly Local Edge-Retaining 2D Emergence (`N = 48, 64`; `n = 8` Paired Dense Starts)

**Status**: `PRE-REGISTERED (FROZEN STRICTLY BEFORE CODE & PRIMARY DATA)`  
**Date**: 2026-12-29  
**Companion Proposed Theorem**: [`mathematics/proofs/continuous_plaquette_locality_theorem.md`](../../mathematics/proofs/continuous_plaquette_locality_theorem.md) (Lean 4.37.1 machine-verified core in [`mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean`](../../mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean))  
**Target Frontier**: Stage 3 **`LOCALITY: 2/4 -> 3/4`** (directly resolving every Role 6 blocker from [`reports/negative_results/adversarial_review_exp060.md`](../../reports/negative_results/adversarial_review_exp060.md) Section 4.2 & Section 5; pending independent Role 6 audit and central integration).  
**Seed Stream**: `np.random.SeedSequence([66066, 131])` (strictly disjoint from all prior experiments `EXP-001..064` and all in-memory pilot runs `[99066, ...]`).  
**Hard Compute & Output Budgets**: Wall-clock `<= 420 s` (`ProcessPoolExecutor(max_workers=4)` for simulation + sequential zero-contention HiGHS MILP at `N = 48`), total archived outputs `<= 15 MB`.

---

## 1. Scientific Mission & Direct Resolution of Every `EXP-060` Role 6 Blocker

In `EXP-060`, Role 6's adversarial audit identified three decisive blockers holding Stage 3 `LOCALITY` at `2/4`:
1. **Zero spatial locality in continuous Phase 1 (`A1`)**: Against bipartite-matched degree-preserving shuffled webs, `EXP-060`'s continuous Phase 1 output `A1` scored `dist_ratio = 0.995 / 0.996` with fewer squares than random bipartite graphs — because at $\beta = 0$, $E_{\mathrm{phase1}}$ had **zero energy gap** between flat 2D manifolds and random $4$-regular bipartite $(0, 2)$-expanders.
2. **Complete Phase-1 erasure via global-move discrete Phase-2 MCMC**: `EXP-060` warm-started Phase 2 at $T = 10.0$ with global uniform edge add/delete, global 2-switches, and global Wolff cluster flips, erasing `A1` edges below random bipartite chance (`14.19%` vs `16.67%` at `N = 48`) and wiping initial $W_0$ correlation to noise (`0.5026` vs `0.4993`).
3. **Asymmetric MILP solver timeouts (`8s` vs `6s`) and small-$N$ finite-size confound at `N = 36`**: Solving `EXP-060` to certified optimality exposed upward bias on `6s` shuffled-web upper bounds, flipping `H092b` to `11/16` (`p = 0.0592 >= 0.05`), while skewed compact tori at `N = 36` (`b = 16`) exceeded random 4-regular cuts (`13–14`).

`EXP-066` resolves **all three blockers simultaneously** at `N = 48` and `N = 64`:
1. **Differentiable $S_N$-equivariant continuous plaquette-flatness potential in Phase 1**: Adding $+\beta \sum_{u < v} W_{uv}\,\Phi(P_3(W)_{uv})$ where $P_3(W)_{uv} := (W^3)_{uv} - W_{uv}(s_u + s_v - W_{uv}^2)$ is the exact continuous simple 3-path sum and $\Phi(z) := \frac{(z - 2)^2}{1 + (z - 2)^2} \in [0, 1)$ is bounded and $C^\infty$ smooth (ZERO coordinates, ZERO target-degree `4`, ZERO connectivity guard). By our companion Proposed Theorem (Lean-4 verified), on every 4-regular bipartite $(0, 2)$-graph $\Phi(P_3(A)_e)$ is an exact monotonic sandwich of $\kappa_{\mathrm{OR}}^{(1/2)}(e)^2$ ($\frac{16}{5}\kappa^2 \le \Phi(c_4(e)) \le 8\kappa^2$) and opens an extensive $\frac{8}{5}\beta |N_\square - N| = \Omega(\beta N)$ energy gap separating flat 2D manifolds from BOTH random expanders and 4D hypercube clumps $Q_4$. Consequently, **continuous Phase 1 ALONE (`A1`)** self-wires unmistakable 2D spatial locality directly from dense $W_{ij}(0) \sim \mathrm{Uniform}(0.4, 0.6)$.
2. **100% strictly local radius-3 edge-retaining Phase 2 (ZERO global moves, ZERO Wolff, ZERO Tarjan/BFS, ZERO hot scramble)**: Starting cool (`T = 0.14 -> 0.04`) directly from `(S1, A1)`, Phase 2 uses exclusively the strictly local radius-$\le 3$ kernel (`L2 + L3 + LS` + single-spin heat-bath `4` picks/step, `wolff_every = 0`) on the zero-target-4 wedge-Ricci Hamiltonian, conserving single-component connectivity (Theorem 20), polishing local defects into flat 2D sheets, and preserving **`>= 50%` of Phase-1 edges (`3x–4x` random bipartite chance)** as well as **initial continuous $W_0$ memory** all the way to terminal `A`.
3. **100% symmetric certified-optimal HiGHS MILP at `N = 48` + spectral/metric scaling to `N = 64`**: All `N = 48` MILPs (`A1`, `bip_shuf(A1)`, `A`, `bip_shuf(A)`, `gen_shuf(A)`) are solved sequentially in the main process (zero thread contention) with **identical** `time_limit = 40.0 s` and `mip_rel_gap = 0.0` (target `100%` `opt == True`), paired with exact algebraic connectivity $\lambda_2$ and metric scaling across `N = 48 -> 64` against **BOTH** bipartite-matched AND general degree-matched shuffled webs.

---

## 2. Exact Frozen Dynamics & Paired Experimental Arms (`48` Runs Total)

### Unified Continuous Phase-1 Functional $E_{\mathrm{phase1}}(S, W; \tau)$
On $(S, W) \in \{-1, +1\}^N \times \mathcal{W}_N$ ($\mathcal{W}_N = \{W \in [0, 1]^{N \times N} : W = W^T, W_{ii} = 0\}$):
$$E_{\mathrm{phase1}}(S, W; \tau) = -J \sum_{i < j} W_{ij} S_i S_j + \frac{\alpha}{2}\sum_{i=1}^N\Big(d_i^2 - \sum_{j=1}^N W_{ij}^2\Big) + \eta \sum_{u < v} \max\!\big(0,\, (W^2)_{uv} - 2\big)^2 + \beta \sum_{u < v} W_{uv}\,\Phi\!\big(P_3(W)_{uv}\big) + \tau \sum_{i < j} W_{ij}(1 - W_{ij}),$$
where $d_i = \sum_j W_{ij}$, $s_i = \sum_j W_{ij}^2$, $P_3(W)_{uv} = (W^3)_{uv} - W_{uv}(s_u + s_v - W_{uv}^2)$ ($u \neq v$), and $\Phi(z) = \frac{(z - 2)^2}{1 + (z - 2)^2}$.

1. **Phase 1 — Continuous All-to-All Self-Wiring (`200` sweeps + Lyapunov-monotone binary polish)**:
   - Initialize $W_{ij}(0) \sim \mathrm{Uniform}(0.4, 0.6)$ independently for all $i < j$ ($W_{ji} = W_{ij}, W_{ii} = 0$) and $S(0) \sim \mathrm{Uniform}(\{-1, +1\}^N)$.
   - For sweep $s \in \{0, \dots, 199\}$ (`n_org = 140`, `n_ramp = 60`, `frac = s / 199`):
     - Spin bath temperature $T_s = 8.0 \cdot (0.35 / 8.0)^{\mathrm{frac}}$; run `3` random-order continuous-$W$ single-spin heat-bath sweeps ($h_i = \sum_j W_{ij} S_j$).
     - Smooth binarization homotopy: $\tau(s) = 20.0 \cdot \frac{s}{139}$ for $s < 140$, and $\tau(s) = 20.0 + 330.0 \cdot \big(\frac{s - 140}{59}\big)^2$ for $s \ge 140$ (reaching $\tau_{\mathrm{hi}} = 350.0$).
     - Perform `5` projected gradient descent steps using the exact analytical gradient $\nabla_W E_{\mathrm{phase1}}(S, W; \tau(s))$ with $\mathrm{lr}_s = 0.012(1 - 0.50\,\mathrm{frac})$, clipped to `max_dx = 0.05` ($s < 140$) or `0.025` ($s \ge 140$), projected onto $[0, 1]$ and symmetrized.
   - Follow with up to `250` exact Lyapunov-monotone backtracking projected gradient polish steps on fractional entries $W_{ij} \in (0, 1)$ at $\tau = \tau_{\mathrm{hi}} = 350.0$ until $\max_{i<j}\min(W_{ij}, 1 - W_{ij}) < 10^{-12}$, collapsing $W$ cleanly onto the exact binary hypercube $\{0, 1\}^{\binom{N}{2}}$ (`A1`).
2. **Phase 2 — 100% Strictly Local Radius-3 Cool Polish (ZERO Global Moves, ZERO Wolff, ZERO Tarjan/BFS)**:
   - Starting directly from $(S^{(1)}, A^{(1)})$ on the zero-target-4 discrete wedge-Ricci Hamiltonian ($|J_2| = 28.0$, $\alpha_2 = 4.0$, $\gamma = 10.0$, $\eta_2 = 2.0$), run exclusively the strictly local radius-$\le 3$ kernel (`L2 + L3 + LS` + radius-1 single-spin heat-bath `4` picks/step, `wolff_every = 0`):
     - `N = 48` (`11,000` steps total): `(T=0.14, 3500, p2=0.12, p3=0.28)`, `(T=0.09, 4000, p2=0.08, p3=0.22)`, `(T=0.04, 3500, p2=0.04, p3=0.12)`.
     - `N = 64` (`14,300` steps total): `(T=0.14, 4550, p2=0.12, p3=0.28)`, `(T=0.09, 5200, p2=0.08, p3=0.22)`, `(T=0.04, 4550, p2=0.04, p3=0.12)`.
   - All terminal metrics are evaluated strictly on the final step (`T = 0.04`, zero early stopping).

### Three Paired Arms (`3` Arms $\times$ `2` Sizes $\times$ `8` Paired Seeds = `48` Runs)
All three arms at each `(N, seed)` share the exact same dense all-to-all continuous start $(W_0, S_0)$ from `np.random.SeedSequence([66066, 131])`:

| Arm | $N$ | Seeds | $J_1$ | $\alpha_1$ | $\eta_1$ | $\beta$ | $J_2$ | $\alpha_2$ | $\gamma$ | Role |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `af_plaq_local` | 48, 64 | 8 + 8 | `-112.0` | `14.0` | `4.0` | `45.0` | `-28.0` | `4.0` | `10.0` | Primary: continuous $P_3$ plaquette self-wiring + strictly local polish |
| `af_ablate_b0` | 48, 64 | 8 + 8 | `-98.0` | `14.0` | `4.0` | `0.0` | `-28.0` | `4.0` | `10.0` | Ablation control: `EXP-060`-style $\beta = 0$ Phase 1 + identical local Phase 2 |
| `hebb_pos_plaq` | 48, 64 | 8 + 8 | `+112.0` | `14.0` | `4.0` | `45.0` | `+28.0` | `4.0` | `10.0` | Spin-sign control: Hebbian-positive ($J > 0$) + identical $P_3$ & local Phase 2 |

**Paired Shuffled Webs & Exact Symmetric MILP Protocol**:
- For every `A1` and terminal `A`, generate `10` connected **bipartite-matched** degree-preserving shuffled webs (using bipartition-preserving double-edge swaps whenever bipartite; general swaps otherwise) and `10` connected **general** degree-preserving shuffled webs (`10 |E|` swaps each), recording `mean_dist`, `diam`, `squares`, and exact combinatorial Laplacian algebraic connectivity `lambda2`.
- At `N = 48` on `af_plaq_local`, solve HiGHS MILP min-bisection (`exact_min_bisection_opt`, returning `(primal_ub, dual_lb, is_optimal)`) sequentially with **100% identical budget** (`time_limit = 40.0 s`, `mip_rel_gap = 0.0`) on: `A1` (`8`), `1` paired `bip_shuf(A1)` (`8`), `A` (`8`), `2` paired `bip_shuf(A)` (`16`), and `1` paired `gen_shuf(A)` (`8`) — `48` total symmetric certified-optimal MILP solves. At `N = 64`, report exact `lambda2` and exact spectral Cheeger lower bound $\lceil \lambda_2 N / 4 \rceil$ without unconverged MILP approximations.

---

## 3. Pre-Registered Falsifiable Pass/Fail Gates (`H096a`, `H096b`, `H096c`)

### `H096a` (`H096a_continuous_phase1_spatial_locality_and_hypercube_collapse`)
Passes **if and only if ALL** hold in `af_plaq_local` on **continuous Phase 1 alone (`A1`, ZERO MCMC)**:
1. **Dense all-to-all start, exact binary collapse & balanced bipartition (`16/16`)**:
   - `16/16` initialize with all $\binom{N}{2}$ entries of $W_0$ in $[0.4, 0.6]$, reach `p1_max_nonbin <= 1e-9`, are connected (`p1_connected == True`), bipartite (`p1_bipartite == True`), triangle-free (`p1_triangles == 0`), and magnetization-balanced (`|M(S1)| == 0`).
2. **Spatial locality vs paired bipartite-matched shuffled webs (growing with $N$)**:
   - `8/8` at `N = 48` AND `8/8` at `N = 64` satisfy `p1_mean_dist > p1_mean_dist_bip_shuf` (`p = 0.00391 < 0.01` at each size) AND `p1_squares > p1_sq_bip_shuf` (`16/16`).
   - `p1_dist_ratio_bip.mean >= 1.06` at `N = 48` AND `>= 1.08` at `N = 64`, with strict size-scaling growth: `p1_dist_ratio_bip.mean(64) > p1_dist_ratio_bip.mean(48)` AND `p1_mean_dist.mean(64) > p1_mean_dist.mean(48)`.
   - `p1_squares.mean >= 42.0` at `N = 48` AND `>= 56.0` at `N = 64`; `p1_rms_kappa.mean <= 0.22` at `N = 48` AND `<= 0.23` at `N = 64`.
3. **100% certified-optimal symmetric MILP min-bisection separation of `A1` at `N = 48`**:
   - `16/16` (`8/8` `A1` + `8/8` `bip_shuf(A1)`) achieve `opt == True` (`primal_ub == dual_lb`).
   - `p1_bal_cut.mean < p1_bal_cut_bip_shuf.mean` AND `>= 7/8` paired wins `p1_bal_cut < p1_bal_cut_bip_shuf` (exact one-sided sign test `p < 0.05`).

### `H096b` (`H096b_strictly_local_phase2_retention_exact_milp_and_2d_scaling`)
Passes **if and only if ALL** hold in `af_plaq_local` after **100% strictly local Phase 2 (`A`)**:
1. **Strict local conservation, flatness & non-erasure memory retention**:
   - `16/16` connected, `16/16` bipartite, `16/16` zero triangles, `16/16` 3-vertex-connected (`node_connectivity >= 3`), `frac_d4.mean >= 0.85` at both sizes, `rms_kappa.mean <= 0.145` (`N = 48`) and `<= 0.165` (`N = 64`), `squares.mean >= 44.0` (`N = 48`) and `>= 55.0` (`N = 64`).
   - **Phase-1 edge retention**: `edge_retention.mean >= 0.50` at `N = 48` (`>= 3.0x` random bipartite chance `16.67%`) AND `>= 0.45` at `N = 64` (`>= 3.6x` random bipartite chance `12.50%`), with `16/16` individual runs `>= 0.35`.
   - **Initial $W_0$ memory survival**: `16/16` runs satisfy `w0_on_A_mean > w0_off_A_mean` (`p < 1e-4`), with pooled `w0_on_A_mean >= 0.520`.
2. **Strict metric, diameter & algebraic-connectivity separation vs BOTH bipartite-matched AND general shuffled webs**:
   - `16/16` runs satisfy `mean_dist > mean_dist_bip_shuf`, `mean_dist > mean_dist_gen_shuf`, `diam > diam_bip_shuf`, `diam > diam_gen_shuf`, `lambda2 < lambda2_bip_shuf`, and `lambda2 < lambda2_gen_shuf`.
   - `dist_ratio_bip.mean >= 1.09` (`N = 48`) and `>= 1.12` (`N = 64`), with strict size-scaling: `dist_ratio_bip.mean(64) > dist_ratio_bip.mean(48)`, `mean_dist.mean(64) > mean_dist.mean(48)`, and `lambda2.mean(64) < lambda2.mean(48)`.
3. **100% certified-optimal symmetric MILP Goldilocks 2D window at `N = 48`**:
   - `32/32` (`8/8` `A` + `16/16` `bip_shuf(A)` + `8/8` `gen_shuf(A)`) achieve `opt == True` (`primal_ub == dual_lb`).
   - Non-pinched lower bound: `8/8` runs have exact `bal_cut >= 10` (strictly above 1D tube `8`).
   - Sub-expander upper bound: `bal_cut.mean < bal_cut_bip_shuf.mean` AND `bal_cut.mean < bal_cut_gen_shuf.mean`, with `>= 7/8` paired wins vs `bip_shuf` AND `>= 7/8` paired wins vs `gen_shuf` (exact one-sided sign test `p < 0.05` on each).
4. **Intrinsic 2D geometry (anti-1D / anti-tube)**:
   - `d_s_loc_15.mean >= 1.72` and `reeb_1width.mean >= 5.25` at `N = 48`; `d_s_loc_15.mean >= 1.82` and `reeb_1width.mean >= 5.50` at `N = 64`.

### `H096c` (`H096c_causal_necessity_of_plaquette_term_and_af_spin_sign`)
Passes **if and only if ALL** hold on the paired dense all-to-all starts:
1. **Causal necessity of continuous $P_3$ plaquette-flatness (`af_plaq_local` vs `af_ablate_b0`, $\beta = 0$)**:
   - `af_ablate_b0` Phase 1 reproduces `EXP-060`'s non-local random-bipartite failure: `p1_dist_ratio_bip.mean <= 1.02` at BOTH `N = 48` and `N = 64`.
   - `16/16` paired wins of `af_plaq_local` over `af_ablate_b0` on `p1_dist_ratio_bip`, `p1_squares`, and lower `p1_rms_kappa` (`p = 0.00391` at each size).
   - `af_plaq_local` has strictly higher mean Phase-2 `edge_retention` than `af_ablate_b0` at BOTH `N = 48` and `N = 64`, with pooled paired one-sided sign test `p < 0.01` (`>= 13/16` wins).
2. **Causal necessity of antiferromagnetic spin sign (`af_plaq_local` $J < 0$ vs `hebb_pos_plaq` $J > 0$)**:
   - `hebb_pos_plaq` yields `0/16` bipartite graphs (`triangles > 0` in `16/16` runs; paired bipartition `16` vs `0`, `p < 1e-4`).
   - `16/16` paired wins of `af_plaq_local` over `hebb_pos_plaq` on terminal `squares` (`p = 0.00391` at each size).

---

## 4. Verification, Pre-Data Tests & Warm-Paper Deliverables

- **Lean 4.37.1 machine verification**: `pytest -v tests/test_lean_proofs.py` passing `100%` (zero `sorry`, zero `native_decide`, zero custom axioms).
- **Pre-data unit tests (`tests/test_exp066.py`, committed strictly before primary data)**:
  1. Exact analytical gradient $\nabla_W E_{\mathrm{phase1}}$ vs central finite differences (`< 1e-6`) including the full $P_3(W)$ plaquette term.
  2. Exact $S_N$ permutation equivariance of $E_{\mathrm{phase1}}$, $\nabla_W E_{\mathrm{phase1}}$, and deterministic Phase-1 flow (`max_diff < 1e-12`).
  3. Exact simple 3-path identity $P_3(A)_{uv} = c_4(u, v)$ (tested on flat torus $C_6 \square C_6$, 4D hypercube $Q_4$, and triangle-containing graphs!) and exact Ollivier–Ricci curvature sandwich $\frac{16}{5}\kappa^2 \le \Phi(P_3(A)_e) \le 8\kappa^2$ on 4-regular bipartite $(0, 2)$-graphs.
  4. Exact Lyapunov-monotone binary hypercube collapse (`max_nonbin < 1e-12`) and exact discrete boundary reduction (`|E_cont - E_disc| < 1e-12`).
  5. Strict-locality source & runtime lock on Phase 2: verifies ZERO target-4 `(d - 4)`, ZERO Wolff (`wolff_every = 0`), ZERO global moves, exact component conservation, and exact $N = 5$ Boltzmann detailed balance of the strictly local `L2 + L3 + LS` kernel.
- **Standalone zero-import verifier (`reports/verification/check_066.py`)**: Independently recomputes HiGHS LP curvature, `P3`, `sum_cong`, bipartiteness, triangles, squares, edge retention, $W_0$ memory, `Reeb 1-width`, `d_s_loc_15`, `lambda2`, all `48/48` `N = 48` symmetric HiGHS MILPs, all `H096a/b/c` gates across all `48/48` archived graphs, plus `2/2` bit-exact from-scratch replays (`0` mismatches).
- **Warm-paper (`#FAF7F0`) visuals**:
  - 4-panel publication summary PNG: `assets/exp066-continuous-local-self-wiring.png` (`src/emergence/visualize_exp066.py`)
  - Real-data 3D rotating GIF: `assets/exp066-all-to-all-phase1-to-2d.gif` (`assets/render_exp066_movie.py`, showing dense noisy $K_{48}$ all-to-all continuous weights self-wiring into a 2D sheet in Phase 1 and polishing locally in Phase 2 while retaining `> 50%` of edges, side-by-side with `af_ablate_b0` and `hebb_pos_plaq`).
