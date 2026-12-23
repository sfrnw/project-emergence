# EXP-006c Specification: $L^2$-Equilibrated 2D Noisy Majority Universality & Exact Discrete Hurwitz-Zeta FK Cluster Audit

**Status**: PRE-REGISTERED (Session 5 Remediation of Role 6 Veto #1 on EXP-006b / H022)  
**Research Questions**: RQ09 (Universality Across Substrates), RQ10 (Criticality & Finite-Size Scaling)  
**Hypothesis Tested**: `H022` (When local-dynamics critical slowing down $\tau \sim L^{2.17}$ is overcome via $L^2$-scaled sweeps with $T_{\mathrm{eff}} \ge 35$, non-equilibrium 2D Noisy Majority CA at $p_c = 0.075$ matches 2D Ising universality $\gamma/\nu = 7/4 = 1.750$ and universal Binder cumulant $U_4^* = 0.6107$, while exact discrete truncated power-law MLE eliminates `EXP-006b`'s continuous CDF `KS` bias!)

## 1. Protocol
1. **2D Noisy Majority CA ($L \in \{12, 16, 24, 32\}$, $p_c = 0.075$, 8 seeds/L)** + **Disordered Negative Control ($L = 24, p = 0.25$)**:
   - $L^2$-scaled sweeps: `n_burn = max(2500, 12 * L^2)`, `n_samples = max(6000, 28 * L^2)`, `thin = 1`.
   - Explicitly compute and log `T_eff_abs_mag` (Sokal integrated autocorrelation time on $|M|$) to verify genuine equilibration (`T_eff >= 35` at every $L$!).
   - Measure $\chi(L) = N\,\mathrm{Var}(|M|)$, $U_4(L)$, and OLS log-log slope $\widehat{\gamma/\nu}$ with SE and $R^2$.
2. **Exact Discrete Truncated Power-Law vs Geometric MLE on Periodic FK Clusters (`ising_2d_wolff_critical` $L = 16..48$ + disordered $\beta = 0.25$)**:
   - Exact discrete normalization $Z(\tau; x_{\min}, x_{\max}) = \sum_{s=x_{\min}}^{x_{\max}} s^{-\tau}$ vs discrete truncated geometric $Z_g(q) = \sum_{s=x_{\min}}^{x_{\max}} (1-q)^{s-x_{\min}} q$.
   - Compare exact discrete KS against `EXP-006b`'s continuous approximation (`0.144`).

## 2. Pre-Registered Falsification Criteria
- **Support `H022` (`[REPRODUCED]`)** if: (i) `noisy_majority_2d` achieves `T_eff_abs_mag >= 35` across $L = 12..32$, (ii) $\widehat{\gamma/\nu} \in [1.55, 1.95]$ ($R^2 \ge 0.98$), (iii) $U_4(L) \in [0.56, 0.66]$ across all $L$ (vs $U_4 \approx 0.0$ on `p = 0.25` disordered control), AND (iv) exact discrete FK `KS <= 0.03` on critical 2D Ising with positive LLR vs negative LLR on disordered $\beta = 0.25$.
