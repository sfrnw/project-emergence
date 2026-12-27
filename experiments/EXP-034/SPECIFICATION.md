# EXP-034 Pre-Registration Specification (`H077a`, `H077b`)

**Date Frozen**: 2026-12-27  
**Experiment ID**: `EXP-034`  
**Worktree / Branch**: `project-emergence-neon` (`neon/exp034-pt-wolff-ricci-flat`)  
**Parent Commit**: `037b3e8` (`EXP-032` complete, Role 6 audited)  
**Paired Formal Proof (Frozen Simultaneously)**: `mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md` (Propositions 1–3)  
**Pre-Registered Hypotheses**: `H077a`, `H077b`  
**Fresh Disjoint Seed Stream**: `np.random.SeedSequence([34034, 67])`  
**Compute & Storage Budgets**: Runtime `<= 240 s` (wall-clock across up to `8` CPU workers); total saved outputs in `results/EXP-034/` `<= 15 MB`.

---

## 1. Scientific Motivation & Direct Resolution of `EXP-032`

Role 6's `EXP-032` forensic audit (`reports/negative_results/adversarial_review_exp032.md`) and our paired proof (`mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md`) established three exact structural facts for the single coordinate-free spin–Ricci Hamiltonian
$$H(S, G) = -J \sum_{\{i,j\} \in E(G)} S_i S_j + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^{N} (d_i - 4)^2, \qquad S \in \{-1, +1\}^N \;(q = 1):$$

1. **Exact Curvature Quantization (Proposition 1)**: On odd-(3,5)-free degree-4 edges, $\kappa_{\mathrm{OR}}(u, v) = (M(u, v) - 2)/4 \in \{-1/2, -1/4, 0, +1/4\}$.
2. **Exact Sublattice Magnetization Conservation Trap (Proposition 2)**: On 4-regular graphs, $|E_{++}| - |E_{--}| = 2M$, so freezing with $|M| = 2$ under single-spin cooling (`8/15` non-bipartite seeds in `EXP-032`) algebraically locks $\ge 4$ frustrated edges against all 2-edge switches behind a `+9.60` single-spin barrier.
3. **Exact 1D Ricci-Flat Non-Manifolds vs Exponential 2D Torus Entropy (Proposition 3)**: The 4-connected 1D blow-up $C_{2L}[2K_1]$ ($N = 4L \ge 12$, `5` squares/edge, `diam = N/4`, `d_s -> 1`) attains the **exact same global minimum energy** $H = -2|J|N$ as 2D flat tori $C_a \square C_b$ ($a, b \ge 6$), yet 2D tori outnumber $C_{2L}[2K_1]$ in labelled Boltzmann weight by $\ge 2^{N/2 - 3}$.

`EXP-034` tests the **true low-temperature equilibrium** of this exact same single coordinate-free Hamiltonian (ZERO hard degree-4, ZERO hard bipartition, ZERO explicit square counting, ZERO coordinates) by combining:
- **Exact Parallel Tempering (Replica Exchange)** across `R = 10` geometric temperatures (`T_0 = 0.12` to `T_9 = 7.50`), exchanging configurations between cold and hot paramagnetic replicas via exact Metropolis swap criterion $\min(1, \exp((\beta_r - \beta_{r+1})(H_r - H_{r+1})))$, AND
- **Exact Antiferromagnetic Wolff Cluster Flips** (exact detailed balance on arbitrary bipartite OR frustrated graphs: grow BFS cluster along satisfied edges $S_u S_w = -1$ with bond probability $p_{\mathrm{add}} = 1 - e^{-2|J|/T}$ and flip the cluster), which flip macroscopic spin domains in one move and directly unlock the $|M| = 2 \to M = 0$ conservation barrier!

---

## 2. Experimental Arms & Exact Sampling Protocol (`4 arms x 2 sizes x 6 seeds = 48 jobs`)

System sizes: **$N \in \{36, 48\}$** (both admit exact flat 2D square tori $C_6 \square C_6$ and $C_6 \square C_8$ as well as exact 1D flat blow-ups $C_{18}[2K_1]$ and $C_{24}[2K_1]$!).

| Arm Name | Sampler | `J` | `gamma` | `lam` | Total MC Steps / Job | Role |
|---|---|---:|---:|---:|---:|---|
| `pt_wolff_af_ricci` | `R = 10` PT + AF Wolff | `-2.40` | `24.0` | `6.0` | `180,000` (`600` rounds x `30` steps x `10` rep) | Exact `EXP-032` Hamiltonian with PT + Wolff |
| `pt_wolff_balanced` | `R = 10` PT + AF Wolff | `-3.00` | `12.0` | `7.5` | `180,000` (`600` rounds x `30` steps x `10` rep) | Lower $\gamma/|J| = 4$ balanced ratio with PT + Wolff |
| `pt_pure_ricci` | `R = 10` PT (no spins) | `0.00` | `24.0` | `6.0` | `180,000` (`600` rounds x `30` steps x `10` rep) | Pure curvature PT baseline |
| `sa_af_ricci_ctrl` | Single-chain SA (no PT, no Wolff) | `-2.40` | `24.0` | `6.0` | `180,000` (`16` stages x `11,250` steps) | Matched-compute single-chain SA causal ablation |

### Exact Per-Step Kernel & Cold-Replica Readout
- **Initialization**: Each replica (or SA chain) starts from an independent connected Erdős–Rényi graph $G(N, p = 4/(N-1))$ and i.i.d. spins $S \in \{-1, +1\}^N$.
- **Temperature ladder**: `R = 10` geometric temperatures from `T_0 = 0.12` to `T_9 = 7.50` (`T_9 > T_c^{\mathrm{Bethe}}(z=4, |J|=2.40) = 6.92`). In `sa_af_ricci_ctrl`, `16` geometric stages from `T_START = 7.50` to `T_END = 0.12`.
- **Per MC step** (within each replica or SA stage):
  1. When `J != 0`: `4` uniform single-spin Gibbs heat-bath updates; and in PT-Wolff arms, **every `10` MC steps**, `1` exact antiferromagnetic Wolff cluster flip (exact detailed balance with acceptance probability `1`).
  2. One exact detailed-balance connected graph move (50% exact-Hastings connected add/del via iterative Tarjan non-bridges, 50% symmetric connected 2-edge switch) using exact incremental local integer-MCF Ollivier–Ricci updates.
- **PT Replica Exchange**: At the end of each `30`-step round, attempt alternating even-pair `(0,1), (2,3), ...` and odd-pair `(1,2), (3,4), ...` Metropolis swaps using exact total energy $H(S, G)$.
- **Unbiased Readout**: Every PT arm reports strictly the final state of the **coldest replica (`r = 0, T_0 = 0.12`)** at round `600` (zero post-hoc cherry-picking across replicas or history).

---

## 3. Pre-Registered Observables

Recorded for all `48` final graphs in `results/EXP-034/runs.csv` (all adjacency & spin arrays archived in `results/EXP-034/final_graphs.npz`, plus `N = 48, seed = 0` coldest-replica 3D trajectory snapshots in `results/EXP-034/pt_wolff_movie_data.json`):

- Mixing & magnetization: `pt_swap_rate`, `min_adj_swap_rate`, `abs_magnetization` ($|M| = |\sum_i S_i|$), `zero_mag` ($|M| == 0$), `acc_rate`.
- Energy, degree & curvature: `final_energy`, `n_edges`, `mean_deg`, `frac_deg4`, `mean_kappa`, `rms_kappa`, `frac_flat_edges`, `frac_all_flat_verts`.
- Local cycles & $K_{2,3}$ branching: `triangles_per_n`, `squares_per_n`, `pentagons_per_n`, `odd_cycle_free`, `frustrated_edge_frac`, `frac_edges_in_2sq` (fraction of edges lying in exactly 2 squares), `frac_edges_in_gt2_sq` (fraction of edges lying in $\ge 3$ squares — $K_{2,3}$ non-manifold diagnostic).
- Connectivity, spatial extension & anti-tube geometry: `node_connectivity`, `is_3connected`, `lambda_2`, `bal_cut`, `sweep_cut_min`, `mean_dist`, `diam`, `reeb_1width`, `reeb_1width_over_diam`, `dist_ratio_vs_rewired`, `dist_ratio_vs_bipartite_rewired`, `d_s_loc_4`, `d_s_loc_6`, `d_s_loc_8`, `d_s_loc_12`, `d_s_loc_15`, `p6_over_inv_n`.
- Discovery flags: `perfect_flat_surface` (`odd_cycle_free and frac_deg4 == 1.0 and rms_kappa < 1e-9 and node_connectivity >= 3 and frac_edges_in_gt2_sq == 0.0`), `perfect_flat_nonmanifold` (`odd_cycle_free and frac_deg4 == 1.0 and rms_kappa < 1e-9 and frac_edges_in_gt2_sq > 0.0`).

All 95% confidence intervals use `2,000`-replicate percentile bootstrap (`boot_rng` from `child_streams[-1]`).

---

## 4. Pre-Registered Hypotheses & Exact Pass/Fail Gates

### `H077a`: Parallel Tempering + Exact AF Wolff Cluster Flips Break the $|M| = 2$ Magnetization Lock and Outperform Matched-Compute SA on the Exact Same Hamiltonian
- **Gate `H077a_g1_pt_wolff_vs_sa`**: **PASS** iff at **BOTH** `N = 36` and `N = 48`, `pt_wolff_af_ricci` satisfies ALL of:
  1. `pt_swap_rate.mean >= 0.10`, `zero_mag_count >= 5` (out of `6`), and `bipartite_count >= 4` (out of `6`) with `bipartite_count > sa_af_ricci_ctrl.bipartite_count`.
  2. `final_energy.ci_hi < sa_af_ricci_ctrl.final_energy.ci_lo`, `rms_kappa.mean <= 0.085`, and `frac_flat_edges.mean >= 0.70`.
  3. `3.90 <= mean_deg.mean <= 4.10`.
- **Verdict Mapping**: `H077a = OBSERVED` iff `H077a_g1_pt_wolff_vs_sa` passes; otherwise `REFUTED`.

### `H077b`: Balanced-Ratio ($\gamma/|J| = 4$) PT + AF Wolff Achieves High-Rate Spontaneous Bipartition and Non-Pinched, Anti-Tube 2D Spatial Extension
- **Gate `H077b_g2_balanced_bipartite_2d_extension`**: **PASS** iff `pt_wolff_balanced` satisfies ALL of:
  1. At **BOTH** `N = 36` and `N = 48`: `bipartite_count >= 5` (out of `6`), `n_3connected >= 5` (out of `6`), `min_bal_cut_3c >= 8`, `rms_kappa.mean <= 0.090`, and `frac_flat_edges.mean >= 0.65`.
  2. At **BOTH** `N = 36` and `N = 48`: among 3-connected bipartite runs, `dist_ratio_bip_3c.mean >= 1.15` and `dist_ratio_bip_3c.ci_lo > 1.08`.
  3. Size growth & anti-tube 2D separation from 1D $C_{24}[2K_1]$ (`d_s_loc_15 = 0.988`, `reeb_1width = 4`): `mean_dist.ci_lo(N=48) > mean_dist.ci_hi(N=36)`, and at `N = 48`, `d_s_loc_15.mean >= 1.50`, `p6_over_inv_n.mean >= 2.0`, and `reeb_1width.mean >= 5.0`.
- **Verdict Mapping**: `H077b = OBSERVED` iff `H077b_g2_balanced_bipartite_2d_extension` passes; otherwise `REFUTED`.

---

## 5. Planned Verification & Adversarial Audit Protocol

1. Freeze `mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md` and this `SPECIFICATION.md` in Git strictly before writing any code.
2. Implement and commit `experiments/EXP-034/run_exp034.py`, `tests/test_exp034.py` (exact `N = 4` Boltzmann detailed balance for BOTH the AF Wolff cluster kernel alone AND the full Parallel Tempering + AF Wolff + Connected Graph MH ladder across all `38` connected graphs, plus Proposition 1 & Proposition 3 exact numerical checks on $C_m[2K_1]$ for $m = 4..8$ and odd-(3,5)-free quantization!), `reports/verification/check_034.py` (zero-import SciPy HiGHS LP verifier), `src/emergence/visualize_exp034.py`, and `assets/render_exp034_movie.py` strictly before generating primary data.
3. Run `EXP-034`, execute tests and verifier, visually inspect the 4-panel figure and real-data 3D GIF contact sheet, and launch an independent Role 6 adversarial audit covering BOTH `EXP-034` and formal `[DERIVED]` certification of `ricci_flat_quantization_and_k23_nonmanifolds.md` (`proved_theorems: 11 -> 12` if accepted).
