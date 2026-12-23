# NEXT_SESSION — Session 15 Plan (2025–2026 Frontier Discrete Ollivier–Ricci Curvature Flow Plasticity)

**Prepared**: 2026-12-23 (Post-Session 14 Role 6 Audit; Credited Evidence Ledger `10/28`)  
**Policy**: No additional weekly `GPT-6.3-Astra High` cross-model audit before `2026-12-30 17:32 UTC` (`logs/astra_weekly_audit_ledger.json`). Keep all public repository files 100% English. Publish each completed session to `origin/main` after routine independent Role 6 review and full verification.

## Session 15 Primary Objective — `EXP-008k` (`H039a` & `H039b`)

- **Frontier Motivation (2025–2026)**:
  - Dec 2026 *Emergent spectral geometry in the Coherence–Curvature Model* (entropic-regularized optimal transport Ollivier–Ricci curvature on combinatorial graphs),
  - Hehl, von Renesse & Weber (Sep 2025 / ICML 2026 Spotlight, *Neural Feature Geometry Evolves as Discrete Ricci Flow*),
  - Srinivasan et al. (Oct 2025, *Intrinsic Geometry of the Stock Market from Graph Ricci Flow / ARCUS*).
- **Scientific Question**:
  Sessions 8–12 (`EXP-008g–j`) proved that adding a *global* Fiedler connectivity term (`const_fiedler_mi`) keeps single snapshots connected only via churning transient bridges while destroying half the persistent core (`lcc_cap = 0.547`, `34.3%` retention at `N = 100`), whereas unmodified box-capped MI (`birkhoff_box_cap_mi_ep120`) retains strong persistent edges (`71.2%`) that fragment into positively curved $K_5$-rich clusters (`clust = 0.88`, `lcc_cap = 0.562`).
  Can a **strictly local, coordinate-free Discrete Ollivier–Ricci Curvature Flow** — which explicitly **penalizes positively curved clique edges** ($\kappa_{\mathrm{OR}}(u, v) > 0$, breaking $K_5$ cliques locally!) and **reinforces negatively/zero-curved bridge and flat-plaquette edges** ($\kappa_{\mathrm{OR}}(u, v) \le 0$, stabilizing bottlenecks locally without global shortcuts!) — break $K_5$ clustering AND achieve **continuous 5-checkpoint persistent connectivity** (`ep = 80, 90, 100, 110, 120`) with `row_error <= 0.0085` across `N = 36, 64, 100`?
- **Mandatory Anti-Confound Controls (from Sessions 10, 12, 14 Role 6 audits)**:
  1. Restore the strict `row_error <= 0.0085` gate across all 5 checkpoints,
  2. Compare against BOTH `birkhoff_box_cap_mi_ep120` AND `const_fiedler_mi` on identical fresh paired seeds (`SeedSequence([815, ...])`),
  3. Measure **Wishart-debiased half-system area-law compression $\eta_{\mathrm{area}}(N/2)$** (from Session 14!) AND `avg_clustering`, `n_isolated_exact_k5`, `lcc_cap`, `retained_edge_frac`, `mass_cap_120`, AND **weight-matched persistent-vs-transient MI** plus genuine **future-epoch predictive power** (`ep = 120` predicting fresh `W120` + `ep = 130` dynamics) to avoid Session 12's `W120` weight-magnitude confound!
  4. Verify strict permutation equivariance of the discrete Ollivier–Ricci curvature flow update in `tests/test_session15.py`!
