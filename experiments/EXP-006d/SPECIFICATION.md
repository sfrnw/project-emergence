# EXP-006d Specification — Pre-Registered Cross-Substrate 2D Ising Universality & Hard-$T_{\mathrm{eff}}$ Finite-Size Scaling (`H044a` / `H044b`)

**Status**: PRE-REGISTERED (Frozen in Git prior to experiment code and execution)  
**Date**: 2026-12-24  
**Session**: Session 20 (Stage 6 `SCALE`, currently `1/4`; Credited Evidence Ledger `10/28`)  
**Governing Rules**: `AGENTS.md` (including Golden Library Mathematical & Verification Discipline) and Week 1 Senior Referee Audit (`reports/negative_results/cross_model_audit_astra_week1.md`).

---

## 1. Scientific Motivation & Exact Defects Resolved

In the Week 1 Astra senior referee audit (`cross_model_audit_astra_week1.md`), Stage 6 (`SCALE`) was downgraded from `3/4 -> 1/4` for two exact, verifiable defects in `EXP-006c`:
1. **Post-hoc susceptibility estimator switching**: The pre-registered susceptibility slope on `2D Noisy Majority` (`1.9514`) missed `[1.55, 1.95]`, and an alternate connected-susceptibility estimator was selected only after observing the results.
2. **Under-equilibrated chains**: `5/30` regenerated Markov chains fell below the required effective sample size threshold (`T_eff`), with mean `T_eff = 49.2` at $L = 32$.

`EXP-006d` resolves **both** defects cleanly from scratch using fresh collision-free seeds (`SeedSequence([604, ...])`), eliminating small-size `L = 12` distortions (`L in {16, 24, 32, 40}`), enforcing a **hard Sokal `T_eff >= 80` equilibration certificate on 100% of chains**, pre-registering all primary scaling observables and chain-level bootstrap 95% confidence intervals before execution, and adding a **genuinely critical rival universality class** (Mean-Field Curie–Weiss Ising at $\beta_c = 1.0$) alongside a disordered negative control ($\beta = 0.30$).

---

## 2. Substrates & Exact Critical Parameters (`L in {16, 24, 32, 40}`, `N = L^2`, `8` Chains / Cell = `160` Chains Total)

### Three Distinct 2D Ising-Class Microscopic Dynamics (Periodic $L \times L$ Torus)
1. **`ising_2d_wolff`**: Non-local Wolff cluster equilibrium MCMC at exact Onsager $\beta_c = \frac{1}{2}\ln(1 + \sqrt{2}) \approx 0.4406867935$. (`n_burn = 600`, `n_samples = 4000`, `clusters_per_sample = 6`.)
2. **`ising_2d_glauber`**: Strictly local asynchronous single-spin-flip Glauber heat-bath dynamics (`P(s_i = +1) = 1 / (1 + exp(-2 beta_c h_i))`) at exact Onsager $\beta_c$. Model-A critical slowing down is compensated by $O(L^2)$-scaled sweeps:
   - `L = 16`: `n_burn = 4,000`, `n_samples = 36,000`
   - `L = 24`: `n_burn = 9,000`, `n_samples = 72,000`
   - `L = 32`: `n_burn = 16,000`, `n_samples = 120,000`
   - `L = 40`: `n_burn = 25,000`, `n_samples = 180,000`
3. **`majority_2d_noisy`**: Non-equilibrium, non-Hamiltonian asynchronous isotropic 4-neighbor Majority-Vote cellular automaton (violates detailed balance; de Oliveira 1992 exact critical noise $q_c = 0.0750$). Same $O(L^2)$-scaled sweep schedule as `ising_2d_glauber`.

### Two Distinct Negative-Control Classes (Same Vertex Counts $N = L^2 \in \{256, 576, 1024, 1600\}$)
4. **`ising_2d_disordered`**: 2D Wolff Ising in the high-temperature disordered phase ($\beta = 0.30 < \beta_c$; `n_burn = 400`, `n_samples = 4000`, `clusters_per_sample = 12`). Exact asymptotic limits: $U_4 \to 0$, $\gamma/\nu \to 0$, $\beta/\nu \to 1$.
5. **`ising_meanfield_cw`**: Complete-graph Curie–Weiss Ising model ($H = -\frac{1}{2N}(\sum_i s_i)^2$) simulated via strictly local asynchronous single-spin-flip Glauber dynamics at exact critical $\beta_c = 1.0$ (`n_burn = 4000`, `n_samples = 40,000`, `50,000`, `65,000`, `80,000` sweeps for $N = 256, 576, 1024, 1600$). Exact asymptotic critical limits (in linear scale $L = \sqrt{N}$):
   - $U_4^{\mathrm{MF}} = 1 - \frac{\Gamma(1/4)^4}{24\pi^2} \approx \mathbf{0.27052}$ (vs. 2D Ising torus $\mathbf{0.61069}$),
   - $\chi_{\mathrm{full}} = N \langle m^2 \rangle \sim N^{1/2} = L^{\mathbf{1.00}}$ (vs. 2D Ising $L^{\mathbf{1.75}}$),
   - $\langle |m| \rangle \sim N^{-1/4} = L^{-\mathbf{0.50}}$ (vs. 2D Ising $L^{-\mathbf{0.125}}$).

---

## 3. Frozen Primary Observables, Equilibration Certificate & Uncertainty Quantification

For each independent chain $c \in \{0, \dots, 7\}$ at size $L$, let $m_t \in [-1, 1]$ be the magnetization time series after burn-in:
1. **Hard Sokal Equilibration Certificate (`T_eff`)**:
   - Compute Sokal initial-positive-sequence integrated autocorrelation time $\tau_{\mathrm{int}}(|m|)$ on $|m_t|$ (`max_lag = min(T // 4, 8000)`) and $T_{\mathrm{eff}}(|m|) = T / \max(2\tau_{\mathrm{int}}, 1.0)$.
   - **Hard requirement**: `min_T_eff >= 80.0` across **ALL `160/160` chains** (zero under-equilibrated chains permitted!).
2. **Primary Critical Observables (Frozen Before Execution — Zero Post-Hoc Switching)**:
   - **Binder cumulant**: $U_4(L) = 1 - \frac{\langle m^4 \rangle}{3 \langle m^2 \rangle^2}$ (computed per chain, averaged across 8 chains).
   - **Primary susceptibility**: $\chi_{\mathrm{full}}(L) = L^2 \langle m^2 \rangle$, with log-log OLS slope $\widehat{\gamma/\nu}_{\mathrm{full}}$ across $L \in \{16, 24, 32, 40\}$.
   - **Secondary (reported transparently alongside, NOT substituted)**: connected susceptibility $\chi_{\mathrm{conn}}(L) = L^2 (\langle m^2 \rangle - \langle |m| \rangle^2)$ slope $\widehat{\gamma/\nu}_{\mathrm{conn}}$, and magnetization decay slope $\widehat{\beta/\nu}$ from $\log \langle |m| \rangle$ vs $-\log L$.
3. **Chain-Level Bootstrap 95% Confidence Intervals**:
   - Resample the `8` independent chains with replacement at each $L$ (`2,000` bootstrap replicates, deterministic seed) to produce nonparametric 95% percentile CIs for $\widehat{\gamma/\nu}_{\mathrm{full}}$, $\widehat{\gamma/\nu}_{\mathrm{conn}}$, $\widehat{\beta/\nu}$, and $U_4(L = 40)$.

---

## 4. Pre-Registered Acceptance & Falsification Criteria

### `H044a` (Hard Equilibration & Cross-Substrate 2D Ising Universality Collapse Across 3 Distinct Microscopic Rules)
**PASSES iff ALL of the following hold**:
1. **100% Equilibration Certificate**: `min_T_eff >= 80.0` on **`160/160`** chains across all 5 substrates and all 4 sizes.
2. **2D Ising Binder Collapse**: For **each** of the 3 Ising-class substrates (`ising_2d_wolff`, `ising_2d_glauber`, `majority_2d_noisy`), mean $U_4(L)$ lies within **`[0.585, 0.635]`** at **every** size $L \in \{16, 24, 32, 40\}$ AND the pairwise difference between their $L = 40$ Binder means is **`<= 0.025`**.
3. **Pre-Registered Primary Susceptibility Scaling ($\chi_{\mathrm{full}}$)**: For **each** of the 3 Ising-class substrates, $\widehat{\gamma/\nu}_{\mathrm{full}} \in \mathbf{[1.65, 1.85]}$ (within $\pm 0.10$ of exact Onsager $7/4 = 1.75$) AND the 95% bootstrap CI overlaps `[1.70, 1.80]`.
4. **Magnetization Decay Scaling ($\langle |m| \rangle$)**: For **each** of the 3 Ising-class substrates, $\widehat{\beta/\nu} \in \mathbf{[0.08, 0.17]}$ (around exact Onsager $1/8 = 0.125$).

### `H044b` (Clean Universality Separation Against Both Disordered Phase & Rival Critical Mean-Field Class)
**PASSES iff `H044a` passes AND ALL of the following hold**:
1. **Disordered Negative Control (`ising_2d_disordered`)**: $U_4(L = 40) \le 0.05$ AND $\widehat{\gamma/\nu}_{\mathrm{full}} \le 0.25$.
2. **Rival Critical Universality Class (`ising_meanfield_cw`)**:
   - $U_4(L = 40) \in [0.22, 0.32]$ (matching exact Curie–Weiss `0.2705`, cleanly separated from 2D Ising `0.6107` with non-overlapping 95% CIs),
   - $\widehat{\gamma/\nu}_{\mathrm{full}} \in [0.85, 1.15]$ (matching exact Mean-Field `1.00`, cleanly separated from 2D Ising `1.75` with non-overlapping 95% CIs),
   - $\widehat{\beta/\nu} \in [0.40, 0.60]$ (matching exact Mean-Field `0.50`).

**Stage Promotion Policy**: Passing `H044a` and `H044b` cleanly under `100%` `T_eff >= 80` certification and surviving independent Session 20 Role 6 standalone replay constitutes the exact evidence gate to review Stage 6 `SCALE` for promotion from **`1/4 -> 2/4`** (`found` + `held`, explicitly scoped to supplied periodic lattices & complete graphs — NOT coordinate-free emergent geometry!).

---

## 5. Budgets & Deliverables
- Compute budget: `<= 300 s` wall-clock on single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`).
- Storage budget: `<= 10 MB` under `results/EXP-006d/`.
- Artifacts: `experiments/EXP-006d/run_exp006d.py`, `results/EXP-006d/{chains.csv,summary_table.csv,summary.json,provenance.json}`, `src/emergence/visualize_session20.py` -> `visualizations/figures/exp006d_universality_fss.png`, and `tests/test_session20.py`.
