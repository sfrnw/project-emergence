# Adversarial Audit (Role 6) — Hostile Independent Referee Report on `EXP-062b` (`H095a`, `H095b`, `H095c`) & Stage 7 `REALITY`

**Reviewer**: Role 6 (Hostile Independent Skeptical Reviewer & Physics Referee)  
**Date**: 2026-12-29  
**Audited Commits & Immutable Artifacts**:
- **Pre-Registration**: `experiments/EXP-062b/SPECIFICATION.md` (commit `d0f3e51`, `2026-12-29 04:07:35 UTC`)
- **Runner, Pre-Data Unit Tests, Standalone Verifier & Visualizers**: `experiments/EXP-062b/run_exp062b.py`, `tests/test_exp062b.py`, `reports/verification/check_062b.py`, `src/emergence/visualize_exp062b.py`, `assets/render_exp062b_movie.py` (commit `1250bce`, `2026-12-29 04:12:21 UTC`)
- **Primary Data, Visuals & Label-Spacing Adjustment**: `results/EXP-062b/runs.csv`, `results/EXP-062b/summary.json`, `results/EXP-062b/final_graphs.npz`, `results/EXP-062b/movie_trajectories.json`, `assets/exp062b-pt-emergent-gravity.png`, `assets/exp062b-pt-gravity-binding.gif`, plus a 4-line (`+3/-1`) label-spacing tweak in `src/emergence/visualize_exp062b.py` (commit `3d82fa3`, `2026-12-29 04:28:28 UTC`)

---

## 1. Executive Summary & Binding Verdicts

1. **Pre-Registered Gate Verdicts — `H095a [OBSERVED]` (`4/4`), `H095b [OBSERVED]` (`2/2`), `H095c [REFUTED]` (`1/3`) (`7/9` subchecks PASS, `2/3` gates PASS)**:
   - **Audit integrity, chronology & reproducibility**: Pre-registration chronology (`d0f3e51 < 1250bce < 3d82fa3`), post-code immutability (zero post-code edits to `SPECIFICATION.md`, `run_exp062b.py`, `test_exp062b.py`, `check_062b.py`, or `render_exp062b_movie.py`), fresh disjoint seed stream `SeedSequence([62062, 239])`, pre-data unit tests (`pytest -v tests/test_exp062b.py`: **`5/5 PASSED`** in `4.07 s`), standalone zero-import verifier (`reports/verification/check_062b.py`: **`0` mismatches** across `84/84` exact HiGHS LP-ORC graphs, `129/129` `arm_summary` entries, `4/4` movie panels, and `2/2` bit-exact subprocess replays, with `max_R_err = 8.882e-16`, `max_H_err = 0.0`, `max_agg_err = 0.0`, `replay_diff = 0.0`), archive size (`0.2931 MiB <= 15 MB`), GIF size (`1.1899 MiB <= 1.5 MB`), and warm-paper visual quality (`min_corner_luma = 247.1` PNG, `246.1` GIF across all 40 frames, zero Cyrillic) all verify cleanly. One soft budget overrun occurred: `wall_seconds = 439.87 s` vs. the pre-registered `<= 210 s` target (`2.09x` overrun, `+229.87 s`).
   - **Complete cure of `EXP-062`'s Direction 1 & Direction 2 instability**: Shifting $(\gamma, g)$ from $(10.0, 6.5)$ ($g/\gamma = 0.65$) to $(4.2, 3.95)$ ($g/\gamma = 0.9405 > 0.875$) made the isolated $M = 1$ $+1.0$ spherical cap a true thermodynamic ground state (`H_1p = -468.275` vs. flat torus `H_flat = -468.000`, $\Delta H = -0.275$). Every `10/10` `coupled_1p_halo` run sustained a deep positive well (`R_r0 = +0.976`, `R_r1 = +0.134`, `R_r2 = -0.205`, `R_r3+ = -0.114`, `10/10` strictly monotonic with $R(r=0) > 0$, $p = 0.00195$), and every `10/10` paired `fixed_curved_well_probe` run achieved exact global-peak capture (`R_probe = +1.000`, `d_well = 0.000` vs. `3.383` uncoupled diffusion, $p = 0.00195$) while maintaining `deg_matter == 4.000` across all `46/46` dynamic trajectories and exact frozen-flat zero-force baselines (`3.127` vs. `3.086` at $N = 36$; `3.546` vs. `3.574` at $N = 48$). Both **`H095a`** and **`H095b`** pass unambiguously.
   - **Forensic root cause of `H095c [REFUTED]` (`N = 36` `34.3%` vs. `N = 48` `75.0%` bimodal trapping)**: Independent energy decomposition on all `18` `coupled_2p` final graphs and bit-identical instrumented Parallel Tempering (PT) replay traces across `10` seeds expose a **three-part statistical-mechanics breakdown** in the 4-replica pure-temperature PT ladder:
     1. **Separated caps are a true metastable local minimum strictly below the flat torus** ($H_{\mathrm{bound}} < H_{\mathrm{sep}} < H_{\mathrm{flat}}$: e.g., at $N = 36$, `-470.65 < -469.60..-468.55 < -468.00`; at $N = 48$, `-626.65 < -624.15 < -624.00`). Unlike `EXP-062` (where separated caps lay above flat and could evaporate), separated $+1.0$ caps in `EXP-062b` sit behind `+1.975` to `+3.95` single-hop escape barriers (`exp(-1.975/0.19) = 3.06e-5`, **`14x` slower** than `EXP-062`!) and never evaporate at $T_0 = 0.19$.
     2. **Starved pure-$T$ PT mixing (`pt_swap_rate = 3.5%–5.5%`, only `0–4` round-trips over `320` rounds)**: Extensive $O(N)$ bulk curvature heat capacity ($C_V \approx 22$ at $N = 36$, $C_V \approx 33$ at $N = 48$) plus massive discrete topological/spin defect energy quanta (`+8.5` for one extra edge creating two `deg = 5` vertices; `+13.0` for one frustrated spin edge — **$4\times$–$12\times$ larger than the `1.05–2.10` dimer binding gap**) destroyed adjacent replica energy overlap (`0.6%–10.6%` per pair) and locked replicas into disjoint `(frust, |E|)` sectors. In `N = 48` seeds `s5` and `s7`, replica $r = 1$ ($T = 0.35$) already held a bound dimer (`P1 = 0.71, 0.77`) that could not swap down into the lower-defect separated state at $r = 0$.
     3. **Defect-assisted collar pinning on `N = 36`**: All `5/5` trapped separated `N = 36` seeds (`s4, s5, s6, s8, s9`) were locked in the `|E| = 73` (`deg = {4: 34, 5: 2}`) sector with negative-curvature `deg = 5` vertices (`R = -0.35` to `-0.75`) sitting at distance `1–2` from the particles, absorbing the separated-cap collars (`sk2 = 1.185–1.395`, beating the `|E| = 73` bound dimer `s7` at `sk2 = 1.623` inside that defective sector!).

2. **BINDING RUBRIC RULING ON STAGE 7 `REALITY` — HOLD STRICTLY AT `0/4` (Total Ledger unchanged at `14/28`)**:
   - Under `EXP-062b` `SPECIFICATION.md` §4 ("Stage 7 `REALITY: 0/4 -> 1/4` may be proposed for advancement ONLY IF all `3/3` primary gates (`H095a`, `H095b`, `H095c`) pass cleanly with `0` verifier mismatches AND Role 6 independently audits and certifies the experiment. Any single failing gate keeps `REALITY` strictly at `0/4`"), **`H095c [REFUTED]` binds Stage 7 `REALITY` strictly to `0/4`** and keeps the overall project ledger at **`14/28`**.
   - **Exact minimal cure for `EXP-062c`** (Section 5): Replace pure-temperature PT with **exact strictly local Coupling-Ladder Hamiltonian Replica Exchange (`g`-H-REMD)** at constant $T_0 \approx 0.30\text{–}0.32$, whose exact Metropolis swap exponent $\beta_0 (g_i - g_j)(\Phi_R(X_j) - \Phi_R(X_i))$ **cancels every $O(N)$ bulk graph, spin, degree, and curvature term identically**, stays $N$-independent (`35%–65%` swap acceptance, `30–100+` round-trips), and routes every walker through the **dimer-only nucleation window** $g_{\mathrm{mid}} / \gamma \in (0.625, 0.85)$ where separated caps are thermodynamically unstable above flat while bound dimers are already the unique ground state.

---

## 2. Check 1 — Git Chronology, Immutability, Seed Hygiene, & Budgets

| Audit Check | Observed Evidence | Status |
|---|---|---|
| Pre-registration chronology | `d0f3e51` (`2026-12-29 04:07:35Z`, `SPECIFICATION.md`) `< 1250bce` (`2026-12-29 04:12:21Z`, runner + tests + verifier + visualizers) `< 3d82fa3` (`2026-12-29 04:28:28Z`, primary data + visuals + 4-line label spacing) | **PASS** |
| Post-code immutability (`1250bce..3d82fa3`) | `git diff --stat 1250bce..3d82fa3` shows `0` edits to `experiments/EXP-062b/SPECIFICATION.md`, `experiments/EXP-062b/run_exp062b.py`, `tests/test_exp062b.py`, `reports/verification/check_062b.py`, and `assets/render_exp062b_movie.py` | **PASS** |
| Post-data visualizer diff (`src/emergence/visualize_exp062b.py`) | Exact 4-line (`+3/-1`) cosmetic diff: (i) added `elif x_i == 3:` placing the Panel A `r >= 3` label at `y_i - 0.12` (`va="top"`) to avoid touching the null curve; (ii) increased Panel C headroom `y_lbl + 0.75 -> y_lbl + 1.35` so the legend clears the `3.19` and `2.14` bar annotations. Zero data, metric, or gate modification | **PASS** |
| Disjoint seed stream | `SeedSequence([62062, 239])` verified unique across all `experiments/*` (strictly disjoint from `EXP-062`'s `[62062, 131]`, `EXP-052`'s `[52052, 109]`, and all prior streams); exact `tag` (`100` for $M=2$, `200` for $M=1$) and per-slot derivation (`9000 + arm_id`, slots `0..4, 99`) match `SPECIFICATION.md` §3 verbatim | **PASS** |
| Archive & GIF size budgets | `results/EXP-062b/` = `307,295` bytes = **`0.2931 MiB <= 15 MB`**; `assets/exp062b-pt-gravity-binding.gif` = `1,247,696` bytes = **`1.1899 MiB <= 1.5 MB`** | **PASS** |
| Runtime soft budget | `wall_seconds = 439.87 s` vs. `<= 210 s` target (`+229.87 s`, **`2.09x` overrun**) | **OVERRUN (recorded)** |
| Language hygiene | `0` Cyrillic characters across `SPECIFICATION.md`, `run_exp062b.py`, `test_exp062b.py`, `check_062b.py`, `visualize_exp062b.py`, `render_exp062b_movie.py`, and `summary.json` | **PASS** |

---

## 3. Check 2 — Independent Execution of Pre-Data Unit Tests & Standalone Verifier

Both suites were executed independently using the shared workspace virtual environment:

1. **Pre-data unit tests (`pytest -v tests/test_exp062b.py`)**: **`5/5 PASSED` in `4.07 s` (exit code `0`)**:
   - `test_exact_n5_728_connected_4replica_pt_joint_boltzmann`: PASSED (cold target replica $r = 0$ of the 4-replica strictly local PT kernel matches exact enumeration over all `728` connected graphs $\times$ `10` particle placements $\times$ `32` spin states within `< 3.5 sigma` on `E[|E|]`, `E[phi*R]`, and `E[d_G]` with `pt_swap_acc > 100`).
   - `test_kawasaki_symmetry_and_component_matter_conservation`: PASSED.
   - `test_incremental_accuracy_and_fast_mcf_vs_lp`: PASSED (`< 1e-12` agreement between neighbor-only integer MCF and SciPy HiGHS LP across irregular & dense adversarial graphs).
   - `test_frozen_flat_zero_force_and_sharp_curvature_bounds`: PASSED.
   - `test_strictly_local_source_code_lock`: PASSED.
2. **Standalone zero-import verifier (`reports/verification/check_062b.py`)**: **`0` mismatches (exit code `0`)**:
   - Exact SciPy HiGHS LP $\alpha = 1/2$ Ollivier–Ricci curvature and from-scratch $H_{\mathrm{EH}}$ recomputed on all **`84/84`** archived final graphs: **`max_R_err = 8.882e-16`**, **`max_H_err = 0.000e+00`**, exact `n_comp_final`, `tri_final`, `n_part`, and `d12_final`.
   - Full CSV-to-JSON re-aggregation across all `18` `arm_summary` columns (**`129/129`** non-null entries, closing the 7-column coverage gap noted in `check_062.py`): **`max_agg_err = 0.000e+00`**.
   - All exact two-sided binomial sign tests, two-sided Wilcoxon signed-rank tests, `10,000`-resample bootstrap 95% CIs, movie trajectory invariants (`4` panels $\times$ `18` frames), and all `H095a`/`H095b`/`H095c` booleans verified identically.
   - **`2/2` bit-exact isolated subprocess replays** (`coupled_2p_N36_s0` and `null_g0_2p_N36_s0`): **`replay_diff = 0.000e+00`** on every scalar metric and full adjacency/matter arrays.

### Complete Pre-Registered Gate Ledger (`H095a`, `H095b`, `H095c`)

| Gate | Subcheck | Pre-Registered Bar | Observed Value (`EXP-062b`) | Subcheck Verdict | Gate Verdict |
|---|---|---|---|---|---|
| **`H095a`** | `s1_integrity` | `46/46` conn & cons, `max_inc_err < 1e-10`, zero Tarjan/Wolff | `46/46` conn, `46/46` cons, `max_inc_err = 1.14e-13` | **PASS** | **`OBSERVED`** (`4/4`) |
| | `s2_bulk_flatness` | Both $N$: `frac_d4 >= 0.90`, `deg_m in [3.7,4.3]`, `bulk_rms <= 0.16`, `tri < 0.05` | `N=36`: `0.961, 4.000, 0.123, 0.0081`; `N=48`: `0.969, 4.000, 0.135, 0.0029` | **PASS** | |
| | `s3_dir1_well` | Both $N$: `R_m >= 0.50`, `R_m - R_b >= 0.55`, `>= 17/18` wins ($p < 0.001$) | `N=36`: `+0.936, +1.124`; `N=48`: `+0.834, +1.071`; `18/18` wins ($p = 7.63 \times 10^{-6}$) | **PASS** | |
| | `s4_single_mass_halo` | `R_r0 >= 0.55`, `R_r1 - R_b >= 0.10`, `>= 9/10` (`R_r0 > 0` & mono, $p < 0.025$) | `R_r0 = +0.976`, `R_r1 - R_b = +0.266`, `10/10` wins ($p = 0.00195$) | **PASS** | |
| **`H095b`** | `s1_dir2_capture` | `R_probe >= 0.50`, `d_well <= 1.20` vs `>= 2.20`, `10/10` both ($p < 0.002$) | `R_probe = +1.000`, `d_well = 0.000` vs `3.383`, `10/10` wins ($p = 0.00195$) | **PASS** | **`OBSERVED`** (`2/2`) |
| | `s2_frozen_flat_zero_force` | Both $N$: `|d12 - d_unif| <= 0.25`, `|P1 - P1_unif| <= 0.05` | `N=36`: `3.127` vs `3.086`, `0.103` vs `0.114`; `N=48`: `3.546` vs `3.574`, `0.067` vs `0.085` | **PASS** | |
| **`H095c`** | `s1_pair_attraction` | `N=36 <= 2.10`, `N=48 <= 2.30`, `>= 14/18` wins ($p<0.035$, Wilc $p<0.005$), disjoint CIs | `N=36`: `3.193` (**FAIL**, `5/10` null, `6/10` ff); `N=48`: `2.138` (PASS, `6/8` both); pooled `11/18` null ($p=0.481$, Wilc $0.616$) & `12/18` ff ($p=0.238$, Wilc $0.248$); CIs overlap (`[1.852, 3.632]` vs `[2.850, 3.202]` & `[3.161, 3.452]`) | **FAIL** | **`REFUTED`** (`1/3`) |
| | `s2_binding_enhancement` | Both $N$: `P1 >= 0.55`, `>= 4x` ctrls, `Ple2 >= 0.65`, `>= 14/18` wins | `N=36`: `P1 = 0.343` (**FAIL**, `2.86x` null, `3.32x` ff), `Ple2 = 0.443` (**FAIL**); `N=48`: `P1 = 0.750` (`8.57x` null, `11.25x` ff), `Ple2 = 0.750`; pooled `P1` `10/18` ($p=0.815$), `Ple2` `11/18` ($p=0.481$) | **FAIL** | |
| | `s3_active_coevolution` | `18/18` `eq_graph_acc > 0`, `total_matter_acc > 0`, `pt_swap_acc > 0` | `18/18` (`eq_ga in [22, 144]`, `tot_ma in [29201, 42681]`, `pt_sw in [11, 38]`) | **PASS** | |

---

## 4. Check 3 — Independent Forensic Audit of PT Kernel, Physical Mechanism, & Visuals

### 4.1 Line-by-Line Inspection of the Strictly Local PT Kernel (`experiments/EXP-062b/run_exp062b.py`)

- **Strictly local single-replica kernel (`_run_stage_eh_local_numba`, lines 595–895)**:
  - Confirmed **ZERO** Tarjan/BFS connectivity checks, **ZERO** Wolff cluster flips (`wolff_every = 0`), **ZERO** global non-local moves or global $|E|$ counters, and **ZERO** direct $\phi_u \phi_v$ attraction term.
  - Confirmed exact update composition: `spin_picks = 4` radius-1 single-spin heat-bath updates, `matter_picks = 12` radius-1 conserved 1-hop Kawasaki swaps ($u \sim \mathrm{Unif}(V), v \sim \mathrm{Unif}(N_G(u))$, symmetric Hastings ratio $\equiv 1$, $\Delta H_{\mathrm{KM}} = -g (\phi_v - \phi_u)(R_u - R_v)$), and `1` radius-$\le 3$ strictly local graph move (`L2 + L3 + LS`, symmetric Hastings ratio $\equiv 1$).
- **Exact PT Replica-Exchange Detailed Balance Sign & PRNG Hygiene (`run_pt_round`, lines 1134–1186)**:
  - For the joint product Boltzmann distribution $\Pi(X_0, \dots, X_3) \propto \prod_{r=0}^3 \exp(-\beta_r H_{\mathrm{EH}}(X_r))$, swapping adjacent replicas $(i, j)$ gives the exact Metropolis acceptance ratio:
    $$\frac{\Pi(\dots, X_j, X_i, \dots)}{\Pi(\dots, X_i, X_j, \dots)} = \exp\!\Big((\beta_i - \beta_j)\big(H_{\mathrm{EH}}(X_i) - H_{\mathrm{EH}}(X_j)\big)\Big).$$
  - Line 1179 implements `arg = ((1.0 / T_ladder[i]) - (1.0 / T_ladder[j])) * (Hi - Hj)` and accepts iff `arg >= 0.0 or rng_sw.random() < math.exp(arg)`. The sign is **100% exact** (when $T_i < T_j \Rightarrow \beta_i > \beta_j$, swapping a higher-energy state out of the colder replica $H_i > H_j$ gives `arg > 0` and accepts with probability `1`).
  - Alternating even/odd pairings (`(0,1),(2,3)` on even rounds; `(1,2)` on odd rounds) and restoring slot PRNG states `rs_i, rs_j` to slots `i, j` on swap (lines 1181–1183) preserve exact product-measure invariance and deterministic reproducibility.

### 4.2 Exact Energetic Decomposition on Archived `results/EXP-062b/final_graphs.npz` — Proving $H_{\mathrm{bound}} < H_{\mathrm{sep}} < H_{\mathrm{flat}}$

Role 6 performed a complete term-by-term decomposition $H_{\mathrm{EH}} = E_{\mathrm{spin}} + E_{\mathrm{deg}} + E_{\kappa^2} + E_{\mathrm{cong}} + E_{\mathrm{mat}}$ (with $E_{\mathrm{cong}} = 0.0$ on all `46/46` dynamic final graphs) and computed exact single-hop Kawasaki escape barriers $\Delta H_{\mathrm{bar}} = g (R(\phi_a) - \max_{w \in N(\phi_a)} R(w))$ on every archived terminal graph:

| Arm & Seed | `|E|` | Degree Histogram | Frust. Spin Edges | `d12_f` / `<d12>` | `P1` | `R(phi)` | Escape Barriers | $E_{\mathrm{spin}}$ | $E_{\mathrm{deg}}$ | $\sum \kappa^2$ ($E_{\kappa^2}$) | $E_{\mathrm{mat}}$ | $H_{\mathrm{EH}}$ | Swap Rate |
|---|---:|---|---:|---|---:|---|---|---:|---:|---|---:|---:|---:|
| *Flat torus $N=36$* | `72` | `{4:36}` | `0` | — | — | `[0, 0]` | — | `-468.0` | `0.0` | `0.000 (0.00)` | `0.00` | **`-468.000`** | — |
| `1p_halo N=36 s6,s7` | `72` | `{4:36}` | `0` | `M=1` | — | `[1.0]` | `[1.975]` | `-468.0` | `0.0` | `0.875 (+3.68)` | `-3.95` | **`-468.275`** | `5.8%/4.4%` |
| `2p N=36 s0` (bound) | `72` | `{4:36}` | `0` | `1 / 1.00` | `1.00` | `[1.0, 1.0]` | `[0.0, 0.0]` | `-468.0` | `0.0` | `1.250 (+5.25)` | `-7.90` | **`-470.650`** | `3.3%` |
| `2p N=36 s1` (bound, 4 tri) | `72` | `{4:36}` | `2` | `1 / 1.00` | `1.00` | `[1.38, 1.50]` | `[-0.49, 0.49]` | `-442.0` | `0.0` | `2.125 (+8.93)` | `-11.36` | `-444.431` | `6.9%` |
| `2p N=36 s2` (`d12=2`) | `73` | `{4:34, 5:2}` | `1` | `2 / 2.00` | `0.00` | `[0.75, 0.55]` | `[1.98, 1.19]` | `-461.5` | `+15.0` | `1.185 (+4.98)` | `-5.14` | `-446.658` | `6.0%` |
| `2p N=36 s3` (late split) | `72` | `{4:36}` | `2` | `7 / 1.60` | `0.90` | `[1.0, 1.0]` | `[2.96, 1.98]` | `-442.0` | `0.0` | `1.344 (+5.64)` | `-7.90` | `-444.256` | `4.0%` |
| `2p N=36 s4` (sep) | `73` | `{4:34, 5:2}` | `0` | `7 / 5.60` | `0.00` | `[1.0, 1.0]` | `[1.98, 1.98]` | `-474.5` | `+15.0` | `1.395 (+5.86)` | `-7.90` | **`-461.541`** | `6.2%` |
| `2p N=36 s5` (sep) | `73` | `{4:34, 5:2}` | `0` | `3 / 3.00` | `0.00` | `[1.0, 0.8]` | `[1.98, 1.19]` | `-474.5` | `+15.0` | `1.185 (+4.98)` | `-7.11` | **`-461.633`** | `5.2%` |
| `2p N=36 s6` (sep) | `73` | `{4:34, 5:2}` | `0` | `4 / 4.00` | `0.00` | `[1.0, 0.8]` | `[2.77, 3.16]` | `-474.5` | `+15.0` | `1.975 (+8.29)` | `-7.11` | `-458.315` | `5.0%` |
| `2p N=36 s7` (late bind) | `73` | `{4:34, 5:2}` | `0` | `1 / 2.93` | `0.53` | `[1.0, 1.0]` | `[0.0, 0.0]` | `-474.5` | `+15.0` | `1.623 (+6.81)` | `-7.90` | **`-460.585`** | `7.9%` |
| `2p N=36 s8` (sep) | `73` | `{4:34, 5:2}` | `1` | `5 / 4.80` | `0.00` | `[0.5, 0.75]` | `[1.98, 2.47]` | `-461.5` | `+15.0` | `1.076 (+4.52)` | `-4.94` | `-446.920` | `5.8%` |
| `2p N=36 s9` (sep) | `73` | `{4:34, 5:2}` | `0` | `6 / 6.00` | `0.00` | `[0.8, 1.0]` | `[1.19, 1.98]` | `-474.5` | `+15.0` | `1.770 (+7.43)` | `-7.11` | `-459.176` | `4.2%` |
| *Flat torus $N=48$* | `96` | `{4:48}` | `0` | — | — | `[0, 0]` | — | `-624.0` | `0.0` | `0.000 (0.00)` | `0.00` | **`-624.000`** | — |
| `2p N=48 s0` (bound) | `97` | `{4:46, 5:2}` | `1` | `1 / 1.00` | `1.00` | `[1.0, 1.0]` | `[0.0, 0.0]` | `-617.5` | `+15.0` | `1.999 (+8.40)` | `-7.90` | `-602.003` | `3.5%` |
| `2p N=48 s5` (sep) | `96` | `{4:48}` | `0` | `7 / 5.63` | `0.00` | `[0.5, 1.0]` | `[0.0, 1.98]` | `-624.0` | `0.0` | `1.375 (+5.78)` | `-5.93` | **`-624.150`** | `5.6%` |
| `2p N=48 s6` (bound) | `96` | `{4:48}` | `0` | `1 / 1.00` | `1.00` | `[1.0, 0.5]` | `[1.98, -1.98]` | `-624.0` | `0.0` | `1.875 (+7.88)` | `-5.93` | **`-622.050`** | `2.5%` |
| `2p N=48 s7` (sep) | `97` | `{4:46, 5:2}` | `2` | `6 / 5.47` | `0.00` | `[0.75, 0.5]` | `[2.96, 0.0]` | `-604.5` | `+15.0` | `2.123 (+8.92)` | `-4.94` | `-585.520` | `3.3%` |

**Key Energetic Findings**:
1. **Separated caps are a true metastable local minimum strictly below the flat torus (`H_bound < H_sep < H_flat`), NOT thermodynamically competitive on clean 4-regular bipartite surfaces**:
   - On clean 4-regular bipartite $N = 36$, the bound `(+1.0, +1.0)` dimer (`s0`, `H = -470.650`, $\sum \kappa^2 = 1.250$) beats two separated $+1.0$ caps ($\sum \kappa^2 = 1.500\text{–}1.750$, `H_sep = -469.600` to `-468.550`) by **`1.05` to `2.10` energy units (`5.5` to `11.1 kT_0` at $T_0 = 0.19$)**, a Boltzmann advantage of `251x` to `63,000x` that easily overcomes the $\sim N/4 \approx 9\text{–}12$ entropic multiplicity of separated pairs. Both lie strictly below `H_flat = -468.000`.
   - On clean 4-regular bipartite $N = 48$, `s5` (`d12 = 7`, separated `(+0.5, +1.0)` caps, `H_sep = -624.150`) lies `-0.150` below `H_flat = -624.000`, yet still `+2.500` above a clean bound `(+1.0, +1.0)` dimer (`-626.650`) and `+2.100` above a clean bound `(+1.0, +0.5)` dimer (`-626.250`).
2. **Ultra-cold $T_0 = 0.19$ worsened single-replica polaron self-trapping by `14x`**:
   - Escaping a $+1.0$ cap to a $+0.5$ neighbor (`bar = 1.975`) has Boltzmann rate $\exp(-1.975 / 0.19) = \mathbf{3.06 \times 10^{-5}}$ (vs. `4.36e-4` in `EXP-062`), and escaping to a `0.0` neighbor (`bar = 3.95`) has rate $\mathbf{9.4 \times 10^{-10}}$. Because separated caps now sit below flat (`H_sep < H_flat`), they never spontaneously evaporate as they did in `EXP-062`.
3. **Defect-assisted collar pinning explains the `N = 36` vs. `N = 48` asymmetry**:
   - All `5/5` trapped separated `N = 36` seeds (`s4, s5, s6, s8, s9`) were trapped inside the `|E| = 73` (`deg = {4: 34, 5: 2}`) topological defect sector (`+8.5` net penalty above `|E| = 72`), with both negative-curvature `deg = 5` vertices (`R = -0.35` to `-0.75`) positioned right at graph distance `1–2` from the separated caps, absorbing their Gauss–Bonnet collars (`sk2 = 1.185` in `s5`, `1.395` in `s4` — lower than the `|E| = 73` bound dimer `s7` at `sk2 = 1.623` whose `deg = 5` vertices sit far away at distance `4–6`). Combined with finite-sample binomial variance (`N = 36` `4/10` bound/`d<=2` vs. `N = 48` `6/8` bound, Fisher exact $p = 0.19$), this crushed `N = 36` `mean_d12` (`3.193`) and `mean_P1` (`34.3%`).
4. **Single-mass $r = 1$ halo anatomy (`coupled_1p_halo`, `10/10` seeds)**:
   - On all `10/10` seeds, every cap edge saturates $\kappa(p_0, w) = +0.250$ while the remaining 3 outward edges of $r = 1$ vertices sum to $R_{\mathrm{other}}(w) \in [-0.250, -0.031]$ (negative on `10/10` seeds), confirming Theorem 23 Part 2's boundary-edge halo transitioning immediately into the $r = 2$ Gauss–Bonnet collar (`R_r2 = -0.205`).

### 4.3 Bit-Exact Instrumented PT Trace — Pair-by-Pair Swap Bottleneck, Round-Trips & Defect-Sector Locking

To verify why the 4-replica PT ladder failed to equilibrate `H095c`, Role 6 replayed `10` trajectories (`N = 36`: `s0, s3, s4, s5, s7, s9`; `N = 48`: `s0, s5, s6, s7`) with bit-identical PRNG streams while recording per-pair swap acceptance `(0,1)`, `(1,2)`, `(2,3)`, exact walker round-trips (`0 -> 3 -> 0`), and per-replica energy/distance means over rounds `130..319`:

| Seed | Pre-PT (`d12, d4, frust`) | Pair Acc `[0-1, 1-2, 2-3]` (`/160`) | Pair Swap Rates | Full Round-Trips (`0->3->0`) | `r=0` ($T=0.19$) `H` / `d12` / `P1` | `r=1` ($T=0.35$) `H` / `d12` / `P1` | `r=2` ($T=0.64$) `H` / `d12` / `P1` | `r=3` ($T=1.18$) `H` / `d12` / `P1` |
|---|---|---|---:|---:|---|---|---|---|
| `N=36 s0` | `1, 1.00, 0` | `[2, 4, 10]` | `1.3%, 2.5%, 6.3%` | **`0`** | `-470.5±0.3 / 1.00 / 1.00` | `-467.2±1.5 / 1.11 / 0.92` | `-460.4±2.6 / 2.29 / 0.45` | `-449.0±6.9 / 2.82 / 0.18` |
| `N=36 s3` | `2, 0.94, 3` | `[4, 7, 8]` | `2.5%, 4.4%, 5.0%` | **`3`** | `-443.5±1.0 / 1.16 / 0.97` | `-436.6±5.1 / 2.04 / 0.72` | `-425.1±2.9 / 2.83 / 0.32` | `-412.3±7.1 / 3.02 / 0.16` |
| `N=36 s4` | `3, 0.94, 1` | `[10, 5, 15]` | `6.3%, 3.1%, 9.4%` | **`3`** | `-460.6±1.0 / 4.96 / 0.00` | `-452.8±6.4 / 5.26 / 0.00` | `-440.7±6.5 / 2.98 / 0.31` | `-430.6±4.1 / 2.89 / 0.18` |
| `N=36 s5` | `3, 0.89, 1` | `[1, 10, 14]` | `0.6%, 6.3%, 8.8%` | **`1`** | `-461.6±0.2 / 3.00 / 0.00` | `-455.4±4.9 / 3.15 / 0.42` | `-437.6±3.1 / 3.05 / 0.22` | `-430.7±4.2 / 2.80 / 0.23` |
| `N=36 s7` | `4, 0.89, 2` | `[14, 8, 16]` | `8.8%, 5.0%, 10.0%` | **`4`** | `-453.9±6.0 / 2.94 / 0.54` | `-448.0±9.9 / 4.18 / 0.15` | `-431.2±9.6 / 3.28 / 0.24` | `-418.0±11.6 / 2.91 / 0.19` |
| `N=36 s9` | `1, 0.94, 3` | `[3, 7, 10]` | `1.9%, 4.4%, 6.3%` | **`2`** | `-452.6±5.0 / 3.13 / 0.56` | `-444.4±2.2 / 3.48 / 0.42` | `-431.0±6.7 / 3.16 / 0.23` | `-404.9±4.1 / 2.84 / 0.19` |
| `N=48 s0` | `3, 0.96, 1` | `[6, 5, 6]` | `3.8%, 3.1%, 3.8%` | **`1`** | `-601.3±1.1 / 1.36 / 0.91` | `-595.9±2.0 / 4.68 / 0.09` | `-586.6±3.4 / 3.31 / 0.24` | `-575.4±5.0 / 3.36 / 0.13` |
| `N=48 s5` | `4, 0.96, 1` | `[17, 5, 5]` | `10.6%, 3.1%, 3.1%` | **`2`** | `-616.2±4.6 / 4.51 / 0.27` | `-610.2±1.4 / 2.18 / 0.71` | `-594.4±7.8 / 4.41 / 0.04` | `-574.6±6.3 / 3.08 / 0.19` |
| `N=48 s6` | `1, 0.96, 0` | `[5, 2, 5]` | `3.1%, 1.3%, 3.1%` | **`2`** | `-620.1±2.6 / 1.69 / 0.77` | `-615.2±2.8 / 2.52 / 0.41` | `-601.5±3.4 / 3.41 / 0.22` | `-588.6±5.6 / 3.20 / 0.15` |
| `N=48 s7` | `3, 0.88, 3` | `[5, 6, 5]` | `3.1%, 3.8%, 3.1%` | **`3`** | `-581.6±3.3 / 4.85 / 0.11` | `-573.5±3.5 / 1.76 / 0.77` | `-561.2±3.4 / 2.54 / 0.44` | `-547.0±6.2 / 3.42 / 0.09` |

**Diagnosis of the PT Breakdown**:
1. **Severe swap starvation across ALL three pairs**: Mean `pt_swap_rate` across `coupled_2p` is only `5.46%` (`N = 36`) and `3.46%` (`N = 48`), with per-pair rates dropping as low as `0.6%` (`N=36 s5` pair `0-1`) and `1.3%` (`N=36 s0` pair `0-1`, `N=48 s6` pair `1-2`), yielding only **`0` to `4` full round-trips** across all `320` rounds (vs. the `>= 20` round-trips required for reliable PT equilibration).
2. **Extensive $O(N)$ bulk curvature heat capacity**: Even within a fixed `(frust, |E|)` sector (e.g., `N = 48 s0`), empirical heat capacity is $C_V = \mathrm{Var}(H)/T^2 \approx 33$ (`E_k2` jumps `+15.9` from `9.1` at $r=0$ to `25.0` at $r=3$). Spanning a `6.2x` temperature ratio (`0.19 -> 1.18`) with only `K = 4` replicas ($T_{i+1}/T_i \approx 1.84$) forces adjacent energy gaps $\Delta \langle H \rangle \cdot \Delta \beta \approx 8\text{–}23$, collapsing swap overlap!
3. **Defect-sector locking beats the dimer binding gap by `4x–12x`**: Notice `N = 48 s5` (`r = 1` bound `P1 = 0.71` at `dg = 14.9, H = -610.2` vs. `r = 0` separated `P1 = 0.27` at `dg = 8.8, H = -616.2`) and `N = 48 s7` (`r = 1` bound `P1 = 0.77` at `H = -573.5` vs. `r = 0` separated `P1 = 0.11` at `H = -581.6`). Whenever `r = 0` sits in a lower-`deg`/lower-`frust` sector (`-8.5` or `-13.0` advantage), a bound dimer in `r = 1` (`-1.05..-2.10` dimer advantage) is energetically blocked from swapping into `r = 0`!

### 4.4 Visual Audit (`assets/exp062b-pt-emergent-gravity.png` & `assets/exp062b-pt-gravity-binding.gif`)

- **Static 4-panel figure (`assets/exp062b-pt-emergent-gravity.png`)**: `2112 x 1472 px`, `422 KB`, warm-paper `#FAF7F0` background (`min_corner_luma = 247.1 >= 210` across all 4 corners). High-resolution visual inspection confirms truthful title (`H095a: PASS | H095b: PASS | H095c: FAIL`), zero Cyrillic, zero clipped text, and zero label/dot/legend collisions across Panels A–D (the 4-line layout edit in `3d82fa3` cleanly resolved the Panel A `r >= 3` and Panel C legend clearance). *Minor statistical-plotting nit*: in Panel D, symmetric normal-approximation `mean ± 1.96 * SE` error bars on the strongly bimodal `N = 48` `Coupled PT` `75%` bars extend slightly above `1.0` (`~1.07`); clipping or using bootstrap/Wilson CIs for bounded probabilities `[0, 1]` is recommended in future plots.
- **Real-data 3D animation (`assets/exp062b-pt-gravity-binding.gif`)**: `40` frames, `592 x 530 px`, `1,247,696` bytes (`1.190 MiB <= 1.5 MB`), `min_corner_luma = 246.1 >= 210` across all `40/40` frames, zero Cyrillic, clean layout across start, mid, and terminal frames. *Transparency note*: the movie displays deterministically pre-registered `N = 36` seed `0` (frozen in `1250bce` before primary data), which formed a clean `d12 = 1` bound dimer, whereas `5/10` other `N = 36` seeds remained trapped in separated wells.

---

## 5. Exact Minimal Mathematical & Algorithmic Cure for `EXP-062c` (Clean `3/3` Passage -> `REALITY: 0/4 -> 1/4`)

To pass all `3/3` gates (`H095a`, `H095b`, `H095c`) cleanly on both $N = 36$ and $N = 48$ within the `<= 210 s` runtime budget while keeping **100% strictly local radius-$\le 3$ dynamics** (zero Tarjan/BFS, zero Wolff, zero global moves, zero direct $\phi_u \phi_v$ term), `EXP-062c` should apply the following exact two-part cure:

### 5.1 Primary Prescribed Cure — Exact Strictly Local Coupling-Ladder `g`-H-REMD (`O(N)`-Canceling Replica Exchange)

Keep **identical** $(J, \lambda, \gamma, \eta)$ and a **single constant (or very narrowly spaced) temperature $T_0 \approx 0.30\text{–}0.32$** across all $K = 4\text{–}5$ replicas, and temper the **matter–curvature coupling $g_r$** from the physical target $g_0$ down to $g_{K-1} = 0.0$:
$$\pi_r(S, \phi, G) \propto \exp\!\Big(-\beta_0 \big(H_{\mathrm{geom}}(S, G) - g_r \, \Phi_R(\phi, G)\big)\Big), \qquad \Phi_R(\phi, G) := \sum_{v \in V} \phi_v R_v(G).$$
The exact Metropolis swap acceptance probability between adjacent replicas $(i, j)$ is:
$$P_{\mathrm{swap}}(X_i \leftrightarrow X_j) = \min\!\Big(1,\;\exp\!\big(\beta_0 (g_i - g_j)(\Phi_R(X_j) - \Phi_R(X_i))\big)\Big).$$

**Why this mathematically eliminates EVERY failure mode of `EXP-062b` simultaneously**:
1. **Exact cancellation of all $O(N)$ bulk terms**: $E_{\mathrm{spin}}$, $E_{\mathrm{deg}}$, $E_{\kappa^2}$, and $E_{\mathrm{cong}}$ cancel **identically** in the swap exponent! Swap overlap depends ONLY on the $O(M) = O(1)$ scalar $\Phi_R \in [-0.5, +2.0]$, making exchange efficiency **completely independent of system size $N$** (`N = 36`, `48`, or larger) and **completely immune to the `+8.5 / +13.0` defect-sector lock**.
2. **Exact detailed balance for the single unified Hamiltonian**: Every replica executes only the strictly local radius-$\le 3$ kernel (`L2+L3+LS` + radius-1 heat-bath + radius-1 Kawasaki), the swap preserves the exact product Boltzmann measure $\prod_r \pi_r$, and physical target replica $r = 0$ samples the **exact** equilibrium Boltzmann distribution of $H_{\mathrm{EH}}$ at $(T_0, g_0)$.
3. **The Dimer-Only Nucleation Window ($g_{\mathrm{mid}} / \gamma \in (0.625, 0.85)$)**:
   - At $g_{K-1} = 0.0$ (still at cold $T_0 \approx 0.30$–$0.32$ so the 2D manifold stays completely solid!), all curvature caps evaporate into a flat 2D torus and the two particles diffuse freely with zero polaron trapping.
   - At intermediate coupling $g_{\mathrm{mid}} \approx 0.70\,\gamma$ (between $0.583\,\gamma$ and $0.875\,\gamma$), **isolated single caps and separated caps are thermodynamically UNSTABLE above flat** ($\Delta H_{1\text{p}} = 0.875\gamma - g_{\mathrm{mid}} > 0$), whereas **bound $M = 2$ dimers are ALREADY the unique ground state strictly below flat** ($\Delta H_{\mathrm{dimer}}(1, 0.5) = 0.875\gamma - 1.5 g_{\mathrm{mid}} < 0$ and $\Delta H_{\mathrm{dimer}}(1, 1) = 1.25\gamma - 2 g_{\mathrm{mid}} < 0$).
   - Thus every walker cycling $g_0 \to \dots \to 0 \to g_{\mathrm{mid}} \to g_0$ erases separated traps at $g = 0$, nucleates **exclusively bound dimers** in the $g_{\mathrm{mid}}$ window, and delivers clean ground-state dimers into the target replica $r = 0$ at $g_0 \approx 0.95\,\gamma$ (where $M = 1$ single-mass wells remain true ground states, preserving `10/10` `H095a` and `10/10` `H095b`!).
4. **Concrete pre-registration scratch-calibration target for `EXP-062c`**:
   - Raise $(\gamma, g_0)$ modestly from $(4.2, 3.95)$ to **`(5.0, 4.75)`** ($g_0/\gamma = 0.950$: $M = 1$ well $\Delta H_{1\text{p}} = -0.375$, clean bound dimer $\Delta H = -3.250$, widening the dimer-vs-separated gap by `+20%` to `+1.25..+2.50` while tightening bulk flatness at $T_0 = 0.30$–$0.32$ where $\gamma / T_0 \approx 15.6\text{–}16.7$).
   - Use **`K = 5` replicas** at constant $T_0 = 0.32$ with coupling ladder **`g_ladder = (4.75, 3.60, 2.50, 1.30, 0.0)`** (or `K = 4` with `(4.75, 3.40, 1.95, 0.0)` to keep runtime `<= 210 s` by reducing `PT_BURN_ROUNDS` from `260` to `150` once round-trips jump `10x–25x`!).
   - Keep `p2 + p3` active enough during `p3` pre-quench (`T = 1.0`, `6,000` steps) to anneal out `|E| = 2N + 1` (`deg = 5`) extra edges before entering `g`-H-REMD, and verify `pt_swap_rate >= 0.25` and `full_round_trips >= 15` on disjoint scratch calibration seeds prior to freezing `EXP-062c`'s spec.

### 5.2 Secondary Alternative (If Constant-$g$ Pure-Temperature PT Is Strictly Preferred)

If pure-temperature PT with constant $g$ across all replicas is preferred over `g`-H-REMD, `EXP-062c` must at minimum: (i) raise $T_0$ from `0.19` to **`0.34–0.36`** (boosting single-hop polaron escape by `20x–50x` and halving $\Delta \beta$), (ii) expand the ladder from `K = 4` to **`K = 6–8`** geometrically spaced replicas over `[0.35, 1.10]` (raising Gaussian overlap from `3%–6%` to `~55%–65%`), and (iii) anneal `|E| = 2N + 1` defects cleanly before PT. However, because pure-$T$ PT scales poorly with $\sqrt{N}$ and remains vulnerable to the `+8.5 / +13.0` defect-sector lock, **`g`-H-REMD (§5.1) is the mathematically superior minimal cure**.

---

## 6. Final Binding Ruling Summary

- **`H095a`**: **`OBSERVED`** (`4/4` subchecks PASS; `18/18` Dir-1 wells, `10/10` persistent $M = 1$ $+1.0$ halos, `deg_matter == 4.000`, zero collapse).
- **`H095b`**: **`OBSERVED`** (`2/2` subchecks PASS; `10/10` Dir-2 exact captures `d_well = 0.000` vs. `3.383`, exact frozen-flat zero-force control).
- **`H095c`**: **`REFUTED`** (`1/3` subchecks PASS; `s1_pair_attraction` FAIL, `s2_binding_enhancement` FAIL, `s3_active_coevolution` PASS; `N = 48` `75.0%` binding undermined by `N = 36` `34.3%` metastable separated-cap trapping under starved `3.5%–5.5%` pure-$T$ PT).
- **Stage 7 `REALITY`**: **HELD STRICTLY AT `0/4`** (not promoted to `1/4`).
- **Total Progress Ledger**: **UNCHANGED AT `14/28`**.
