# Session 57 (`EXP-047`) Technical Report — Unified Coordinate-Free Emergence Probes (`METRIC + SCALE + REVERSIBLE CAUSALITY`) on Single-Rule `EXP-046` Flat 2D Crystals

**Date**: 28 December 2026 | **RQs**: `RQ01`, `RQ04`, `RQ05`, `RQ09`, `RQ14`, `RQ15` | **Design**: [`SPECIFICATION.md`](../../experiments/EXP-047/SPECIFICATION.md) (`7f7510b`) | **Code/Tests**: `94a31a3` | **Primary Data**: `df1f852` | **Role 6 Audit**: [`adversarial_review_exp047.md`](../negative_results/adversarial_review_exp047.md)  
**Verdicts**: **`H084c [OBSERVED]`** (`12/12` atomic checks), **`H084a [REFUTED]`** (`10/11`), **`H084b [REFUTED]`** (`13/15`); **`35/38`** overall atomic inequalities passed (**`13/13 = 100%`** crystal-vs-RRG-4 checks passed; **`3/3`** failures strictly vs. `exp046_null_j0`); **Stage Ledger unchanged at `14/28`** (`17` certified theorems).

---

## 1. Motivation & Experimental Setup (`72` Graphs, `16.03 s`, `0` Verification Mismatches)

Addressing Cross-Model Audit #2 Section 2.5 (*"Do not transfer the `EXP-022b` result to single-rule substrates without testing them"*), `EXP-047` evaluates all `48` terminal graphs of `EXP-046` (`15` `exp046_crystal`, `9` `exp046_defect`, `24` `exp046_null_j0`) plus `24` freshly generated connected bipartite 4-regular random graphs (`matched_bip_rrg4`, `SeedSequence([47047, 101])`) under three coordinate-free probes:
- **Part A (`METRIC`, `H084a`)**: Strictly local uniform-site Antiferromagnetic Heat-Bath MCMC (`J = -1`, $\beta = 0.28$, `400` burn-in sweeps, `T = 16,000` samples, `thin = 6` full sweeps) on secret randomly vertex-permuted graphs, followed by blind precision-matrix Bonferroni reconstruction ($\alpha = 0.05$).
- **Part B (`SCALE`, `H084b`)**: Exact general-degree Ferromagnetic Wolff MCMC (`n_burn = 400`, `10,000` samples, `thin = 3`) at $\beta_c^{2D} = 0.440687$ and $\beta_c^{\text{Bethe}} = 0.346574$ (`144` chains; gauge-isomorphic to AF Wolff on all `48` bipartite graphs, unfrustrated on `24` non-bipartite `null_j0` graphs).
- **Part C (`TIME` & `LOCALITY`, `H084c`)**: Coordinate-free bijective bipartite graph CA (`s_v' = s_v XOR 1[sum_{u in N(v)} s_u in {1, 2}]`) across all `48` bipartite graphs $\times$ `16` fresh seeds (`768` runs).

Standalone zero-import verification (`reports/verification/check_047.py`) confirmed `72/72` graph properties, `48/48` pure-Python CA reversibility & light-cone checks, bit-exact `wave_movie_data.json` frame replay, and exact bootstrap/gate replay (`max_dist_diff = 0.000e+00`, `max_reagg = 0.000e+00`, `0` mismatches).

---

## 2. Quantitative Results Across All Four Substrate Groups

### 2.1 Part A — Blind Local AF Spin-Correlation Metric Recovery (`H084a [REFUTED]`: `g1` PASS `6/6`, `g2` FAIL `4/5`)

| Group | `N` | `n` | `F1` | `Recall` | `rho_S` | `mean_dist_hat` `[95% CI]` | `mean_dist_true` |
|---|---:|---:|---:|---:|---:|---|---:|
| `exp046_crystal` | `36` | `8` | `0.9983` | `1.0000` | `0.9905` | **`3.0442`** `[2.9895, 3.0986]` | `3.0667` |
| `exp046_crystal` | `48` | `7` | `0.9993` | `1.0000` | `0.9983` | **`3.6101`** `[3.5018, 3.7197]` | `3.6213` |
| `exp046_defect` | `36` | `4` | `0.9983` | `1.0000` | `0.9929` | `2.9532` `[2.9286, 2.9778]` | `2.9619` |
| `exp046_defect` | `48` | `5` | `0.9990` | `1.0000` | `0.9932` | `3.4112` `[3.3594, 3.4743]` | `3.4284` |
| `matched_bip_rrg4` | `36` | `12` | `1.0000` | `1.0000` | `1.0000` | `2.7648` `[2.7450, 2.7841]` | `2.7648` |
| `matched_bip_rrg4` | `48` | `12` | `1.0000` | `1.0000` | `1.0000` | `2.9891` `[2.9789, 2.9991]` | `2.9891` |
| `exp046_null_j0` | `36` | `12` | `0.9994` | `1.0000` | `0.9991` | `2.8964` `[2.8632, 2.9336]` | `2.8983` |
| `exp046_null_j0` | `48` | `12` | `1.0000` | `1.0000` | `1.0000` | **`3.6713`** `[3.4422, 3.8959]` | `3.6713` |

- **`g1` PASS (`6/6`)**: Replacing `EXP-022b`'s `thin = 2` Wolff sampler with strictly local AF heat-bath (`thin = 6` full sweeps) eliminated autocorrelation under-correction, yielding **`F1 = 0.9987`**, **`1,248 TP / 0 FN / 3 FP`** (`100%` recall!), and **`rho_S = 0.9941`** across all `15` single-rule crystals.
- **`g2` FAIL (`4/5`)**: `exp046_crystal` cleanly beat `matched_bip_rrg4` at both sizes and `exp046_null_j0` at `N = 36` and grew strictly from `N = 36 -> 48`, **but failed vs. `exp046_null_j0` at `N = 48`** (`3.610` vs `3.671`).

### 2.2 Part B — Double Critical Crossover (`H084b [REFUTED]`: `g3` PASS `1/1`, `g4` FAIL `12/14`)

All `144/144` Wolff chains cleared `T_eff >= 100` (`min = 6,236.1`, `median = 7,902.7`).

| Group | `N` | `U4 (beta_2d)` `[95% CI]` | `chi_conn (beta_2d)` `[95% CI]` | `U4 (beta_rrg4)` `[95% CI]` | `Delta U4` |
|---|---:|---|---|---|---:|
| `exp046_crystal` | `36` | **`0.6101`** `[0.6060, 0.6137]` | **`0.7820`** `[0.7288, 0.8385]` | `0.4091` `[0.4013, 0.4171]` | `0.2010` |
| `exp046_crystal` | `48` | **`0.5996`** `[0.5891, 0.6078]` | **`1.1725`** `[1.0372, 1.3340]` | `0.3569` `[0.3465, 0.3676]` | `0.2427` |
| `exp046_defect` | `36` | `0.6131` `[0.6127, 0.6136]` | `0.7408` `[0.7279, 0.7486]` | `0.4146` `[0.4129, 0.4168]` | `0.1985` |
| `exp046_defect` | `48` | `0.6089` `[0.6054, 0.6124]` | `1.0183` `[0.9595, 1.0735]` | `0.3695` `[0.3623, 0.3771]` | `0.2394` |
| `matched_bip_rrg4` | `36` | `0.6201` `[0.6183, 0.6217]` | `0.6433` `[0.6225, 0.6688]` | `0.4325` `[0.4283, 0.4362]` | `0.1876` |
| `matched_bip_rrg4` | `48` | `0.6295` `[0.6287, 0.6304]` | `0.6515` `[0.6326, 0.6675]` | `0.4148` `[0.4121, 0.4175]` | `0.2147` |
| `exp046_null_j0` | `36` | `0.6041` `[0.6003, 0.6073]` | **`0.8452`** `[0.8045, 0.8943]` | `0.4017` `[0.3955, 0.4069]` | `0.2024` |
| `exp046_null_j0` | `48` | **`0.5397`** `[0.5000, 0.5757]` | **`1.7971`** `[1.4086, 2.2023]` | `0.3190` `[0.2972, 0.3412]` | `0.2207` |

- Against `matched_bip_rrg4`, **`7/7` crossover checks passed cleanly** (`chi_conn` ratio `1.800×` at `N = 48`; non-overlapping `U4` CIs at both $\beta_c^{2D}$ and $\beta_c^{\text{Bethe}}$).
- Against `exp046_null_j0`, **`chi_conn` failed at BOTH `N = 36` (`0.782` vs `0.845`) and `N = 48` (`1.173` vs `1.797`)**.

### 2.3 Part C — Bijective Bipartite Graph CA (`H084c [OBSERVED]`: `g5/g6/g7` ALL PASS `12/12`)

| Group | `N` | `rev_err` | `lc_viol` | `f_dmg(t=3)` `[95% CI]` | `t_25` `[95% CI]` | `H_echo` | `rho_out` |
|---|---:|---:|---:|---|---|---:|---:|
| `exp046_crystal` | `36` | `0` | `0` | `0.1708` `[0.1513, 0.1905]` | `4.875` `[4.461, 5.289]` | `0.3991` | `0.4317` |
| `exp046_crystal` | `48` | `0` | `0` | **`0.1270`** `[0.1187, 0.1354]` | **`6.170`** `[5.830, 6.473]` | `0.5106` | `0.4865` |
| `exp046_defect` | `36` | `0` | `0` | `0.1740` `[0.1615, 0.1879]` | `4.703` `[4.516, 4.875]` | `0.4266` | `0.4410` |
| `exp046_defect` | `48` | `0` | `0` | `0.1260` `[0.1154, 0.1359]` | `5.913` `[5.400, 6.425]` | `0.4781` | `0.4849` |
| `matched_bip_rrg4` | `36` | `0` | `0` | `0.1740` `[0.1560, 0.1902]` | `4.745` `[4.469, 5.136]` | `0.4618` | `0.4630` |
| `matched_bip_rrg4` | `48` | `0` | `0` | `0.1434` `[0.1363, 0.1502]` | `5.094` `[4.943, 5.255]` | `0.4501` | `0.4378` |

---

## 3. Forensic Root Cause of the `exp046_null_j0` Anomaly & Crystal-vs-Defect Stratification

Independent Role 6 forensics established three sharp lessons:
1. **Exact 2-Edge Dumbbell Decoupling (NOT Variable Degree)**: All `24/24` `no_spin_8w_null` graphs are strictly 4-regular (`<k> = 4.000`, `0` degree defects; correcting the initial `SPECIFICATION.md` prose). At `N = 48`, **`5/12` pinched into 2-edge-cut dumbbells (`s1, s2, s4, s6, s8`)** with `node_conn in {1, 2}`, Stoer–Wagner min-cut `= 2` splitting into ~24/24 lobes, $\lambda_2 \in [0.055, 0.075]$, and `d_s_loc_15 in [1.145, 1.206]`. On those 5 dumbbells, `d_hat = 4.137`, `chi_conn = 2.611`, and **`U4` collapses to `0.462`** (`r(U4, node_conn) = +0.9805, p = 4.93e-17` across all `24` null graphs) via bimodal anti-parallel lobe flipping ($p \approx 0.63 \implies U_4 \approx 1 - \frac{1}{3p} = 0.471$, $\chi_{\mathrm{conn}} \approx N\beta p(1-p)m_0^2 \approx 3.23$). On the `7/12` unpinched 4-connected null graphs, `d_hat = 3.339 < 3.610` (below crystals).
2. **Why `chi_conn` already exceeded crystals at `N = 36`**: Even without pinching (`12/12` 4-connected at `N = 36`), active Ricci + congestion suppresses shortcuts (`fiedler = 0.640` vs crystal `0.798` and RRG-4 `0.861`), elevating `null_j0` `chi_conn` (`0.845`) slightly above compact crystals (`0.782`).
3. **Compact Crystals vs. Defects**: At `N = 48`, the `3` compact `L = 8` crystals (`s5, s6, s7`, `bal = 16`: `d_hat = 3.447–3.454`, `U4 = 0.612–0.613`, `chi_conn = 0.932–0.963`) are statistically indistinguishable from the `5` near-flat defects (`p = 0.432–0.935`), while the `4` intermediate `L = 6` crystals (`bal = 12`) drive the entire group-mean difference.

---

## 4. Visuals & Reproducibility

![EXP-047 4-panel unified probes figure](../../visualizations/figures/exp047_single_rule_unified_probes.png)

![EXP-047 3D rotating causal wave on single-rule EXP-046 crystal vs RRG-4](../../assets/exp047-single-rule-causal-wave.gif)

- Interactive 3D viewer: [`visualizations/interactive/exp047_single_rule_causal_wave_live.html`](../../visualizations/interactive/exp047_single_rule_causal_wave_live.html)

```powershell
$env:PYTHONPATH = 'src'; $env:OPENBLAS_NUM_THREADS = '1'; $env:MKL_NUM_THREADS = '1'
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests\test_exp047.py
.\.venv\Scripts\python.exe reports\verification\check_047.py
```

---

## 5. Limits & Stage Ledger

- All three probes run on **frozen** `EXP-046` terminal substrates, not simultaneous co-evolving spacetime + matter + reversible-causality dynamics; Stage 7 `REALITY` remains **`0/4`** and total ledger remains **`14/28`** (`17` certified theorems).
- Next open frontier (`EXP-049`): removing nonlocal Wolff clusters and global 2-edge switches to test **100% strictly local single-rule crystallization** (`LOCALITY` / `SPACE 4/4` / `REALITY`).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
