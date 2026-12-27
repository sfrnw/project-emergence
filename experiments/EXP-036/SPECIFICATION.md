# EXP-036 Pre-Registration Specification (`H078a`, `H078b`)

**Date Frozen**: 2026-12-27  
**Experiment ID**: `EXP-036`  
**Worktree / Branch**: `project-emergence-neon` (`neon/exp036-cn2-ricci-crystallization`)  
**Parent Commit**: `769ef37` (`EXP-034` complete, Role 6 audited)  
**Paired Formal Proofs**:
- **New Theorem (Frozen Simultaneously)**: `mathematics/proofs/cn2_ricci_flat_surface_theorem.md` (Theorem 1: exact equivalence of $H(S, G) = -2|J|N$ under $q=1$ AF spins + exact LP $\kappa_{\mathrm{OR}}^2$ + soft degree-4 + purely 2-hop local congestion $\eta \sum_{u<v} \max(0, (A^2)_{uv} - 2)^2$ to closed flat Euclidean $2$-manifolds $T^2$ or $K^2$, ZERO square counting!)
- **Formal Re-Audit**: Patched `mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md` (from `769ef37`, pending Role 6 re-audit of Proposition 3).

**Pre-Registered Hypotheses**: `H078a`, `H078b`  
**Fresh Disjoint Seed Stream**: `np.random.SeedSequence([36036, 71])`  
**Compute & Storage Budgets**: Runtime `<= 240 s` (wall-clock across up to `8` CPU workers); total saved outputs in `results/EXP-036/` `<= 15 MB`.

---

## 1. Scientific Motivation & Direct Resolution of `EXP-034`

In `EXP-034`, our balanced spin–Ricci Hamiltonian (`pt_wolff_balanced`) achieved **`12/12` `|M| = 0`**, **`11/12` spontaneous bipartition**, **`12/12` 4-connected**, and up to **`94.4%` exact Ricci-flat edges** (`sa_af_ricci_ctrl N=36 s3`), yet crystallized `0/48` perfect flat surfaces because `19%–40%` of edges leaked into **$K_{2,3}$-branched 3-square flat local minima** (`kappa_OR = 0` via $M(e) = 2$ without enforcing `2` squares per edge!).

Our paired proof (`mathematics/proofs/cn2_ricci_flat_surface_theorem.md`) proves that adding the **strictly 2-hop local, coordinate-free, zero-square-counting** common-neighbor congestion term
$$E_{\mathrm{cong}}(G) := \eta \sum_{1 \le u < v \le N} \max\!\big(0,\; (A^2)_{uv} - 2\big)^2$$
to the exact same coupled Hamiltonian
$$H(S, G) = -J \sum_{\{i,j\} \in E(G)} S_i S_j + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^{N} (d_i - 4)^2 + E_{\mathrm{cong}}(G)$$
(with $2\lambda > |J|$) makes **$H(S, G) = -2|J|N$ hold IF AND ONLY IF** the $4$-cycle complex $\mathcal{K}(G)$ is a **closed, connected, flat Euclidean $2$-manifold ($T^2$ or $K^2$)** — eliminating ALL $K_{2,3}$ branches and ALL 1D $C_{2L}[2K_1]$ blow-ups at `O(deg)` incremental cost using the already-maintained $A^2$ matrix, with **ZERO hard degree-4, ZERO hard bipartition, ZERO explicit square counting, and ZERO coordinates**!

`EXP-036` tests whether random connected Erdős–Rényi graphs under this single coordinate-free rule **spontaneously crystallize into exact defect-free closed flat 2D surfaces (`rms_kappa == 0.000`, `100%` exact flat edges, `100%` 2-square manifold patches, `H = -2|J|N`)** across $N \in \{36, 48\}$.

---

## 2. Experimental Arms & Sampling Protocol (`4 arms x 2 sizes x 8 seeds = 64 jobs`)

System sizes: **$N \in \{36, 48\}$** (`8` seeds/arm/size, `64` total jobs).

| Arm Name | Sampler | `J` | `gamma` | `lam` | `eta` | Total MC Steps / Job | Role |
|---|---|---:|---:|---:|---:|---:|---|
| `cn2_af_ricci_sa_wolff` | SA + exact AF Wolff (`20` stages, `T=7.50->0.06`) | `-3.00` | `16.0` | `7.5` | `4.0` | `160,000` | Primary single-rule crystallization arm |
| `no_cn2_af_ricci_sa_wolff` | SA + exact AF Wolff (`20` stages, `T=7.50->0.06`) | `-3.00` | `16.0` | `7.5` | `0.0` | `160,000` | Exact causal ablation of 2-hop congestion (`eta=0`) |
| `cn2_pure_ricci_sa` | SA (`20` stages, `T=7.50->0.06`, no spins) | `0.00` | `16.0` | `7.5` | `4.0` | `160,000` | Exact causal ablation of AF spins (`J=0`) |
| `cn2_af_ricci_pt_wolff` | `R = 12` transition-concentrated PT + AF Wolff | `-3.00` | `16.0` | `7.5` | `4.0` | `192,000` (`640` rd x `25` st x `12` rep) | Transition-focused PT replica-exchange comparison |

### Exact Kernel Details
- **Incremental $E_{\mathrm{cong}}$**: Maintained bit-exact inside `_toggle_edge_A2_deg` (whenever `A2[u, w]` or `A2[v, w]` changes by `±1`, `sum_cong` updates by `max(0, new - 2)^2 - max(0, old - 2)^2`), verified against full $O(N^2)$ recomputation at the end of every run.
- **SA + exact AF Wolff**: `20` geometric stages from `T = 7.50` to `T = 0.06`, `8,000` MC steps/stage (`160,000` steps/run), `4` single-spin heat-bath picks/step + `1` exact AF Wolff cluster flip every `10` steps (when `J != 0`) + `1` exact detailed-balance connected graph move (50% exact-Hastings connected add/del, 50% symmetric connected 2-edge switch).
- **Transition-concentrated PT ladder (`R = 12`)**: Explicitly concentrates replicas across the ordering/annealing cliff `[0.45, 5.50]` identified by Role 6 in `EXP-034`:
  `T = [0.08, 0.22, 0.45, 0.72, 1.02, 1.38, 1.82, 2.35, 3.00, 3.85, 4.95, 6.50]`.
  Tracks exact `pt_swap_rate`, `min_adj_swap_rate`, and `pt_round_trips` (number of completed `Hot (r=11) -> Cold (r=0) -> Hot (r=11)` or `Cold -> Hot -> Cold` traversals by tracked walkers!) with unbiased `r = 0` final readout.

---

## 3. Pre-Registered Observables & Exact Manifold Classification

Recorded for all `64` final graphs in `results/EXP-036/runs.csv` (all adjacency & spin arrays archived in `results/EXP-036/final_graphs.npz`, plus `N = 48, seed = 0` 3D movie in `results/EXP-036/cn2_ricci_movie_data.json`):

- Standard observables (identical definitions to `EXP-034`): `final_energy`, `energy_gap_to_min` (`final_energy - (-2*|J|*N)`), `e_cong`, `max_cn`, `n_cn_gt2_pairs`, `abs_magnetization`, `zero_mag`, `mean_deg`, `frac_deg4`, `mean_kappa`, `rms_kappa`, `frac_flat_edges`, `frac_all_flat_verts`, `triangles_per_n`, `squares_per_n`, `pentagons_per_n`, `frac_edges_in_2sq`, `frac_edges_in_gt2_sq`, `odd_cycle_free`, `frustrated_edge_frac`, `node_connectivity`, `is_3connected`, `lambda_2`, `bal_cut`, `sweep_cut_min`, `mean_dist`, `diam`, `reeb_1width`, `reeb_1width_over_diam`, `dist_ratio_vs_rewired`, `dist_ratio_vs_bipartite_rewired`, `d_s_loc_4..15`, `p6_over_inv_n`, `acc_rate`, `pt_swap_rate`, `min_adj_swap_rate`, `pt_round_trips`.
- **Exact Perfect Flat 2D Surface Flag**: `perfect_flat_surface` = `bool(odd_cycle_free and frac_deg4 == 1.0 and rms_kappa < 1e-9 and n_cn_gt2_pairs == 0 and node_connectivity >= 3)` (by Theorem 1, every such graph is certified to be a closed flat Euclidean torus $T^2$ or Klein bottle $K^2$!). For every `perfect_flat_surface`, we additionally record `surface_orientable` (`True` = flat torus $T^2$, `False` = flat Klein bottle $K^2$, computed by orienting the 4-cycle faces along shared edges via BFS!).

All 95% CIs use `2,000`-replicate percentile bootstrap (`boot_rng` from `child_streams[-1]`).

---

## 4. Pre-Registered Hypotheses & Benchmark-Calibrated Pass/Fail Gates

*(Benchmarks verified in `EXP-034`: ideal flat torus $C_6 \square C_6$ at `N = 36` gives `dist_ratio_bip = 1.120`, `bal_cut = 12`, `d_s_loc_15 = 1.66`; ideal $C_6 \square C_8$ at `N = 48` gives `dist_ratio_bip = 1.189`, `bal_cut = 12`, `d_s_loc_15 = 1.83`, `reeb_1width = 6`.)*

### `H078a`: Adding Purely 2-Hop Local Congestion Eliminates $K_{2,3}$ Non-Manifold Traps and Unlocks High-Rate Exact Ricci-Flatness & Spontaneous Bipartition
- **Gate `H078a_g1_cn2_eliminates_k23_and_deepens_flatness`**: **PASS** iff at **BOTH** `N = 36` and `N = 48`, `cn2_af_ricci_sa_wolff` satisfies ALL of:
  1. `bipartite_count >= 6` (out of `8`), `zero_mag_count >= 7` (out of `8`), and `3.95 <= mean_deg.mean <= 4.05`.
  2. `frac_edges_in_gt2_sq.mean <= 0.02` AND `frac_edges_in_gt2_sq.ci_hi < no_cn2_af_ricci_sa_wolff.frac_edges_in_gt2_sq.ci_lo`.
  3. `rms_kappa.mean <= 0.075`, `frac_flat_edges.mean >= 0.85`, `frac_edges_in_2sq.mean >= 0.85`, AND `rms_kappa.ci_hi < cn2_pure_ricci_sa.rms_kappa.ci_lo`.
- **Verdict Mapping**: `H078a = OBSERVED` iff `H078a_g1_cn2_eliminates_k23_and_deepens_flatness` passes; otherwise `REFUTED`.

### `H078b`: Single-Rule Coordinate-Free Crystallization Into Exact Defect-Free Closed Flat 2D Surfaces ($T^2 / K^2$) With Non-Pinched, Anti-Tube 2D Geometry
- **Gate `H078b_g2_perfect_flat_2d_crystallization`**: **PASS** iff `cn2_af_ricci_sa_wolff` satisfies ALL of:
  1. **Exact defect-free flat 2D surface crystallization (`rms_kappa == 0`, `H = -2|J|N`, closed flat $T^2$ or $K^2$)**: `perfect_flat_surface_count >= 3` (out of `8`) at `N = 36` AND `>= 1` (out of `8`) at `N = 48`, strictly exceeding BOTH `no_cn2_af_ricci_sa_wolff` and `cn2_pure_ricci_sa` at both sizes.
  2. **Non-pinched 3-connectivity & benchmark-calibrated 2D spatial extension**: at BOTH `N = 36` and `N = 48`, `n_3connected >= 7` (out of `8`), `min_bal_cut_3c >= 10`, `dist_ratio_bip_3c.mean >= 1.10` (`ci_lo > 1.07`) at `N = 36`, and `dist_ratio_bip_3c.mean >= 1.16` (`ci_lo > 1.12`) at `N = 48`.
  3. **Size growth & anti-tube 2D geometry**: `mean_dist.ci_lo(N=48) > mean_dist.ci_hi(N=36)`, and at `N = 48`, `d_s_loc_15.mean >= 1.65`, `p6_over_inv_n.mean >= 2.0`, and `reeb_1width.mean >= 5.5`.
- **Verdict Mapping**: `H078b = OBSERVED` iff `H078b_g2_perfect_flat_2d_crystallization` passes; otherwise `REFUTED`.

---

## 5. Planned Verification & Adversarial Audit Protocol

1. Freeze `mathematics/proofs/cn2_ricci_flat_surface_theorem.md` and this `SPECIFICATION.md` in Git strictly before writing any code.
2. Implement and commit `experiments/EXP-036/run_exp036.py`, `tests/test_exp036.py` (exact incremental `sum_cong` parity across 200 toggles + 200 switches, exact `N = 4` Boltzmann detailed balance INCLUDING `eta > 0`, Theorem 1 verification on flat tori, Klein bottles, and $C_{2L}[2K_1]$, and orientability classifier check on $T^2$ vs $K^2$), `reports/verification/check_036.py`, `src/emergence/visualize_exp036.py`, and `assets/render_exp036_movie.py` strictly before generating primary data.
3. Run `EXP-036`, verify raw data and visuals, and launch an independent Role 6 audit covering: (a) formal re-audit of patched `ricci_flat_quantization_and_k23_nonmanifolds.md`, (b) formal audit of `cn2_ricci_flat_surface_theorem.md`, and (c) full zero-import audit of `EXP-036` and its Evidence Ledger implications (`SPACE` / `REALITY`!).
