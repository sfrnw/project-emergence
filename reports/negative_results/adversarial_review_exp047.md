# Adversarial Audit (Role 6) — EXP-047 (`H084a`, `H084b`, `H084c`): Unified Coordinate-Free Probes on Single-Rule `EXP-046` Flat 2D Crystals

**Reviewer**: Role 6 (Independent Hostile Skeptical Reviewer)  
**Date**: 2026-12-28  
**Branch / Commit**: `antigravity/exp047-single-rule-unified-probes` (`HEAD: df1f852`)  
**Audit Method**: 100% zero-import independent verification from raw CSVs/NPZs/JSONs, independent 10,000-resample bootstrap (`seed=20261228666`), independent pure-Python/NumPy Wolff single-cluster spot-checks, and full graph-theoretic + spectral forensics across all `24` `EXP-046` `no_spin_8w_null` graphs.

---

## 1. Provenance, Budgets, Tests & Metadata Integrity

- **Strict Pre-Registration Commit Chronology — PASS**:
  - `7f7510b` (`2026-12-28 14:04:06Z`): `experiments/EXP-047/SPECIFICATION.md` only (untouched thereafter).
  - `94a31a3` (`2026-12-28 14:07:05Z`): `run_exp047.py`, `tests/test_exp047.py`, `reports/verification/check_047.py`, `src/emergence/visualize_exp047.py`, `assets/render_exp047_movie.py` (untouched thereafter).
  - `df1f852` (`2026-12-28 14:08:02Z`): 11 primary data & visual files only.
- **Disjoint Seed Stream, Budgets & Hygiene — PASS**:
  - `SeedSequence([47047, 101])` verified strictly disjoint from all prior experiments.
  - Runtime: `16.03 s <= 180 s`; total saved outputs: `2.201 MiB <= 15 MB`; `0` Cyrillic characters.
  - `pytest -q -p no:cacheprovider tests/test_exp047.py` -> **`3 passed in 5.49s`**.
  - `reports/verification/check_047.py` -> **`72/72 graphs + 48/48 CA + movie bit-exact verified | max_dist_diff=0.000e+00 | max_reagg=0.000e+00 | gates_indep=(False, False, True) | mismatches=0`**.
- **Factual & Cosmetic Corrections Enforced by Role 6**:
  1. **Exact degree regularity of `exp046_null_j0`**: Contrary to `SPECIFICATION.md` §1 ("variable degree") and commit `df1f852` ("pinched/low-deg"), **all `24/24` `no_spin_8w_null` graphs are strictly 4-regular** (`<k> = 4.000`, `0` vertices with $d \ne 4$), enforced by $\lambda = 7.5$ even at $J = 0$. The failure is **purely topological (2-edge dumbbell pinching + Ricci-minimized bottlenecks)**, with zero degree contribution.
  2. **Empty `a01_class` display label**: `results/EXP-046/runs.csv` contains no `a01_class` column, causing a dangling comma in the initial GIF/HTML titles; repaired cosmetically in the visualizer without touching primary data.
  3. **Editorial figure Panel B**: `EXP-046 Null (J=0)` added to Panel B (`U4`) so its simultaneous `U4` collapse (`0.540`, min `0.444`) is directly visible alongside Panel C's `chi_conn` explosion (`1.797`, max `2.791`).

---

## 2. Zero-Import Audit of Every Atomic Inequality (10,000-Resample Bootstrap)

Across all **38 atomic pre-registered inequalities**: **`35/38 PASS`, `3/38 FAIL`** under BOTH the original 2,000-resample bootstrap and the independent 10,000-resample bootstrap (**0 mismatches, 0 bootstrap-sensitive flips**):

| Sub-Gate | Atomic Tally | Verified Numbers & Failures (10k-Boot 95% CI) |
|---|---|---|
| `H084a_g1` (blind recovery) | **6/6 PASS** | `F1 = 0.9983` (`N=36`), `0.9993` (`N=48`); `rho_S = 0.9905`, `0.9983`; `15/15` connected; recall `1.0000` (`1,248 TP, 0 FN, 3 FP`). |
| `H084a_g2` (blind geometry) | **4/5 PASS, 1 FAIL** | **FAIL (`N=48`, vs `null_j0`)**: `d_hat(cryst) = 3.6101 [3.5018, 3.7194]` vs `null_j0 = 3.6713 [3.4467, 3.8984]` (CI gap `-0.3967`). |
| `H084b_g3` (equilibration) | **1/1 PASS** | `144/144` Wolff chains clear `T_eff >= 100` (`min = 6236.06`, `median = 7902.68`). |
| `H084b_g4` (double crossover) | **12/14 PASS, 2 FAIL** | **FAIL (`N=36`, vs `null_j0`)**: `chi_conn(cryst) = 0.7820 [0.7282, 0.8388]` vs `null_j0 = 0.8452 [0.8050, 0.8941]` (gap `-0.1659`). **FAIL (`N=48`, vs `null_j0`)**: `1.1725 [1.0315, 1.3346]` vs `1.7971 [1.4061, 2.2111]` (gap `-1.1796`). |
| `H084c_g5` (rev + lightcone) | **2/2 PASS** | `0/768` bit-reversal errors and `0/768` geodesic superluminal light-cone violations. |
| `H084c_g6` (causal separation) | **5/5 PASS** | `N=48`: `f_dmg_t3 = 0.1270 [0.1183, 0.1350] < RRG-4 0.1434 [0.1363, 0.1506]`; `t_25 = 6.170 [5.830, 6.482] > RRG-4 5.094 [4.948, 5.260]`; `N=36` means ordered (`0.1708 < 0.1740`, `4.875 > 4.745`); `t_25(48).lo > t_25(36).hi`. |
| `H084c_g7` (Loschmidt echo) | **5/5 PASS** | `max_exact_out_density = 0.0`; 1-bit flip `H_echo = 0.3991 (N=36), 0.5106 (N=48) >= 0.35`; `rho_out = 0.4317, 0.4865 >= 0.35`. |

### Comparator Stratification
1. **Single-Rule `exp046_crystal` vs. `matched_bip_rrg4`**: **`13/13` PASS (100%)** across all three parts (`d_hat` CI gaps `+0.204, +0.503`; `U4(b2d) = 0.6101, 0.5996 < RRG-4 0.6201, 0.6295`; `chi_conn(b2d) = 0.7820 -> 1.1725` vs `0.6433 -> 0.6515`, `1.800×` at `N=48`; `U4` drops `0.2010 / 0.2427` at `beta_rrg4`; `4/4` CA light-cone checks).
2. **Single-Rule `exp046_crystal` vs. `exp046_defect`**: Modest separation in `d_hat` at `N=48` (`3.610` vs `3.411`, Mann–Whitney `p = 0.0225`), **NO significant separation** in `U4`, `chi_conn`, `t_25`, or `f_dmg_t3` (`p = 0.432–0.935`). Per-graph inspection shows the `3` compact `L=8` crystals (`s5, s6, s7`, `bal=16`: `d_hat = 3.447–3.454`, `U4 = 0.612–0.613`, `chi_conn = 0.932–0.963`) are indistinguishable from the `5` near-flat defects, while the `4` intermediate `L=6` crystals (`s3, s4, s10, s11`, `bal=12`) drive the entire group-mean shift (`d_hat = 3.629–3.872`, `chi_conn = 1.278–1.520`).
3. **Single-Rule `exp046_crystal` vs. `exp046_null_j0`**: **`1/4` PASS, `3/4` FAIL**.

---

## 3. Forensic Root Cause — Exact Two-Lobe Dumbbell Ising Decoupling in `exp046_null_j0`

All `24/24` `no_spin_8w_null` graphs are strictly 4-regular, `0/24` bipartite, odd-cycle-rich (`N=36`: `3.8` triangles, `26.1` pentagons; `N=48`: `5.2` triangles, `39.5` pentagons), and Ricci-minimized (`rms_kappa = 0.086 / 0.096`).

1. **5/12 Pinched 2-Edge Dumbbells at `N = 48` (`s1, s2, s4, s6, s8`)**:
   - `s2, s4, s6` have `node_conn = 1` (articulation vertex), `s1, s8` have `node_conn = 2`; **all 5** have Stoer–Wagner min-cut `= 2` splitting the graph into two ~24-vertex lobes (`22/26`, `19/29`, `22/26`, `23/25`, `24/24`), MILP `bal_cut in {2, 4, 6}`, collapsed $\lambda_2 \in [0.055, 0.075]$ (`8×` below crystals' `0.446`), and quasi-1D `d_s_loc_15 in [1.145, 1.206]`.
   - On these 5 dumbbells: `d_hat = 4.1367`, `chi_conn(b2d) = 2.6108`, `U4(b2d) = 0.4624` — whereas on the `7/12` unpinched 4-connected null graphs (`bal_cut in [8, 14]`), `d_hat = 3.3389 < 3.6101` (below crystals!), `U4(b2d) = 0.5950`, `chi_conn(b2d) = 1.2159`.
   - Correlations within `N = 48` `null_j0`: `r(U4, mean_dist_hat) = -0.9929` (`p = 1.36e-10`), `r(U4, node_conn) = +0.9806` (across all `24` null graphs: **`r = +0.9805, p = 4.93e-17`**), `r(chi_conn, bal_cut) = -0.9692`, `r(mean_dist_hat, d_s_loc_15) = -0.9852`.
2. **Exact Two-Lobe Decoupling Algebra**:
   - On `no_spin_8w_null_N48_s6` (24/24 cut `= 2`), independent Wolff sampling yields `<|m_A|> = 0.8033`, `<|m_B|> = 0.8115`, `corr(m_A, m_B) = 0.3209`, and parallel-lobe fraction $p = 0.6286$ (`P(|m| < 0.25) = 0.2966`, `P(|m| > 0.70) = 0.5297` vs crystal `s5` unimodal `0.0321 / 0.7893`).
   - A bimodal two-lobe mixture ($|m| \approx m_0$ w.p. $p$, $|m| \approx 0$ w.p. $1-p$) yields:
     $$U_4 \approx 1 - \frac{1}{3p} \xrightarrow{p=0.63} \mathbf{0.471} \quad (\text{observed } 0.444\text{--}0.482), \qquad \chi_{\mathrm{conn}} \approx N\beta\,p(1-p)\,m_0^2 \xrightarrow{N=48} \mathbf{3.23} \quad (\text{observed } 2.41\text{--}2.79).$$
3. **Why `chi_conn` already failed at `N = 36` (`0/12` pinched)**: Active Ricci-flatness ($\gamma = 10$) + congestion ($\eta = 2$) suppresses shortcuts even without spins (`fiedler = 0.640` vs crystal `0.798` and RRG-4 `0.861`; `reeb_1width = 4.25` vs crystal `5.75`), elevating `null_j0` `chi_conn(b2d)` (`0.845`) slightly above compact `N=36` crystals (`0.782`).

---

## 4. Independent Pure-Python Wolff Spot-Checks & Visual Verification

- Pure-Python/NumPy Wolff (`n_burn=500, n_samples=15,000, thin=3`) matches archived CSV within $\le 1.67\sigma$ combined MC SE on all 4 tested `(graph, beta)` pairs (`local_zsw_8w_eta20_N48_s5`: `U4 = 0.61565 vs 0.61321`, `chi_conn = 0.8944 vs 0.9316` at $\beta_c^{2D}$; `no_spin_8w_null_N48_s6`: `U4 = 0.44846 vs 0.44358`, `chi_conn = 2.8021 vs 2.7914`).
- HTML embeds `wave_movie_data.json` identically; GIF has `51 = 17 x 3` verified unique frames matching bit-exact pure-Python CA replay.

---

## 5. Binding Rulings

- **`H084a`**: **`[REFUTED]`** (`g1` PASS 6/6; `g2` FAIL 4/5 on `N=48` `null_j0` dumbbells; `2/2` crystal-vs-RRG-4 passed).
- **`H084b`**: **`[REFUTED]`** (`g3` PASS 1/1; `g4` FAIL 12/14 on `chi_conn` vs `null_j0` at `N=36` & `N=48`; `7/7` crystal-vs-RRG-4 passed).
- **`H084c`**: **`[OBSERVED]`** (`g5/g6/g7` PASS 12/12; `4/4` crystal-vs-RRG-4 passed).
- **Stage Ledger**: **UNCHANGED at `14/28`** (`METRIC 3, SPACE 3, LOCALITY 2, TIME 2, OBJECTS 2, SCALE 2, REALITY 0`; `proved_theorems = 17`).
