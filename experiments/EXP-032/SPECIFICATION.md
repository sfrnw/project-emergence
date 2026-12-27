# EXP-032 Pre-Registration Specification (`H076a`, `H076b`)

**Date Frozen**: 2026-12-27  
**Experiment ID**: `EXP-032`  
**Worktree / Branch**: `project-emergence-neon` (`neon/exp032-q1-deep-ricci-flat`)  
**Parent Commit**: `235e332` (`EXP-030` complete, Role 6 audited, 11th theorem certified)  
**Pre-Registered Hypotheses**: `H076a`, `H076b`  
**Fresh Disjoint Seed Stream**: `np.random.SeedSequence([32032, 61])`  
**Compute & Storage Budgets**: Runtime `<= 240 s` (wall-clock across up to `8` CPU workers); total saved outputs in `results/EXP-032/` `<= 15 MB`.

---

## 1. Scientific Motivation & Direct Follow-Up to `EXP-030`

In `EXP-030` (`235e332`), exact incremental local LP Ollivier–Ricci flatness produced **`32/32` strictly 3-connected (`min node_connectivity = 3`, `min bal_cut = 10`, ZERO pinched dumbbells)** graphs with size-growing 2D-like spatial extension (`af_ricci_flat`: `r3c = 1.125 -> 1.205`, `mean_dist = 3.249 -> 3.796`, `d_s_loc(15) = 1.78`). However, Role 6's forensic diagnosis (`reports/negative_results/adversarial_review_exp030.md`) proved that `af_ricci_flat` failed spontaneous bipartition (`0/16`) and lost to `pure_ricci_flat` on `rms_kappa` (`0.1409 / 0.1485` vs `0.1211 / 0.1358`) due to two concrete kinetic bottlenecks — NOT thermodynamic competition (the ideal Néel flat torus sits `97–147` energy units below the frozen states):

1. **Multi-copy ($q = 4$) spin-glass domain misalignment**: Independent copies froze into mutually misaligned Néel domains (`mean |S_a . S_b|/N = 0.848 / 0.728`, `min = 0.438`), creating `13.6%–15.1%` partially frustrated edges that acted as quenched pinning disorder blocking curvature relaxation.
2. **Shallow annealing depth & low starting temperature**: Only `12,000` single MC steps (`~94–125` proposals/edge; `~340` accepted graph moves under `gamma = 24.0`), starting at `T = 2.50`.

`EXP-032` directly resolves both bottlenecks inside the **exact same single coordinate-free Hamiltonian** (ZERO hard degree-4 constraint, ZERO hard bipartition constraint, ZERO explicit square counting, ZERO coordinates) by:
- Replacing `q = 4, J = -0.60` with a **single ($q = 1$) antiferromagnetic spin field** at matched per-edge coupling **`J = -2.40`** (preserving identical degree-4 equilibrium and per-edge spin scale `|J| q = 2.40`, while mathematically eliminating inter-copy spin-glass domain walls).
- Increasing annealing depth **`6x`** to **`72,000` MC steps/run** (`16` geometric stages `x 4,500` steps/stage) starting strictly **paramagnetic** at **`T_START = 8.00 > T_c^{Bethe}(z=4, |J|=2.40) = 6.92`** down to **`T_END = 0.08`**, with `8` single-spin heat-bath updates per graph proposal.
- Adding **anti-tube macroscopic 2D geometry diagnostics** inspired by Role 6's `EXP-030` Section 6 audit and `openai/math` Family `336` (Urysohn width vs spectral curvature): exact `node_connectivity`, `bal_cut` (deterministic Fiedler spectral ordering + local Kernighan–Lin bisection refinement), `d_s_loc(t)` at `t in {4, 6, 8, 12, 15}` with saturation ratio `p6_over_inv_n`, and a permutation-invariant discrete Reeb/Urysohn 1-width proxy **`reeb_1width`** (minimum over all sources $s \in V$ of the maximum intrinsic $d_G$-diameter of 2-step connected components within BFS distance layers $L_r(s)$: separates true 2D tori like $C_8 \square C_8 \to 8$ (`ratio = 1.000`) from 1D tubes like $C_4 \square C_{16} \to 6$ (`ratio = 0.600`)).

---

## 2. Exact Hamiltonian, State Space & Monte Carlo Kernel

On the state space of pairs $(S, G)$ where $G = (V, E)$ is a **connected simple graph** on $N \in \{48, 64\}$ vertices and $S \in \{-1, +1\}^N$ ($q = 1$):

$$H(S, G) = -J \sum_{\{i,j\} \in E(G)} S_i S_j + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^{N} (d_i - 4)^2,$$

where $\kappa_{\mathrm{OR}}(u, v) := 1 - W_1(\mu_u, \mu_v)$ is the exact $\alpha_{\mathrm{ORC}} = \frac{1}{2}$ lazy-walk 1-Wasserstein Ollivier–Ricci curvature computed via exact integer min-cost flow (`_exact_orc_edge_int_mcf`, vertex-permutation-invariant to `0.0` difference, bit-exact against SciPy HiGHS LP).

### Experimental Arms (`4 arms x 2 sizes x 8 seeds = 64 runs`)

| Arm Name | `q` | `J` | `gamma` | `lam` | Role |
|---|---:|---:|---:|---:|---|
| `af_q1_deep_ricci_flat` | `1` | `-2.40` | `24.0` | `6.0` | Primary single-rule $q=1$ AF + exact LP Ricci-flatness |
| `pure_deep_ricci_flat` | `1` | `0.00` | `24.0` | `6.0` | Matched-depth pure curvature control (causal spin ablation) |
| `af_q1_only_null` | `1` | `-2.40` | `0.0` | `6.0` | Zero-curvature $q=1$ AF bipartite null |
| `deg4_null` | `1` | `0.00` | `0.0` | `6.0` | Soft degree-4 random null |

### Exact Detailed-Balance Update Kernel & Annealing Schedule
- **Initialization**: Connected Erdős–Rényi graph $G(N, p = 4/(N-1))$ (exact rejection/bridging helper as in `EXP-030`) and uniform i.i.d. spins $S \in \{-1, +1\}^N$.
- **Schedule**: `16` geometric temperature stages from `T_START = 8.00` to `T_END = 0.08`, `4,500` MC steps/stage (`72,000` MC steps/run total).
- **Per MC Step**:
  1. When `J != 0`: `8` uniform vertex picks, each updated by exact single-spin Gibbs heat-bath $P(S_i = +1) = (1 + e^{-2 J h_i / T})^{-1}$.
  2. One connected graph move (50/50 split):
     - **Connected single-edge add/delete** with exact Hastings ratio using iterative Tarjan non-bridge enumeration (`_list_non_bridges_numba`) and exact boundary factors (`b_cur == 0 -> p_add = 1`, `a_cnt == 0 -> p_del = 1`).
     - **Symmetric connected 2-edge switch** $(u, v), (x, y) \to (u, x), (v, y)$ rejecting self-loops, multi-edges, and disconnected proposals.
- **Exact Incremental Local ORC**: Recomputes $\kappa_{\mathrm{OR}}(a, b)$ strictly for present edges intersecting the union of closed 1-neighborhoods of toggled endpoints ($U = N_{\mathrm{old}}[u] \cup N_{\mathrm{old}}[v]$ or union of four closed 1-neighborhoods for switches). Full recomputation invariants (`A2`, `deg`, `sum_k2 < 1e-10`, `kmat < 1e-12`, connectivity) are asserted at the end of every run.

---

## 3. Pre-Registered Observables

Recorded for every one of the `64` final graphs in `results/EXP-032/runs.csv` (with all adjacency & spin arrays archived in `results/EXP-032/final_graphs.npz` and `N = 48, s = 0` real-data 3D trajectory snapshots in `results/EXP-032/q1_deep_movie_data.json`):

- Degree & energy: `n_edges`, `mean_deg`, `frac_deg4`, `final_energy`, `acc_rate`.
- Curvature: `mean_kappa`, `rms_kappa`, `frac_flat_edges` ($|\kappa_{\mathrm{OR}}| < 10^{-9}$), `frac_all_flat_verts`.
- Local cycles & spins: `triangles`, `triangles_per_n`, `squares`, `squares_per_n`, `pentagons`, `pentagons_per_n`, `odd_cycle_free` (`nx.is_bipartite`), `frustrated_edge_frac`.
- Non-pinched connectivity & cuts: `node_connectivity`, `is_3connected` (`>= 3`), `lambda_2`, `bal_cut` (minimum balanced bisection cut from deterministic Fiedler ordering + local Kernighan–Lin refinement), `sweep_cut_min` (minimum cut along Fiedler sweep for $k \in [\lfloor N/4 \rfloor, \lceil 3N/4 \rceil]$).
- Intrinsic spatial geometry & anti-tube width: `mean_dist`, `diam`, `rewired_mean_dist` (`5` connected degree-preserving rewires), `dist_ratio_vs_rewired`, `dist_ratio_vs_bipartite_rewired` (for bipartite runs), `d_s_loc_4`, `d_s_loc_6`, `d_s_loc_8`, `d_s_loc_12`, `d_s_loc_15`, `p6_over_inv_n`, `reeb_1width`, `reeb_1width_over_diam`.
- Secondary discovery flag (non-gating): `perfect_flat_surface` (`odd_cycle_free and frac_deg4 == 1.0 and rms_kappa < 1e-9 and node_connectivity >= 3`).

All 95% confidence intervals use `2,000`-replicate percentile bootstrap (`boot_rng` from `child_streams[-1]`).

---

## 4. Pre-Registered Hypotheses & Exact Pass/Fail Gates

### `H076a`: Single-Copy ($q=1$) AF Spin + 6x Deep Annealing Unlocks Spontaneous Bipartition and Deeper Exact Ricci Flatness
- **Gate `H076a_g1_bipartition_and_flatness`**: **PASS** iff at **BOTH** `N = 48` and `N = 64`, `af_q1_deep_ricci_flat` satisfies ALL of:
  1. `bipartite_count >= 6` (out of `8`), `triangles_per_n.mean <= 0.02`, `pentagons_per_n.mean <= 0.05`, and `triangles_per_n.ci_hi < pure_deep_ricci_flat.triangles_per_n.ci_lo`.
  2. `rms_kappa.mean <= 0.090`, `frac_flat_edges.mean >= 0.55`, `rms_kappa.ci_hi < pure_deep_ricci_flat.rms_kappa.ci_lo`, and `rms_kappa.ci_hi < af_q1_only_null.rms_kappa.ci_lo`.
  3. `3.85 <= mean_deg.mean <= 4.15`.
- **Verdict Mapping**: `H076a = OBSERVED` iff `H076a_g1_bipartition_and_flatness` passes; otherwise `REFUTED`.

### `H076b`: Single-Rule $q=1$ AF + Deep Exact Ricci Flatness Produces Non-Pinched, Anti-Tube, Size-Growing 2D Spatial Extension
- **Gate `H076b_g2_non_pinched_2d_extension`**: **PASS** iff `af_q1_deep_ricci_flat` satisfies ALL of:
  1. At **BOTH** `N = 48` and `N = 64`: `n_3connected >= 6` (out of `8`) AND `min_bal_cut_3c >= 8`.
  2. At **BOTH** `N = 48` and `N = 64`: among 3-connected runs, `dist_ratio_3c.mean >= 1.18`, `dist_ratio_3c.ci_lo > 1.12`, `dist_ratio_3c.ci_lo > af_q1_only_null.dist_ratio_vs_rewired.ci_hi`, and `dist_ratio_3c.ci_lo > deg4_null.dist_ratio_vs_rewired.ci_hi`.
  3. At **BOTH** `N = 48` and `N = 64`: among 3-connected bipartite runs, `dist_ratio_bip_3c.mean >= 1.15`, `dist_ratio_bip_3c.ci_lo > 1.10`, and `dist_ratio_bip_3c.ci_lo > af_q1_only_null.dist_ratio_vs_bipartite_rewired.ci_hi` (when defined).
  4. Size scaling & anti-tube 2D geometry: `mean_dist.ci_lo(N=64) > mean_dist.ci_hi(N=48)`, and at `N = 64`, `d_s_loc_15.mean >= 1.60`, `p6_over_inv_n.mean >= 2.0`, `reeb_1width.mean >= 6.0`, and `reeb_1width_over_diam.mean >= 0.70`.
- **Verdict Mapping**: `H076b = OBSERVED` iff `H076b_g2_non_pinched_2d_extension` passes; otherwise `REFUTED`.

---

## 5. Planned Verification & Adversarial Audit Protocol

1. Freeze this `SPECIFICATION.md` in Git strictly before writing any code.
2. Implement and commit `experiments/EXP-032/run_exp032.py`, `tests/test_exp032.py` (exact incremental local ORC parity, exact `N = 4` coupled `q = 1` spin-Ricci Boltzmann detailed balance, `reeb_1width` & `bal_cut` reference geometry tests including permutation invariance), `reports/verification/check_032.py` (zero-import SciPy HiGHS LP verifier), `src/emergence/visualize_exp032.py`, and `assets/render_exp032_movie.py` before generating primary data.
3. Run `EXP-032`, execute `tests/test_exp032.py` and `reports/verification/check_032.py`, render and visually inspect the 4-panel figure and animated 3D movie contact sheet, and launch an independent Role 6 adversarial audit (`reports/negative_results/adversarial_review_exp032.md`) before crediting any result or pushing to `origin/main`.
