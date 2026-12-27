# Adversarial Audit (Role 6) — EXP-022 & EXP-022b (`H070a–c` Archived; `H071a–c` Prospective)

**Reviewer**: Role 6 (Independent Skeptical Reviewer / Adversarial Auditor)  
**Date**: 2026-12-27  
**Track / Worktree**: `project-emergence-neon` (`branch: neon/exp022-reality`)  
**Audited Specifications**:
- `experiments/EXP-022/SPECIFICATION.md` (pre-registered at commit `155327b`)
- `experiments/EXP-022b/SPECIFICATION.md` (pre-registered at commit `295d8df`)

**Audited Code, Tests & Verifier**:
- `experiments/EXP-022/run_exp022.py`, `tests/test_exp022.py`, `src/emergence/visualize_exp022.py`, `assets/render_exp022_3d_wave.py` (commit `ea99a32`)
- `experiments/EXP-022b/run_exp022b.py`, `tests/test_exp022b.py`, `reports/verification/check_022b.py`, `src/emergence/visualize_exp022b.py` (commit `f1d0666`)

**Audited Outputs**:
- `results/EXP-022/` (archived untouched at commit `b168d90`: 4 CSVs, `summary.json`, `provenance.json`, `causal_wave_3d_data.json`)
- `results/EXP-022b/` (4 CSVs, `summary.json`, `provenance.json`) and `reports/verification/check_022b.json`

---

## 1. Executive Summary & Binding Conservative Rulings

`EXP-022` and `EXP-022b` follow strict Golden Library pre-registration chronology (`155327b -> ea99a32 -> b168d90` archived untouched; `295d8df -> f1d0666 -> results/EXP-022b/`), fresh disjoint seed streams (`[22022, 45]` vs `[22023, 46]`, `0/236` Part B `U4` overlap), zero post-hoc edits, `4/4` passing unit tests, `0.000` (`2.776e-17` on curve `t = 3`) re-aggregation error across all four `EXP-022b` CSVs, exact bit-for-bit verification of all `15` frames of both `surface_80` and `rrg4_80` in `results/EXP-022/causal_wave_3d_data.json`, and independent pure-NumPy PCG64 Wolff and exact-$K_{4,4}$ partition-function verification of the Part B double critical crossover.

Under strict conjunctive gate discipline (**zero goalpost moving**), `EXP-022b` passes **`5/7`** pre-registered gates: **`H071b` passes cleanly (`2/2` gates)** while **`H071a` (`g1` miss)** and **`H071c` (`g6` miss)** are strictly **`[REFUTED]`**. Crucially, our independent forensic audit **disproved** the initial hypothesis that `H071a_g1`'s false positives were caused by Gaussian precision misspecification on binary Ising 4-cycles: instead, they are **uncalibrated random Type-I errors (`~1.0` FP/graph across ALL topologies, `FWER ~ 60%`) caused by lag-1 Bartlett autocorrelation under-correction on `thin = 2` subcritical Wolff samples** (`SD(z) = 1.22–1.26` instead of `1.00`, replicating the exact lag-1 Bartlett failure mechanism previously identified in Session 19 `EXP-001f`).

| Target | Pre-Registered Outcome | Binding Role 6 Ruling | Key Verified Evidence & Scope |
|---|---|---|---|
| **`H070a`, `H070b`, `H070c` (`EXP-022`)** | `3/7` gates PASS (`g2, g3, g5, g7` PASS; `g1, g4, g6` FAIL) | **ALL THREE `[REFUTED]`** (archived untouched at `b168d90`) | Part A un-permutation bug (`inv_perm` vs `perm` dropped `F1` to `0.05–0.11` while label-invariant `d_hat` passed `g2`); Part B finite-size `N = 64` RRG-4 `U4 = 0.636 < 0.650` and `chi_conn` ratio `2.02x < 2.5x`; Part C `f_dmg(t=3)` overlap at `N = 48, 64, 80`. |
| **`H071a` (`EXP-022b`)** | `g1 = FAIL`, `g2 = PASS` (`1/2`) | **`[REFUTED]`** (zero goalpost moving) | **`0` false negatives across all `133/133` graphs (`100%` recall)**, `133/133` connected, overall surface `F1 = 0.9948`, overall surface `rho_S = 0.9739`, and clean `g2` blind geometric hierarchy (`RRG-4 < Surface < Chain` at `N = 48`, `Surface > RRG-4` at all `N`). Fails `g1` strictly on `surface_48` mean `rho_S = 0.9591 < 0.9600` (`F1 = 0.9922`), driven by `35` random long-range FP shortcuts (`1.52` FPs/graph on `surface_48`) from lag-1 Bartlett autocorrelation under-correction (`SD_z = 1.22` at `thin = 2`). |
| **`H071b` (`EXP-022b`)** | `g3 = PASS`, `g4 = PASS` (`2/2`) | **`[OBSERVED]`** (explicit finite-size scope) | Prospective confirmation on fresh seeds `[22023, 46]`: `236/236` Wolff chains clear `T_eff >= 100` (`min = 4743.8`); exact $K_{4,4}$ detailed balance and independent PCG64 Wolff replay match CSVs cleanly. At $\beta_c^{2D} = 0.4407$, surfaces sit in the 2D Ising window (`U4 = 0.6060, 0.5920` at `N = 64, 80`) with monotonically growing `chi_conn` (`0.730 -> 0.998 -> 1.369 -> 2.004`, exceeding frozen RRG-4 by `2.021x` at `N = 64` and `3.155x` at `N = 80`); at $\beta_c^{\text{RRG-4}} = 0.3466$, surfaces drop sharply disordered (`U4 = 0.3122, 0.2689`, $\Delta U_4 = 0.294, 0.323$) while RRG-4 stays Bethe-critical (`U4 = 0.3960, 0.3884`). **Scope**: finite-size `N <= 80` crossover only (`n = 3` at `N = 80`, no critical exponents), on frozen `EXP-017` graphs. |
| **`H071c` (`EXP-022b`)** | `g5 = PASS`, `g6 = FAIL`, `g7 = PASS` (`2/3`) | **`[REFUTED]`** (zero goalpost moving) | Exact `0/2,128` reversal bit errors, `0/2,128` geodesic light-cone violations, exact `0.000` unperturbed echo exterior density vs `0.499–0.518` perturbed echo density (`H_echo = 0.482–0.497`), and **`4/4` `t_25` hierarchy sub-clauses PASS with zero overlap**. Fails `g6` strictly on the `2/2` early `f_dmg(t=3)` sub-clauses (`N = 64` 95% CI overlap `[0.0991, 0.1095]`; `N = 80` `max(surf) = 0.0914 > min(rrg) = 0.0797`). |
| **Stage 7 `REALITY`** | `0/4` vs `1/4` (`found`) | **VETO — `REALITY` STAYS `0/4`** (applies to `EXP-022b` AND to any frozen-graph `7/7` `EXP-022c`) | Two of three hypotheses are `[REFUTED]` in `EXP-022b`. More fundamentally, even a clean `7/7` `EXP-022c` on frozen `EXP-017` graphs does **not** satisfy `REALITY`'s rubric (*"one coordinate-free rule"*): `EXP-022/b` pastes two unrelated dynamical probes (Wolff Ising + alternating bipartite CA) onto a frozen graph produced by a third rule (`EXP-017` two-square MC), with zero co-evolution, zero emergent `OBJECTS`, and zero self-organized `LOCALITY`. |
| **Stage 6 `SCALE` & Stage 4 `TIME` `2/4` Caps** | Keep `2/4` cap vs lift to `3/4` (`non-circular`) | **VETO — KEEP `SCALE` AND `TIME` HARD-CAPPED AT `2/4`** (`Total Ledger: 13/28`) | `EXP-017` substrates failed Check 3 (`non-circular`) in Session 40 Role 6 review (`adversarial_review_session40.md`) because imposed degree-4, bipartition, common-neighbor $\le 2$, and two-squares-per-edge locally define a flat 2D surface. A substrate vetoed as circular in Stage 2 (`SPACE`) cannot unlock `non-circular` (`3/4`) in Stage 6 (`SCALE`) or Stage 4 (`TIME`). Moreover, `H071b` has `N <= 80` (`n = 3` at `N = 80`) and extracts no critical exponents. |

---

## 2. Pre-Registration Chronology, Disjointness, Tests & Hygiene Audit

1. **Strict Git Pre-Registration Chronology (Golden Library Rule #1) — PASS**:
   - `155327b` (`2026-12-27T13:37:53Z`): Pre-registered `experiments/EXP-022/SPECIFICATION.md` (`84` lines).
   - `ea99a32` (`2026-12-27T13:40:23Z`): Committed `experiments/EXP-022/run_exp022.py`, `tests/test_exp022.py`, `src/emergence/visualize_exp022.py`, and `assets/render_exp022_3d_wave.py`.
   - `results/EXP-022/*` generated at `2026-12-27T13:40:35Z` (`provenance.json` UTC `13:40:35.780068+00:00`), then archived at `b168d90` (`2026-12-27T13:42:01Z`). Verified `git diff b168d90..HEAD -- results/EXP-022 experiments/EXP-022` is **empty** (`EXP-022` archived untouched).
   - `295d8df` (`2026-12-27T13:42:01Z`): Pre-registered `experiments/EXP-022b/SPECIFICATION.md` (`49` lines).
   - `f1d0666` (`2026-12-27T13:43:48Z`): Committed `experiments/EXP-022b/run_exp022b.py`, `tests/test_exp022b.py`, `reports/verification/check_022b.py`, and `src/emergence/visualize_exp022b.py`.
   - `results/EXP-022b/*` generated at `2026-12-27T13:44:00Z` (`provenance.json` UTC `13:44:00.220469+00:00`, `elapsed_seconds = 9.48 s`), strictly after both `295d8df` and `f1d0666`.
2. **Seed Disjointness, Budgets, Unit Tests & Language Hygiene — PASS**:
   - Seed streams are strictly disjoint (`[22022, 45]` vs `[22023, 46]`): **`0/236`** exact matches in Part B `U4` between `EXP-022` and `EXP-022b`.
   - Runtime: `9.48 s` (budget `<= 180 s`). Output footprint: `104,289 bytes` (`0.099 MB`) for `EXP-022b` and `114,275 bytes` (`0.109 MB`) for `EXP-022` (budget `<= 15 MB`).
   - Automated unit tests: `pytest -q -p no:cacheprovider tests/test_exp022.py tests/test_exp022b.py` -> **`4 passed in 4.42s`**.
   - English-only hygiene: **`0` Cyrillic characters** across all `12` audited specification, runner, test, verifier, visualization, and HTML files.

---

## 3. Independent Pure-NumPy Verification (Zero Imports from `run_exp022/b` or `check_022b.py`)

A standalone pure-NumPy audit script reconstructed BFS bipartition & shortest-path matrices, random 4-regular bipartite configuration-model sampling, both independent PCG64 and exact SplitMix64 Wolff cluster samplers, exact $2^8$ $K_{4,4}$ Boltzmann enumeration, inverse-covariance Fisher-$z$ Bonferroni inference, first-zero and standard Sokal ($c = 5$) $T_{\mathrm{eff}}$, bijective bipartite CA evolution, and bootstrap resampling from scratch:

1. **Full 4-CSV Re-Aggregation & Gate Verification (`EXP-022b`)**:
   - Verified exact row counts: `part_a_metric_recovery.csv` (`133`), `part_b_criticality.csv` (`236`), `part_c_causal_ca.csv` (`133`), `part_c_damage_curves.csv` (`153 = 9 groups x 17 ticks`).
   - Re-aggregated every mean, min, max, top-level scalar, deterministic `2,000`-resample bootstrap 95% CI, and `t = 3` curve match:
     - `max_err_means = 0.000e+00`, `max_err_minmax = 0.000e+00`, `max_err_ci = 0.000e+00`, `max_err_top = 0.000e+00`, `max_curve_t3_err = 2.776e-17`, and exact `dmg_frac(t=0) == 1/N` across all 9 groups.
   - Recomputed all `10` gate and hypothesis booleans directly from `SPECIFICATION.md`: **100% identical** to `results/EXP-022b/summary.json`.

---

## 4. Deep Forensic Analysis of the Two Failed Gates & Passed Pillars

### 4.1 Failed Gate #1 (`H071a_g1`): True Mechanism Is Lag-1 Bartlett Autocorrelation Under-Correction, NOT 4-Cycle Gaussian Precision Bias

- **Zero False Negatives & High Overall Accuracy**: Across all `133/133` graphs (`59` surfaces, `59` RRG-4, `15` chains), **`total_FN == 0`** (`100.0%` edge recall!) and **`133/133`** inferred graphs are connected. Overall surface `F1 = 0.9948` (`>= 0.98`) and overall surface `rho_S = 0.9739` (`>= 0.97`). `H071a_g2` passes cleanly on every size (`surface > rrg4` at `N = 36, 48, 64, 80`; `rrg4 2.984 < surface 3.364 < chain 3.802` at `N = 48` with disjoint 95% CIs). The **sole failure** in `H071a_g1` is `surface_48` mean `rho_S = 0.9591 < 0.9600` (missing by `0.00086`, despite `surface_48` `F1 = 0.9922 >= 0.97`).
- **Exact Replay of All `59` Surface False Positives (Disproving the 4-Cycle Bias Hypothesis)**:
  - Replaying Part A verbatim on all `59` surfaces reproduced every CSV `fp` count exactly (`59` surface FPs total; `129` FPs across all `133` graphs).
  - **Geodesic-distance distribution of all `59` surface FPs**: `{d=2: 21, d=3: 20, d=4: 10, d=5: 6, d=7: 1, d=8: 1}`. Only **`12/59` (`20.3%`)** are 4-cycle diagonals (`d = 2, common_nb >= 2`), whereas **`38/59` (`64.4%`)** are long-range shortcuts at `d >= 3`, with balanced random signs (`28` positive vs `31` negative `pcorr`).
  - On the three worst `surface_48` graphs:
    - `two-square_48_6019` (`fp = 5`, `F1 = 0.9746`, `rho_S = 0.8734`): **`4/5`** FPs are `d = 3..4` distant shortcuts (`(2,23) d=4`, `(11,37) d=3`, `(13,28) d=3`, `(14,20) d=4`); only `1/5` (`(5,13)`) is a 4-cycle diagonal.
    - `two-square_48_6015` (`fp = 3`, `F1 = 0.9846`, `rho_S = 0.9035`): **`0/3`** are 4-cycle diagonals (`d = 2 (cn=1), 3, 5`).
    - `two-square_48_6009` (`fp = 3`, `F1 = 0.9846`, `rho_S = 0.9108`): **`0/3`** are 4-cycle diagonals (`d = 3, 4, 4`).
  - **Large-sample PCG64 Wolff control on `two-square_48_6019` (`T = 60,000, thin = 4, beta = 0.26`)**:
    - True edges (`d = 1`, `k = 96`): `mean_pcorr = +0.20941` (`96/96` detected).
    - 4-cycle diagonals (`d = 2, cn >= 2`, `k = 96`): `mean_pcorr = +0.00050`, `mean_|pcorr| = 0.00470` (`0/96` FPs) — virtually identical to distant `d >= 4` pairs (`mean_pcorr = -0.00000`, `mean_|pcorr| = 0.00472`), proving Gaussian precision misspecification on binary Ising 4-cycles at $\beta = 0.26$ is negligible (`< 10^{-3}`).
- **Exact Root Cause — Uncalibrated FWER (`~60%`) from Lag-1 Bartlett Under-Correction at `thin = 2`**:
  - Observed empirical FWER (`P(fp > 0)`) and mean FPs/graph are **identical across all three topologies**: `surface`: `mean_fp = 1.000`, `FWER = 62.7%` (`37/59`); `rrg4`: `mean_fp = 0.949`, `FWER = 59.3%` (`35/59`); `chain`: `mean_fp = 0.933`, `FWER = 60.0%` (`9/15`) — roughly **`12x–20x`** above the nominal Bonferroni target $\alpha = 0.05$!
  - At subcritical $\beta = 0.26$, Wolff clusters are small (`~2–4` spins), so `thin = 2` single-cluster flips per frame leave strong multi-lag spin autocorrelation (`r1 = 0.570` at `N = 36`, `0.658` at `N = 48`, `0.733` at `N = 64`, `0.782` at `N = 80`; with heavy tail `r2 = 0.451, r3 = 0.319` at `N = 48`).
  - Because `blind_precision_bonferroni_graph` applies a scalar **lag-1 AR(1) marginal Bartlett factor** `B_lag1 = (1 + r1^2)/(1 - r1^2)` to inverse-covariance partial correlations, it underestimates the null variance of `z_stat` across non-edges: **`SD(z_stat) = 1.182` (`N=36`), `1.220` (`N=48`), `1.255` (`N=64`), `1.196` (`N=80`)** instead of calibrated `1.000`. (Even multi-lag marginal Bartlett leaves `SD_z = 1.15–1.21` because partial correlations involve spatially correlated simultaneous Wolff cluster flips.)
  - A `1.22x` `SD(z)` inflation degrades `z_crit = 4.084` (`p = 4.4e-5`) to an effective `3.35`-sigma test (`p = 8.1e-4`), producing `~0.9–1.0` random FPs per graph. Increasing Wolff thinning to `thin = 8` immediately slashes `SD(z)` to `1.06–1.14` (`0` FPs on `two-square_48_6019`), and combining sufficient Wolff thinning (`thin >= 16` or `N/3`) with `EXP-001f`'s calibrated multi-lag HAC/circular-shift null would eliminate the FWER inflation cleanly.

### 4.2 Failed Gate #2 (`H071c_g6`): Clean Zero-Overlap `t_25` Separation vs Noisy Early `f_dmg(t=3)` Overlap

Re-verifying all six sub-clauses of `H071c_g6` (and cross-checking with independent `10,000`-resample bootstraps):

| Sub-Clause in `H071c_g6` | Result | Exact Verified Numbers |
|---|---|---|
| `N = 48` `t_25` (`RRG-4 < Surface`, 95% CI) | **PASS** | `RRG-4 5.174 [4.984, 5.383]` < `Surface 5.734 [5.590, 5.886]` (disjoint) |
| `N = 48` `t_25` (`Surface < Chain`, 95% CI) | **PASS** | `Surface 5.734 [5.590, 5.886]` < `Chain 6.458 [6.171, 6.754]` (disjoint) |
| `N = 64` `t_25` (`RRG-4 < Surface`, 95% CI) | **PASS** | `RRG-4 5.778 [5.639, 5.944]` < `Surface 6.938 [6.514, 7.354]` (disjoint) |
| `N = 80` `t_25` (`max(RRG-4) < min(Surface)`) | **PASS** | `max(RRG-4) = 6.250` < `min(Surface) = 7.375` (`mean 5.938` vs `7.896`, `+1.96` ticks gap) |
| `N = 64` `f_dmg(t=3)` (`Surface < RRG-4`, 95% CI) | **FAIL** | `Surface 0.0980 [0.0872, 0.1095]` vs `RRG-4 0.1081 [0.0991, 0.1165]` (CI overlap `[0.0991, 0.1095]`) |
| `N = 80` `f_dmg(t=3)` (`max(Surface) < min(RRG-4)`) | **FAIL** | `max(Surface) = 0.0914` (`two-square_80_6011`) > `min(RRG-4) = 0.0797` (`rrg4_80_6009`) |

**Mechanism**: Under alternating-sublattice updates (`A` on even ticks, `B` on odd ticks), by `t = 3` only `~6–8` vertices (`~8%–10%` of `N = 64, 80`) are damaged; `16`-seed variance from random initial bit states and `x0` sublattice parity (`A` vs `B` at `t = 0`) overwhelms the modest radius-3 ball-volume difference between a 2D square mesh and a 4-regular tree. By `t_25` (`25%` of vertices damaged, `t = 5–8`), polynomial vs exponential volume growth cleanly separates `RRG-4 < Surface < Chain` across every size with **zero overlap**.

### 4.3 Independent Verification of `H071b [OBSERVED]` (Double Critical Crossover)

1. **Exact Wolff Detailed Balance Check ($K_{4,4}$, $N = 8$, $\beta_c^{2D} = 0.440687$)**:
   - Exact $2^8$ partition-function enumeration: `|m| = 0.88907`, `U4 = 0.62757`.
   - Independent PCG64 Wolff (`40,000` samples): `|m| = 0.88864`, `U4 = 0.62732`.
   - Immediate-flip SplitMix64 Wolff replica (`40,000` samples): `|m| = 0.88921`, `U4 = 0.62748`.
   - Confirms that `run_exp022.py`'s immediate-flip Wolff update satisfies exact detailed balance.
2. **Independent PCG64 Wolff Replay on Representative `EXP-017` Surfaces vs Matched RRG-4**:

| Graph & Coupling | Independent PCG64 `U4` (CSV `U4`, diff) | Independent PCG64 `chi_conn` (CSV, diff) | `T_eff` First-Zero / Sokal `c = 5` |
|---|---|---|---|
| `two-square_64_6000` @ $\beta_c^{2D}$ | `0.6069` (`0.6014`, `+0.0055`) | `1.364` (`1.486`, `-0.122`) | `6039` / `6455` |
| `two-square_64_6000` @ $\beta_c^{\text{RRG-4}}$ | `0.3189` (`0.3095`, `+0.0094`) | `1.272` (`1.262`, `+0.010`) | `5522` / `5908` |
| `rrg4_64_6000` @ $\beta_c^{2D}$ | `0.6369` (`0.6359`, `+0.0009`) | `0.668` (`0.679`, `-0.011`) | `5577` / `5634` |
| `rrg4_64_6000` @ $\beta_c^{\text{RRG-4}}$ | `0.3935` (`0.3960`, `-0.0025`) | `1.322` (`1.286`, `+0.036`) | `5047` / `5150` |
| `two-square_80_6001` @ $\beta_c^{2D}$ | `0.5880` (`0.5923`, `-0.0043`) | `2.132` (`2.051`, `+0.081`) | `6123` / `6374` |
| `two-square_80_6001` @ $\beta_c^{\text{RRG-4}}$ | `0.2711` (`0.2621`, `+0.0090`) | `1.358` (`1.348`, `+0.010`) | `5791` / `6142` |
| `rrg4_80_6001` @ $\beta_c^{2D}$ | `0.6430` (`0.6429`, `+0.0001`) | `0.632` (`0.645`, `-0.013`) | `6041` / `5844` |
| `rrg4_80_6001` @ $\beta_c^{\text{RRG-4}}$ | `0.3914` (`0.3967`, `-0.0053`) | `1.525` (`1.500`, `+0.025`) | `4805` / `4799` |

3. **Full Double-Crossover Trajectory (`N = 36 -> 48 -> 64 -> 80`) & `N = 80` Aspect-Ratio Forensics**:
   - At $\beta_c^{2D} = 0.4407$: Surface `chi_conn` climbs monotonically `0.730 -> 0.998 -> 1.369 -> 2.004` (`1.187x -> 1.476x -> 2.021x -> 3.155x` over frozen RRG-4 `0.615, 0.676, 0.677, 0.635`), while RRG-4 `U4` climbs toward ordered `2/3` (`0.6218 -> 0.6282 -> 0.6365 -> 0.6427`).
   - At $\beta_c^{\text{RRG-4}} = 0.3466$: Surface `U4` plunges into the disordered phase (`0.4136 -> 0.3680 -> 0.3122 -> 0.2689`, $\Delta U_4 = 0.2939$ at `N = 64` and `0.3231` at `N = 80`), while RRG-4 stays Bethe-critical (`0.4367 -> 0.4144 -> 0.3960 -> 0.3884`).
   - Individual `N = 80` surfaces show textbook Selke (2006) torus aspect-ratio variation: near-square `two-square_80_6009` (`width=10, block=8`) gives `U4 = 0.6116, chi_conn = 1.497` (matching square-torus `0.6107`), `two-square_80_6001` (`width=8, block=6`) gives `U4 = 0.5923, chi_conn = 2.051`, and sheared `two-square_80_6011` (`width=8, block=4`) gives `U4 = 0.5723, chi_conn = 2.463`.

### 4.4 Independent Verification of Part C Bijective CA & `EXP-022` 3D Causal Wave (`15` Frames)

- **CSV Verification**: `total_ca_rev_errors = 0` across `2,128` runs (`F^{-40}F^{+40}`, `F^{+40}F^{-40}`, exact echo rewind), `total_ca_lc_violations = 0`, `max_exact_out_density = 0.0`, and perturbed surface echo exterior density `0.4991–0.5176` (`echo_hamming = 0.4815–0.4972`).
- **Independent Pure-NumPy CA Stress Replay** (`6` archived substrates across `N = 36, 48, 64, 80`, RRG-4, and Chain $\times 8$ seeds = `48` runs): **`0` reversal bit errors**, **`0` geodesic light-cone violations**, **`max_exact_out_density = 0.000000`**, and perturbed exterior density **`0.5221`**.
- **Bit-for-Bit 3D Animation Data Verification (`results/EXP-022/causal_wave_3d_data.json`)**: Independently reconstructed both `two-square_80_6001` and `rrg4_80_6001` (from `EXP-022`'s `SeedSequence([22022, 45])`) and verified **160/160 edges** and **15/15 frames (`t = 0..14`: `damaged`, `n_damaged`, `r_max <= t`) bit-for-bit** for **BOTH** `surface_80` (`t=14: n_damaged=40, r_max=8`) and `rrg4_80` (`t=14: n_damaged=40, r_max=5`).

---

## 5. Non-Blocking Code & Verifier Hygiene Notes

1. **Unused dead variables in `_wolff_ising_samples_numba`** (`experiments/EXP-022/run_exp022.py` L189–196): `in_cl` and `cl_list_top` are allocated/initialized but unused because immediate-flip Wolff already guarantees exact single-visit semantics (verified against exact $K_{4,4}$ $Z_N$).
2. **Test docstring vs assertion threshold** (`tests/test_exp022b.py` L25 vs L51): docstring states `rho_S >= 0.98`, whereas the assertion tests `ev["rho_s"] >= 0.95`.
3. **Figure title wording** (`src/emergence/visualize_exp022b.py` L111): while the title truthfully reports `H071a=FAIL, H071b=PASS, H071c=FAIL`, its trailing phrase `"Certified Coordinate-Free Metric, Criticality & Reversible Cones"` should be softened if re-rendered since only `H071b` passed.
4. **Verifier coverage gap closed by Role 6**: `reports/verification/check_022b.py` omitted `part_c_damage_curves.csv`, bootstrap CI checks, `rrg4_80`'s `15` animation frames, Part B Wolff replay, and Part A FP diagnostics; all five were independently verified above.

---

## 6. Binding Stage-Credit & Rubric Rulings

Applying the exact four-check cumulative rubric of `assets/progress.json` (`found`, `held`, `non-circular`, `settled`), the Week 1 Astra senior referee report (`reports/negative_results/cross_model_audit_astra_week1.md`, Section 6), Session 20 `SCALE` (`adversarial_review_session20.md`), Session 40 `EXP-017` (`adversarial_review_session40.md`), and `EXP-020c` `TIME` (`adversarial_review_exp020c.md`):

1. **Stage 7 `REALITY` (`0/4` vs `1/4`) — BINDING VETO: `REALITY` REMAINS `0/4`**:
   - **On `EXP-022b`**: Cannot promote when `2/3` hypotheses (`H071a`, `H071c`) are `[REFUTED]`.
   - **On a hypothetical clean `7/7` `EXP-022c` follow-up**: Even if `EXP-022c` repairs Part A's Wolff thinning/HAC calibration and drops noisy `f_dmg(t=3)` in favor of `t_25` to pass `7/7` gates, **`REALITY` MUST STILL REMAIN `0/4`**. `REALITY`'s rubric requires *"Unify geometry, locality, time, curvature, and objects in **one coordinate-free rule**"* (Astra Week 1: *"No common rule demonstrates the complete target"*). Running unrelated Wolff Ising MCMC and alternating-sublattice CA probes on a **frozen** graph crystallized by a third rule (`EXP-017`) is a valuable **staged multi-probe benchmark**, NOT a single unified rule: there is zero co-evolution between graph topology and matter/spin dynamics, zero emergent `OBJECTS`, and zero self-organized `LOCALITY`. Qualifying for `REALITY: 0/4 -> 1/4` (`found`) requires either (a) a single co-evolving coordinate-free micro-rule simultaneously producing multiple emergent pillars without freezing one rule's graph to paste unrelated dynamics on top, or (b) a derived theorem/obstruction directly governing single-rule unification.
2. **Stage 6 `SCALE` & Stage 4 `TIME` `2/4` Hard-Cap Policy — BINDING VETO: BOTH REMAIN HARD-CAPPED AT `2/4`**:
   - **Inherited circularity from `EXP-017`**: Check 3 (`non-circular`) requires *"Verified free of hidden coordinates, 2D face lists, or null-model leaks."* While `EXP-022b`'s Ising and CA probes take zero coordinates or face lists (a genuine step beyond supplied $\mathbb{Z}_L^2$), the underlying `EXP-017` substrates were explicitly ruled **circular** in Session 40 (`adversarial_review_session40.md`, vetoing `SPACE` promotion beyond `2/4`) because imposed degree-4, bipartition, connectivity, common-neighbor $\le 2$, and two-squares-per-edge locally define a flat 2D surface. A substrate that fails `non-circular` in Stage 2 (`SPACE`) cannot unlock Check 3 (`non-circular`) in Stage 6 (`SCALE`) or Stage 4 (`TIME`).
   - **Finite-size & scope limits of `H071b`**: `H071b` runs a single equilibrium dynamic (Wolff Ising) up to `N = 80` (`L_eff ~ 6..9`, only `n = 3` surfaces at `N = 80`, below `EXP-019`'s sphere-foam breakdown scale) and demonstrates a finite-size double critical crossover rather than cross-substrate exponent extraction ($\gamma/\nu, \beta/\nu$) or RG universality collapse.
3. **Total Credited Evidence Ledger**: **UNCHANGED at `13/28`** (`Metric 3, Space 2, Locality 2, Time 2, Objects 2, Scale 2, Reality 0`).
4. **Scientific Value Appropriately Credited (Without Stage Inflation)**: `H071b [OBSERVED]` cleanly demonstrates on record that topological closure into flat surfaces — **controlling identically for degree 4 and bipartition via matched RRG-4 graphs, and supplying zero coordinates or face lists to the spin dynamics** — drives a sharp finite-size double critical crossover from Bethe/mean-field ($\beta_c = 0.3466$) to 2D Ising ($\beta_c = 0.4407$). If a prospective `EXP-022c` fixes Part A's `thin = 2` lag-1 Bartlett autocorrelation inflation (via `thin >= 16` or `EXP-001f` multi-lag HAC) and evaluates Part C's causal hierarchy on `t_25`, it would stand as a clean `7/7` multi-probe coordinate-free benchmark on frozen `EXP-017` surfaces (while keeping `SCALE`, `TIME` capped at `2/4` and `REALITY` at `0/4`).
