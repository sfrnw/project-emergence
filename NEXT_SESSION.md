# NEXT_SESSION — Session 20 Plan (`EXP-006d`: Pre-Registered Cross-Substrate 2D Ising Universality & Multi-Lag-Certified Finite-Size Scaling — Stage 6 `SCALE` `1/4 -> 2/4` Test)

**Prepared**: 2026-12-24 (Post-Session 19 Role 6 Audit; Credited Evidence Ledger `10/28`)  
**Policy**: No additional weekly `GPT-6.3-Astra High` cross-model audit before `2026-12-30 17:32 UTC` (`logs/astra_weekly_audit_ledger.json`). Enforce all 5 Golden Library verification rules in `AGENTS.md`. Keep all public repository files 100% English. Publish each completed session to `origin/main` after routine independent Role 6 review and full verification.

## Session 20 Primary Objective — `EXP-006d` (`H044a` & `H044b`, Stage 6 `SCALE`)

Directly resolves **both** specific defects flagged by the Week 1 Astra senior referee (`reports/negative_results/cross_model_audit_astra_week1.md`) that downgraded Stage 6 `SCALE` from `3/4 -> 1/4`:
1. **Post-hoc estimator switching**: In `EXP-006c`, the registered full susceptibility slope (`1.9514`) missed `[1.55, 1.95]` and connected susceptibility $\chi_2$ (`1.726`) was chosen only after observing the results.
2. **Insufficient effective sample size**: `5/30` regenerated chains fell below the `T_eff` threshold.

### Pre-Registered Design for `EXP-006d`
1. **Three Distinct Microscopic Ising-Class Rules + Two Negative-Control Substrates** across $L \in \{16, 24, 32, 48\}$ (`8` independent fresh chains per `(substrate, L)`):
   - **Ising-Class #1**: `2D Wolff Ising` at exact Onsager $T_c$ ($\beta_c = \frac{1}{2}\ln(1 + \sqrt{2})$).
   - **Ising-Class #2**: `2D Glauber/Metropolis Ising` (strictly local single-spin-flip Model-A dynamics at $\beta_c$, equilibrated with $O(L^2)$ sweeps/sample!).
   - **Ising-Class #3**: `2D Noisy Majority CA` (non-equilibrium probabilistic cellular automaton tuned to its exact critical noise $p_c \approx 0.0750$ via independent pre-scan or exact critical point from `EXP-006c`, equilibrated with $O(L^2)$ synchronous sweeps/sample!).
   - **Negative Control #1 (Disordered Phase)**: `2D Ising` at $\beta = 0.30 < \beta_c$ (must give $\gamma/\nu \approx 0$ and Binder $U_4 \to 0$!).
   - **Negative Control #2 (Different Universality Class — 2D 3-State Potts Model at exact $\beta_c = \ln(1 + \sqrt{3})$ via Swendsen–Wang/Wolff!)**: Distinct exact critical Binder cumulant $U_4^{\mathrm{Potts}}$ and exact critical magnetization/susceptibility scaling ($\gamma/\nu = 26/15 = 1.733$, $\beta/\nu = 2/15 = 0.1333$ vs Ising $\beta/\nu = 1/8 = 0.125$) — plus **Mean-Field / Complete-Graph Ising** ($\gamma/\nu = 1.0$, $U_4 \approx 0.2705$!) so we test **true universality discrimination** against BOTH disordered AND non-2D-Ising critical classes!!
2. **Pre-Registered Primary Endpoints & Hard `T_eff` Certificate (Golden Library Rule #3)**:
   - Primary susceptibility estimator frozen BEFORE running: **connected susceptibility** $\chi_{\mathrm{conn}}(L) = L^2 (\langle m^2 \rangle - \langle |m| \rangle^2)$ AND **full susceptibility** $\chi_{\mathrm{full}}(L) = L^2 \langle m^2 \rangle$ (both reported transparently; primary slope gate on $\chi_{\mathrm{conn}}$ with exact Onsager $\gamma/\nu = 1.75$ AND $\langle |m| \rangle \sim L^{-\beta/\nu}$ with exact $\beta/\nu = 0.125$, plus Binder $U_4(L) = 1 - \langle m^4 \rangle / (3 \langle m^2 \rangle^2) \approx 0.6107$!).
   - **Hard `T_eff >= 100` Certificate on `100%` of chains**: Compute integrated autocorrelation time $\tau_{\mathrm{int}}$ using **exact Sokal automatic windowing** (`c = 5`) on $|m(t)|$ AND assert `T_eff = N_samples / (2 * tau_int) >= 100` on **every single chain** (`0` under-equilibrated chains!).
   - **Blocked Jackknife / Bootstrap 95% CIs** over the `8` independent chains per `(substrate, L)` so exact theoretical values (`1.75`, `0.125`, `0.6107`) are tested directly against rigorous uncertainty intervals!
