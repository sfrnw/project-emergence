# EXP-001f Specification — Multi-Lag Autocorrelation-Robust FWER Graph Recovery (`H043a` / `H043b`)

**Status**: PRE-REGISTERED (Frozen in Git prior to experiment code and execution)  
**Date**: 2026-12-24  
**Session**: Session 19 (Stage 1 `METRIC`, currently `3/4`; Credited Evidence Ledger `10/28`)  
**Governing Rules**: `AGENTS.md` (including Golden Library Mathematical & Verification Discipline) and Session 13 Role 6 Audit (`reports/negative_results/adversarial_review_session13.md`).

---

## 1. Scientific Motivation & Exact Blocker Addressed

In Session 13 (`EXP-001e`), abstention-capable lag-1 Bartlett precision (`bartlett_precision_bonf`) eliminated the legacy MST's `100%` null hallucination rate on iid (`0.050`) and AR(1) $\phi=0.70$ (`0.033`) nulls and recovered connected/disconnected $\beta = 0.30$ Wolff Ising graphs (`F1 >= 0.999`). However, independent Role 6 stress testing (`adversarial_review_session13.md`) exposed a **catastrophic non-AR(1) FWER breakdown**: on an edgeless independent noisy hidden-Markov null (`N = 64, T = 4000`, latent binary Markov flip probability `0.01`, `20%` independent observation flips), observation noise attenuates lag-1 autocorrelation to `~0.35`, causing lag-1 Bartlett to estimate `VIF ~ 1.28` against the true long-run `VIF ~ 7.28` and fail **`10/10` FWER (`55.4` false edges/run)**.

`EXP-001f` tests two genuinely multi-lag autocorrelation-robust, zero-forced-edge abstention estimators head-to-head against the legacy lag-1 Bartlett baseline across **four distinct independent-node null processes** (including Role 6's exact sticky noisy-HMM null and oscillatory AR(2)) AND **six disconnected/connected structural recovery regimes** (including a temporally sticky noisy-HMM coupled 2D Gaussian MRF to rule out trivial over-abstention!).

---

## 2. Estimators (Zero Forced MST Edges)

Given a $(T \times N)$ observation matrix $X$, standardize each non-constant column to zero mean and unit variance ($X_s$), compute $\hat{\Sigma} = \frac{1}{T} X_s^T X_s$, regularized precision $\hat{\Omega} = ((1 - \lambda)\hat{\Sigma} + \lambda I)^{-1}$ ($\lambda = 10^{-4}$), and standardized partial correlation matrix $r_{ij} = -\hat{\Omega}_{ij} / \sqrt{\hat{\Omega}_{ii}\hat{\Omega}_{jj}}$ (`0` on diagonal and constant columns).

1. **`bartlett_lag1_legacy` (Negative-Control Baseline from `EXP-001e`)**:
   - Pairwise lag-1 VIF $\mathrm{VIF}^{(1)}_{ij} = (1 + |\hat{\phi}_i \hat{\phi}_j|) / (1 - |\hat{\phi}_i \hat{\phi}_j|)$, $T_{\mathrm{eff},ij} = T / \mathrm{VIF}^{(1)}_{ij}$, Fisher-$z$ Bonferroni threshold at $\alpha = 0.05$.

2. **`flattop_pw_precision_bonf` (Politis–White Adaptive Flat-Top Multi-Lag Precision Bonferroni)**:
   - Compute exact sample autocorrelation $\hat{\rho}_i(\ell)$ for each column $i$ across lags $\ell = 0, \dots, L_{\max}$ ($L_{\max} = \lfloor T / 10 \rfloor = 400$) via exact zero-padded FFT.
   - Apply the Politis–White (2004) / Politis (2003) adaptive lag cutoff per vertex: let $c_T = 2 \sqrt{\ln(T) / T}$ and $K_T = 5$; set $\hat{m}_i$ to the smallest integer $m \ge 0$ such that $|\hat{\rho}_i(m + k)| < c_T$ for all $k = 1, \dots, K_T$ (capped at $L_{\max} // 2$), and bandwidth $M_i = 2 \hat{m}_i$.
   - For each pair $(i, j)$, set pairwise bandwidth $M_{ij} = \min(\max(M_i, M_j), L_{\max})$ and trapezoidal flat-top kernel weights
     $$w_{M}(\ell) = \begin{cases} 1, & 1 \le \ell \le M/2, \\ 2(1 - \ell / M), & M/2 < \ell \le M, \\ 0, & \ell > M. \end{cases}$$
   - Compute multi-lag long-run variance inflation factor
     $$\widehat{\mathrm{VIF}}^{\mathrm{FT}}_{ij} = \max\!\left(1.0,\; 1.0 + 2 \sum_{\ell=1}^{M_{ij}} w_{M_{ij}}(\ell)\, \hat{\rho}_i(\ell)\, \hat{\rho}_j(\ell)\right).$$
   - Compute $T_{\mathrm{eff},ij} = T / \widehat{\mathrm{VIF}}^{\mathrm{FT}}_{ij}$, $\mathrm{dof}_{ij} = \max(T_{\mathrm{eff},ij} - N - 1, 1.0)$, Fisher-$z$ statistic $z_{ij} = \sqrt{\mathrm{dof}_{ij}} \operatorname{arctanh}(\mathrm{clip}(|r_{ij}|, 0, 1 - 10^{-12}))$, and select edges with $z_{ij} \ge \Phi^{-1}(1 - \alpha / (2 \binom{N}{2}))$ ($\alpha = 0.05$).
   - **Hard invariance check**: strictly deterministic and exact permutation-equivariant under full numeric-order vertex reordering (`X[:, perm]`).

3. **`circular_shift_precision_fwer` (Parameter-Free Circular-Shift Westfall–Young Max-Stat FWER)**:
   - Draw $B = 199$ independent circular shift vectors $\tau^{(b)} \in \{0, \dots, T-1\}^N$ from a dedicated disjoint child seed per run.
   - For each replicate $b$, construct $X_s^{(b)}$ by rolling column $i$ by $\tau_i^{(b)}$ (preserving **exact** arbitrary circular autocorrelation at all lags $0 \dots T-1$ and exact marginal distribution for every vertex while destroying all cross-vertex couplings), compute its standardized precision partial correlation matrix $r^{(b)}$, and record $M^{(b)} = \max_{i < j} |r^{(b)}_{ij}|$.
   - Set exact finite-sample Westfall–Young FWER threshold $q_{1-\alpha}$ to the $\lceil (1 - \alpha)(B + 1) \rceil$-th smallest value of $\{M^{(1)}, \dots, M^{(B)}\}$ (for $B = 199, \alpha = 0.05$: the 190th order statistic, giving exact theoretical null FWER $\le 10 / 200 = 0.05$).
   - Select edges with $|r_{ij}| > q_{1-\alpha}$. (Note: exact global-null & cross-component FWER calibration with zero parametric bandwidth assumptions.)

---

## 3. Experimental Regimes & Collision-Free Seed Schedule

All seeds are generated deterministically via `np.random.SeedSequence([106, regime_id, n, seed, slot])` (`min > 60,000`, verified zero collisions, disjoint from all prior sessions). Every trial uses `T = 4000` samples.

### Part A — Four Global Null Regimes (`N = 64`, `30` fresh seeds each = `120` null runs)
1. **`null_iid`** (`regime_id = 1`): iid symmetric Rademacher spins $\{-1, +1\}$.
2. **`null_ar1_phi70`** (`regime_id = 2`): independent 2-state binary Markov chains with stay prob `0.85` (exact lag-1 autocorrelation $\phi = 0.70$).
3. **`null_ar2_osc`** (`regime_id = 3`): independent Gaussian damped oscillatory AR(2) processes $x_t = 1.2 x_{t-1} - 0.65 x_{t-2} + \varepsilon_t$ (after `400`-step burn-in).
4. **`null_noisy_hmm`** (`regime_id = 4`, Role 6's exact Session 13 killer null): independent sticky 2-state latent Markov chains (flip probability `0.01`, latent $\rho = 0.98$, `400`-step burn-in) corrupted by `20%` independent binary observation flips!

### Part B — Six Disconnected & Connected Structural Recovery Regimes (`15` fresh seeds each = `90` runs)
5. **`disjoint_2x_grid4x4`** (`regime_id = 5`, `N = 32`): two disconnected `4×4` periodic Wolff Ising grids ($\beta = 0.30$, `n_burn = 600`, `cps = 24`).
6. **`disjoint_4x_grid4x4`** (`regime_id = 6`, `N = 64`): four disconnected `4×4` periodic Wolff Ising grids ($\beta = 0.30$, `n_burn = 600`, `cps = 38`).
7. **`connected_ising_2d`** (`regime_id = 7`, `N = 64`): non-periodic `8×8` Wolff Ising lattice ($\beta = 0.30$, `n_burn = 600`, `cps = 38`).
8. **`connected_ising_tree`** (`regime_id = 8`, `N = 64`): binary tree Wolff Ising ($\beta = 0.30$, `n_burn = 600`, `cps = 38`).
9. **`connected_ising_regular4`** (`regime_id = 9`, `N = 64`): random 4-regular Wolff Ising ($\beta = 0.30$, `n_burn = 600`, `cps = 38`).
10. **`connected_gauss_hmm_2d`** (`regime_id = 10`, `N = 64`): **temporally sticky noisy-HMM coupled 2D Gaussian MRF** — latent state evolves as $Z_t = \rho Z_{t-1} + \sqrt{1 - \rho^2}\,\eta_t$ ($\rho = 0.96$, `400`-step burn-in) where $\eta_t \sim \mathcal{N}(0, \Omega_{\mathrm{grid}}^{-1})$ with exact precision matrix $\Omega_{\mathrm{grid}} = I - 0.18 A_{\mathrm{grid}}$ on the `8×8` lattice, observed with independent additive Gaussian white noise $X_t = Z_t + \sigma_{\mathrm{obs}} \xi_t$ ($\sigma_{\mathrm{obs}} = 0.50$). (Directly tests non-vacuous edge recovery under multi-lag sticky-HMM temporal dependence!)

---

## 4. Pre-Registered Acceptance & Falsification Criteria

### `H043a` (Multi-Lag Null FWER Calibration Including Sticky Noisy-HMM & Oscillatory AR(2))
An estimator **PASSES `H043a`** iff ALL of the following hold:
1. Empirical global-null FWER (`P(>= 1 false edge)`) is **`<= 0.133`** (`<= 4/30`, exact two-sided 95% binomial tolerance around nominal `0.05`) in **EACH** of all four global null regimes (`null_iid`, `null_ar1_phi70`, `null_ar2_osc`, `null_noisy_hmm`).
2. Pooled global-null FWER across all `120` null runs is **`<= 0.083`** (`<= 10/120`).
3. Legacy `bartlett_lag1_legacy` reproduces its catastrophic failure (`FWER >= 0.80`) on `null_noisy_hmm` (positive control confirming the stress test is genuinely lethal to lag-1 Bartlett).

### `H043b` (Simultaneous Disconnected Zero-Bridge & Connected Multi-Lag Recovery Without Over-Abstention)
An estimator **PASSES `H043b`** iff it passes `H043a` AND ALL of the following hold:
1. **Disconnected Exact Partitioning**: across all `15/15` `disjoint_2x_grid4x4` and `15/15` `disjoint_4x_grid4x4` runs:
   - `>= 14/15` runs per regime have **`0` false cross-component bridges** AND **exact vertex-partition recovery** (not merely component count!),
   - mean `edge_f1 >= 0.98`.
2. **Connected Ising Recovery (`lattice_2d`, `tree`, `regular4`, $\beta = 0.30$)**:
   - mean `edge_f1 >= 0.98` and mean geodesic Spearman $\rho_S \ge 0.97$ in every topology, with strong FWER `<= 0.15`.
3. **Connected Sticky Noisy-HMM 2D MRF (`connected_gauss_hmm_2d`)**:
   - mean `edge_f1 >= 0.85` AND `>= 90%` true edge recall (proving the multi-lag FWER fix does NOT achieve null calibration by trivially abstaining on coupled multi-lag signals!), with mean geodesic Spearman $\rho_S \ge 0.90$.
   - *(Note on `connected_gauss_hmm_2d` observation noise: additive observation noise turns an exact sparse Gaussian MRF into a noisy Gaussian MRF whose marginal precision $\Omega_X = (\Omega_Z^{-1} + \sigma_{\mathrm{obs}}^2 I)^{-1}$ has weak exponentially decaying 2-hop tails; we therefore log both exact `edge_f1` AND `2-hop FP count` transparently and evaluate the pre-registered `edge_f1 >= 0.85` gate strictly without moving goalposts!)*

**Stage Promotion Policy**: Passing `H043a` and `H043b` closes the specific multi-lag non-AR(1) FWER defect from Session 13 Role 6 (`adversarial_review_session13.md`), but Stage 1 `METRIC` (`3/4`) will NOT be promoted to `4/4` without independent Session 19 Role 6 verification and explicit check against the Week 1 Astra senior referee scope requirements.

---

## 5. Budgets & Deliverables
- Compute budget: `<= 300 s` wall-clock on single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`).
- Storage budget: `<= 10 MB` under `results/EXP-001f/`.
- Artifacts: `experiments/EXP-001f/run_exp001f.py`, `results/EXP-001f/{trials.csv,summary_table.csv,summary.json,provenance.json}`, `src/emergence/visualize_session19.py` -> `visualizations/figures/exp001f_multilag_fwer.png`, and `tests/test_session19.py`.
