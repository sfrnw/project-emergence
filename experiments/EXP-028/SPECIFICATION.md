# EXP-028 Specification — Stress-Testing the December 2026 Coherence–Curvature Model (`arXiv:2511.13423v3`) & Testing Exact Ollivier–Ricci Flatness Without Hard Degree, Bipartition, or Square Rules

**Status**: PRE-REGISTERED (Frozen strictly before code or results; Golden Library Rule #1)  
**Date**: 2026-12-27  
**Track**: Parallel Neon track (`branch: neon/exp028-ccm-ricci-flat`, isolated worktree `project-emergence-neon`)  
**Primary RQs**: `RQ02` (Emergent geometry without imposed manifold inputs), `RQ03` (Emergent locality), `RQ05` (Discrete curvature), `RQ15` (Unified coordinate-free rules)  
**Hypotheses**: `H074a` (Exact equilibrium clique collapse of Lamas's CCM Hamiltonian once the missing Hastings factor is restored — Proposition 1 verification), `H074b` (Small-world expander critique of Lamas's no-Hastings CCM protocol against matched rewires & zero-curvature ablation), `H074c` (Genuinely open discovery test: whether exact detailed-balance Ollivier–Ricci flatness $\sum_e \kappa_{\mathrm{OR}}(e)^2$ + soft degree-4 escapes ALL three `EXP-024/026` island traps AND random expanders to produce connected spatially extended geometry with non-1D spectral dimension!)  
**Fresh Disjoint Seed Stream**: `np.random.SeedSequence([28028, 53])`  
**Derived Proof Paired With This Experiment**: `mathematics/proofs/ccm_hastings_and_flat_ricci.md` (`[DERIVED]`)  
**Frontier Literature Anchor**: Live-verified arXiv paper Jorge Lamas (2026), *Emergent spectral geometry in the Coherence–Curvature Model*, `arXiv:2511.13423v3` (revised 2026-12-09).

---

## 1. Scientific Motivation

`EXP-024` and `EXP-026` (Theorems 1–3) proved that pure pairwise Ising spin-graph co-evolution on $4$-regular graphs either stays trapped in random expanders ($q < q^*$) or collapses into $O(1)$-size islands ($K_5$, $K_{4,4}$, `14`-vertex Heawood complement, `16`-vertex $Q_4$).

In December 2026, Jorge Lamas (`arXiv:2511.13423v3`) proposed the **Coherence–Curvature Model (CCM)** on connected simple graphs:
$$H_{\mathrm{CCM}}(G) = -\alpha\,\lambda_2(G) + \beta\,|E| + \gamma \sum_{v \in V} R_O(v), \qquad (\alpha, \beta, \gamma) = (1.0, 0.0091, 0.15),$$
reporting finite-size spectral ($d_s$) and Hausdorff ($d_h$) dimensions while noting two major caveats: (i) entropic Sinkhorn ($\varepsilon = 0.1$) curvature instead of exact $1$-Wasserstein LP, and (ii) an omitted Hastings factor in connected simulated annealing from Prüfer trees.

In `mathematics/proofs/ccm_hastings_and_flat_ricci.md`, we proved:
- **Proposition 1**: At $(\alpha, \beta, \gamma) = (1.0, 0.0091, 0.15)$, $H_{\mathrm{CCM}}(K_N) = -N + 0.0091 \frac{N(N-1)}{2} + 0.15 \frac{N^2}{2(N-1)}$ strictly crushes all sparse graphs for $N \le 180$ (`-25.00` at $N=32$, `-34.06` at $N=48$), and omitting the Hastings factor injects an undeclared sparsity penalty $+T \ln(a(G)/b(G'))$.
- **Proposition 2**: Under exact lazy-walk ($\alpha_{\mathrm{ORC}} = 0.5$) $1$-Wasserstein Ollivier–Ricci curvature on $4$-regular graphs, flat $2\text{D}$ tori have exact $\kappa_{\mathrm{OR}} = 0$, whereas random tree-like expanders ($\kappa = -1/2$), $Q_4$/Heawood/$K_{4,4}$ ($\kappa = +1/4$), and $K_5$ ($\kappa = +5/8$) all incur strictly positive flatness action $\kappa_{\mathrm{OR}}^2 > 0$!

`EXP-028` implements an **exact permutation-invariant $1$-Wasserstein min-cost-flow Ollivier–Ricci solver** (verified to `< 1e-12` against `scipy.optimize.linprog` and `0.0` relabeling error) and runs 4 pre-registered arms at `N = 32` and `N = 48` (`8` fresh seeds per `(arm, N)` cell = `64` runs).

---

## 2. Four Pre-Registered Arms (`N = 32` and `N = 48`, `8` Fresh Seeds per Cell = `64` Runs)

All arms enforce graph connectivity (standard connected graph ensemble as in `arXiv:2511.13423v3`) with **ZERO hard degree-4 constraint, ZERO hard bipartition constraint, ZERO explicit square counting, and ZERO coordinates**:

| Arm ID | Hamiltonian & Protocol | Physical Role |
|---|---|---|
| `ccm_lamas_no_hastings` | $H_{\mathrm{CCM}}$ $(\alpha=1.0, \beta=0.0091, \gamma=0.15)$, Prüfer tree init, 50/50 add/del **without** Hastings factor, $T(k) = 1/(1 + k/250)$, `2,500` MC steps, **exact LP ORC** | Faithful exact-LP reproduction of Lamas (`arXiv:2511.13423v3`) |
| `ccm_lamas_exact_mh` | Exact same $H_{\mathrm{CCM}}$ $(\alpha=1.0, \beta=0.0091, \gamma=0.15)$, Prüfer tree init, **exact connected Metropolis–Hastings** (restoring exact Hastings ratio $a(G)/b(G')$!), same $T(k)$ & `2,500` steps | Tests Proposition 1 dense-clique collapse once Hastings bug is fixed |
| `ccm_lamas_zero_curv` | Exact same protocol as `ccm_lamas_no_hastings` with **$\gamma = 0.0$** (ZERO curvature!) | Curvature ablation isolating whether CCM geometry needs curvature at all |
| `ricci_flat_exact_mh` | $H_{\mathrm{flat}}(G) = 12.0 \sum_{e \in E} \kappa_{\mathrm{OR}}(e)^2 + 4.0 \sum_i (d_i - 4)^2$, Prüfer tree init, **exact detailed-balance connected MH** (`10` geometric stages $T \in [2.0, 0.05]$, `400` MC sweeps/stage = `4,000` steps mixing exact MH single-edge toggles + symmetric connected 2-edge switches!) | Genuinely open discovery test of exact Ollivier–Ricci flatness escaping cliques, bicliques, $(0,2)$-islands, and random expanders! |

For every final connected graph (saved verbatim in `results/EXP-028/final_graphs.npz`), compute:
- `mean_deg`, `frac_deg4`, `edge_density` ($2|E|/(N(N-1))$), `lambda_2`, `H_ccm`, `H_flat`.
- `mean_kappa`, `rms_kappa` ($\sqrt{\frac{1}{|E|}\sum_e \kappa_e^2}$), `triangles_per_n`, `squares_per_n`, `odd_cycle_free`.
- `mean_dist`, `diam`, `dist_ratio_vs_rewired` (vs `5` degree-preserving connected random rewires).
- **Exact Matrix-Power Spectral Dimension `d_s`**: Using exact lazy transition matrix $P = \frac{1}{2}(I + D^{-1} A)$, compute exact $\langle P(t) \rangle = \frac{1}{N} \mathrm{tr}(P^t)$ for $t \in \{2, 3, \dots, 16\}$ (zero Monte Carlo noise, zero bipartite parity oscillation!) and fit $-2 \cdot \text{slope}(\ln \langle P(t) \rangle \text{ vs } \ln t)$ on $t \in [2, 16]$.
- **All-Vertex Exact Hausdorff Dimension `d_h`**: Exact averaged ball volume $V(r) = \frac{1}{N} \sum_v |B(v, r)|$, fitted on $r \in [1, \max(2, \lfloor \mathrm{diam} / 2 \rfloor)]$.
- **Real-Data 3D Movie (`Show It Moving`)**: Record annealing snapshots at `seed = 0, N = 32` for `ccm_lamas_no_hastings`, `ccm_lamas_exact_mh`, and `ricci_flat_exact_mh` into `results/EXP-028/ccm_movie_data.json` -> `assets/exp028-ccm-vs-ricci-flat.gif` and `visualizations/interactive/exp028_ccm_live.html`.

---

## 3. Pre-Registered Hypotheses & Pass/Fail Gates

All 95% CIs use `2,000` deterministic seed-level bootstrap resamples.

### `H074a` — Equilibrium Clique Collapse of Lamas's CCM Once Exact Detailed Balance Is Restored (Proposition 1)
- **`H074a_g1_hastings_dense_collapse`**: Restoring the exact Hastings ratio in `ccm_lamas_exact_mh` drives dense collapse at BOTH sizes (`mean_deg >= 12.0` at `N = 32` and `>= 18.0` at `N = 48`, strictly above `ccm_lamas_no_hastings` `mean_deg <= 7.0` with non-overlapping 95% CIs) AND achieves strictly lower `H_ccm` than `ccm_lamas_no_hastings` (non-overlapping 95% CIs at both sizes).

### `H074b` — Small-World / Expander Critique of Lamas's No-Hastings CCM Protocol
- **`H074b_g2_lamas_no_spatial_extension`**: At BOTH `N = 32` and `N = 48`, `ccm_lamas_no_hastings` exhibits **no** emergent spatial extension beyond matched random rewires (`mean dist_ratio_vs_rewired <= 1.05`), retains negative mean curvature (`mean_kappa <= -0.05`), AND stays within `10%` of the zero-curvature ablation `ccm_lamas_zero_curv` on mean distance (`|mean_dist(ccm) - mean_dist(zero_curv)| / mean_dist(zero_curv) <= 0.10`).

### `H074c` — Genuinely Open Discovery Test: Exact Ollivier–Ricci Flatness Without Hard Degree, Bipartition, or Square Rules
- **`H074c_g3_ricci_flat_convergence`**: At BOTH `N = 32` and `N = 48`, `ricci_flat_exact_mh` converges to genuine Ricci-flatness (`mean rms_kappa <= 0.12`, strictly below `ccm_lamas_no_hastings` with non-overlapping 95% CIs) while remaining sparse and regulated (`3.60 <= mean_deg <= 4.40`).
- **`H074c_g4_emergent_spatial_extension`**: At BOTH `N = 32` and `N = 48`, `ricci_flat_exact_mh` achieves genuine emergent spatial distance extension beyond matched degree-preserving random rewires (`mean dist_ratio_vs_rewired >= 1.15` with 95% CI lower bound `> 1.10`) AND strictly larger `mean_dist` than `ccm_lamas_no_hastings` (non-overlapping 95% CIs) AND avoids 1D-chain collapse (`mean d_s >= 1.50` at `N = 48`).

---

## 4. Compute Budget & Verification

- **Compute Budget**: `<= 240 s` wall time across 8 worker processes (`emergence.compute.full_speed()`, Numba `@njit`), `<= 15 MB` outputs.
- **Verification**:
  - `tests/test_exp028.py`: (1) Exact LP parity of our `@njit` exact min-cost-flow Ollivier–Ricci solver vs `scipy.optimize.linprog` to `< 1e-12` across 50 random edges on irregular & regular graphs; (2) Strict vertex-relabeling invariance (`max |diff| == 0.0`) after rebuilding graph in reversed/permuted order (Week 1 Astra regression!); (3) Exact Proposition 1 & 2 analytical check on $K_5, K_{32}, K_{4,4}, Q_4$, Heawood complement, $6 \times 6$ torus, and Petersen/tree-like edges; (4) Exact detailed-balance stationary distribution test of connected MH with Hastings factor on $N = 4$ (all `38` connected simple graphs!).
  - Standalone zero-import verifier `reports/verification/check_028.py`.
  - Independent Role 6 adversarial audit `reports/negative_results/adversarial_review_exp028.md`.
