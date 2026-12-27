# EXP-030 Specification — Single-Rule Co-Evolving Antiferromagnetic Spins + Exact LP Ollivier–Ricci Flatness: Can Spontaneous Bipartition Unlock Defect-Free, Non-Pinched Spatial Geometry at `N = 48, 64` (Zero Hard Degree-4, Bipartition, or Square Rules)?

**Status**: PRE-REGISTERED (Frozen strictly before code or results; Golden Library Rule #1)  
**Date**: 2026-12-27  
**Track**: Parallel Neon track (`branch: neon/exp030-af-ricci-flat`, isolated worktree `project-emergence-neon`)  
**Primary RQs**: `RQ02` (Emergent geometry without imposed manifold inputs), `RQ03` (Emergent locality), `RQ05` (Discrete curvature), `RQ15` (Unified coordinate-free rules)  
**Hypotheses**: `H075a` (Spontaneous AF bipartition eliminates odd-cycle defects and significantly deepens exact LP Ollivier–Ricci flatness over pure Ricci-flatness alone), `H075b` (Genuinely open discovery test: whether single-rule AF + exact LP Ricci-flatness achieves non-pinched, vertex-3-connected, spatially extended geometry strictly above matched **bipartite** degree-preserving rewires across BOTH `N = 48` and `N = 64` without hard degree-4, hard bipartition, or explicit square counting!)  
**Fresh Disjoint Seed Stream**: `np.random.SeedSequence([30030, 59])`  
**Proof Scheduled for Role 6 Re-Audit Alongside EXP-030**: `mathematics/proofs/ccm_hastings_and_flat_ricci.md` (all 4 Role 6 `EXP-028` boundary fixes applied in `bd4dac2`).

---

## 1. Scientific Motivation — Synthesizing `EXP-024`, `EXP-026`, and `EXP-028`

Three prior parallel experiments isolated the exact two complementary obstacles blocking coordinate-free emergent geometry in a single rule:
1. **`EXP-024` (`4ee4182`)**: Pure antiferromagnetic spin-graph co-evolution ($q = 4$, $J = -0.60$, soft degree-4) spontaneously eliminated **100% of odd cycles** (`48/48` strictly bipartite runs, `0` triangles, `0` frustrated edges) with zero hard constraints — yet stayed a random bipartite expander (`dist_ratio = 0.99` vs bipartite rewires).
2. **`EXP-026` (`87defee`)**: Crossing $q = \Omega(\ln N)$ in the paramagnetic phase triggered exact $O(1)$-island collapse ($K_5$, $K_{4,4}$, $Q_4$, Heawood complement — Theorems 1–3).
3. **`EXP-028` (`bd4dac2`)**: Exact LP Ollivier–Ricci flatness ($\sum_e \kappa_{\mathrm{OR}}(e)^2$ + soft degree-4) broke out of random expanders at `N = 48` (`dist_ratio = 1.185` overall, `1.139` across 7 non-pinched seeds) while penalizing $K_5$, $K_{4,4}$, $Q_4$, and Heawood — **yet stalled at `31.6%` flat edges (`rms_kappa = 0.135`) due to `3–9` triangles and `31–54` pentagons per graph plus shallow `4,000`-step annealing and one 1-vertex pinched dumbbell (`s2`)**.

In `EXP-030`, we couple BOTH mechanisms into **ONE single coordinate-free co-evolving spin-graph Hamiltonian** (ZERO hard degree-4, ZERO hard bipartition, ZERO explicit square counting, ZERO coordinates!) on connected simple graphs:
$$H(S, G) = -J \sum_{\alpha=1}^4 \sum_{\{i, j\} \in E} S_i^{(\alpha)} S_j^{(\alpha)} + \gamma \sum_{e \in E} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^N (d_i - 4)^2,$$
where $\kappa_{\mathrm{OR}}(e)$ is the **exact, bit-for-bit vertex-permutation-invariant** lazy-walk ($\alpha_{\mathrm{ORC}} = 0.5$) $1$-Wasserstein Ollivier–Ricci curvature computed via our exact integer-scaled min-cost-flow solver (with exact incremental local neighborhood updates verified against full recomputation to `< 1e-13`).

---

## 2. Four Pre-Registered Single-Rule Arms (`N = 48` and `N = 64`, `8` Fresh Seeds/Cell = `64` Runs)

All runs initialize from independent connected Erdős–Rényi random graphs (`p = 4 / (N - 1)`) and random spins $S^{(\alpha)}_i \in \{\pm 1\}$, and run **exact detailed-balance connected Metropolis–Hastings simulated annealing** over `12` geometric temperature stages $T \in [2.50, 0.08]$ (`1,000` joint MC steps/stage = **`12,000` MC steps/run**; each step performs `4` single-spin heat-bath updates + `1` graph move chosen 50/50 between exact-Hastings connected single-edge add/del and symmetric connected 2-edge switch!):

| Arm ID | Parameters $(J, \gamma, \lambda)$ | Physical Role |
|---|---|---|
| `af_ricci_flat` | $(-0.60, 24.0, 6.0)$ | **Flagship single-rule co-evolution**: AF spins + exact LP Ricci-flatness + soft degree-4 |
| `pure_ricci_flat` | $(0.00, 24.0, 6.0)$ | Zero-spin ablation (isolates causal impact of AF spontaneous bipartition on flatness & geometry) |
| `af_only_null` | $(-0.60, 0.0, 6.0)$ | Zero-curvature ablation (AF spins + soft degree-4 only) |
| `deg4_null` | $(0.00, 0.0, 6.0)$ | Pure soft-degree connected null control |

### Role-6-Hardened Geometric Observables (Saved Verbatim in `final_graphs.npz` + `runs.csv`)
Addressing EVERY forensic catch from `EXP-028`:
- **Exact Curvature & Local Flatness**: `rms_kappa`, `mean_kappa`, `frac_flat_edges` (fraction of edges with $|\kappa_{\mathrm{OR}}(e)| < 10^{-9}$), `frac_all_flat_verts` (fraction of vertices whose ALL incident edges have $|\kappa_{\mathrm{OR}}| < 10^{-9}$).
- **Spontaneous Bipartition & Cycles**: `odd_cycle_free` (`nx.is_bipartite`), `triangles_per_n`, `squares_per_n`, `pentagons_per_n` (exact 5-cycle count diagnostic), `frustrated_edge_frac`.
- **Anti-Dumbbell / Anti-Pinch Topology**: `node_connectivity` (exact `nx.node_connectivity(G)` — flags pinched 1- or 2-vertex dumbbells explicitly!), `is_3connected` (`node_connectivity >= 3`), `lambda_2` (algebraic connectivity).
- **Non-Circular Spatial Extension**: `mean_dist`, `diam`, `dist_ratio_vs_rewired` (vs `5` unconstrained connected degree-preserving rewires), **`dist_ratio_vs_bipartite_rewired`** (for bipartite graphs, vs `5` bipartite-preserving connected degree-preserving rewires!), AND **non-pinched conditional mean** of `dist_ratio` restricted strictly to `node_connectivity >= 3` graphs!
- **Non-Saturated Spectral Dimension**: Exact instantaneous local lazy-walk spectral dimension $d_s^{\mathrm{loc}}(t) = -2 \frac{\ln P(t+1) - \ln P(t-1)}{\ln(t+1) - \ln(t-1)}$ at `t = 4, 6, 8`, PLUS saturation ratio `P(6) / (1/N)` (proving non-saturation `>> 1`!), plus exact `mean_deg`, `frac_deg4`, and `perfect_flat_surface_count` (exact 4-regular bipartite graphs with `rms_kappa == 0.0` and `node_connectivity >= 3`).
- **Real-Data 3D Movie (`Show It Moving`)**: Record exact annealing snapshots at `seed = 0, N = 48` for `af_only_null`, `pure_ricci_flat`, and `af_ricci_flat` into `results/EXP-030/af_ricci_movie_data.json` -> `assets/exp030-af-ricci-flat.gif` and `visualizations/interactive/exp030_af_ricci_live.html`.

---

## 3. Pre-Registered Hypotheses & Pass/Fail Gates

All 95% CIs use `2,000` deterministic seed-level bootstrap resamples.

### `H075a` — Spontaneous Antiferromagnetic Bipartition Unlocks Deeper Exact LP Ricci Flatness
- **`H075a_g1_spontaneous_bipartition_and_flatness`**: At BOTH `N = 48` and `N = 64`, `af_ricci_flat` achieves:
  - Spontaneous bipartition (`>= 6/8` strictly bipartite at each size, `mean triangles_per_n <= 0.02`, strictly below `pure_ricci_flat`),
  - Strictly lower `rms_kappa` than BOTH `pure_ricci_flat` AND `af_only_null` (non-overlapping 95% CIs) with `mean rms_kappa <= 0.090` and `mean frac_flat_edges >= 0.55`,
  - Regulated soft degree (`3.85 <= mean_deg <= 4.15`).

### `H075b` — Open Discovery Test: Non-Pinched, 3-Connected, Spatially Extended Emergent Geometry From ONE Single Coordinate-Free Rule
- **`H075b_g2_non_pinched_spatial_extension`**: At BOTH `N = 48` and `N = 64`, `af_ricci_flat`:
  - Avoids dumbbell pinching (`>= 6/8` runs have `node_connectivity >= 3` at each size!),
  - Achieves genuine emergent spatial extension **STRICTLY AMONG non-pinched `node_connectivity >= 3` runs**: `mean dist_ratio_vs_rewired >= 1.20` (95% CI lower bound `> 1.15`) AND `mean dist_ratio_vs_bipartite_rewired >= 1.15` (95% CI lower bound `> 1.10`) among bipartite 3-connected runs — strictly beating `af_only_null` and `deg4_null` with non-overlapping 95% CIs,
  - Shows growing physical distance (`mean_dist(N=64) > mean_dist(N=48)` with non-overlapping 95% CIs) AND non-saturated non-1D local spectral dimension at `N = 64` (`mean d_s_loc(t=6) >= 1.40` with `mean P(6)/(1/N) >= 2.0`).

---

## 4. Compute Budget & Verification

- **Compute Budget**: `<= 240 s` wall time across 8 worker processes (`emergence.compute.full_speed()`, Numba `@njit` incremental local ORC updates), `<= 15 MB` outputs.
- **Verification**:
  - `tests/test_exp030.py`: (1) Exact bit-level parity (`< 1e-13`) of incremental local ORC `sum_k2` updates vs full recomputation across 300 random single-edge toggles AND 300 random 2-edge switches; (2) Exact detailed balance stationary-distribution test of the coupled spin + connected-graph MH sampler on `N = 4` (`38` connected graphs × exact `2^4` Ising $Z^q$); (3) Exact $C_5 \square C_5$ ($\kappa = +1/8$) & girth-6 Levi graph ($\kappa = -1/2$) regression checks locking Role 6's `EXP-028` proof fixes!
  - Standalone zero-import verifier `reports/verification/check_030.py` (including SciPy HiGHS LP cross-check).
  - Independent Role 6 adversarial audit `reports/negative_results/adversarial_review_exp030.md` (plus re-audit of revised `ccm_hastings_and_flat_ricci.md`).
