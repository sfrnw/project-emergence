# Session 20 Technical Report — `EXP-006d`: Pre-Registered Cross-Substrate 2D Ising Universality & Hard-$T_{\mathrm{eff}}$ Finite-Size Scaling

**Date**: 2026-12-24  
**Pre-Registration Commit**: `9f72efc` (`experiments/EXP-006d/SPECIFICATION.md`)  
**Role 6 Adversarial Audit**: `reports/negative_results/adversarial_review_session20.md`  
**Figure**: `visualizations/figures/exp006d_universality_fss.png`  
**Runtime / Storage**: `261.62 s` (`<= 300 s` budget) / `0.046 MB` (`<= 10 MB` budget)  
**Tests**: `112/112` passing (`tests/test_session20.py`: `3/3` + full suite).

---

## 1. Complete Finite-Size Scaling Results (`160` Independent Chains, `L in {16, 24, 32, 40}`)

Independent Role 6 re-aggregation of all `160` rows in `results/EXP-006d/chains.csv` matched `summary_table.csv` and `summary.json` (all OLS slopes, 2,000-rep bootstrap CIs, Binder spreads, and all 8 gate booleans) to `0.000e+00` discrepancy.

| Substrate (Control Param) | $\widehat{\gamma/\nu}_{\mathrm{full}}$ `[95% CI]` | $\widehat{\gamma/\nu}_{\mathrm{conn}}$ | $\widehat{\beta/\nu}$ | $U_4(40)$ `[95% CI]` | `min T_eff` (first-zero) | Theory $(\gamma/\nu, \beta/\nu, U_4)$ |
|---|---|---|---|---|---:|---|
| **`ising_2d_wolff`** ($\beta_c = 0.44069$) | **`1.754`** `[1.747, 1.763]` | `1.724` | `0.122` | **`0.6119`** `[0.6107, 0.6132]` | `2184.7` | `(1.750, 0.125, 0.6107)` |
| **`ising_2d_glauber`** ($\beta_c = 0.44069$) | **`1.725`** `[1.700, 1.748]` | `1.898` | `0.144` | **`0.6113`** `[0.6062, 0.6159]` | `137.3` | `(1.750, 0.125, 0.6107)` |
| **`majority_2d_noisy`** ($q_c = 0.0750$, num.) | **`1.789`** `[1.765, 1.813]` | `1.559` | `0.097` | **`0.6167`** `[0.6129, 0.6206]` | `143.1` | `(1.750, 0.125, 0.6107)` |
| **`ising_meanfield_cw`** ($\beta_c = 1.0$) | **`1.020`** `[1.000, 1.041]` | `1.033` | `0.493` | **`0.2800`** `[0.2725, 0.2865]` | `2270.8` | Finite-$N$ `(1.009, 0.499, 0.2791)` |
| **`ising_2d_disordered`** ($\beta = 0.30$) | **`-0.016`** `[-0.046, 0.016]` | `0.015` | `1.017` | **`-0.0101`** `[-0.0383, 0.0184]` | `947.3` | `(0.000, 1.000, 0.0000)` |

---

## 2. Independent Role 6 Verification Highlights

1. **Exact Finite-$N$ Curie–Weiss Analytical Benchmark**: Computing exact log-domain $Z_N$ (`scipy.special.gammaln`) across $N \in \{256, 576, 1024, 1600\}$ yielded exact finite-$N$ slopes $\gamma/\nu_{\mathrm{full}} = 1.0093$, $\gamma/\nu_{\mathrm{conn}} = 1.0256$, $\beta/\nu = 0.4987$, and $U_4(40) = 0.2791$ — every single value falls inside `EXP-006d`'s 95% bootstrap CIs and every cell moment agrees within `<= 1.41 SE`.
2. **Standalone PCG64 Replay**: Zero-import PCG64 Wolff (`L = 16, 24`) and Glauber (`L = 16`) simulations matched `EXP-006d` within `<= 0.50 SE`, ruling out PRNG or simulator artifacts from `Xorshift64*`.
3. **Multi-Estimator Equilibration Verification (`6` worst-case $L = 40$ chains)**: First-zero-crossing `teff_1d_sokal_fft` (`137.3` on Glauber `ch=3`, `143.1` on Majority `ch=0`) proved strictly **more conservative** than standard Sokal (1997) `c = 5` automatic windowing (`165.1`, `224.8`), `c = 6` (`155.8`), Geyer IMS (`146.6`), and Batch Means (`185.0`). Paired half2-vs-half1 checks across all 8 $L = 40$ chains confirmed zero burn-in transient (`Glauber p = 0.333, 0.702`; `Majority p = 0.614, 0.792`).
4. **Honest Precision Caveats**:
   - De Oliveira's $q_c = 0.0750$ is a *numerical* critical estimate sitting slightly on the ordered side of refined $q_c \approx 0.0751\text{–}0.0752$ (confirmed by Role 6's PCG32 $q$-scan), accounting for `majority_2d_noisy`'s mild upward $U_4(L)$ trend (`+0.000369/L`, `U4(40) = 0.6167`).
   - `EXP-006c`'s historical miss (`1.9514 > 1.95`, `5/30` low-`T_eff` chains) is preserved transparently alongside `EXP-006d`.

---

## 3. Verdicts & Evidence Ledger Update
- **`H044a`**: **`[OBSERVED]`** (scoped to supplied periodic 2D tori; numerical $q_c$ caveat noted).
- **`H044b`**: **`[OBSERVED]`** (analytically benchmarked against exact finite-$N$ Curie–Weiss $Z_N$).
- **Stage 6 `SCALE`**: **Promoted `1/4 -> 2/4` (`found` + `held`, hard-capped at `2/4` on supplied geometries)** -> Total Credited Evidence Ledger advances **`10/28 -> 11/28`**.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
