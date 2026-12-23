# EXP-008l | H040a & H040b | Symmetric & asymmetric quadratic flat-curvature Ollivier–Ricci potentials vs monotonic Ricci flow

23 December 2026 · Session 16 · RQ02, RQ03, RQ08, RQ15

## Frontier motivation (Direct follow-up to Session 15 Role 6 audit)

Session 15 (`EXP-008k`) proved that strictly local entropic-OT Ollivier–Ricci modulation $\exp(-\gamma\,\kappa_{\mathrm{OR}})$ achieves `18/18` continuous 5-checkpoint connectivity (`lcc_cap = 1.000`, `68%` retention, `90.9%` persistent weight mass, `max_row_error <= 0.0085`) without any global Fiedler eigenvector — yet failed `H039a/H039b` for two exact geometric reasons identified by Role 6:
1. Monotonic $\exp(-\gamma\,\kappa_{\mathrm{OR}})$ strictly rewards negative curvature ($\kappa < 0$ gets a `~2.2×` bonus over non-edges), driving `strong` ($\gamma = 1.6$) into a negatively curved hyperbolic quasi-expander ($\bar{\kappa} = -0.49$, `eta = 0.447`, `CE = 0.0138 < 0.015`).
2. Mild monotonic flow ($\gamma = 0.8$) had near-zero *mean* curvature (`-0.007`) only via bimodal cancellation (`kap_std = 0.607`, only `15.9%` genuinely flat edges `|kappa| <= 0.15`, and `27.7` embedded non-isolated $K_5$ cliques inside Louvain modules `Q = 0.671`).

In discrete Einstein–Hilbert / Coherence–Curvature actions ($S \propto \sum \kappa_{\mathrm{OR}}^2$), flat zero-curvature plaquettes ($\kappa_{\mathrm{OR}} = 0$) are the unique energy minimum when **both** positive curvature ($\kappa > 0$, cliques) and negative curvature ($\kappa < 0$, hyperbolic shortcuts/bottlenecks) are penalized quadratically.

## Design frozen before the run

- **Seed schedule**: Collision-free `SeedSequence([816, n, seed, slot])`, verified `> 60000` and strictly disjoint from `EXP-008i` (`810`), `EXP-008j` (`812`), and `EXP-008k` (`815`).
- **Sizes & seeds**: `N in {36, 64, 100}`, `6` fresh paired runs per size (`seed = 0..5`), `4` strictly local coordinate-free arms (`72` trajectories total):
  1. `ricci_quad_flat_sym`: $\exp(-2.5\,\kappa_{\mathrm{OR}}^2)$ (symmetric quadratic flatness potential; unique global maximum `1.0` at $\kappa = 0$, penalizing both cliques and hyperbolic shortcuts equally),
  2. `ricci_quad_flat_asym`: $\exp(-3.0\max(\kappa_{\mathrm{OR}}, 0)^2 - 0.8\max(-\kappa_{\mathrm{OR}}, 0)^2)$ (asymmetric quadratic flatness potential: strong clique suppression + moderate hyperbolic damping),
  3. `ricci_mono_mid`: $\exp(-1.15\,\kappa_{\mathrm{OR}})$ (intermediate monotonic Ricci flow probing the exact boundary between `EXP-008k`'s `0.8` and `1.6`),
  4. `birkhoff_box_cap_mi_ep120`: unmodified baseline ablation (paired on identical seeds).
- **Curvature operator**: Exact `A/A^2` (`d in {0, 1, 2, 3}`) log-domain stabilized Sinkhorn-OT Ollivier–Ricci curvature (`eps = 0.05`, `120` iterations, early stop `1e-7`, verified `< 0.002` mean abs error vs HiGHS LP in Session 15). Applied to `extract_top_3n(W)` every epoch `ep = 1..120`, modulating `(MI + 1e-6) ** 1.5` before blending (`alpha = 0.35`), scale-invariant L1 shrinkage `0.28 * 0.85 / (N - 1)`, and box projection (`max_edge_frac = 0.25, n_iter = 50`).
- **Checkpoints & diagnostics (`T = (80, 90, 100, 110, 120)`)**:
  Archive all `360` weight matrices in `results/EXP-008l/weights/` and record:
  - `lcc_120`, `lcc_cap`, `retained_edge_frac`, `mass_120`, `mass_cap_120`, `max_row_error`,
  - **Anti-bimodal flatness metrics**: `mean_ricci_kappa_120`, `kap_std_120`, `flat_edge_frac_120` (fraction of `ep=120` edges with $|\kappa_{\mathrm{OR}}| \le 0.15$), `pos_edge_frac_120` ($\kappa > 0.25$), `neg_edge_frac_120` ($\kappa < -0.25$),
  - **Embedded clique & modularity metrics**: `n_embedded_k5_120` (total maximal cliques of size $\ge 5$), `n_isolated_exact_k5_120`, `avg_clustering_120`, `louvain_Q_120` (fixed `seed = 0`), `lcc_diameter_120`, `lcc_aspl_120`,
  - **Held-out dynamics**: fresh Glauber trajectory (`T = 3000`, `1000/2000` split) measuring `ce_gain_full`, `ce_gain_pers`, and Wishart-debiased `eta_area_debiased`.

## Pre-registered hypotheses & gates

- **`H040a` (True curvature flattening without bimodal cancellation, embedded $K_5$ cliques, or loss of 5-epoch persistence)**:
  Passes if at least one quadratic flat-curvature arm (`ricci_quad_flat_sym` or `ricci_quad_flat_asym`) achieves at EVERY size `N in {36, 64, 100}` in at least `5/6` runs:
  1. `max_row_error <= 0.0085`, `lcc_cap >= 0.90`, `retained_edge_frac >= 0.50`,
  2. True flatness: `flat_edge_frac_120 >= 0.45` AND `kap_std_120 <= 0.35`,
  3. Embedded clique suppression: `n_embedded_k5_120 <= 2` AND `avg_clustering_120 <= 0.45`,
  4. Predictive locality: `ce_gain_full >= 0.015` bits.
- **`H040b` (Flat-curvature emergent manifold area-law scaling)**:
  Passes if the same arm clears `H040a` AND achieves `eta_area_debiased <= 0.40` at `N = 100` AND `diam_exponent_alpha >= 0.35`.

## Scope & budget
- Single CPU, single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`), under 8 minutes, under 25 MB output.
- Strictly local, coordinate-free curvature potential; falsification sharpens whether negative-curvature bridges are strictly required to prevent fragmentation in local Hebbian MI plasticity.
