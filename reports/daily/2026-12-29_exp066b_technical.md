# EXP-066b Technical Report: Interior-Band Continuous Plaquette Self-Wiring, Strictly-Local Edge Retention, and Promotion of Stage 3 `LOCALITY: 2/4 -> 3/4`

**Date**: 2026-12-29 | **Stage**: Stage 3 (**`LOCALITY` promoted `2/4 -> 3/4`**; total audited ledger **`14/28 -> 15/28`**)  
**Specification**: [`experiments/EXP-066b/SPECIFICATION.md`](../../experiments/EXP-066b/SPECIFICATION.md) (`11d27da`)  
**Runner & Tests**: [`experiments/EXP-066b/run_exp066b.py`](../../experiments/EXP-066b/run_exp066b.py), [`tests/test_exp066b.py`](../../tests/test_exp066b.py) (`7bf2f08`, `10/10` combined tests PASS including `50/50` Lean 4.37.1 proofs)  
**Primary Archive**: [`results/EXP-066b/`](../../results/EXP-066b/summary.json) (`5779559`, `0.589 MB <= 15 MB`, `824.59 s <= 1500 s`, zero post-data edits)  
**Certified Companion Theorem**: [Theorem #26 (`continuous_plaquette_locality_theorem.md`)](../../mathematics/proofs/continuous_plaquette_locality_theorem.md) + **6 Lean 4.37.1 Proofs** ([`ContinuousPlaquetteLocality.lean`](../../mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean))  
**Independent Verification & Hostile Audit**: [`reports/verification/check_066b.py`](../../reports/verification/check_066b.py) (`0` mismatches, `48/48` certified-optimal MILP, `2/2` bit-exact replays) · [`reports/negative_results/adversarial_review_exp066b.md`](../negative_results/adversarial_review_exp066b.md)

---

## 1. Executive Summary & Binding Audit Ruling

Implementing the exact two Role 6 prescriptions from `EXP-066` ([`adversarial_review_exp066.md`](../negative_results/adversarial_review_exp066.md)) on a strictly disjoint seed stream (`SeedSequence([660662, 137])`) with **zero relaxation of any of the 22 pre-registered thresholds**:
1. Pulling Phase-1 spin coupling strictly into the interior of $(6\alpha_1, 8\alpha_1) = (84, 112)$ (`J1 = -108.0`, $r = 7.714$, $\alpha_1 = 14.0$, $\eta_1 = 4.0$, $\beta_1 = 45.0$) eliminated Phase-1 degree-5 over-wiring and lifted Phase-2 edge retention across all `16/16` primary runs (`min = 42.7%` at `N = 48`, `min = 43.8%` at `N = 64`, clearing the `35.0%` individual floor by `+7.7%–+8.8%`).
2. Running symmetric sequential zero-contention HiGHS MILP (`MILP_TIME_LIMIT = 150.0 s`, `mip_rel_gap = 0.0`) natively certified **`48/48` (`100%`) `opt == True`** within budget (`824.59 s <= 1500 s`).

### Binding Audited Verdicts (`3/3` Gates, `22/22` Sub-Checks PASS)
- **`H100a` (`OBSERVED`, `7/7` PASS)**: Continuous Phase 1 **alone** (`A1`, zero MCMC, dense $W_0 \sim \mathrm{Uniform}(0.4, 0.6)$) collapsed `16/16` to exact binary connected bipartite triangle-free $|M| = 0$ graphs with growing spatial locality (`dist_ratio_bip = 1.0981 -> 1.1311`, `16/16` wins) and **`8W/0L` (`12.88 vs 16.00`, `p = 0.00391`)** certified-optimal MILP wins (`16/16 opt = True`).
- **`H100b` (`OBSERVED`, `10/10` PASS)**: 100% strictly-local radius-$\le 3$ Phase 2 (`L2 + L3 + LS` + single-spin heat-bath, zero global moves, zero Wolff, zero Tarjan/BFS, zero target-degree `4`) retained **`56.76%`** (`min 42.71%`) at `N = 48` and **`52.83%`** (`min 43.85%`, `4.23x` random bipartite chance) at `N = 64`, preserved initial $W_0$ memory individually on **`16/16`** runs (`max Welch p = 2.84e-07`), beat both bipartite-matched and general shuffled webs `16/16` on `mean_dist`, `diam`, and `lambda2` (`0.443 -> 0.321`, `< 0.5x` shuffled), achieved **`32/32 opt = True`** certified MILP (`13.13`, `min = 12 >= 10` vs `16.31` bip **`8W/0L, p = 0.00391`** and `15.38` gen **`7W/0L/1T, p = 0.00781`**), and cleared intrinsic 2D geometry gates (`d_s_loc_15 = 1.730 -> 1.850`, `Reeb 1-width = 5.75 -> 6.00`).
- **`H100c` (`OBSERVED`, `5/5` PASS)**: Causal necessity confirmed for both the continuous $P_3$ plaquette potential (`af_ablate_b0` Phase 1 stayed random-bipartite `1.004 / 0.997`, losing `16/16` on `p1_dr`, `p1_squares`, `p1_rms_kappa` and `15W/1L`, `p = 0.000259` on Phase-2 retention) and the antiferromagnetic spin sign (`hebb_pos_plaq` yielded `0/16` bipartite, `16/16` triangles > 0, and `16/16` losses on terminal squares).
- **Stage 3 `LOCALITY` Ledger**: **Promoted `2/4 -> 3/4`** (`found`, `held`, `non-circular`; total audited ledger **`14/28 -> 15/28`**).

---

## 2. Quantitative Results (`N = 48, 64`, `n = 8` Paired Dense Starts, `48` Runs)

| Metric (Mean across `n = 8`) | `af_plaq_local` (`N = 48`) | `af_ablate_b0` (`N = 48`) | `hebb_pos_plaq` (`N = 48`) | `af_plaq_local` (`N = 64`) | `af_ablate_b0` (`N = 64`) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Phase-1 `dist_ratio_bip` (`A1`, zero MCMC)** | **1.0981** (`8/8`) | 1.0042 | 1.1312 | **1.1311** (`8/8`) | 0.9965 |
| **Phase-1 `squares` (`A1` vs bip-shuf)** | **45.25** vs 23.86 | 20.88 | 46.38 | **61.38** vs 27.18 | 23.63 |
| **Phase-1 `rms_kappa` (`A1`)** | **0.182** | 0.352 | 0.158 | **0.199** | 0.383 |
| **Phase-1 Exact MILP `A1` vs `bip_shuf` (`16/16 opt=True`)** | **12.88 vs 16.00** (`8W/0L`, `p=0.0039`) | — | — | — | — |
| **Phase-2 Edge Retention (vs `16.7% / 12.5%` chance)** | **56.76%** (`min 42.7%`) | 38.56% | 57.68% | **52.83%** (`min 43.8%`) | 30.89% |
| **Initial `W0` Memory (`w0_on_A` vs `w0_off_A`)** | **0.5386 vs 0.4958** (`8/8`) | 0.522 vs 0.497 | 0.530 vs 0.497 | **0.5393 vs 0.4974** (`8/8`) | 0.524 vs 0.498 |
| **Terminal `dist_ratio_bip` / `dist_ratio_gen`** | **1.1268 / 1.1664** (`8/8`) | 1.107 / 1.145 | 1.127 / 1.124 | **1.1805 / 1.2206** (`8/8`) | 1.147 / 1.188 |
| **Terminal `lambda2` (vs bip / gen shuf)** | **0.443** vs 0.779 / 0.725 | 0.544 | 0.457 | **0.321** vs 0.730 / 0.711 | 0.385 |
| **Terminal `squares` / `triangles`** | **45.50 / 0** | 45.88 / 0 | 31.25 / 40 | **59.13 / 0** | 57.25 / 0 |
| **Terminal `d_s_loc_15` / `Reeb 1-width`** | **1.730 / 5.75** | 1.800 / 5.75 | 1.740 / 5.00 | **1.850 / 6.00** | 1.906 / 6.00 |
| **Terminal Certified-Optimal MILP (`32/32 opt=True`)** | **13.13** (`min 12`) vs 16.31 / 15.38 (`8W/0L`, `7W/0L`) | — | — | — | — |

### Visual Documentation

![EXP-066b Interior-Band Continuous Plaquette Self-Wiring & Strictly-Local 2D Emergence](../../assets/exp066b-locality-3of4.png)

---

## 3. Honest Limitations & Scope Reserved for `LOCALITY 4/4`

Per the binding hostile referee report ([`adversarial_review_exp066b.md`](../negative_results/adversarial_review_exp066b.md)):
1. **Mechanism decomposition (`P_3` vs AF spin sign)**: `hebb_pos_plaq` ($J > 0$) is **not** a random expander — its continuous $P_3$ plaquette term still induces stretched triangle-clustered webs (`40/70` triangles, higher raw `dist_ratio = 1.245/1.236` at `N = 64` aided by non-bipartite null fallback), while collapsing squares (`16/16` losses) and narrowing 2D geometry (`rw = 5.00/5.50`, `d_s = 1.743 < 1.82`). Thus $P_3$ drives locality, whereas $J < 0$ specifically enforces bipartite triangle-free 2D square-sheet geometry.
2. **Near-flat defective 2D sheets vs exact `rms_kappa == 0` crystals**: Under this cool edge-retaining Phase-2 schedule, `perfect_flat_surface_count == 0` across all `48/48` runs (near-flat `frac_d4 = 86.5%–90.6%`, `rms_kappa = 0.121 / 0.134`). Earning **`LOCALITY 4/4` (`settled`)** remains strictly reserved for simultaneously achieving exact defect-free `rms_kappa == 0` flat 2D crystals alongside Phase-1 edge/$W_0$ retention, scaling beyond `N = 64`, and passing an independent cross-model audit.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
