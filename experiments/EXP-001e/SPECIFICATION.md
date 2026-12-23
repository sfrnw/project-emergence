# EXP-001e | H037a & H037b | Abstention-capable FWER-calibrated graph recovery on global nulls, disconnected graphs and Ising families

23 December 2026 · Session 13 · RQ01, RQ14, RQ15

## Motivation

The Week 1 independent referee audit (`reports/negative_results/cross_model_audit_astra_week1.md`, Section 5.3 & Action #3) vetoed the familywise error control claim of `EXP-001d` because its mandatory maximum spanning tree forced `N - 1 = 35` spurious edges on `10/10` edgeless independent-bit controls (`FWER = 1.00`), while its 3-shuffle heuristic had minimum permutation $p$-value `1/4` and broke temporal autocorrelation.

Can an **abstention-capable** edge estimator (zero forced spanning-tree edges) simultaneously:
1. Control empirical familywise false-positive rate (FWER) at nominal $\alpha = 0.05$ on **both** edgeless iid fair-bit nulls **and** edgeless temporally autocorrelated independent Markov-chain nulls ($\phi = 0.70$),
2. Recover exact connected components without hallucinating bridges on **disconnected** multi-component ferromagnetic Ising graphs, and
3. Recover true edges (`F1 >= 0.95`) and within-component geodesic rank correlation ($\rho_S \ge 0.95$) on **connected** ferromagnetic Ising families (`lattice_2d`, `tree`, `regular_4`, `erdos_renyi`) while testing **strong FWER under partial alternatives** (comparing linear inverse correlation against exact nodewise Ising logistic regression)?

## Design frozen before the run

- **Seed schedule**: Collision-free `SeedSequence([105, regime_id, n, seed, slot])`, verified strictly disjoint and `> 60000`.
- **Estimators (all 100% coordinate-free)**:
  1. `bartlett_precision_bonf`: Standardized correlation matrix with tiny numerical safeguard $\epsilon = 10^{-4}$, inverse precision partial correlation $r_{ij}$, Bartlett pairwise effective sample size $T_{\mathrm{eff}}(i, j) = T / \frac{1 + |\hat{\phi}_i \hat{\phi}_j|}{1 - |\hat{\phi}_i \hat{\phi}_j|}$ (clipping $|\hat{\phi}_i| \le 0.95$), Fisher-$z$ statistic $\sqrt{\max(T_{\mathrm{eff}}(i, j) - N - 1, 1)}\,\mathrm{atanh}(|r_{ij}|)$, two-sided Bonferroni acceptance at $\alpha = 0.05$ across $M = \binom{N}{2}$ pairs. Zero forced edges.
  2. `ising_logistic_wald_bonf`: Exact nodewise binary logistic regression $P(H_{t,i}=1 \mid S_{t,-i}) = \sigma(\beta_{i,0} + \sum_{j\neq i}\beta_{i,j} S_{t,j})$ via damped Newton-IRLS (tiny $\ell_2 = 10^{-3}$ stabilizer), Bartlett-adjusted Wald statistic $z_{i \to j} = |\hat{\beta}_{i,j}| / (\mathrm{SE}_{i \to j} \sqrt{\mathrm{VIF}_{ij}})$, conservative symmetric AND-rule $\min(z_{i \to j}, z_{j \to i})$ thresholded at two-sided Bonferroni $\alpha = 0.05$ over $M = \binom{N}{2}$ pairs. Zero forced edges.
  3. `exp001d_mst_legacy`: Legacy MST + 3-shuffle heuristic from `EXP-001d` as a negative control confirming forced-edge failure on global nulls and disconnected graphs.
- **Test regimes (fixed sample length $T = 4000$ frames per run)**:
  1. **Edgeless iid fair-bit global null**: `N in {36, 64, 100}`, `20` runs per size (`60` runs total).
  2. **Edgeless autocorrelated independent Markov-chain null**: Independent per-vertex symmetric binary Markov chains with flip probability `0.15` (exact lag-1 autocorrelation $\phi = 0.70$, variance inflation factor $\mathrm{VIF} = (1 + 0.49)/(1 - 0.49) = 2.922$), `N in {36, 64, 100}`, `20` runs per size (`60` runs total).
  3. **Disconnected multi-component ferromagnetic Ising ($\beta = 0.30$, Wolff sampling with $N$-scaled clusters `cps = max(12, round(0.60 * N))`)**:
     - `disjoint_2x_grid6x6` (`N = 72`, `2` disjoint $6\times 6$ periodic grids, `10` runs),
     - `disjoint_4x_grid4x4` (`N = 64`, `4` disjoint $4\times 4$ periodic grids, `10` runs).
  4. **Connected ferromagnetic Ising families ($\beta = 0.30$, Wolff `cps = max(12, round(0.60 * N))`)**:
     - `lattice_2d`, `tree`, `regular_4`, `erdos_renyi` at `N in {64, 100}`, `8` runs per `(family, N)` (`64` runs total).
     - Report exact `edge_f1`, `precision`, `recall`, `n_fp` (false positives under partial alternatives!), `empirical_strong_fwer` (fraction of runs with `n_fp >= 1`), `n_components_hat` vs true component count, `n_cross_component_fp`, and within-component geodesic Spearman $\rho_S$ (evaluated strictly on pairs connected in BOTH true and estimated graphs, reporting exact pair-coverage fraction so no infinite/missing distance is silently masked!).

## Pre-registered hypotheses & gates

- **`H037a` (Global-null FWER calibration & disconnected component fidelity)**:
  Passes for an abstention-capable estimator (`bartlett_precision_bonf` or `ising_logistic_wald_bonf`) if:
  1. Across ALL `60` edgeless iid runs and ALL `60` edgeless autocorrelated ($\phi = 0.70$) runs, pooled empirical $\widehat{\mathrm{FWER}} \le 0.10$ in EACH null regime (at most `6/60` runs with `>= 1` false edge, consistent with nominal $\alpha = 0.05$ with finite-sample binomial headroom), AND at every individual size `N in {36, 64, 100}` empirical FWER $\le 0.15$ (`<= 3/20`),
  2. On `disjoint_2x_grid6x6` (`10` runs) and `disjoint_4x_grid4x4` (`10` runs), mean `edge_f1 >= 0.98`, exact component count recovery in at least `9/10` runs each, and `0` cross-component false-positive bridges in at least `9/10` runs each.
- **`H037b` (Connected Ising recovery & strong FWER under partial alternatives without MST)**:
  Passes for an abstention-capable estimator if across ALL 8 `(family, N)` connected ferromagnetic cells (`4` families × `{64, 100}`):
  1. Mean `edge_f1 >= 0.95` and mean within-component geodesic Spearman $\rho_S \ge 0.95$ with pair coverage `>= 0.98` in every cell (zero forced MST edges!), AND
  2. Pooled empirical strong FWER under partial alternatives across the `64` connected runs is $\le 0.15$ (at most `9/64` runs with `>= 1` false-positive non-edge; explicitly testing whether exact `ising_logistic_wald_bonf` eliminates nonlinear 2-hop false positives relative to Gaussian linear `bartlett_precision_bonf`).

## Scope & budget
- Single CPU, single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`), under 5 minutes, under 20 MB output.
- Passing `H037a` and `H037b` calibrates conditioned graphical-model inference on binary spin histories; it does not claim spontaneous coordinate-free emergence of space. Any stage ledger decision remains subject to routine independent Role 6 audit.
