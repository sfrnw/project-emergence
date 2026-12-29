# EXP-062b Technical Report — Separation-of-Scales Strictly Local Parallel Tempering for Emergent Matter–Curvature Gravity (`H095a/b OBSERVED`, `H095c REFUTED`, `REALITY` Held `0/4`)

**Date**: 2026-12-29  
**Pre-Registration**: [`experiments/EXP-062b/SPECIFICATION.md`](../../experiments/EXP-062b/SPECIFICATION.md) (`d0f3e51`)  
**Code & Pre-Data Tests**: [`experiments/EXP-062b/run_exp062b.py`](../../experiments/EXP-062b/run_exp062b.py), [`tests/test_exp062b.py`](../../tests/test_exp062b.py) (`1250bce`, `5/5 PASSED`)  
**Primary Data & Visuals**: [`results/EXP-062b/`](../../results/EXP-062b/) (`3d82fa3`, `0.293 MiB`), [`assets/exp062b-pt-emergent-gravity.png`](../../assets/exp062b-pt-emergent-gravity.png), [`assets/exp062b-pt-gravity-binding.gif`](../../assets/exp062b-pt-gravity-binding.gif)  
**Independent Verification**: [`reports/verification/check_062b.py`](../../reports/verification/check_062b.py) (`0` mismatches across `84/84` HiGHS LP graphs, `129/129` summary cells, `2/2` bit-exact replays)  
**Independent Audit**: [`reports/negative_results/adversarial_review_exp062b.md`](../negative_results/adversarial_review_exp062b.md) (`f4481a7`)

---

## 1. Executive Summary

`EXP-062b` tested Role 6's `EXP-062` prescription (`g/gamma = 3.95 / 4.20 = 0.940` + 4-replica pure-temperature strictly local Parallel Tempering `T = (0.19, 0.35, 0.64, 1.18)`, zero Tarjan/BFS, zero Wolff, zero global moves, zero direct $\phi_u \phi_v$ coupling) across `84` runs (`SeedSequence([62062, 239])`).

- **`H095a` (`OBSERVED`, `4/4` sub-checks)**: Completely cured `EXP-062`'s single-mass cap metastability: `46/46` exact connectivity & matter conservation (`max_inc_err = 1.14e-13`), near-flat 4-regular bulk (`deg_matter = 4.000`, `frac_d4 = 0.961 / 0.969`), `18/18` paired Direction-1 ($M \to G$) curvature wells (`p = 7.63e-6`), and **`10/10` strictly positive monotonic $M = 1$ halos (`R_r0 = +0.976`, `R_r1 = +0.134`, `R_r2 = -0.205`, `p = 0.00195`)**.
- **`H095b` (`OBSERVED`, `2/2` sub-checks)**: Completely cured Direction-2 ($G \to M$) capture: **`10/10` exact bullseye captures** (`R_probe = +1.000`, `d_well = 0.000` vs `3.383` null, `p = 0.00195`) paired with exact zero force on frozen flat tori (`g = 3.95` ON).
- **`H095c` (`REFUTED`, `1/3` sub-checks)**: At `N = 48`, `6/8` seeds formed exact bound dimers (`d12 = 1.000, P(1) = 75.0% = 8.57x/11.25x` controls, `mean_d12 = 2.138 <= 2.30`), but at `N = 36` bimodal trapping left `5/10` seeds in separated $+1.0$ caps (`mean_d12 = 3.193`, `P(1) = 34.3%`, pooled `11/18` vs null, `p = 0.481`).

## 2. Independent Forensic Diagnosis & Exact Cure (`EXP-062c`)

Independent audit confirmed `H_bound < H_sep < H_flat` (separated $+1.0$ caps are true metastable local minima below flat space when $g/\gamma > 0.875$) and traced the `N = 36` trapping to pure-$T$ PT swap starvation (`pt_swap_rate = 5.46%` at `N=36`, `3.46%` at `N=48`, only `0–4` round-trips across `320` rounds) caused by extensive $O(N)$ bulk curvature heat capacity ($C_V \approx 22\text{–}33$) and `+8.5/+13.0` defect-sector locking.

**Prescribed cure for `EXP-062c`**: Replace pure-$T$ PT with **exact $O(N)$-canceling coupling-ladder `g`-H-REMD** at constant cold $T_0 \approx 0.30\text{–}0.32$ (`gamma = 5.0, g_ladder = (4.75, 3.60, 2.50, 1.30, 0.0)`), whose exact swap exponent $\beta_0 (g_i - g_j)(\Phi_R(X_j) - \Phi_R(X_i))$ cancels all $O(N)$ bulk terms identically and routes walkers through the dimer-only nucleation window $g/\gamma \in (0.625, 0.85)$.

**Binding Ledger Ruling**: Per pre-registered rule requiring `3/3` gates, Stage 7 `REALITY` stays strictly at **`0/4`** (total **`14/28`**).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
