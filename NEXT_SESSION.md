# NEXT_SESSION — Session 19 Plan (`EXP-001f`: Multi-Lag HAC / Circular-Block FWER Graph Recovery — Stage 1 `METRIC` `3/4 -> 4/4` Test)

**Prepared**: 2026-12-24 (Post-Session 18 Role 6 Audit; Credited Evidence Ledger `10/28`)  
**Policy**: No additional weekly `GPT-6.3-Astra High` cross-model audit before `2026-12-30 17:32 UTC` (`logs/astra_weekly_audit_ledger.json`). Enforce all 5 Golden Library verification rules in `AGENTS.md`. Keep all public repository files 100% English. Publish each completed session to `origin/main` after routine independent Role 6 review and full verification.

## Session 19 Primary Objective — `EXP-001f` (`H043a` & `H043b`, Stage 1 `METRIC`)

Stage 1 (`METRIC`, currently `3/4`) has **one exact remaining blocker** identified by Role 6 in Session 13 (`reports/negative_results/adversarial_review_session13.md` on `EXP-001e`):
- Abstention-capable Bonferroni lag-1 Bartlett precision and Ising logistic Wald controlled FWER on iid (`0.050`) and AR(1) $\phi=0.70$ (`0.033`) nulls and recovered connected/disconnected graphs cleanly (`F1 >= 0.992`), **but lag-1 Bartlett failed catastrophically (`10/10` FWER) on multi-lag noisy 2-state HMM independent nulls** (where autocorrelation decays across many lags $\tau \ge 2$)!

### Pre-Registered Design for `EXP-001f`
1. **Replace Lag-1 Bartlett with Two Multi-Lag Autocorrelation-Robust Abstention Estimators (Zero Forced MST Edges)**:
   - **Estimator A — Newey–West / Bartlett-Kernel HAC Precision Test**: Estimate the long-run variance of each pairwise sample correlation/partial-correlation residual series via positive-definite Bartlett-kernel HAC weighting across lags $0 \le \ell \le L_T$ ($L_T = \lfloor 2 T^{1/3} \rfloor$) with exact Bonferroni FWER control $\alpha / \binom{N}{2}$.
   - **Estimator B — Independent Circular-Shift / Stationary-Block Permutation FWER Test (Westfall–Young Max-Stat)**: Independently apply random circular time shifts $\tau_i \sim \mathrm{Unif}\{0, \dots, T-1\}$ to each node's time series ($B = 250$ shifts per trial!), preserving **exact arbitrary multi-lag marginal autocorrelation** of every node while destroying all cross-node couplings! Use the empirical max-statistic across all $\binom{N}{2}$ pairs (exact finite-sample FWER control without parametric AR(1) assumptions!) for global abstention + edge selection!
2. **Adversarial Null Suite (`4` distinct independent-node null processes, `30` fresh seeds each, $N = 36, T = 4000$)**:
   - `iid_gaussian_null`,
   - `ar1_phi070_null`,
   - `ar2_oscillatory_null` (multi-lag damped oscillatory AR(2)),
   - **Role 6's exact Session 13 `noisy_hmm_null`** (independent 2-state symmetric Markov chains with stay prob `0.95` + additive Gaussian observation noise `sigma = 0.5`, which broke lag-1 Bartlett `10/10`!).
3. **Connected & Disconnected Structural Recovery Suite (`20` fresh seeds each, $N = 36$)**:
   - Disconnected 2-component `2D_grid_split` (must recover `0` false bridges between components and exact within-component edges!),
   - Connected `1D_ring`, `2D_grid`, `tree_binary`, and `expander_4reg` (both Gaussian MRF with temporal AR(1)/HMM observation dynamics AND Wolff-equilibrated ferromagnetic Ising spins at $\beta = 0.30$!).
4. **Hard Golden Library Guards**:
   - Verify exact permutation equivariance under random vertex reordering (full numeric-order rebuild!).
   - Compare against legacy lag-1 Bartlett (reproducing its `~10/10` failure on `noisy_hmm_null`) AND verify whether HAC and/or Circular-Shift Max-Stat controls FWER `<= 0.10` across ALL 4 null families while maintaining `F1 >= 0.95` on connected graphs and `0` false inter-component bridges!
