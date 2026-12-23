# EXP-006b Specification: Multi-$L$ Finite-Size Scaling & Periodic Fortuin–Kasteleyn Cluster Audit

**Status**: PRE-REGISTERED (Session 4 Remediation of EXP-006 / H017a)  
**Research Questions**: RQ08 (Universality Across Substrates), RQ15 (Failure Modes)  
**Hypothesis Tested**: `H017a` (2D $\mathbb{Z}_2$ universality between equilibrium 2D Ising and non-equilibrium 2D Noisy Majority CA)

## 1. Motivation & Session 3 Remediation
Session 3 Role 6 review downgraded `H017a` to `[UNKNOWN]` due to four estimator defects in `EXP-006`:
1. Single lattice size $L = 24$ (cannot demonstrate finite-size scaling exponents $\gamma/\nu = 7/4 = 1.750$).
2. Non-periodic `scipy.ndimage.label` slicing wrapping clusters on a torus.
3. Pooling raw `spin == 1` geometric clusters *including* giant spanning clusters, producing $\alpha = 1.57$ at criticality and failing to separate critical ($\beta = 0.44$) from deep disordered ($\beta = 0.25$) phases.
4. No bounded power-law vs. exponential log-likelihood ratio test.

## 2. Experimental Protocol
- **Lattices**: Periodic 2D tori $L \in \{16, 24, 32, 48\}$ ($N = L^2 \in \{256, 576, 1024, 2304\}$).
- **Substrates**:
  1. `ising_2d_wolff_critical`: Exact critical 2D Ising ($\beta_c = \frac{1}{2}\ln(1+\sqrt{2}) = 0.4406868$) with $L$-scaled Wolff sampling (`clusters_per_sample = max(6, L // 2)`).
  2. `noisy_majority_2d_peak`: Non-equilibrium 2D asynchronous noisy majority CA scanned over $p_{\mathrm{noise}} \in \{0.062, 0.068, 0.075, 0.082, 0.090\}$ to locate finite-size susceptibility peak $\chi_{\max}(L)$ (`n_burn = 600, n_samples = 600, thin = 2`).
  3. **Disordered Negative Controls** ($L = 32$): `ising_2d_disordered` ($\beta = 0.25$) and `noisy_majority_2d_disordered` ($p = 0.25$), verifying that periodic FK droplets + bounded power-law vs. exponential LLR cleanly reject criticality in the disordered phase.
- **Observables**:
  - Susceptibility $\chi(L) = N\,\mathrm{Var}(|M|)$ and OLS log-log slope $\widehat{\gamma/\nu}$ with standard error (exact 2D Ising theory: $\gamma/\nu = 7/4 = 1.750$).
  - Fourth-order Binder cumulant $U_4(L) = 1 - \frac{\langle M^4 \rangle}{3 \langle M^2 \rangle^2}$ (exact 2D Ising torus universal value $U_4^* \approx 0.6107$, Kamieniarz & Blöte 1993).
  - Exact periodic-torus Fortuin–Kasteleyn (FK) bond clusters ($p_{\mathrm{FK}} = 1 - e^{-2\beta}$) on 2D Ising (exact Fisher exponent $\tau_{\mathrm{FK}} = 31/15 = 2.0667$), evaluated via **exact truncated power-law MLE vs. truncated exponential MLE** on non-spanning clusters $s \in [4, \lfloor 0.35 N \rfloor]$.

## 3. Pre-Registered Falsification Criteria
- **Support `H017a` (`[REPRODUCED]` / `[OBSERVED]`)** ONLY if:
  1. Both 2D Ising and 2D Noisy Majority yield $\widehat{\gamma/\nu} \in [1.55, 1.95]$ (within $\pm 0.20$ of exact $1.750$) with $R^2 \ge 0.98$.
  2. Both achieve critical $U_4(L)$ near $0.61 \pm 0.08$ at $L = 48$.
  3. 2D Ising periodic FK clusters yield $\hat{\tau}_{\mathrm{FK}} \in [1.90, 2.25]$ with positive truncated LLR ($\mathrm{LL}_{\mathrm{pow}} > \mathrm{LL}_{\mathrm{exp}}$), whereas disordered $\beta = 0.25$ yields negative LLR (exponential beats power law) or sharp rejection.
- **Falsify `H017a`** if `noisy_majority_2d_peak` deviates by $> 0.25$ from $\gamma/\nu = 1.75$ or fails to show scaling collapse.
