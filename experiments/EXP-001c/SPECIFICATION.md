# EXP-001c Specification — Conditional-Independence Geodesic Stitching & Symmetric Collider Metricity

**Pre-registration Timestamp**: 2026-12-23 (written BEFORE running EXP-001c)
**Linked Hypothesis & RQs**: H015 | RQ01, RQ10, RQ14, RQ15
**Trigger**: EXP-001b refuted H008 because permutation-thresholded marginal MI admitted $6\times$–$28\times$ too many indirect multi-hop edges at $N=144$.

---

## 1. Research Questions

1. **H015 (Conditional-Independence Geodesic Stitching)**: Can an observer with ZERO knowledge of $|E|$ or the hidden graph overcome the finite-correlation-length epistemic horizon across $N \in \{16, 36, 64, 144, 256\}$ by reconstructing direct 1-hop edges via **regularized partial correlation (precision matrix $\Theta = (\Sigma + \lambda I)^{-1}$, scaled $\tilde{\rho}_{ij} = -\Theta_{ij}/\sqrt{\Theta_{ii}\Theta_{jj}}$)** + permutation thresholding on partial correlations, and computing shortest-path geodesic distances $d_{\hat{G}}$?
2. **Symmetric Collider Test for `d_TV_ind`**: Under a **symmetric marginal binary collider** ($A, B \sim \mathrm{Bern}(0.5)$ independent; $C$ correlated with both via symmetric mixture/noisy majority so $P(C=1) = 0.5$ and $|\rho_{AC}|, |\rho_{BC}| > 0.5$ — specifically, $X_1, X_3$ independent symmetric bits, $X_2$ copies $X_1$ or $X_3$ with slight bias, or a 3-node correlated Gaussian-thresholded symmetric spin triple with $R_{12}=R_{23}=0.65, R_{13}=0.0$), verify that BOTH `d_corr_naive` ($1 - |\rho|$) AND `d_TV_ind` ($1 - 2\,\mathrm{TV}$) violate the triangle inequality while all 5 proven metrics pass 100%!
3. **Odd-Cluster Wolff Parity Fix**: Verify that using `clusters_per_sample = 3` (odd) restores high $T_{\mathrm{eff,mag}}$ at $\beta = 1.00$ on `lattice_2d` and `regular` while still confirming equilibrium saturation collapse.

---

## 2. Falsification Criteria

- **Falsify H015** if precision-matrix partial-correlation geodesic stitching fails to achieve $\rho_S(d_{\hat{G}}, d_G) \ge 0.85$ and edge F1 $\ge 0.80$ on `lattice_2d` and `tree` at $N = 144$ and $N = 256$ (where direct `d_NVI` falls below $0.35$).
- **Falsify symmetric-collider claim** if `d_TV_ind` retains 0 violations when $P(X_i=1)=0.5$ and $\rho_{12}=\rho_{23}>0.55, \rho_{13}\approx 0$.
