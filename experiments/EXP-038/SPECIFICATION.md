# EXP-038 Pre-Registration Specification (`H079a`, `H079b`)

**Date Frozen**: 2026-12-27  
**Experiment ID**: `EXP-038`  
**Worktree / Branch**: `project-emergence-neon` (`neon/exp038-gentle-cn2-crystallization`)  
**Parent Commit**: `23cd279` (`EXP-036` complete, Role 6 audited, Theorem #12 certified)  
**Paired Formal Proof Re-Audit**: Patched `mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md` (2-line Proof item 3 fix applied in `23cd279`; candidate for `proved_theorems: 12 -> 13`)  
**Pre-Registered Hypotheses**: `H079a`, `H079b`  
**Fresh Disjoint Seed Stream**: `np.random.SeedSequence([38038, 73])`  
**Compute & Storage Budgets**: Runtime `<= 240 s` (wall-clock across up to `8` CPU workers); total saved outputs in `results/EXP-038/` `<= 15 MB`.

---

## 1. Scientific Motivation & Stage 2 (`SPACE`) Promotion Rationale

In `EXP-036` (`23cd279`), two landmark results converged:
1. **Theorem 1 (`cn2_ricci_flat_surface_theorem.md`, certified `[DERIVED]`, `proved_theorems = 12`)**: Under the single coordinate-free, zero-square-counting Hamiltonian
   $$H(S, G) = -J \sum_{\{i,j\} \in E(G)} S_i S_j + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^N (d_i - 4)^2 + \eta \sum_{u < v} \max\!\big(0,\; (A^2)_{uv} - 2\big)^2$$
   with $J < 0, \gamma > 0, \eta > 0, 2\lambda > |J|$, $H(S, G) \ge -2|J|N$ with equality **if and only if** the 4-cycle complex $\mathcal{K}(G)$ is a compact, connected, closed flat Euclidean $2$-manifold (flat torus $T^2$ or flat Klein bottle $K^2$).
2. **First Single-Rule Coordinate-Free Crystallization & Exact `eta` Barrier Diagnosis**:
   - The pure 3-term ablation (`eta = 0.0`, zero hard degree-4, zero hard bipartition, zero square counting, zero `cn <= 2`, zero coordinates) crystallized **TWO** random Erdős–Rényi graphs at `N = 36` into exact defect-free closed flat 2D manifolds (`s1` twisted circulant torus $\mathrm{Cay}(\mathbb{Z}_{36}, \{\pm 1, \pm 5\})$ and `s4` diagonal-glide Klein bottle; `H = -216.0, rms_kappa = 0.000, max_cn = 2, chi = 0`).
   - Meanwhile, strong `eta = 4.0` eliminated `100%` of `cn > 2` pairs yet flipped `5/7` downhill defect-healing switches uphill across `cn = 3` transition states, whereas Role 6 proved **gentle `eta = 0.5`** blocks **`0/7` (`0%`)** of downhill healing moves while still exponentially suppressing every $K_{2,3}$ trap and $C_{2L}[2K_1]$ blow-up at low temperature (`0.5 >> T_end = 0.04`).

`EXP-038` prospectively tests **gentle congestion (`eta = 0.5`)** + deeper SA-Wolff (`260,000` MC steps/run including a `6`-stage cold polish) alongside a prospective fresh-seed replication of `eta = 0.0` (`pure_3term_eta00`) and a matched-depth spin ablation (`no_spin_eta05_null`) across **$N \in \{36, 48\}$**.

---

## 2. Experimental Arms & Sampling Protocol (`3 arms x 2 sizes x 8 seeds = 48 jobs`)

| Arm Name | Sampler | `J` | `gamma` | `lam` | `eta` | Total MC Steps / Job | Role |
|---|---|---:|---:|---:|---:|---:|---|
| `gentle_cn2_eta05` | Deep SA + exact AF Wolff + cold polish | `-3.00` | `16.0` | `7.5` | `0.50` | `260,000` (`26` stages x `10,000`) | Primary single-rule crystallization arm |
| `pure_3term_eta00` | Deep SA + exact AF Wolff + cold polish | `-3.00` | `16.0` | `7.5` | `0.00` | `260,000` (`26` stages x `10,000`) | Prospective `eta = 0` replication & `eta` causal ablation |
| `no_spin_eta05_null` | Deep SA + cold polish (no spins) | `0.00` | `16.0` | `7.5` | `0.50` | `260,000` (`26` stages x `10,000`) | Exact causal spin ablation at matched `eta = 0.5` |

### Exact Annealing + Cold-Polish Schedule (`26` stages x `10,000` MC steps = `260,000` steps/run)
- **Initialization**: Random connected Erdős–Rényi graph $G(N, p = 4/(N-1))$ and uniform i.i.d. spins $S \in \{-1, +1\}^N$ ($q = 1$).
- **Stages `1..20`** (`200,000` steps): Geometric cooling from `T = 6.50` to `T = 0.12`.
- **Stages `21..26`** (`60,000` steps, cold defect-annihilation polish): `T = [0.22, 0.16, 0.12, 0.09, 0.06, 0.04]` (brief mild re-warm to `0.22` followed by slow freeze to `0.04` to annihilate residual 1–2-switch defects).
- **Per MC Step**: When `J != 0`, `4` uniform single-spin Gibbs heat-bath updates + `1` exact antiferromagnetic Wolff cluster flip every `10` steps; followed by `1` exact detailed-balance connected graph move (50% exact-Hastings connected add/del via iterative Tarjan non-bridges, 50% symmetric connected 2-edge switch) with exact incremental local integer-MCF Ollivier–Ricci updates and exact integer incremental `sum_cong`.

---

## 3. Pre-Registered Observables

Identical exact definitions to `EXP-036` recorded for all `48` final graphs in `results/EXP-038/runs.csv` (all adjacency & spin arrays archived in `results/EXP-038/final_graphs.npz`, plus `N = 48, seed = 0` 3D movie in `results/EXP-038/gentle_cn2_movie_data.json`):

- `final_energy`, `energy_gap_to_min` (`final_energy - (-2*|J|*N)`), `e_cong`, `sum_cong`, `max_cn`, `n_cn_gt2_pairs`, `abs_magnetization`, `zero_mag`, `n_edges`, `mean_deg`, `frac_deg4`, `mean_kappa`, `rms_kappa`, `frac_flat_edges`, `frac_all_flat_verts`, `triangles_per_n`, `squares_per_n`, `pentagons_per_n`, `frac_edges_in_2sq`, `frac_edges_in_gt2_sq`, `odd_cycle_free`, `frustrated_edge_frac`, `node_connectivity`, `is_3connected`, `lambda_2`, `bal_cut`, `sweep_cut_min`, `mean_dist`, `diam`, `reeb_1width`, `reeb_1width_over_diam`, `dist_ratio_vs_rewired`, `dist_ratio_vs_bipartite_rewired`, `d_s_loc_4..15`, `p6_over_inv_n`, `acc_rate`, `perfect_flat_surface`, `surface_orientable` (`torus` / `klein`).

All 95% CIs use `2,000`-replicate percentile bootstrap (`boot_rng` from `child_streams[-1]`).

---

## 4. Pre-Registered Hypotheses & Exact Pass/Fail Gates

### `H079a`: Gentle 2-Hop Local Congestion (`eta = 0.5`) + Deep SA-Wolff Unlocks Multi-Size Single-Rule Crystallization of Exact Defect-Free Closed Flat 2D Manifolds ($T^2 / K^2$)
- **Gate `H079a_g1_multi_size_flat_manifold_crystallization`**: **PASS** iff `gentle_cn2_eta05` satisfies ALL of:
  1. **Multi-size exact defect-free flat 2D manifold crystallization (`perfect_flat_surface`: exact `rms_kappa == 0`, `n_cn_gt2_pairs == 0`, bipartite, 4-regular, 3-connected, `H == -2|J|N`)**:
     - `N = 36`: `perfect_flat_surface_count >= 4` (out of `8`) AND `> no_spin_eta05_null.perfect_flat_surface_count`.
     - `N = 48`: `perfect_flat_surface_count >= 2` (out of `8`) AND `> no_spin_eta05_null.perfect_flat_surface_count`.
  2. **Spontaneous bipartition, zero magnetization & $K_{2,3}$ suppression** at **BOTH** `N = 36` and `N = 48`:
     - `bipartite_count >= 7` (out of `8`), `zero_mag_count >= 7` (out of `8`), `3.98 <= mean_deg.mean <= 4.02`.
     - `frac_edges_in_gt2_sq.mean <= 0.03` AND `frac_edges_in_gt2_sq.ci_hi < pure_3term_eta00.frac_edges_in_gt2_sq.ci_lo`.
  3. **Ensemble flatness & emergent pure 2-square structure (zero square counting)** at **BOTH** `N = 36` and `N = 48`:
     - `rms_kappa.mean <= 0.065`, `frac_flat_edges.mean >= 0.88`, `frac_edges_in_2sq.mean >= 0.88`, AND `rms_kappa.ci_hi < no_spin_eta05_null.rms_kappa.ci_lo`.
- **Verdict Mapping**: `H079a = OBSERVED` iff `H079a_g1_multi_size_flat_manifold_crystallization` passes; otherwise `REFUTED`.

### `H079b`: Non-Pinched, Anti-Tube, Size-Growing 2D Macroscopic Geometry & Prospective Pure 3-Term (`eta = 0`) Crystallization Replication
- **Gate `H079b_g2_non_pinched_2d_geometry_and_replication`**: **PASS** iff ALL of:
  1. `gentle_cn2_eta05` at **BOTH** `N = 36` and `N = 48`: `n_3connected == 8` (out of `8`), `min_bal_cut_3c >= 10`, `dist_ratio_bip_3c.mean >= 1.10` (`ci_lo > 1.07`) at `N = 36`, and `dist_ratio_bip_3c.mean >= 1.15` (`ci_lo > 1.11`) at `N = 48`.
  2. `gentle_cn2_eta05` size scaling & anti-tube 2D geometry: `mean_dist.ci_lo(N=48) > mean_dist.ci_hi(N=36)`, and at `N = 48`, `d_s_loc_15.mean >= 1.68`, `p6_over_inv_n.mean >= 2.0`, and `reeb_1width.mean >= 5.5`.
  3. Prospective fresh-seed replication of `EXP-036`: `pure_3term_eta00` achieves `perfect_flat_surface_count >= 2` (out of `8`) at `N = 36`.
- **Verdict Mapping**: `H079b = OBSERVED` iff `H079b_g2_non_pinched_2d_geometry_and_replication` passes; otherwise `REFUTED`.

---

## 5. Planned Verification & Adversarial Audit Protocol

1. Freeze this `SPECIFICATION.md` in Git strictly before writing any code.
2. Implement and commit `experiments/EXP-038/run_exp038.py`, `tests/test_exp038.py` (exact `N = 4` Boltzmann detailed balance at `eta = 0.50` + AF Wolff, incremental `sum_cong`/ORC parity, and exact verification of the patched `ricci_flat_quantization_and_k23_nonmanifolds.md` `bal_cut = 8` / lazy-walk prefactor $\frac{1}{2\sqrt{\pi t}}$ bounds!), `reports/verification/check_038.py`, `src/emergence/visualize_exp038.py`, and `assets/render_exp038_movie.py` strictly before generating primary data.
3. Run `EXP-038`, verify raw data and visuals, and launch an independent Role 6 audit covering: (a) final formal re-audit of `ricci_flat_quantization_and_k23_nonmanifolds.md` (`proved_theorems: 12 -> 13`), (b) full 100% zero-import HiGHS LP & topological classification audit of `EXP-038`, and (c) binding ruling on Stage 2 `SPACE` (`2/4 -> 3/4` if `H079a` and `H079b` pass cleanly!).
