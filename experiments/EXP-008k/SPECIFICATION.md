# EXP-008k | H039a & H039b | Strictly local entropic-OT Ollivier–Ricci curvature-flattening flow vs global Fiedler and box-capped MI plasticity

23 December 2026 · Session 15 · RQ02, RQ03, RQ08, RQ15

## Frontier motivation (2025–2026)

Sessions 8–12 (`EXP-008g–j`) exposed a sharp failure of global spectral connectivity feedback: adding a constant global Fiedler term (`const_fiedler_mi`) kept single snapshots connected at `N = 100` only via churning transient bridges, slashing 5-checkpoint persistent edge retention to `34.3%` (`LCC = 0.547`, `0/6` on `H036b`) and cutting predictive gain nearly 4×. Meanwhile, unmodified box-capped MI (`birkhoff_box_cap_mi_ep120`) retained `71.2%` persistent edges that fragmented into positively curved $K_5$-rich clusters (`clust = 0.88`, `LCC = 0.562`).

Recent 2025–2026 discrete differential geometry work — including *Emergent spectral geometry in the Coherence–Curvature Model* (Dec 2026, entropic-regularized optimal transport Ollivier–Ricci curvature on combinatorial graphs), Hehl, von Renesse & Weber (*Neural Feature Geometry Evolves as Discrete Ricci Flow*, Sep 2025 / ICML 2026 Spotlight), and Srinivasan et al. (*Intrinsic Geometry of the Stock Market from Graph Ricci Flow*, Oct 2025) — motivates a **strictly local, coordinate-free** alternative: **curvature-flattening discrete Ollivier–Ricci flow**.

On unweighted 1-hop graph metrics, exact Ollivier–Ricci curvature separates the three structural regimes locally:
- $K_5$ clique edges have strongly positive curvature ($\kappa_{\mathrm{OR}} = +0.75$),
- 2D square-torus flat manifold edges have exact zero curvature ($\kappa_{\mathrm{OR}} = 0.00$),
- inter-cluster bridges and tree bottlenecks have negative curvature ($\kappa_{\mathrm{OR}} < 0$).

Modulating Hebbian MI drive by $\exp(-\gamma_{\mathrm{RC}}\,\kappa_{\mathrm{OR}}(u, v))$ locally weakens positively curved $K_5$ cliques, leaves flat 2D plaquettes invariant ($\exp(0) = 1$), and reinforces negatively curved bridges without adding global long-range shortcuts.

## Design frozen before the run

- **Seed schedule**: Collision-free `SeedSequence([815, n, seed, slot])`, verified `> 60000` and strictly disjoint from `EXP-008i` (`810`) and `EXP-008j` (`812`).
- **Sizes & seeds**: `N in {36, 64, 100}`, `6` fresh paired runs per size (`seed = 0..5`), `3` arms (`54` trajectories total):
  1. `ricci_flow_mi_mild` ($\gamma_{\mathrm{RC}} = 0.80$),
  2. `ricci_flow_mi_strong` ($\gamma_{\mathrm{RC}} = 1.60$),
  3. `birkhoff_box_cap_mi_ep120` (unmodified baseline ablation, paired on identical seeds),
  plus `const_fiedler_mi` reference comparator (same fresh seeds, `72` trajectories total? Keep 4 arms × 3 sizes × 6 seeds = `72` trajectories!).
- **Strictly local entropic-OT Ollivier–Ricci curvature operator** (verified permutation-equivariant and calibrated against exact LP in `tests/test_session15.py`):
  At every epoch `ep = 1..120`, extract the current sparse top-`3N` backbone $G_W$ (tie-excluding `extract_top_3n(W)`), compute pairwise hop distances $d_{G_W}$ on $G_W$ (capping disconnected pairs at `d_max = 4`), and for every edge $(u, v) \in E(G_W)$ compute the entropic-regularized Sinkhorn 1-Wasserstein distance $W_{1,\varepsilon}(\mu_u, \mu_v)$ ($\varepsilon = 0.05$, 25 Sinkhorn iterations, uniform 1-hop neighborhood measures $\mu_u$ with laziness `0.0`), giving $\kappa_{\mathrm{OR}}(u, v) = \mathrm{clip}(1 - W_{1,\varepsilon}(\mu_u, \mu_v), -1.5, 1.0)$. Set $\kappa_{\mathrm{OR}}(i, j) = 0$ on non-edges of $G_W$, and multiply the MI drive `(MI + 1e-6) ** 1.5` elementwise by `exp(-gamma_rc * kappa_OR)` before blending (`alpha = 0.35`), scale-invariant L1 shrinkage `0.28 * 0.85 / (N - 1)`, and box projection (`max_edge_frac = 0.25, n_iter = 50`).
- **Checkpoints & metrics**:
  Archive full weight matrices at `T = (80, 90, 100, 110, 120)` and compute:
  - `lcc_120`, `lcc_cap` (5-epoch intersection $G_\cap$), `retained_edge_frac = |E_cap| / |E_120|`, `mass_120`, `mass_cap_120`, `max_row_error` across all 5 checkpoints (restoring the strict `<= 0.0085` gate!),
  - Structural geometry diagnostics on $G_{120}$ and $G_\cap$: `avg_clustering_120`, `n_isolated_exact_k5_120`, `mean_ricci_kappa_120`, `lcc_diameter_120`, `lcc_aspl_120`,
  - **Held-out dynamics & Wishart-debiased area-law check** (fresh Glauber trajectory on $W_{120}$, `T = 3000`, `1000/2000` split): `ce_gain_full`, `ce_gain_pers`, `eta_area_debiased` (Session 14 Wishart-debiased half-system boundary compression $\eta_{\mathrm{area}}(N/2)$ on $W_{120}$'s Fiedler cut, distinguishing manifold-like low-boundary geometry from expander volume-law geometry!).

## Pre-registered hypotheses & gates

- **`H039a` (Local Ricci flow breaks $K_5$ clustering and achieves 5-checkpoint persistent connected backbones without global Fiedler churning)**:
  Passes if at least one Ricci arm (`ricci_flow_mi_mild` or `ricci_flow_mi_strong`) achieves at EVERY size `N in {36, 64, 100}` in at least `5/6` runs:
  1. Strict budget fidelity: `max_row_error <= 0.0085` across all 5 checkpoints,
  2. Continuous 5-epoch connectivity: `lcc_cap >= 0.90` AND `retained_edge_frac >= 0.50`,
  3. Clique suppression: `n_isolated_exact_k5_120 == 0` AND `avg_clustering_120 <= 0.45`,
  4. Genuine predictive locality: `ce_gain_full >= 0.015` bits.
- **`H039b` (Ricci-flattened emergent graphs exhibit manifold-like area-law compression rather than random-expander volume law)**:
  Passes if the same Ricci arm clears `H039a` AND at `N = 100` achieves:
  1. Mean Wishart-debiased half-system area-law compression `eta_area_debiased <= 0.40` (strictly below random 4-regular expander `~0.44–0.47`), AND
  2. Diameter growth from `N = 36 -> 64 -> 100` with log-log exponent $\alpha_{\mathrm{diam}} \ge 0.35$ (strictly above `const_fiedler_mi` and random 4-regular expanders).

## Scope & budget
- Single CPU, single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`), under 8 minutes, under 25 MB output.
- Strictly local, coordinate-free curvature flow (zero global eigenvectors, zero coordinates). Any stage ledger decision remains subject to routine independent Role 6 audit.
