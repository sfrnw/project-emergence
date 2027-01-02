# EXP-066c Technical Report: Beyond-`N=64` Continuous Self-Wiring Scaling (`N = 48, 64, 80`), Strictly-Local Exact Flat 2D Closure, and the Defect-Healing Memory-Erasure Wall

**Date:** 2 January 2027 | **Stage:** Stage 3 (`LOCALITY` held strictly at **`3/4`**; total audited ledger **`18/28`**)  
**Pre-Registration:** [`experiments/EXP-066c/SPECIFICATION.md`](../../experiments/EXP-066c/SPECIFICATION.md) (frozen at commit `9cdc8cc` before code/data)  
**Runner, Tests & Independent Verifier:** [`experiments/EXP-066c/run_exp066c.py`](../../experiments/EXP-066c/run_exp066c.py), [`tests/test_exp066c.py`](../../tests/test_exp066c.py), [`reports/verification/check_066c.py`](../../reports/verification/check_066c.py) (`dd0873a`; 1-line pre-data key fix `7c45204`)  
**Primary Archive:** [`results/EXP-066c/`](../../results/EXP-066c/summary.json) (`daac8f1`, `0.446 MB <= 15 MB`, `1071.28 s <= 1500 s`, zero post-data edits)  
**Independent Hostile Audit:** [`reports/negative_results/adversarial_review_exp066c.md`](../negative_results/adversarial_review_exp066c.md) (`0` mismatches, `21/21` HiGHS LP `max_diff = 1.388e-17`, `14/14` closed sheets independently verified at `max_err = 0.0`, `3/3` total bit-exact replays including unaudited `N=48 s=1` closure replay)  
**Companion Corollary & Lean 4 Module:** [`mathematics/proofs/flat_sheet_local_barrier_theorem.md`](../../mathematics/proofs/flat_sheet_local_barrier_theorem.md) · [`FlatSheetLocalBarrier.lean`](../../mathematics/lean/EmergenceProofs/FlatSheetLocalBarrier.lean) (`7` arithmetic/list-quantization identities in Lean 4.37.1; Lean inventory `102 -> 109` across `20` modules; credited theorem ledger held strictly at `28`)

---

## 1. Executive Summary & Binding Audited Verdicts

`EXP-066c` executed **80 paired runs** from a fresh disjoint seed stream (`SeedSequence([660663, 149])`, `n = 8` dense symmetric starts $W_0 \sim \mathrm{Uniform}(0.4, 0.6)$ per size) directly testing all three open questions blocking Stage 3 `LOCALITY 4/4` (`OPEN_QUESTIONS.md` RQ03, `NEXT_SESSION.md` §3, `adversarial_review_exp066b.md`):

- **`H100d` (`[OBSERVED]`, `8/8` PASS)**: Continuous all-to-all $P_3(W)$ plaquette Phase 1 (`J1 = -108.0, alpha1 = 14.0, eta1 = 4.0, beta1 = 45.0`) + cool strictly-local radius-$\le 3$ Phase 2 (`af_plaq_cool`) scales cleanly beyond `N = 64` to **`N = 80`** with strictly growing spatial extension (`p1_dist_ratio_bip`: `1.107 -> 1.124 -> 1.143`; terminal `dist_ratio_bip`: `1.124 -> 1.135 -> 1.186`; `lambda2`: `0.502 -> 0.450 -> 0.298`; `N = 80` `d_s_loc_15 = 2.014`, `Reeb 1-width = 6.00`), **`50.12%` Phase-1 edge retention at `N = 80`** (`min = 37.5%`, `5.01x` random bipartite chance `10.0%`), **`24/24` initial-$W_0$ memory** (surviving Role 6's stricter within-bipartition test `24/24` with `max_p = 1.07e-5`), strong **mesoscopic metric correlation** (`rho_S(D_A1, D_A) = +0.446 / +0.385 / +0.436`), and **`24/24` paired wins** over `af_ablate_b0_cool` (`p = 5.96e-8`) on `p1_dist_ratio_bip`, `p1_squares`, `p1_rms_kappa`, `edge_retention`, and `rho_S`.
- **`H100e` (`[OBSERVED]`, `4/4` PASS)**: Starting from the identical Phase-1 binary sheets `(A1, S1)`, holding 100% strictly-local radius-$\le 3$ Phase 2 (`L2 + L3 + LS` + single-spin heat-bath; zero global moves, zero Wolff, zero Tarjan/BFS, zero target-degree `4`, exact early-abort local ORC verified on all `728` connected `N = 5` graphs) at constant temperature (`T = 0.32, <= 6M` steps at `N = 48`; `T = 0.38, <= 10M` steps at `N = 64`) closed **`4/8` (`50.0%`)** at `N = 48` and **`5/8` (`62.5%`)** at `N = 64` (**`9/16`** total `af_plaq_heal`, plus `5/16` in `af_ablate_b0_heal`) into exact defect-free closed flat 2D manifolds (`14/14` independently HiGHS LP verified at `rms_kappa == 0.0`, `sum_cong == 0`, `node_connectivity == 4`, `11/14` compact `L_sys >= 8` including `8/8` at `N = 64`, `3/14` intermediate `L_sys = 6`, `0/14` thin).
- **`H100f` (`[OBSERVED]`, `4/4` PASS)**: Comparing `af_plaq_cool` vs `af_plaq_heal` on the identical `16` paired `(N = 48, 64)` Phase-1 starts exposes a sharp **Defect-Healing Memory-Erasure Wall**: `16/16` paired drops (`p = 1.53e-5`) on microscopic `edge_retention` (`57.9% -> 17.2%` at `N = 48`, `51.5% -> 13.3%` at `N = 64`), mesoscopic metric correlation `rho_S(D_A1, D_A)` (`+0.446 -> +0.004`, `+0.385 -> +0.021`), and `w0_on_A_mean` (`0.538 -> 0.503`). Across the `9` exact closed flat sheets of `af_plaq_heal`, mean retention falls to `20.57%` (`N = 48`, vs `16.67%` chance) and `13.12%` (`N = 64`, vs `12.50%` chance), and mean `rho_S` collapses to `+0.0148` (`N = 48`) and `+0.0275` (`N = 64`).
- **Binding Stage & Theorem Ledger Rulings**: Stage 3 `LOCALITY` remains strictly at **`3/4`** (`18/28` total), and `proved_theorems` remains strictly at **`28`** (recording the 7 Lean 4.37.1 statements of `FlatSheetLocalBarrier.lean` as `102 -> 109` audited statements across `20` modules).

---

## 2. Quantitative Results (`80` Runs Across `4` Arms, `N = 48, 64, 80`)

| Arm & Size (`n = 8`) | `p1_drB` | Terminal `drB` | `lambda2` | `d_s_loc_15` | `Reeb 1w` | `rms_kappa` | Closed Flat | `edge_retention` (`min`) | `rho_S(D_A1, D_A)` | `W0` on `A` (`welch<0.05`) | Mean `acc_ls` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `af_plaq_cool` `N = 48` | **1.107** | 1.124 | 0.502 | 1.751 | 5.75 | 0.118 | 0/8 | **57.9%** (`49.0%`) | **+0.446** | **0.538** (`8/8`) | 66 |
| `af_ablate_b0_cool` `N = 48` | 1.003 | 1.108 | 0.544 | 1.786 | 5.75 | 0.132 | 0/8 | 37.5% (`34.0%`) | +0.184 | 0.523 (`8/8`) | 98 |
| `af_plaq_cool` `N = 64` | **1.124** | 1.135 | 0.450 | 1.985 | 6.00 | 0.142 | 0/8 | **51.5%** (`39.5%`) | **+0.385** | **0.537** (`8/8`) | 100 |
| `af_ablate_b0_cool` `N = 64` | 0.995 | 1.143 | 0.419 | 1.960 | 6.00 | 0.140 | 0/8 | 29.5% (`24.8%`) | +0.132 | 0.520 (`8/8`) | 158 |
| `af_plaq_cool` `N = 80` | **1.143** | **1.186** | **0.298** | **2.014** | **6.00** | 0.148 | 0/8 | **50.1%** (`37.5%`) | **+0.436** | **0.538** (`8/8`) | 140 |
| `af_ablate_b0_cool` `N = 80` | 0.999 | 1.177 | 0.325 | 2.006 | 6.00 | 0.154 | 0/8 | 28.4% (`23.4%`) | +0.148 | 0.523 (`8/8`) | 219 |
| `af_plaq_heal` `N = 48` | 1.107 | 1.170 | 0.474 | 1.725 | 6.00 | 0.032 | **4/8** | 17.2% (`10.4%`) | +0.004 | 0.503 (`2/8`) | 8,071 |
| `af_ablate_b0_heal` `N = 48` | 1.003 | 1.153 | 0.525 | 1.784 | 6.00 | 0.043 | 2/8 | 17.6% (`8.3%`) | +0.016 | 0.504 (`2/8`) | 5,841 |
| `af_plaq_heal` `N = 64` | 1.124 | 1.241 | 0.383 | 1.887 | 6.75 | 0.023 | **5/8** | 13.3% (`9.4%`) | +0.021 | 0.503 (`2/8`) | 27,297 |
| `af_ablate_b0_heal` `N = 64` | 0.995 | 1.208 | 0.426 | 1.952 | 6.75 | 0.042 | 3/8 | 12.9% (`10.2%`) | +0.017 | 0.508 (`4/8`) | 11,197 |

### All `14` Independently Verified Closed Flat 2D Manifolds (`11` Compact, `3` Intermediate, `0` Thin)

| Arm | `N` | Seed | Closed Step | `acc_ls` | Class (`A01`) | `edge_retention` | `rho_S(D_A1, D_A)` | `w0_on_A` | `Reeb 1w` |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| `af_plaq_heal` | 48 | 1 | 3,128,141 | 980 | `T2: torus-16-5-3` | 21.9% | -0.013 | 0.510 | 6 |
| `af_plaq_heal` | 48 | 4 | 1,891,703 | 3,631 | `K2: diagonal-8-6-0` | 16.7% | -0.007 | 0.499 | 6 |
| `af_plaq_heal` | 48 | 6 | 2,994,017 | 2,299 | `T2: torus-48-5-1` | 22.9% | +0.055 | 0.506 | 6 |
| `af_plaq_heal` | 48 | 7 | 4,065,309 | 7,691 | `K2: diagonal-6-8-0` | 20.8% | +0.024 | 0.513 | 6 |
| `af_ablate_b0_heal` | 48 | 2 | 3,783,207 | 6,743 | `K2: diagonal-6-8-0` | 8.3% | -0.027 | 0.492 | 6 |
| `af_ablate_b0_heal` | 48 | 7 | 976,205 | 1,493 | `T2: torus-16-7-3` | 15.6% | +0.002 | 0.506 | 6 |
| `af_plaq_heal` | 64 | 0 | 9,359,772 | 148,796 | `K2: diagonal-8-8-0` | 13.3% | -0.004 | 0.503 | 8 |
| `af_plaq_heal` | 64 | 1 | 6,374,160 | 9,808 | `T2: torus-8-4-8` | 13.3% | -0.020 | 0.501 | 6 |
| `af_plaq_heal` | 64 | 2 | 9,474,607 | 12,420 | `K2: diagonal-8-8-0` | 10.9% | -0.012 | 0.501 | 8 |
| `af_plaq_heal` | 64 | 5 | 9,873,772 | 1,532 | `T2: torus-8-2-8` | 10.9% | +0.039 | 0.496 | 6 |
| `af_plaq_heal` | 64 | 7 | 4,830,481 | 10,511 | `K2: diagonal-8-8-0` | 17.2% | +0.133 | 0.514 | 8 |
| `af_ablate_b0_heal` | 64 | 1 | 9,079,338 | 15,670 | `K2: diagonal-8-8-0` | 10.9% | -0.006 | 0.506 | 8 |
| `af_ablate_b0_heal` | 64 | 5 | 6,943,890 | 8,013 | `T2: torus-64-7-1` | 12.5% | +0.014 | 0.519 | 8 |
| `af_ablate_b0_heal` | 64 | 7 | 4,555,894 | 7,610 | `T2: torus-64-19-1` | 16.4% | +0.040 | 0.510 | 6 |

---

## 3. Hostile Audit Findings & Mandatory Scope Disclosures

Per the independent hostile audit ([`adversarial_review_exp066c.md`](../negative_results/adversarial_review_exp066c.md)):

1. **Bipartition-cut confound in `w0_welch_p`**: All `80/80` runs preserve exact Phase-1 spin bipartition (`S == ±S1`), introducing a permanent `~+0.011` `W0` offset between opposite-color and same-color pairs (`W0(bip_S) ~ 0.505` vs `W0(same_S) ~ 0.494`). This explains why `af_ablate_b0_heal N=64 s=5` showed `w0_welch_p = 2.13e-5` despite `ret = 12.5%` and `rho_S = +0.014`. Under the stricter within-bipartition Welch test (`W0(on A)` vs `W0(bip_S off A)`), **`af_plaq_cool` still passes `24/24` (`max_p = 1.07e-5`)**, while `af_plaq_heal` drops from `4/16` to **`1/16`** (`N=64 s=7`).
2. **`af_plaq_heal N=64 s=7` residual-memory outlier**: One closed 64-dot sheet (`diagonal-8-8-0`, `4.83M` steps) retained small genuine residual memory (`22/128 = 17.2%` overlap, `rho_S = +0.133`, within-bipartition `p = 7.78e-3`), demonstrating that `H100f` is a statistical thermal mixing wall rather than an absolute zero-memory law on every seed.
3. **Causal scope of $P_3(W)$ Phase 1**: Because `af_ablate_b0_cool` ($\beta_1 = 0$) also develops strong terminal 2D geometry during Phase 2 (`drB = 1.108 -> 1.143 -> 1.177`, `d_s = 2.006`, slightly edging `af_plaq_cool` on `drB`/`lambda2` at `N = 64`), the causal contribution of $P_3(W)$ Phase 1 is specifically **Phase-1 spatial pre-wiring** (`p1_drB = 1.107 -> 1.143` vs `~1.00`) and **Phase-2 microscopic (`50.1%` vs `28.4%`) and mesoscopic (`rho_S = +0.436` vs `+0.148`) memory preservation**.
4. **Tight boundary & non-significant secondary closure test**: `H100e.c2` passed at the exact pre-registered floor (`4/8 >= 4/8` at `N = 48`). The secondary closure comparison (`9/16` vs `5/16`) is non-significant (paired one-sided `p = 0.1094`; Fisher two-sided `p = 0.2852`) and supports no claim that Phase 1 increases closure yield.
5. **Exact scope of `FlatSheetLocalBarrier.lean`**: The 7 Lean 4.37.1 statements machine-check the underlying integer-arithmetic inequalities, $r = 7$ midpoint optimality, rational curvature sums, and `List Nat` curved-edge count bound; graph-level incidence counting is derived in prose and the 34-move `LS` minima on $C_6 \square C_6$ and $C_8 \square C_8$ (`|B_3| = 23` vs `25`) are verified computationally in `tests/test_exp066c.py`.

## 4. Verification Commands

```powershell
.\.venv\Scripts\python.exe -m pytest -v tests\test_exp066c.py tests\test_lean_proofs.py
.\.venv\Scripts\python.exe -B reports\verification\check_066c.py
```

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
