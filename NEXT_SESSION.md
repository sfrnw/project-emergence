# NEXT_SESSION — Session 16 Plan (Quadratic Flat-Curvature Ricci Flow & 2025–2026 Frontier Follow-Up)

**Prepared**: 2026-12-23 (Post-Session 15 Role 6 Audit; Credited Evidence Ledger `10/28`)  
**Policy**: No additional weekly `GPT-6.3-Astra High` cross-model audit before `2026-12-30 17:32 UTC` (`logs/astra_weekly_audit_ledger.json`). Keep all public repository files 100% English. Publish each completed session to `origin/main` after routine independent Role 6 review and full verification.

## Session 16 Primary Objective — `EXP-008l` (`H040a` & `H040b`)

- **Direct Theoretical Consequence of Session 15 (`EXP-008k` Role 6 Audit)**:
  Monotonic $\exp(-\gamma\,\kappa_{\mathrm{OR}})$ solved 5-epoch persistence (`lcc_cap = 1.000`, `90.9%` mass on `18/18` runs!) without global eigenvectors, **yet** strictly rewarded negative curvature ($\kappa \to -0.49$ hyperbolic quasi-expander) rather than flat $\kappa = 0$ manifolds, while mild monotonic flow left bimodal cancellation (`kap_std = 0.607`, only `15.9%` flat `|kappa| <= 0.15`, `27.7` embedded $K_5$ cliques).
- **Test the Symmetric Einstein–Hilbert / Coherence–Curvature Flatness Potential**:
  Replace monotonic $\exp(-\gamma\,\kappa_{\mathrm{OR}})$ with a **symmetric quadratic flatness potential** $\exp(-\gamma_{\mathrm{flat}}\,\kappa_{\mathrm{OR}}^2)$ (and an asymmetric Huber-style variant $\exp(-\gamma_+ \max(\kappa,0)^2 - \gamma_- \max(-\kappa,0)^2)$) which assigns its **unique global maximum (`1.0`) to flat zero-curvature plaquettes ($\kappa_{\mathrm{OR}} = 0$)** while simultaneously penalizing *both* positively curved $K_5$ cliques ($\kappa = +0.75$) AND negatively curved hyperbolic shortcuts ($\kappa < -0.30$)!
- **Pre-Registered Metrics (closing EVERY Session 15 Role 6 diagnostic directly!)**:
  Across `N in {36, 64, 100}` (`6` fresh disjoint seeds `SeedSequence([816, ...])`, `ep = 80..120`, log-domain exact-distance Sinkhorn verified `< 0.002` mean abs error vs HiGHS LP):
  - `flat_edge_frac_120`: fraction of `ep=120` edges with `|kappa_OR| <= 0.15` (vs `15.9%` in `EXP-008k` mild and `100%` on 2D torus!),
  - `kap_std_120`: standard deviation of edge curvature (directly testing elimination of bimodal cancellation!),
  - `n_embedded_k5_120`: total maximal $K_5+$ cliques (NOT just isolated $K_5$!),
  - `louvain_Q_120`, `lcc_cap`, `retained_edge_frac`, `mass_cap_120`, `max_row_error <= 0.0085`, `ce_gain_full`, `eta_area_debiased`, and `alpha_diam`!
- **Decision Outcome (Win-Win Science)**:
  - If quadratic flat-curvature flow raises `flat_edge_frac_120 >= 0.50`, collapses `kap_std_120 <= 0.30`, eliminates embedded $K_5$ cliques, and holds `lcc_cap >= 0.90` + `eta_area_debiased <= 0.38`: first genuinely flat, connected, coordinate-free emergent manifold candidate!
  - If penalizing negative shortcuts causes the graph to re-fragment into disconnected clusters (proving that negative-curvature bridges are *necessary* to hold local Hebbian MI connected at `N = 100`!): sharpens the **Curvature–Connectivity Obstruction** for local relational plasticity!
