# EXP-032 Technical Report — Single-Copy ($q=1$) AF Spin + 6x Deep-Annealed Exact LP Ollivier–Ricci Flatness

**Date**: 2026-12-27  
**Pre-Registration Commit**: `ed9026b` (`experiments/EXP-032/SPECIFICATION.md`)  
**Code Commit Before Data**: `dabfbc5` (`run_exp032.py`, `test_exp032.py`, `check_032.py`, `visualize_exp032.py`, `render_exp032_movie.py`)  
**Seed Stream**: `np.random.SeedSequence([32032, 61])` | **Runtime**: `53.60 s` (`<= 240 s`) | **Outputs**: `0.162 MB` (`<= 15 MB`)  
**Independent Role 6 Audit**: `reports/negative_results/adversarial_review_exp032.md`  
**Verdict**: **`0/2` gates passed -> `H076a [REFUTED]`, `H076b [REFUTED]`** | **Evidence Ledger**: **`13/28`** (unchanged)

---

## 1. Model, Exact Kernel & Macroscopic Diagnostics

On connected simple graphs $G = (V, E)$ ($N \in \{48, 64\}$) coupled to a single spin field $S \in \{-1, +1\}^N$ ($q = 1$), we simulate the exact same coordinate-free Hamiltonian as `EXP-030` with matched per-edge spin scale $|J|q = 2.40$ and zero hard degree-4, bipartition, square-counting, or coordinate constraints:
$$H(S, G) = -J \sum_{\{i,j\} \in E(G)} S_i S_j + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^N (d_i - 4)^2.$$

Four arms (`8` seeds/arm/size, `64` runs total) were annealed across `16` geometric stages from `T_START = 8.00` (strictly paramagnetic above $T_c^{\mathrm{Bethe}}(z=4, |J|=2.40) = 6.92$) to `T_END = 0.08` for `72,000` MC steps/run (`8` single-spin Gibbs heat-bath picks + `1` exact-Hastings connected add/del or symmetric connected 2-edge switch per step, with bit-exact incremental local integer-MCF Ollivier–Ricci updates):
1. `af_q1_deep_ricci_flat`: $J = -2.40, \gamma = 24.0, \lambda = 6.0$.
2. `pure_deep_ricci_flat`: $J = 0.00, \gamma = 24.0, \lambda = 6.0$.
3. `af_q1_only_null`: $J = -2.40, \gamma = 0.0, \lambda = 6.0$.
4. `deg4_null`: $J = 0.00, \gamma = 0.0, \lambda = 6.0$.

Anti-tube macroscopic 2D diagnostics added per `SPECIFICATION.md`: `bal_cut` (sign-invariant Fiedler + greedy Kernighan–Lin bisection), `sweep_cut_min`, instantaneous lazy-walk `d_s_loc(t)` at $t \in \{4, 6, 8, 12, 15\}$ with saturation ratio `p6_over_inv_n`, and permutation-invariant discrete Reeb/Urysohn 1-width proxy `reeb_1width` (minimum over all sources $s \in V$ of the maximum intrinsic $d_G$-diameter of 2-step connected components inside BFS distance layers $L_r(s)$: $C_8 \square C_8 \to 8$ [`ratio = 1.000`], $C_4 \square C_{16} \to 6$ [`ratio = 0.600`]).

---

## 2. Quantitative Results & Pre-Registered Gate Evaluation

| Arm | `N` | `bip` | `3c` (`4c`) | `min_bal` | `rms_kappa` [95% CI] | `frac_flat` [95% CI] | `all_flat_v` | `sq/N` | `r3c` [95% CI] | `ds15` | `rw (rw/d)` |
|---|---:|---:|---|---:|---|---|---:|---:|---|---:|---|
| `af_q1_deep_ricci_flat` | `48` | `1/8` | `8/8 (7/8)` | `6` | `0.1097 [0.102, 0.117]` | **`0.635 [0.586, 0.703]`** | **`0.313`** | **`1.016`** | **`1.205 [1.176, 1.232]`** | `1.637` | `5.00 (0.733)` |
| `af_q1_deep_ricci_flat` | `64` | `0/8` | `8/8 (8/8)` | `10` | `0.1260 [0.121, 0.132]` | **`0.533 [0.492, 0.572]`** | **`0.213`** | **`0.965`** | **`1.239 [1.207, 1.283]`** | **`1.760`** | `5.88 (0.752)` |
| `pure_deep_ricci_flat` | `48` | `0/8` | `8/8 (8/8)` | `6` | **`0.1025 [0.100, 0.105]`** | `0.521 [0.496, 0.551]` | `0.177` | `0.615` | `1.172 [1.140, 1.204]` | `1.632` | `4.63 (0.723)` |
| `pure_deep_ricci_flat` | `64` | `0/8` | `8/8 (8/8)` | `9` | **`0.1103 [0.108, 0.113]`** | `0.455 [0.424, 0.486]` | `0.113` | `0.615` | `1.223 [1.198, 1.252]` | `1.754` | `5.63 (0.784)` |
| `af_q1_only_null` | `48` | `8/8` | `8/8 (8/8)` | `14` | `0.3452 [0.338, 0.355]` | `0.161 [0.122, 0.193]` | `0.005` | `0.448` | `1.038 [1.033, 1.045]` | `2.007` | `4.00 (0.733)` |
| `af_q1_only_null` | `64` | `7/8` | `8/8 (8/8)` | `22` | `0.3770 [0.367, 0.387]` | `0.102 [0.088, 0.115]` | `0.000` | `0.354` | `1.034 [1.030, 1.039]` | `2.384` | `4.38 (0.729)` |
| `deg4_null` | `48` | `0/8` | `8/8 (8/8)` | `14` | `0.2918 [0.277, 0.305]` | `0.095 [0.076, 0.115]` | `0.000` | `0.216` | `1.006 [0.996, 1.015]` | `2.020` | `4.38 (0.854)` |
| `deg4_null` | `64` | `0/8` | `8/8 (8/8)` | `18` | `0.3362 [0.324, 0.349]` | `0.056 [0.045, 0.067]` | `0.000` | `0.162` | `0.999 [0.993, 1.006]` | `2.383` | `5.00 (0.979)` |

- **`H076a_g1_bipartition_and_flatness`: FAIL -> `H076a [REFUTED]`** (`1/8` & `0/8` bipartite < `6/8`; `tri/N = 0.026 / 0.025 > 0.02`; `pent/N = 0.206 / 0.275 > 0.05`; `rms_kappa = 0.110 / 0.126 > 0.090` and above `pure_deep_ricci_flat`; `N = 64` `frac_flat = 0.533 < 0.55`).
- **`H076b_g2_non_pinched_2d_extension`: FAIL -> `H076b [REFUTED]`** (passes `8/8` 3-connected, `r3c = 1.205 / 1.239 >= 1.18`, `mean_dist` scaling `3.494 -> 3.898`, `N = 64` `min_bal = 10 >= 8`, `d_s_loc_15 = 1.760 >= 1.60`, `p6_over_inv_n = 6.95 >= 2.0`, and `rw/diam = 0.752 >= 0.70`; fails `N = 48` `min_bal_cut_3c = 6 < 8` from necked seed `s5`, `N = 64` `dist_ratio_bip_3c = null`, and `N = 64` `reeb_1width = 5.875 < 6.0` from elongated seed `s4` while `7/8` other seeds hit `6`).

---

## 3. Forensic Discoveries (Role 6 Independent Audit)

1. **Exact Odd-(3,5)-Free 4-Regular Curvature Quantization**: For any degree-4 edge $e = \{u, v\}$ in zero $3$- and $5$-cycles, $\kappa_{\mathrm{OR}}(u, v) = (M(u, v) - 2)/4 \in \{-1/2, -1/4, 0, +1/4\}$ where $M(u, v) \in \{0, 1, 2, 3\}$ is the maximum 4-cycle matching across $(A_u, B_v)$ (verified **`3,508/3,508`, `0` exceptions**). Because AF spins purge odd $(3, 5)$-cycles (`67.9% / 59.5%` of degree-4 edges vs `14.1% / 14.0%` in `pure_deep_ricci_flat`), `af_q1_deep_ricci_flat` attains far higher exact flatness (`63.5% / 53.3%`, `all_flat_v = 31.3% / 21.3%`, `squares/N = 1.016 / 0.965`) while eliminating the $|\kappa| = 1/8$ triangle/pentagon cushion (`40.4% / 44.9%` in `pure`), forcing every residual non-flat edge onto $|\kappa| \ge 1/4$ (**`4x` higher $\kappa^2$**).
2. **$q = 1$ Magnetization Conservation Lock (`|E_{++}| - |E_{--}| = 2M`)**: Eliminating `q = 4` copy misalignment halved the energy gap to the ideal flat torus (`+46.34 / +81.16` vs `+97.32 / +147.11` in `EXP-030`) and reduced frustrated edges to `3.4%–3.8%` (`1–6` edges/graph). However, `8/15` non-bipartite seeds froze with sublattice magnetization $|M| = 2$, algebraically locking $\ge 4$ same-sign frustrated edges against all 2-edge switches (`spin_imp_sw = 0` in `5/7` `N = 48` and `1/8` `N = 64` non-bipartite seeds) behind a `+9.60` single-spin flip barrier, while `M = 0` switches face `+15.75..+24.94` curvature barriers vs `-9.60` spin gain.
3. **Bipartite $K_{2,3}$-Branched Flatness Warning (`N = 48, s2`)**: The spontaneously bipartite `N = 48, s2` run (`E_spin = -230.40`, `85.4%` exact flat edges, `bal = 12, rw = 6, dm = 7`) contained `27` exact $\kappa_{\mathrm{OR}} = 0$ edges sitting in `3` squares via `8` $K_{2,3}$ pairs — demonstrating that exact $\kappa_{\mathrm{OR}} = 0$ enforces $M(u, v) = 2$, not strictly `2` squares per edge.

---

## 4. Verification & Artifacts

- **Unit Tests**: `tests/test_exp032.py` (`4/4` PASS: incremental local ORC `< 1e-13`, exact `N = 4` $q = 1$ Boltzmann detailed balance across all 38 connected graphs, `reeb_1width` & `bal_cut` references + permutation invariance, `d_s_loc_15` 2D vs 1D separation).
- **Standalone & Role 6 Verification**: `reports/verification/check_032.py` (`max_raw_diff = 2.842e-14`, `max_reagg = 0.0`, `mismatches = 0`) + Role 6 100% HiGHS LP audit across all `64/64` graphs (`7,180` edges) and bit-exact movie check.
- **Visualizations**: `visualizations/figures/exp032_q1_deep_ricci_flat.png`, `assets/exp032-q1-deep-ricci-flat.gif`, `visualizations/interactive/exp032_q1_deep_ricci_live.html`.
- **Next Step (`EXP-034`)**: Formally prove the **Curvature Quantization Theorem & $K_{2,3}$-Branched Flat Non-Manifold Classification**, and deploy **Parallel Tempering (Replica Exchange) + Exact Antiferromagnetic Wolff Cluster Flips** on the exact same single-rule Hamiltonian to overcome the $|M| = 2$ conservation lock and resolve true equilibrium crystallization.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
