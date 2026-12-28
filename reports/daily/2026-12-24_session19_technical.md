# Session 19 Technical Report — `EXP-001f`: Multi-Lag Autocorrelation-Robust FWER Graph Recovery

**Date**: 2026-12-24  
**Pre-Registration Commit**: `df99cd3` (`experiments/EXP-001f/SPECIFICATION.md`)  
**Role 6 Adversarial Audit**: `reports/negative_results/adversarial_review_session19.md`  
**Figure**: `visualizations/figures/exp001f_multilag_fwer.png`  
**Runtime / Storage**: `291.70 s` (`<= 300 s` budget) / `0.090 MB` (`<= 10 MB` budget)  
**Tests**: `109/109` passing (`tests/test_session19.py`: `3/3` + full suite).

---

## 1. Results Summary (`210` Fresh Trials × `3` Estimators = `630` Rows)

Independent Role 6 re-aggregation of all `630` rows in `results/EXP-001f/trials.csv` matched `summary_table.csv` and `summary.json` to `0.0` discrepancy, and a standalone pure-NumPy/SciPy Politis–White implementation replayed `14` trials from raw seeds with `0/14` discrepancies (`mean_vif <= 4.97e-14`) plus exact full-rebuild vertex-permutation equivariance.

| Regime (`n`, `N`) | `bartlett_lag1_legacy` FWER / F1 | `flattop_pw_precision_bonf` FWER / F1 | `circular_shift_precision_fwer` FWER / F1 |
|---|---:|---:|---:|
| `null_iid` (`30`, `64`) | `0.033` / — | `0.033` / — | `0.033` / — |
| `null_ar1_phi70` (`30`, `64`) | `0.067` / — | `0.067` / — | `0.067` / — |
| `null_ar2_osc` (`30`, `64`) | `0.000` / — | `0.000` / — | `0.000` / — |
| **`null_noisy_hmm` (`30`, `64`)** | **`1.000` (`54.5` FPs)** | **`0.000` (`0.00` FPs)** | **`0.033` (`0.03` FPs)** |
| **Pooled Global Null (`120`)** | **`0.275` (FAIL)** | **`0.025` (PASS)** | **`0.033` (PASS)** |
| `disjoint_2x_grid4x4` (`15`, `32`) | `0.067` / `0.9995` (`15/15` part) | `0.067` / `0.9995` (`15/15` part) | `0.000` / `0.4093` (`5/15` part) |
| `disjoint_4x_grid4x4` (`15`, `64`) | `0.000` / `1.0000` (`15/15` part) | `0.000` / `1.0000` (`15/15` part) | `0.000` / `0.0000` (`0/15` part) |
| `connected_ising_2d` (`15`, `64`) | `0.000` / `1.0000` | `0.000` / `1.0000` | `0.000` / `0.9293` |
| `connected_ising_tree` (`15`, `64`) | `0.067` / `0.9995` | `0.067` / `0.9995` | `0.067` / `0.9995` |
| `connected_ising_regular4` (`15`, `64`) | `0.000` / `1.0000` | `0.000` / `1.0000` | `0.000` / `0.9465` |
| `connected_gauss_hmm_2d` (`15`, `64`) | `1.000` (`22.0` FPs) / `0.5732` | `0.000` / `0.0024` | `0.067` / `0.0585` |

---

## 2. Causal Forensics of Both `H043b` Failure Modes & Estimator Duality (Role 6 Audit)

1. **Birthday-Paradox Shift-Collision Contamination in `circular_shift_precision_fwer`**:
   - On `disjoint_4x_grid4x4`, Wolff mixing is fast (`mean |ACF(1)| = 0.0140`, `flattop_pw mean_vif = 1.0000`).
   - Sampling circular shifts *with replacement* (`rng.integers(0, T)`) across `480` correlated within-component pairs on four `4×4` periodic grids yields exact shift collisions ($\tau_u = \tau_v$) with probability $1 - (1 - 1/4000)^{480} = 11.3\% > \alpha = 5\%$ (`19/199` argmax hits on seed `0`), inflating `q_crit` from `0.0674` to `0.3044` (above all true partial correlations `0.166–0.275`, crushing recall to `0.000`).
   - Role 6 causal counterfactual (`replace=False` on seeds `0..4`): `q_crit` drops to `0.0659–0.0690` and recall/F1 jumps from **`0.0000` to `1.0000` (`0` FPs) on `5/5` seeds** (while noting distinct shifts still remain vulnerable to near-collisions $|\tau_u - \tau_v| \lesssim \tau_{\mathrm{corr}}$ on sticky coupled graphs).
2. **Exact Information-Theoretic $T_{\mathrm{eff}}$ Power Barrier on `connected_gauss_hmm_2d`**:
   - Observation noise $\sigma_{\mathrm{obs}} = 0.50$ attenuates true partial correlation from `0.1800` to exact population $r_X^{(1)} = 0.1483$ (with 2-hop marginal leakage `0.0053–0.0108`).
   - Exact long-run $\mathrm{VIF} = 16.897$ (`flattop_pw` estimate `16.149` vs legacy `4.254`) reduces `T = 4000` to $T_{\mathrm{eff}} = 236.73$ ($\mathrm{dof} = 171.73$), setting Bonferroni minimum detectable partial correlation to $r_{\min} = 0.3111 > 2 r_X^{(1)}$ (`90%` power requires $T \ge 23,979$).
   - Role 6 sensitivity verification (`5` seeds each): `flattop_pw` achieves `F1 = 0.8706` (`0` FPs) at $\rho = 0.80, T = 4000$, `F1 = 0.8831` (`0` FPs) at $\rho = 0.96, T = 20,000$, and **`F1 = 0.9919` (`recall = 0.9839`, `0` FPs, $\rho_S = 0.9970$)** at $\rho = 0.96, T = 30,000$.
3. **Adversarial Sub-$c_T$ Sticky-Tail Duality**:
   - When heavy observation noise (`obs = 0.35–0.36`) suppresses every individual lag ACF below Politis–White's single-lag cutoff $c_T = 2\sqrt{\ln T / T} = 0.09107$ while ultra-slow latent decay (`p_flip = 0.001–0.002`) keeps true VIF `3.0–4.1`, `flattop_pw` truncates prematurely (`est_vif = 1.07–1.29`) and breaks FWER to **`12/20` (`60%`)** and **`16/20` (`80%`)**, whereas `circular_shift` stays calibrated (`2/20` and `1/20`).
   - On supercritical $\beta = 0.55$ Ising lattices, linear precision (`flattop_pw`) also inherits `6/10` 2-hop FWER leakage (`0/10` at $\beta = 0.44$).

---

## 3. Verdicts & Ledger Decision
- **`H043a`**: **`[OBSERVED]`** (scoped to stationary global nulls above $c_T$ for `flattop_pw` and global nulls for `circular_shift`).
- **`H043b`**: **`[REFUTED]`** (logged honestly with causal explanations for both failures).
- **Stage 1 `METRIC`**: Held at **`3/4`** (`10/28` total credited evidence ledger).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
