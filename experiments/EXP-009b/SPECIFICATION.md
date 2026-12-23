# EXP-009b Specification: Kesten–Stigum Phase Transition of $p$-Adic Bulk-Boundary Information Geometry (RQ07)

**Status**: PRE-REGISTERED (Session 6 Follow-Up to EXP-009 / H025)  
**Research Questions**: RQ07 (Hierarchical / $p$-adic / Hyperbolic Geometry), RQ01 (Information Geometry), RQ15 (Epistemic Horizons)  
**Hypothesis Tested**: `H025` (Crossing the exact Kesten–Stigum reconstruction threshold $\beta_c^{\mathrm{KS}}(p) = \mathrm{arctanh}(1/\sqrt{p})$ switches ON clean $p$-adic ultrametric & Gromov $\delta$-hyperbolic separation via unbounded $d_{\mathrm{neglog\text{-}corr}} = -\ln|\hat{\rho}|$ between Bruhat–Tits trees and Euclidean 1D/2D boundaries!)

## 1. Theoretical Thresholds
- Binary Bruhat–Tits tree ($p = 2$): $\beta_c^{\mathrm{KS}}(2) = \mathrm{arctanh}(1/\sqrt{2}) \approx 0.8814$.
- Ternary Bruhat–Tits tree ($p = 3$): $\beta_c^{\mathrm{KS}}(3) = \mathrm{arctanh}(1/\sqrt{3}) \approx 0.6585$.
- Bounded metrics (`d_NVI`, `d_JSD_prof`) are **explicitly disqualified** as ultrametricity detectors due to saturation near `1.0` (established in `EXP-009`). We evaluate strictly unbounded $d_{\mathrm{neglog\text{-}corr}} = -\ln\max(|\hat{\rho}|, 10^{-6})$.

## 2. Protocol (`8` seeds/point, $N$-scaled Wolff `n_samples = 4000`)
- Systems: `padic_tree_p2_h5` ($N_{\partial}=32$), `padic_tree_p3_h3` ($N_{\partial}=27$), `ctrl_1d_ring_32` ($N=32$), `ctrl_2d_grid_boundary_32` (perimeter of $9\times 9$ grid at matched subcritical/near-critical $\beta$).
- Coupling sweep: $\beta \in \{0.40, 0.55, 0.70, 0.88, 1.05, 1.20\}$ on trees and 1D ring (and $\beta \in \{0.25, 0.35, 0.42\}$ on 2D grid where $\beta_c = 0.4407$, since $\beta > 0.44$ freezes 2D spins globally!).
- Observables:
  1. Gromov $\bar{\delta}_{\mathrm{rel}}$ (`delta_mean_rel`),
  2. Ultrametricity within $10\%$ (`ultra_frac_10pct`),
  3. UPGMA cophenetic Spearman (`upgma_coph_spearman`),
  4. **Exact True-Clade Recall** (`true_clade_recall = |pred \cap true| / |true|`, fixing binary UPGMA's `24/37` F1 cap on ternary trees!).

## 3. Pre-Registered Falsification Criteria
- **Support `H025` (`[OBSERVED]` / `[ANALOGY]`)** if:
  1. Below $\beta_c^{\mathrm{KS}}$ ($\beta = 0.40$), `padic_tree_p2_h5` has degraded ultrametricity (`ultra10% < 0.45`) and high $\bar{\delta}_{\mathrm{rel}} > 0.12$,
  2. Above $\beta_c^{\mathrm{KS}}$ ($\beta = 1.05, 1.20$), BOTH `padic_tree_p2_h5` and `padic_tree_p3_h3` achieve `ultra10% >= 0.75`, `delta_mean_rel <= 0.06`, `upgma_coph_spearman >= 0.95`, and `true_clade_recall >= 0.95`,
  3. Simultaneously, Euclidean `ctrl_1d_ring_32` (at matched $\beta = 1.05, 1.20$) and `ctrl_2d_grid_boundary_32` stay non-ultrametric (`ultra10% <= 0.45`, `delta_mean_rel >= 0.11`).
