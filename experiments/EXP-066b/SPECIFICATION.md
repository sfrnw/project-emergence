# EXP-066b Pre-Registered Specification — Interior-Band Continuous Plaquette Self-Wiring & Certified-Optimal Strictly-Local 2D Emergence (`N = 48, 64`; `n = 8` Paired Dense Starts)

**Status**: `PRE-REGISTERED (FROZEN STRICTLY BEFORE CODE & PRIMARY DATA)`  
**Date**: 2026-12-29  
**Certified Companion Theorem**: [Theorem #26 (`mathematics/proofs/continuous_plaquette_locality_theorem.md`)](../../mathematics/proofs/continuous_plaquette_locality_theorem.md) (Lean 4.37.1 machine-verified core in [`mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean`](../../mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean))  
**Target Frontier**: Stage 3 **`LOCALITY: 2/4 -> 3/4`** (implementing the exact two prescriptions from [`reports/negative_results/adversarial_review_exp066.md`](../../reports/negative_results/adversarial_review_exp066.md) Section 5 with zero threshold relaxation; pending independent Role 6 audit).  
**Seed Stream**: `np.random.SeedSequence([660662, 137])` (strictly disjoint from `EXP-066` `[66066, 131]`, all prior experiments `EXP-001..068`, and all in-memory pilot runs `[990662, 7]`).  
**Hard Compute & Output Budgets**: Wall-clock `<= 1500 s` (`ProcessPoolExecutor(max_workers=2)` for simulation + sequential zero-contention symmetric `150.0 s` HiGHS MILP at `N = 48`), total archived outputs `<= 15 MB`.

---

## 1. Scientific Motivation & Exact Role 6 Prescriptions From `EXP-066`

In `EXP-066` ([`adversarial_review_exp066.md`](../../reports/negative_results/adversarial_review_exp066.md)), `af_plaq_local` passed `19/22` archived sub-checks (`21/22` under standalone `120s` certified-optimal MILP) and `H096c` (`5/5`, `100%`), while Role 6 strictly held Stage 3 `LOCALITY` at `2/4` on two cleanly diagnosed issues:
1. **Boundary Phase-1 spin coupling `|J1| = 112.0 = 8 * alpha1`**: Sitting on the upper boundary of the degree-4 window $(6\alpha_1, 8\alpha_1) = (84, 112)$ allowed mild Phase-1 over-wiring (`N64_s4` had `135` edges, $\langle d \rangle = 4.22$), causing `1/16` seeds to dip to `33.86% < 35.0%` Phase-2 edge retention even though both pre-registered means passed (`55.25% >= 50%` and `47.20% >= 45%`).
2. **Under-budgeted `40.0 s` MILP time limit under sibling CPU contention**: `14/16` (`A1`) and `21/32` (`A`) hit `opt == True` at `40 s` during the primary run (overrunning the `420 s` budget), whereas standalone `120 s` MILP certified `48/48` `opt == True` with `7W/0L` (`A1`), `8W/0L` (`A vs bip_shuf`), and `7W/0L` (`A vs gen_shuf`).

`EXP-066b` executes the **exact two Role 6 prescriptions** on a fresh disjoint seed stream while keeping **ALL 22 pre-registered pass/fail thresholds identically as strict as `EXP-066` (zero threshold loosening)**:
1. Pull Phase-1 coupling strictly into the interior of $(6\alpha_1, 8\alpha_1)$: **`J1 = -108.0`** (`r = 7.714`, `alpha1 = 14.0`, `eta1 = 4.0`, `beta1 = 45.0`; spin-sign control `hebb_pos_plaq` uses `+108.0`; ablation control `af_ablate_b0` stays at `J1 = -98.0, beta1 = 0.0`).
2. Set symmetric `MILP_TIME_LIMIT = 150.0 s` (`mip_rel_gap = 0.0`) sequentially in the main process for all `48` `N = 48` MILP solves (`A1`, `bip_shuf(A1)`, `A`, `2 x bip_shuf(A)`, `gen_shuf(A)`) with an honest pre-registered wall-clock budget `<= 1500 s`.

---

## 2. Exact Frozen Dynamics & Three Paired Arms (`48` Runs Total)

All dynamics are 100% identical to `EXP-066` (coordinate-free, target-degree-free, connectivity-free, $S_N$-equivariant continuous simple-3-path plaquette Phase 1 from dense $W_{ij}(0) \sim \mathrm{Uniform}(0.4, 0.6)$, followed by 100% strictly local radius-$\le 3$ `L2 + L3 + LS` + radius-1 single-spin heat-bath Phase 2, zero global moves, zero Wolff, zero Tarjan/BFS, zero target-degree `4`):

- **Phase 1**: `200` sweeps (`n_org = 140`, `n_ramp = 60`, `T_s: 8.0 -> 0.35`, `3` spin sweeps + `5` analytical PGD steps/sweep, `tau: 0 -> 20 -> 350`, `lr0 = 0.012`), followed by up to `250` exact Lyapunov-monotone backtracking binary polish steps to `max_nonbin < 1e-12`.
- **Phase 2**:
  - `N = 48` (`11,000` steps): `(T=0.14, 3500, p2=0.12, p3=0.28)`, `(T=0.09, 4000, p2=0.08, p3=0.22)`, `(T=0.04, 3500, p2=0.04, p3=0.12)`.
  - `N = 64` (`14,300` steps): `(T=0.14, 4550, p2=0.12, p3=0.28)`, `(T=0.09, 5200, p2=0.08, p3=0.22)`, `(T=0.04, 4550, p2=0.04, p3=0.12)`.

| Arm | $N$ | Seeds | $J_1$ | $\alpha_1$ | $\eta_1$ | $\beta$ | $J_2$ | $\alpha_2$ | $\gamma$ | Role |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `af_plaq_local` | 48, 64 | 8 + 8 | `-108.0` | `14.0` | `4.0` | `45.0` | `-28.0` | `4.0` | `10.0` | Primary: interior-band continuous $P_3$ self-wiring + strictly local polish |
| `af_ablate_b0` | 48, 64 | 8 + 8 | `-98.0` | `14.0` | `4.0` | `0.0` | `-28.0` | `4.0` | `10.0` | Ablation control: $\beta = 0$ Phase 1 + identical local Phase 2 |
| `hebb_pos_plaq` | 48, 64 | 8 + 8 | `+108.0` | `14.0` | `4.0` | `45.0` | `+28.0` | `4.0` | `10.0` | Spin-sign control: Hebbian-positive ($J > 0$) + identical $P_3$ & local Phase 2 |

---

## 3. Pre-Registered Falsifiable Pass/Fail Gates (`H100a`, `H100b`, `H100c`)

**Every single threshold below is 100% identical to `EXP-066`'s `H096a/b/c` (zero goalpost moving).**

### `H100a` (`H100a_continuous_phase1_spatial_locality_and_hypercube_collapse`)
Passes **if and only if ALL 7** hold in `af_plaq_local` on **continuous Phase 1 alone (`A1`, ZERO MCMC)**:
1. `16/16` dense starts ($W_0 \in [0.4, 0.6]$), `p1_max_nonbin <= 1e-9`, connected, bipartite, zero triangles, and `|M(S1)| == 0`.
2. `16/16` (`8/8` at `N = 48`, `8/8` at `N = 64`) satisfy `p1_mean_dist > p1_mean_dist_bip_shuf` AND `p1_squares > p1_sq_bip_shuf`.
3. `p1_dist_ratio_bip.mean >= 1.06` (`N = 48`) AND `>= 1.08` (`N = 64`), with strict size growth `p1_dist_ratio_bip.mean(64) > p1_dist_ratio_bip.mean(48)` AND `p1_mean_dist.mean(64) > p1_mean_dist.mean(48)`.
4. `p1_squares.mean >= 42.0` (`N = 48`) AND `>= 56.0` (`N = 64`).
5. `p1_rms_kappa.mean <= 0.22` (`N = 48`) AND `<= 0.23` (`N = 64`).
6. `16/16` (`8/8` `A1` + `8/8` `bip_shuf(A1)`) achieve exact certified optimality `opt == True` (`primal_ub == dual_lb`) at symmetric `150.0 s`.
7. `p1_bal_cut.mean < p1_bal_cut_bip_shuf.mean` AND `>= 7/8` paired wins `p1_bal_cut < p1_bal_cut_bip_shuf` (exact one-sided sign test `p < 0.05`).

### `H100b` (`H100b_strictly_local_phase2_retention_exact_milp_and_2d_scaling`)
Passes **if and only if ALL 10** hold in `af_plaq_local` after **100% strictly local Phase 2 (`A`)**:
1. `16/16` connected, bipartite, zero triangles, and 3-vertex-connected (`node_connectivity >= 3`).
2. `frac_d4.mean >= 0.85` at both sizes; `rms_kappa.mean <= 0.145` (`N = 48`) and `<= 0.165` (`N = 64`); `squares.mean >= 44.0` (`N = 48`) and `>= 55.0` (`N = 64`).
3. **Phase-1 edge retention**: `edge_retention.mean >= 0.50` (`N = 48`) AND `>= 0.45` (`N = 64`), with `16/16` individual runs `>= 0.35`.
4. **Initial $W_0$ memory survival**: `16/16` runs satisfy `w0_on_A_mean > w0_off_A_mean` (`p < 1e-4`), with pooled `w0_on_A_mean >= 0.520`.
5. `16/16` runs beat BOTH `bip_shuf` AND `gen_shuf` on `mean_dist` (`>`), `diam` (`>`), and `lambda2` (`<`).
6. `dist_ratio_bip.mean >= 1.09` (`N = 48`) and `>= 1.12` (`N = 64`), with strict size scaling: `dist_ratio_bip.mean(64) > dist_ratio_bip.mean(48)`, `mean_dist.mean(64) > mean_dist.mean(48)`, and `lambda2.mean(64) < lambda2.mean(48)`.
7. `32/32` (`8/8` `A` + `16/16` `bip_shuf(A)` + `8/8` `gen_shuf(A)`) achieve exact certified optimality `opt == True` at symmetric `150.0 s`.
8. Non-pinched 2D lower bound: `8/8` `N = 48` runs have exact `bal_cut >= 10` (strictly above 1D tube `8`).
9. Sub-expander upper bound: `bal_cut.mean < bal_cut_bip_shuf.mean` AND `< bal_cut_gen_shuf.mean`, with `>= 7/8` paired wins vs `bip_shuf` AND `>= 7/8` paired wins vs `gen_shuf` (`p < 0.05` on each).
10. Intrinsic 2D geometry: `d_s_loc_15.mean >= 1.72` and `reeb_1width.mean >= 5.25` at `N = 48`; `d_s_loc_15.mean >= 1.82` and `reeb_1width.mean >= 5.50` at `N = 64`.

### `H100c` (`H100c_causal_necessity_of_plaquette_term_and_af_spin_sign`)
Passes **if and only if ALL 5** hold on paired dense all-to-all starts:
1. `af_ablate_b0` Phase 1 stays random-bipartite: `p1_dist_ratio_bip.mean <= 1.02` at BOTH `N = 48` and `N = 64`.
2. `16/16` paired wins of `af_plaq_local` over `af_ablate_b0` on `p1_dist_ratio_bip`, `p1_squares`, and lower `p1_rms_kappa`.
3. `af_plaq_local` has strictly higher mean Phase-2 `edge_retention` than `af_ablate_b0` at BOTH sizes, with pooled paired one-sided sign test `p < 0.01` (`>= 13/16` wins).
4. `hebb_pos_plaq` yields `0/16` bipartite graphs (`triangles > 0` in `16/16` runs).
5. `16/16` paired wins of `af_plaq_local` over `hebb_pos_plaq` on terminal `squares`.

---

## 4. Verification & Deliverables

- Pre-data unit tests (`tests/test_exp066b.py`) verifying `J1 = -108.0` interior-band parameters, `MILP_TIME_LIMIT = 150.0`, disjoint seed stream, exact analytical gradient + $S_N$ equivariance, and strict-locality source lock (committed strictly before primary data).
- Standalone verifier (`reports/verification/check_066b.py`) independently recomputing all `48/48` HiGHS LP curvatures, retention, $W_0$ memory, `Reeb 1-width`, `d_s_loc_15`, `lambda2`, `48/48` certified-optimal HiGHS MILPs, all `22` gate checks, and `2/2` bit-exact replays (`0` mismatches).
- Warm-paper `#FAF7F0` 4-panel figure (`assets/exp066b-locality-3of4.png`, `src/emergence/visualize_exp066b.py`).
