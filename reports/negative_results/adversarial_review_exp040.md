# Adversarial Audit (Role 6) — Independent Verification of EXP-040 (`H080a`, `H080b`, `H080_astra_spin_blind_advantage`), Forensic `N = 48` Diagnosis, EXP-042 Engineering Design, and Formal Theorem Audit of Astra A01 Section 5 & A03 `SURVIVAL.md`

**Reviewer**: Role 6 (Independent Skeptical Reviewer & Theorem Auditor)  
**Date**: 2026-12-28  
**Track / Worktree**: `project-emergence-neon` (`branch: neon/exp040-cyclic-warm-crystallization`)  
**Audited Specifications, Code & Primary Outputs**:
- **Pre-Registration & Amendment**: `experiments/EXP-040/SPECIFICATION.md` (commit `03c482c`), `experiments/EXP-040/AMENDMENT_1.md` (commit `3aaf4b0`)
- **Runner, Tests, Verifier & Visual Scripts**: `experiments/EXP-040/run_exp040.py`, `tests/test_exp040.py`, `reports/verification/check_040.py` (commit `db89bee`; 2 post-run verifier-only bugfixes on `check_040.py`), `assets/render_exp040_movie.py`, `src/emergence/visualize_exp040.py`
- **Primary Data & Visuals**: `results/EXP-040/runs.csv` (`48` runs), `results/EXP-040/final_graphs.npz` (`48` adjacency & spin arrays), `results/EXP-040/summary.json`, `results/EXP-040/cyclic_warm_movie_data.json`, `visualizations/interactive/exp040_cyclic_warm_live.html`, `assets/exp040-cyclic-warm-crystallization.gif`, `visualizations/figures/exp040_cyclic_warm_crystallization.png`
- **External Analytic Results Audited (Read-Only)**: `project-emergence-astra/research/astra/A01/surface.py`, `A01/REPORT.md` (Section 5), and `A03/SURVIVAL.md`

---

## 1. Executive Summary & Binding Rulings

1. **Provenance, Code & Full `48/48` Verification of `EXP-040` — PASS (with 1 non-blocking `check_040.py` MILP-contention note)**:
   - Strict chronological provenance holds: `SPECIFICATION.md` (`03c482c`, `21:57:25 UTC`) $\to$ initial code (`704ea0e`, `22:02:55 UTC`) $\to$ Cross-Model Audit #2 fixes (`ff09fd3`, `22:26:29 UTC`) $\to$ `AMENDMENT_1.md` (`3aaf4b0`, `22:28:46 UTC`) $\to$ amended runner/tests/verifier (`db89bee`, `22:31:48 UTC`) $\to$ primary data (`results/EXP-040/*`, `22:35:19 UTC`, `3m 31s` after `db89bee`).
   - Only `reports/verification/check_040.py` carries uncommitted post-run edits (2 verifier-only bugfixes: anchoring the 1D gauge shift and sign of SciPy HiGHS `res.eqlin.marginals`, and raising MILP `time_limit` from `15.0` s to `60.0` s). Both `run_exp040.py` and `tests/test_exp040.py` are completely untouched since `db89bee`.
   - `pytest -v tests/test_exp040.py` passes **`4/4` in `22.29 s`**. Budgets pass cleanly: runtime **`208.28 s <= 240 s`**, saved outputs **`1,369,082 bytes = 1.31 MB <= 15 MB`**, disjoint seed stream `np.random.SeedSequence([40040, 79])`.
   - Running `reports/verification/check_040.py` verified integer primal/dual HiGHS LP optimality across all `48/48` graphs (`max_raw_diff = 1.110e-16`, `max_reagg = 0.000e+00`, independent gates `(False, False, False)`), while exposing a minor verifier-concurrency quirk: under 8-worker CPU contention, two `N = 48` MILPs (`cyclic_warm_eta10_N48_s3` and `s5`) hit the `60 s` limit after certifying `dual_lb = 10 >= 8` and `14 >= 8`, triggering strict equality mismatches against the CSV's proven-optimal `16` and `15`. Independent uncontended HiGHS MILP solves confirm exact optimality on both (`s3`: `primal = dual_lb = 16` in `14.12 s`; `s5`: `primal = dual_lb = 15` in `12.42 s`), yielding **`0/48` genuine mismatches**.
   - **Independent A01 Intrinsic Classification of All `48/48` Graphs (`surface.py`)**: Exactly **`10/48`** graphs are accepted as closed flat unit-square 2-manifolds — all `10` crystallized `N = 36` runs (`5/8` in `cyclic_warm_eta05`: `s0, s1, s2, s4, s6`; `5/8` in `cyclic_warm_eta10`: `s0, s1, s2, s4, s5`), spanning **`5/10` distinct bipartite isomorphism classes** (`torus-36-5-1` $\times 3$, `diagonal-6-6-0` $\times 2$, `axial-6-6-0` $\times 2$, `torus-12-5-3` $\times 2$, `torus-6-2-6` $\times 1$). Remarkably, `cyclic_warm_eta10` crystallized **two maximally compact `L_sys = 8, bal_cut = 16` tori (`torus-12-5-3`, `|Aut| = 72`, `4/47 = 8.51%` A01 labelled mass)** (`s0, s5`). **`0/16`** spin-blind flat surfaces (including odd-systole-3 surfaces) exist in `no_spin_cyclic_null` (all `16/16` fail `surface._links` with `'Link has a vertex of degree below two'`). Exact paired one-sided sign-test $p$-values match verbatim: **`p = 1/32 = 0.03125`** at `N = 36` (`n10 = 5, n01 = 0` for both `eta = 0.5` and `eta = 1.0` vs null) and **`p = 1.0`** at `N = 48` (`n10 = 0, n01 = 0`).

2. **Visual Bit-Verification — PASS**:
   - `visualizations/interactive/exp040_cyclic_warm_live.html` embeds `results/EXP-040/cyclic_warm_movie_data.json` (`62,614` bytes, SHA-256 `86169b1a1c0a40f12c5be126429490275dcf57990d2c558a8405210c14898f10`) **byte-for-byte identically**.
   - All `3/3` final movie frames (`w3_9`, `step = 280,000`, `T = 0.04`, `N = 48, seed = 0`) match `final_graphs.npz` and `runs.csv` **bit-for-bit**.
   - `assets/exp040-cyclic-warm-crystallization.gif` (`840,265` bytes, `1080 x 440`, `50` frames, durations `[650, 110, ..., 1600]` ms) passes **`50/50` frame pixel-exact verification (`max RGB pixel diff = 0`)**.

3. **Forensic Diagnosis of `N = 48` (`0/16` Perfect) & Verified Engineering Cure for `EXP-042`**:
   - **Failure Mode 1 (`7/16` trapped at `n_edges = 97`)**: Every one of the `7` runs has degree histogram `{4: 46, 5: 2}` with **two non-adjacent degree-5 vertices** (`0/7` adjacent, `dist(u5, v5) in {2, 3, 5}`, `e_deg = 15.0`, `best_1del_dH in [+1.33, +4.87]`). Cause: `EXP-040` starved Phase 0 (`T in [0.85, 6.50]`) to only `30,000 x 0.20 = 6,000` add/del draws — **`8.33x–9.17x` fewer** than `EXP-038`'s `50,000` (`T >= 0.85`) to `55,000` (`T >= 0.78`) — while the entropic add/del bias $\ln(a/b) = \ln(1032/96) = +2.375$ favors `|E| = 97` above $T \approx 1.2$.
   - **Failure Mode 2 (`9/16` exact 4-regular `n_edges = 96` defect graphs)**: **`9/9` (`100%`) are strict 1-switch local minima** (`0` downhill 1-switches) and **`0/9` have a 2-switch path to `H = -288.0`** (including `eta10 s1` `gap = 6.0`, `93.75%` flat, `0` cong and `eta05 s6` `gap = 7.0`, `96.88%` flat!). Movie trajectories prove `N = 48 s0` wasted Wave 1 shedding its 97th edge, was still actively improving through `w3_3 -> w3_6`, and froze solid from `w3_6 (T = 0.26)` to `w3_9 (T = 0.04)`. Targeted continuation shows `T_peak = 0.72/0.64` (`140k` steps) gives `0/9`, whereas undamped `T_peak = 0.80` (`160k` steps) crystallizes `eta10_N48_s0` into an exact **`torus-12-4-4` (`L_sys = 8, |Aut| = 192`)**.
   - **From-Scratch Validation for `EXP-042`**: Lengthening Phase 0 at `p_add_del = 0.50` (`60k–100k` steps, `30k–50k` add/del draws) followed by 3 warm waves (`240k` steps at `p_add_del = 0.10`) immediately breaks the `N = 48` barrier from scratch, crystallizing **`6/32` (`18.8%`)** fresh `N = 48` runs across **4 distinct exact flat 2D manifold classes** (`torus-48-5-1`, `axial-6-8-0`, `diagonal-16-3-0`, `diagonal-6-8-0`) within a projected `185–203 s <= 240 s` 48-job budget.

4. **Independent Audit of Astra's Two New Analytic Results — BOTH BINDING PASS `[DERIVED]`**:
   - **A01 Section 5** (`1/3` Klein-bottle / bounded-systole labelled-mass lower bound along `N = 6r` for prime $r \ge 5$): Every algebraic step verified airtight and confirmed numerically by two independent enumerations across all 7 primes $r \in \{5, 7, 11, 13, 17, 19, 23\}$ -> **BINDING PASS (Theorem 14)**.
   - **A03 `SURVIVAL.md`** (`P_survival(k) = [1 - p(1-p)]^k` and exact fixed-mass generating function along unique shortest paths in the A02 reversible gas, weaker cross-port sufficient condition, and sharp distinguished-port counterexample): Every assumption, proof step, and counterexample identity verified algebraically and numerically (all `16` local inputs, full $2^{20} = 1,048,576$ $K_5$ enumeration, and all `145` fixed-mass polynomial coefficients on $C_6 \square C_6$) -> **BINDING PASS (Theorem 15)**.

5. **Binding Ledger Verdict**:
   - **`H080a` -> `[REFUTED]`**; **`H080b` -> `[REFUTED]`**; **`H080_astra_spin_blind_advantage` -> `[REFUTED]`**.
   - **Stage 2 `SPACE` STAYS `2/4`; Total Ledger STAYS `13/28`**.
   - **Certified `proved_theorems`**: **`15`** upon integration of `A01–A03` onto `main` (`13` baseline once `proof_reaudit_ff09fd3.md` restores Proofs #11 & #13, plus `+1` for A01 Section 5 and `+1` for A03 `SURVIVAL.md`; remaining `13` on `project-emergence-neon` until `A01–A03` merge onto `main`).

| Audit Target | Verification / Gate Result | Binding Role 6 Ruling | Key Verified Evidence |
|---|---|---|---|
| **Provenance, Tests, `48/48` Data & Visuals (`EXP-040`)** | `03c482c -> 3aaf4b0 -> db89bee -> data`; `4/4` tests; `48/48` HiGHS LP + MILP | **PASS** | `208.28 s <= 240 s`, `1.31 MB <= 15 MB`, `0/48` genuine mismatches (`max_raw_diff = 1.110e-16`), HTML byte-exact, GIF `50/50` frames `0` RGB diff. |
| **`H080a`** (`cyclic_warm_eta05` multi-size crystallization) | **FAIL** (`N = 48` sub-gates) | **`[REFUTED]`** | Passes ALL `N = 36` gates (`5/8` perfect, `rms = 0.028`, `flat = 97.0%`, `2sq = 93.9%`, `gt2sq = 4.7%`) and `0/16` null; fails `N = 48` (`0/8` perfect, `bip = 5/8`, `rms = 0.084`, `flat = 82.5%`). |
| **`H080b`** (Non-pinched 2D geometry & `eta = 1.0` comparison) | **FAIL** (`r3b_48`, `eta10_gt2sq_48`) | **`[REFUTED]`** | Passes `3c = 16/16`, certified MILP `min_bal = 12 / 8 >= 8`, size growth, `N = 48` `ds15 = 1.724 >= 1.72`, `rw = 5.75 >= 5.50`, `eta10 perf = 5/8 (N=36)`; fails `r3b_48` (`1.128 < 1.14`) and `eta10_gt2sq_48` (`0.05057 > 0.05`). |
| **`H080_astra_spin_blind_advantage`** (Non-circular paired test) | **FAIL** (passes `N = 36`, fails `N = 48`) | **`[REFUTED]`** | `N = 36`: `5/8 vs 0/8` (`n10 = 5, n01 = 0, p = 0.03125`); `N = 48`: `0/8 vs 0/8` (`p = 1.0`). |
| **Astra A01 Section 5** (`1/3` Klein share along `N = 6r`, prime $r \ge 5$) | Algebraic proof + 7-prime exact numerical audit | **BINDING PASS — CERTIFIED `[DERIVED]` (Theorem 14)** | Exact `(4r-4)/(48r)` torus mass & 3 $L=6$ Klein classes verified across $r \in \{5,7,11,13,17,19,23\}$ by two independent methods. |
| **Astra A03 `SURVIVAL.md`** (`(1-q)^k` & fixed-mass law + counterexample) | Algebraic proof + $K_5$ ($2^{20}$) & $C_6 \square C_6$ exact checks | **BINDING PASS — CERTIFIED `[DERIVED]` (Theorem 15)** | All 16 local states, `589,824` $K_5$ survivors, all 21 $K_5$ & 145 $C_6 \square C_6$ polynomial coefficients (`507/16384`, `1/144`) verified exact. |
| **Evidence Ledger & Theorem Counter** | `0/3` `EXP-040` gates; `2/2` new theorems | **Stage 2 `SPACE` STAY `2/4` (`13/28`); `proved_theorems` -> `15` on `main` merge** | `METRIC 3, SPACE 2, LOCALITY 2, TIME 2, OBJECTS 2, SCALE 2, REALITY 0` (`13/28`). |

---

## 2. Part 1 — Provenance, Code, Full `48/48` Verification & A01 Classification of `EXP-040`

### 2.1 Git Provenance & Transparent Disclosure of Post-Run Verifier Bugfixes

Inspecting `git log --stat` and file modification timestamps (`GMT Standard Time = UTC`) confirms unbroken pre-registration discipline:
1. `03c482c` (`2026-12-27 21:57:25 UTC`): `experiments/EXP-040/SPECIFICATION.md` frozen before code.
2. `704ea0e` (`2026-12-27 22:02:55 UTC`): initial runner, unit tests, verifier, and visualization scripts.
3. `ff09fd3` (`2026-12-27 22:26:29 UTC`): GPT-6.3-Astra High Cross-Model Audit #2 applied (`proved_theorems` held at `11` pending proof re-audit).
4. `3aaf4b0` (`2026-12-27 22:28:46 UTC`): `experiments/EXP-040/AMENDMENT_1.md` frozen strictly before code revision and primary data.
5. `db89bee` (`2026-12-27 22:31:48 UTC`): `run_exp040.py`, `tests/test_exp040.py`, and `reports/verification/check_040.py` updated to implement Amendment 1.
6. `results/EXP-040/{runs.csv, final_graphs.npz, summary.json, cyclic_warm_movie_data.json}` generated at **`2026-12-27 22:35:19 UTC`** (`3m 31s` strictly after `db89bee`; total runtime `208.28 s <= 240 s`).

`git diff` confirms **`run_exp040.py` and `tests/test_exp040.py` have ZERO post-run edits**. Only `reports/verification/check_040.py` has two legitimate verifier-only post-run bugfixes:
- **Dual marginal sign & 1D gauge shift** (`indep_orc_edge_lp_certified`): SciPy HiGHS returns `res.eqlin.marginals` with `+y` already satisfying $A_{\mathrm{eq}}^T y \le c$ and $b_{\mathrm{eq}}^T y = c^T x$, modulo the 1D redundant-sum gauge $(y_u - s, y_v + s)$. Anchoring $s = y_0$ restores exact integer dual potentials `y_int` (`|y_shifted - y_int| < 1e-6`).
- **MILP timeout increase** (`indep_exact_bisection_milp`): `time_limit` raised from `15.0` s to `60.0` s.

### 2.2 Unit Tests & Full `48/48` Standalone Verification (Including MILP Contention Audit)

- **`pytest -v tests/test_exp040.py`**: **`4/4` PASSED in `22.29 s`** (exact 31-stage schedule lock, `N = 4` Boltzmann TVD `< 0.012`, `N = 5` `728`-graph $K_{2,3}$ $\eta$-sensitive Boltzmann ratio $\exp(-0.5/T)$ at `wolff_every = 10`, and Astra's 36-vertex exact MILP bisection counterexample returning `exact_cut = dual_lb = 6 < 8`).
- **`reports/verification/check_040.py`**: Independently verified all `48/48` graphs via uncancelled integer-certified HiGHS LP, opposite-pair 4-cycle + $\mathbb{R}$-homology 2-manifold check, and seeded bootstrap replay (`max_raw_diff = 1.110e-16`, `max_reagg = 0.000e+00`, `perfect = 10`, `spin_blind = 10`, independent gates `(False, False, False)`). Under 8-worker parallel load, `check_040.py` flagged 2 `bal_cut_dual_lb` equality mismatches:
  - `cyclic_warm_eta10_N48_s3`: `indep = 10 != csv = 16`
  - `cyclic_warm_eta10_N48_s5`: `indep = 14 != csv = 15`
  **Root cause verified**: Both graphs timed out at `60 s` under 8-way CPU contention in `check_040.py` after their HiGHS dual lower bounds had already crossed `threshold = 8` (`10 >= 8` and `14 >= 8`), returning `(primal, early_dual_lb, cert=True)`, and line 264 of `check_040.py` erroneously demanded exact equality `b_lb == csv_dual_lb` even when `res.status != 0`. Re-running `indep_exact_bisection_milp` uncontended on those two graphs proves exact optimality cleanly:
  - `cyclic_warm_eta10_N48_s3`: `dt = 14.12 s`, `primal = 16, dual_lb = 16, cert = True` (exact match to CSV).
  - `cyclic_warm_eta10_N48_s5`: `dt = 12.42 s`, `primal = 15, dual_lb = 15, cert = True` (exact match to CSV).
  Thus **all `48/48` graphs have `0` genuine mismatches** across every observable and certificate.

### 2.3 Independent A01 Intrinsic Classification of All `48/48` Graphs & Comparison to A01 Labelled Mass at `N = 36`

Passing every adjacency matrix in `final_graphs.npz` directly to Astra's intrinsic classifier (`A01/surface.py:classify(G)`, zero metadata or spin input) accepts **exactly `10/48` graphs** — matching `runs.csv`'s `10` `perfect_flat_surface` and `10` `spin_blind_flat_surface` hits `48/48`:

| Run Key | Canonical Deck Key | Trans. HNF `(a,b,c)` | Glide Type & Params | `|Aut|` | `L_sys` | `F2_sys` | Aspect | Shape Bin | `bal_cut` | `<d>` | `lambda_2` | `d_s_loc_15` |
|---|---|---|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| `cyclic_warm_eta05_N36_s0` | `torus-36-5-1` | `(36, 5, 1)` | none | `72` | `6` | `6` | `1.38675` | `compact` | `12` | `3.086` | `0.745` | `1.564` |
| `cyclic_warm_eta05_N36_s1` | `torus-36-5-1` | `(36, 5, 1)` | none | `72` | `6` | `6` | `1.38675` | `compact` | `12` | `3.086` | `0.745` | `1.564` |
| `cyclic_warm_eta05_N36_s2` | `diagonal-6-6-0` | `(12, 6, 6)` | `diagonal (6,6,0)` | `24` | `6` | `6` | `1.00000` | `compact` | `12` | `3.143` | `0.536` | `1.457` |
| `cyclic_warm_eta05_N36_s4` | `torus-6-2-6` | `(6, 2, 6)` | none | `72` | `6` | `6` | `1.05409` | `compact` | `12` | `2.971` | `1.000` | `1.721` |
| `cyclic_warm_eta05_N36_s6` | `diagonal-6-6-0` | `(12, 6, 6)` | `diagonal (6,6,0)` | `24` | `6` | `6` | `1.00000` | `compact` | `12` | `3.143` | `0.536` | `1.457` |
| **`cyclic_warm_eta10_N36_s0`** | **`torus-12-5-3`** | **`(12, 5, 3)`** | **none** | **`72`** | **`8`** | **`8`** | **`1.08465`** | **`compact`** | **`16`** | **`2.914`** | **`0.982`** | **`1.716`** |
| `cyclic_warm_eta10_N36_s1` | `torus-36-5-1` | `(36, 5, 1)` | none | `72` | `6` | `6` | `1.38675` | `compact` | `12` | `3.086` | `0.745` | `1.564` |
| `cyclic_warm_eta10_N36_s2` | `axial-6-6-0` | `(12, 0, 6)` | `axial (6,6,0)` | `48` | `6` | `6` | `2.00000` | `compact` | `12` | `3.010` | `1.000` | `1.706` |
| `cyclic_warm_eta10_N36_s4` | `axial-6-6-0` | `(12, 0, 6)` | `axial (6,6,0)` | `48` | `6` | `6` | `2.00000` | `compact` | `12` | `3.010` | `1.000` | `1.706` |
| **`cyclic_warm_eta10_N36_s5`** | **`torus-12-5-3`** | **`(12, 5, 3)`** | **none** | **`72`** | **`8`** | **`8`** | **`1.08465`** | **`compact`** | **`16`** | **`2.914`** | **`0.982`** | **`1.716`** |

Comparing all `10` hits against A01's exact `N = 36` bipartite labelled-mass distribution (exact `10` classes, total reduced mass `47/288`):

| A01 Bipartite `N = 36` Class | `|Aut|` | `L_sys` | Aspect | Exact A01 Prob | Exact % | `eta05` (`5`) | `eta10` (`5`) | Pooled (`10`) | Pooled % | Expected (`10`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `axial-6-6-0` | `48` | `6` | `2.0000` | `6/47` | `12.77%` | `0` | `2` | `2` | `20.0%` | `1.277` |
| `diagonal-6-6-0` | `24` | `6` | `1.0000` | `12/47` | `25.53%` | `2` | `0` | `2` | `20.0%` | `2.553` |
| `diagonal-12-3-0` | `48` | `6` | `4.0000` | `6/47` | `12.77%` | `0` | `0` | `0` | `0.0%` | `1.277` |
| `torus-6-0-6` ($C_6 \square C_6$) | `288` | `6` | `1.0000` | `1/47` | `2.13%` | `0` | `0` | `0` | `0.0%` | `0.213` |
| `torus-6-2-6` | `72` | `6` | `1.0541` | `4/47` | `8.51%` | `1` | `0` | `1` | `10.0%` | `0.851` |
| `torus-12-3-3` | `144` | `6` | `2.0000` | `2/47` | `4.26%` | `0` | `0` | `0` | `0.0%` | `0.426` |
| **`torus-12-5-3`** | **`72`** | **`8`** | **`1.0847`** | **`4/47`** | **`8.51%`** | **`0`** | **`2`** | **`2`** | **`20.0%`** | **`0.851`** |
| `torus-18-4-2` | `72` | `6` | `1.8439` | `4/47` | `8.51%` | `0` | `0` | `0` | `0.0%` | `0.851` |
| `torus-36-5-1` | `72` | `6` | `1.3868` | `4/47` | `8.51%` | `2` | `1` | `3` | `30.0%` | `0.851` |
| `torus-36-11-1` | `72` | `6` | `2.0276` | `4/47` | `8.51%` | `0` | `0` | `0` | `0.0%` | `0.851` |

- **Aggregate & Structural Findings**:
  1. **Distinct isomorphism classes**: `3/10` in `cyclic_warm_eta05`, `3/10` in `cyclic_warm_eta10`, and **`5/10` pooled**. High-symmetry $C_6 \square C_6$ (`|Aut| = 288`, `2.13%` labelled mass) remains `0/10`, consistent with labelled-entropy weighting.
  2. **Torus vs Klein balance**: Pooled `6/10` (`60%`) tori vs `4/10` (`40%`) Klein bottles closely tracks A01's exact equilibrium split (`48.94%` tori / `51.06%` Klein).
  3. **Maximally Compact `L_sys = 8` Tori in `eta = 1.0`**: `torus-12-5-3` (`L_sys = 8`, `bal_cut = 16`, `aspect = 1.085`) is the **unique** `L_sys = 8` bipartite flat surface at `N = 36` (`8.51%` exact labelled mass), yet accounts for **`2/5` (`40%`)** of `cyclic_warm_eta10` hits (`s0, s5`) and `2/10` (`20%`) pooled! Notably, `torus-12-5-3` is so compact (`<d> = 2.914`) that its `dist_ratio_vs_bipartite_rewired` is only `1.063–1.071` (pulling `eta10`'s cell mean down to `1.087`), showing that overly aggressive `r3b` floors can paradoxically penalize maximally compact flat tori.
  4. **Zero missed spin-blind surfaces in `no_spin_cyclic_null` & exact paired statistics**: All `16/16` `no_spin_cyclic_null` graphs fail A01's `surface.classify()` (`16/16` rejected at `_links` with `'Link has a vertex of degree below two'`, confirming `0` missed non-bipartite or odd-systole-3 flat surfaces). Paired sign-test on `spin_blind_flat_surface`:
     - `N = 36`: `cyclic_warm_eta05` vs `null` has `n10 = 5, n01 = 0`, exact one-sided $p = (1/2)^5 = \mathbf{1/32 = 0.03125}$ (two-sided `0.0625`), Clopper–Pearson 95% CI `[0.245, 0.915]` vs `[0.000, 0.369]`. Identical `n10 = 5, n01 = 0, p = 0.03125` for `cyclic_warm_eta10` vs `null`.
     - `N = 48`: `n10 = 0, n01 = 0`, exact one-sided $p = \mathbf{1.00000}$.

---

## 3. Part 2 — Visual Bit-Verification

Independent zero-import verification of all `EXP-040` visual artifacts confirms **100% data fidelity and zero fabrication**:
- **Interactive HTML5 Viewer (`visualizations/interactive/exp040_cyclic_warm_live.html`)**: Extracted `const DATA = ...` JSON payload (`62,614` bytes, SHA-256 `86169b1a1c0a40f12c5be126429490275dcf57990d2c558a8405210c14898f10`) is **byte-for-byte identical** to `results/EXP-040/cyclic_warm_movie_data.json`.
- **Final Movie Frames vs `final_graphs.npz` & `runs.csv` (`N = 48, seed = 0`)**: All `3/3` arms (`10` snapshots each, ending at `stage = w3_9, step = 280,000, T = 0.04`) match `final_graphs.npz` exact edge lists (`96` edges each) and `spin0` arrays, plus `runs.csv`'s `rms_kappa`, `frac_flat`, `edge_flat`, `is_bipartite`, `sum_cong`, and `mean_dist` **100% bit-for-bit**:
  - `no_spin_cyclic_null`: `rms = 0.089, flat = 0.615, bip = False, cong = 0`
  - `cyclic_warm_eta10`: `rms = 0.081, flat = 0.896, bip = True, cong = 0`
  - `cyclic_warm_eta05`: `rms = 0.088, flat = 0.906, bip = True, cong = 1`
- **Animated 3D GIF (`assets/exp040-cyclic-warm-crystallization.gif`)**: `840,265` bytes, `1080 x 440`, exact `50` frames (`10 stages x 5 substeps`), durations `[650, 110, ..., 1600]` ms. Independent in-memory re-rendering from `cyclic_warm_movie_data.json` yields **`max RGB pixel diff = 0` across all `50/50` frames**.
- **Static Figure & Output Budget**: `visualizations/figures/exp040_cyclic_warm_crystallization.png` (`297,599` bytes); total saved `EXP-040` outputs = **`1,369,082 bytes = 1.31 MB <= 15 MB`**.

---

## 4. Part 3 — Forensic Diagnosis of `N = 48` (`0/16` Perfect) & Exact Engineering Design for `EXP-042`

### 4.1 Failure Mode 1 — `7/16` Runs Trapped at `n_edges = 97` (Phase 0 Add/Del Starvation)

In `EXP-038` (`np.geomspace(6.50, 0.12, 20)`, `10,000` steps/stage, `p_add_del = 0.50`), **`10/20` stages** had $T \ge 0.85$ (`50,000` add/del draws; `11/20` had $T \ge 0.78$, `55,000` add/del draws), yielding `16/16` (`100%`) exact 4-regularity in `gentle_cn2_eta05`. In `EXP-040`, shrinking Phase 0 to `6` stages $\times 5,000$ steps at `p_add_del = 0.20` delivered only **`6,000` add/del draws** in $T \in [0.85, 6.50]$ — an **`8.33x–9.17x` starvation**!

At `N = 48`, adding a 97th edge carries a strong combinatorial Hastings entropy factor $a / b = (\binom{48}{2} - 96)/96 = 1032/96 = 10.75$ ($\ln(a/b) = +2.375$), stabilizing `|E| = 97` at high $T$. Once two degree-5 vertices drift apart via 2-edge switches, no single edge deletion lowers $\sum (d_i - 4)^2$: deleting any `(5, 4)` edge creates a `(4, 3)` vertex (`e_deg: 15 -> 15`, $\Delta E_{\mathrm{deg}} = 0$) while paying spin + Ricci cost (`+1.33` to `+4.87`). Direct inspection of all `7/16` `n_edges = 97` runs proves this trap is **100% universal**:

| Trapped Run (`n_edges = 97`) | Degree Histogram | `d5` Vertices | `dist(u5, v5)` | Adjacent? | Same Spin? | Bipartite? | Energy Gap | `e_deg` | Best 1-Del `dH` (`degs`) |
|---|---|---|---:|---|---|---|---:|---:|---:|
| `cyclic_warm_eta05_N48_s1` | `{4: 46, 5: 2}` | `[25, 34]` | **`5`** | `False` | `False` | `True` | `25.32` | `15.0` | `+4.84` `(5,4)` |
| `cyclic_warm_eta05_N48_s2` | `{4: 46, 5: 2}` | `[5, 29]` | **`2`** | `False` | `True` | `False` | `26.90` | `15.0` | `+1.33` `(5,4)` |
| `cyclic_warm_eta05_N48_s4` | `{4: 46, 5: 2}` | `[1, 24]` | **`2`** | `False` | `True` | `False` | `26.18` | `15.0` | `+4.13` `(5,4)` |
| `cyclic_warm_eta05_N48_s7` | `{4: 46, 5: 2}` | `[16, 42]` | **`2`** | `False` | `True` | `False` | `35.80` | `15.0` | `+1.36` `(4,5)` |
| `cyclic_warm_eta10_N48_s5` | `{4: 46, 5: 2}` | `[2, 24]` | **`5`** | `False` | `False` | `True` | `22.32` | `15.0` | `+4.87` `(5,4)` |
| `cyclic_warm_eta10_N48_s6` | `{4: 46, 5: 2}` | `[4, 34]` | **`5`** | `False` | `False` | `True` | `28.32` | `15.0` | `+4.84` `(5,4)` |
| `cyclic_warm_eta10_N48_s7` | `{4: 46, 5: 2}` | `[17, 20]` | **`3`** | `False` | `False` | `True` | `32.88` | `15.0` | `+2.92` `(5,4)` |

Notice that ALL `3` non-bipartite `cyclic_warm_eta05 N = 48` runs (`s2, s4, s7`) are precisely the `dist = 2, same_spin = True` degree-5 traps — fixing Phase 0 simultaneously fixes `N = 48` bipartition (`5/8 -> 8/8`) AND `eta10_gt2sq_48` (`0.05057 -> < 0.05`).

### 4.2 Failure Mode 2 — `9/16` Exact 4-Regular (`n_edges = 96`) Defect Graphs & Stage Trajectories

Inspecting the `N = 48, seed = 0` movie trajectories confirms how Failure Mode 1 cascades into Failure Mode 2:
- At `p0_6` (`step = 30,000, T = 0.85`), **both** `eta05` and `eta10` are still stuck at `|E| = 97` (`non-bipartite`, `flat = 44.3% / 48.5%`). `eta05` does not shed its 97th edge until **between `w1_4 (T = 0.56)` and `w1_8 (T = 0.14)`**, burning its warmest wave (`T_peak = 0.80`) on degree-5 condensation rather than dislocation healing.
- Both active arms are **still improving during Wave 3** (`eta05`: `w2_8 rms = 0.095, flat = 85.4%` $\to$ `w3_3 flat = 91.7%, cong = 0` $\to$ `w3_6 rms = 0.088`; `eta10`: `w2_8 rms = 0.102, flat = 83.3%` $\to$ `w3_3 rms = 0.088, flat = 90.6%` $\to$ `w3_6 rms = 0.081`), and then **freeze completely from `w3_6 (T = 0.26)` through `w3_9 (T = 0.04)`** (`30,000` dead steps).

Exhaustive 1-switch enumeration and defect-neighborhood 2-switch search across all `9/16` `n_edges = 96` graphs shows:

| Exact 4-Reg Run (`n_edges = 96`) | Gap to `-288` | `flat%` | `sum_cong` | 1-Sw Downhill | 1-Sw Flat | Min 1-Sw `dH` | Best 2-Sw Gap (`dH1, dH2`) | 2-Sw Paths to `-288` |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| `cyclic_warm_eta05_N48_s0` | `12.5` | `90.62%` | `1` | `0` | `1` | `+0.00` | `12.0` (`+2.00, -2.50`) | `0` |
| `cyclic_warm_eta05_N48_s3` | `14.0` | `85.42%` | `0` | `0` | `1` | `+0.00` | `12.5` (`+4.00, -5.50`) | `0` |
| `cyclic_warm_eta05_N48_s5` | `14.0` | `85.42%` | `0` | `0` | `0` | `+0.50` | `12.0` (`+2.00, -4.00`) | `0` |
| **`cyclic_warm_eta05_N48_s6`** | **`7.0`** | **`96.88%`** | **`2`** | **`0`** | **`3`** | **`+0.00`** | **`7.0`** | **`0`** |
| `cyclic_warm_eta10_N48_s0` | `10.0` | `89.58%` | `0` | `0` | `4` | `+0.00` | `4.0` (`+0.00, -6.00`) | `0` |
| **`cyclic_warm_eta10_N48_s1`** | **`6.0`** | **`93.75%`** | **`0`** | **`0`** | **`4`** | **`+0.00`** | **`6.0`** | **`0`** |
| `cyclic_warm_eta10_N48_s2` | `15.0` | `85.42%` | `1` | `0` | `1` | `+0.00` | `15.0` | `0` |
| `cyclic_warm_eta10_N48_s3` | `10.0` | `91.67%` | `2` | `0` | `2` | `+0.00` | `10.0` | `0` |
| `cyclic_warm_eta10_N48_s4` | `10.0` | `89.58%` | `0` | `0` | `2` | `+0.00` | `10.0` | `0` |

**9/9 (`100%`) are strict 1-switch local minima**, and **0/9 have a 2-switch path directly to `H = -288.0`** (even `eta10 s1` at `gap = 6.0` and `eta05 s6` at `gap = 7.0, 96.88%` flat!). Clearing `N = 48` dislocation loops requires $\ge 3$-switch collective reorganizations across $\Delta H \approx 2.0\text{--}4.0$ saddles, for which Wave 3's damped peak `T = 0.54` ($\exp(-4.0/0.54) = 6 \times 10^{-4}$) is too cold.

### 4.3 Continuation & Prospective From-Scratch Validation Benchmarks

Direct replay and fresh-ER from-scratch experiments (exact constant single-rule Hamiltonian, zero parameter ramping) verify the diagnosis causally:

| Experiment / Schedule | Target Cell | Runtime (8 seeds) | Exact 4-Reg | Bipartite | Crystallized (`H = -2|J|N`) | Recovered A01 Flat 2D Manifolds |
|---|---|---:|---:|---:|---:|---|
| **Cont-1** (`140k`, damped `T_peak = 0.72, 0.64`, `80/20`) | 9 archived `N = 48` `|E|=96` | `107.0 s` | `9/9` | `9/9` | `0/9` | Gaps dropped (`12.5->8.0`, `14.0->6.5`, `15.0->10.0`), none cleared |
| **Cont-2 (`E3`-style)** (`160k`, undamped `T = 0.80->0.55->0.35->0.08 x2`, `95/5`) | 9 archived `N = 48` `|E|=96` | `46.2 s` | `9/9` | `9/9` | **`1/9`** | **`torus-12-4-4` (`L_sys = 8, |Aut| = 192`)** (`eta10_s0`) |
| **From-Scratch Cand-1 (`300k`)**: `60k` P0 (`50/50`) + 3 waves `240k` (`90/10`, `T_peak = 0.85, 0.80, 0.76`) | `N = 48, eta = 0.5` | `47.1 s` | **`8/8`** | **`8/8`** | **`2/8` (`25%`)** | `diagonal-16-3-0` (`L=6, |Aut|=64`), `diagonal-6-8-0` (`L=6, |Aut|=24`) |
| **From-Scratch Cand-1 (`300k`)** | `N = 48, eta = 1.0` | `28.9 s` | `6/8` | `7/8` | **`1/8` (`12.5%`)** | `diagonal-6-8-0` (`L=6, |Aut|=24`) (`2/8` still `|E|=97`) |
| **From-Scratch Cand-1 (`300k`)** | `N = 36, eta = 0.5` | `25.4 s` | `7/8` | `8/8` | **`3/8` (`37.5%`)** | `torus-6-2-6` $\times 3$ (`T_peak,3 = 0.76` re-melts some `N=36` crystals) |
| **From-Scratch Opt-2 (`340k`)**: `100k` P0 (`50/50`) + 3 waves `240k` (`90/10`, `T_peak = 0.82, 0.76, 0.60`) | `N = 48, eta = 0.5` | `49.4 s` | `7/8` | **`8/8`** | **`1/8` (`12.5%`)** | `torus-48-5-1` (`L=6, |Aut|=96`) |
| **From-Scratch Opt-2 (`340k`)** | `N = 48, eta = 1.0` | `34.3 s` | `6/8` | **`8/8`** | **`2/8` (`25%`)** | `diagonal-6-8-0` (`L=6, |Aut|=24`), `axial-6-8-0` (`L=6, |Aut|=48`) |
| **From-Scratch Opt-2 (`340k`)** | `N = 36, eta = 0.5` | `28.9 s` | **`8/8`** | **`8/8`** | **`2/8` (`25%`)** | `torus-6-2-6`, `diagonal-6-6-0` |

### 4.4 Concrete, Falsifiable Engineering Design for `EXP-042` (Targeting `SPACE: 2/4 -> 3/4`)

To eliminate both failure modes simultaneously AND avoid `n = 8` binomial false-negative risk (`P(Bin(8, 0.22) < 2) = 45.7%`!), `EXP-042` should lock the following exact pre-registered parameters (zero Hamiltonian ramping, exact detailed balance at every stage):

1. **Two-Regime Proposal-Mix Schedule (Constant Single-Rule Hamiltonian `J = -3.0, gamma = 16.0, lam = 7.5, eta = 0.50` / `1.00`, `340,000` steps/job)**:
   - **Phase 0 — Full Degree-4 & Bipartition Condensation (`80,000` steps at `p_add_del = 0.50`, `40,000` add/del draws)**: `8` geometric stages from **`T = 6.50` down to `T = 0.68`** (`10,000` steps/stage). Extending `p_add_del = 0.50` down to `T = 0.68` (instead of cutting off at `T = 0.85`) covers the exact `T in [0.85, 0.68]` window where surviving `|E| = 97` `(5, 5)` pairs coalesce and annihilate.
   - **Waves 1–3 — Damped Warm Defect-Annihilation (`260,000` steps at `p_add_del = 0.10`, `234,000` 2-edge switch draws)**:
     - **Wave 1 (`90k`)**: `[0.84, 0.74, 0.64, 0.54, 0.44, 0.36, 0.28, 0.18, 0.10]` (`10k` each)
     - **Wave 2 (`90k`)**: `[0.78, 0.68, 0.58, 0.48, 0.40, 0.32, 0.24, 0.16, 0.08]` (`10k` each)
     - **Wave 3 (`80k`)**: `[0.58, 0.50, 0.42, 0.36, 0.30, 0.22, 0.12, 0.04]` (`10k` each — Wave 1 & 2 stay warm enough at `0.84 / 0.78` to heal `N = 48` dislocations, while Wave 3's `0.58` peak protects already-crystallized `N = 36` surfaces from re-melting).
   - **Runtime**: Measured at `~112 s` for `24` jobs (`16` `N = 48` + `8` `N = 36`) $\implies$ **`~195–210 s <= 240 s`** for `48` jobs.
2. **Statistical Power & Sample-Size Allocation (`n = 12` Seeds/Cell on Primary vs Null = `48` Jobs, or `10` Seeds/Cell Across 3 Arms)**:
   - With `p_48 ~ 0.22–0.28`, `n = 12` seeds/cell raises power for `perf_48 >= 2/12` to `>= 78%–89%` (and paired one-sided sign-test reaches `p < 0.05` at `>= 5` discordant wins). Running `2` primary-vs-null arms (`cyclic_warm_eta05`, `no_spin_cyclic_null`) at `n = 12` seeds/cell (`48` jobs total) fits inside `~200 s` cleanly; if retaining `cyclic_warm_eta10` as a 3rd arm, use `n = 10` seeds/cell (`60` jobs, cutting `T = 0.04` final stage to `5k` steps to keep total wall-clock `<= 230 s`).
3. **A01-Calibrated Gate Floors & Verifier Patch**:
   - Calibrate `dist_ratio_bip_3c` floors against the actual A01 exact-surface distribution (recognizing maximally compact `L_sys = 8` tori such as `torus-12-5-3` at `1.063–1.071`): `r3b >= 1.08` (`N = 36`) and `r3b >= 1.12` (`N = 48`), while keeping strict `H080a` crystallization (`>= 5/12` at `N = 36`, `>= 3/12` at `N = 48`), certified exact MILP `min_bal_cut >= 8`, anti-1D `d_s_loc_15 >= 1.72` & `reeb_1width >= 5.50`, and `H080_astra_spin_blind_advantage` at BOTH sizes.
   - Patch `check_042.py`: use `max_workers = 4` for MILP verification and compare `b_lb == csv_dual_lb` only when `res.status == 0` (otherwise verifying `b_lb >= threshold` and `b_lb <= csv_primal`).

---

## 5. Part 4 — Independent Formal Audit of Astra's Two New Analytic Results

### 5.1 Audit of A01 Section 5 — Exact `1/3` Klein-Bottle / Thin Labelled-Mass Limit Along `N = 6r` (Prime $r \ge 5$)

**Line-by-line algebraic verification** (checking every step and its Section 3 prerequisites):
1. **Checkerboard sublattice reduction**: Bipartite torus deck lattices $\Lambda \subset \mathbb{Z}^2$ of index $N = 6r$ are precisely sublattices of the even checkerboard lattice $E = \{(x, y) \in \mathbb{Z}^2 : x + y \equiv 0 \pmod 2\}$ of index $[E : \Lambda] = N / 2 = 3r$. In the basis $e_1 = (1, 1), e_2 = (1, -1)$, a point $(u, v)_E = (u+v, u-v)_{\mathbb{Z}^2}$ has Manhattan norm $|u+v| + |u-v| = 2\max(|u|, |v|)$. Exact.
2. **HNF count**: Index-$3r$ sublattices of $E \cong \mathbb{Z}^2$ are counted by $\sigma_1(3r) = \sum_{d \mid 3r} d$. For prime $r \ge 5$, $\gcd(3, r) = 1$, so $\sigma_1(3r) = 1 + 3 + r + 3r = 4(r + 1)$. Exact.
3. **Exact count of forbidden sublattices (`= 8`)**: Admissibility excludes nonzero lattice vectors of Manhattan norm $1, 2, 4$; in $E$ these are precisely the `24` nonzero vectors in the box $B = \{(u, v) \ne (0, 0) : \max(|u|, |v|) \le 2\}$. Any non-primitive vector in $B$ is $2w$ with $w \in B$ primitive (`8` vectors). Because $[E : \Lambda] = 3r$ is odd, multiplication by $2$ is invertible in $E/\Lambda$, so $2w \in \Lambda \iff w \in \Lambda$. Hence $\Lambda$ fails admissibility iff it contains one of the $(24 - 8)/2 = 8$ primitive rays $\{\pm w\} \subset B$. Each primitive $w$ extends to a basis of $E$, so $E / \mathbb{Z} w \cong \mathbb{Z}$ has a unique index-$3r$ subgroup, yielding a unique index-$3r$ sublattice $\Lambda_w \supset \mathbb{Z} w$. Two distinct primitive rays $w_1, w_2$ cannot lie in the same $\Lambda$ because $3r = [E : \Lambda]$ would divide $|\det(w_1, w_2)| \in [1, 5]$ (A01 bounds this validly by $\le 8$; the sharp maximum over all $\binom{8}{2} = 28$ pairs is `5`), impossible for $3r \ge 15$. Thus exactly `8` sublattices are inadmissible, leaving $4r - 4$ admissible sublattices. Exact.
4. **Torus reduced mass**: By $D_4$ orbit-stabilizer ($|\mathrm{Aut}| = 8N / |D_4 \cdot \Lambda|$), summing $1/(8N)$ over all $4r - 4$ admissible sublattices yields torus reduced mass $(4r - 4)/(48r) = (r - 1)/(12r)$. Exact.
5. **Exhaustive Klein enumeration**: Checking all `8` divisors $p \in \{1, 2, 3, 6, r, 2r, 3r, 6r\}$ of $6r$ ($q = 6r/p$):
   - *Axial $(p, q, k)$* (bipartite iff $q$ even and $p + k$ even; admissible iff $2p \ge 5, q \ge 5, p + k \ge 6$): eliminates $p = 1$ ($p+k=2$), $p = 3$ ($p+k=4$), $p = 3r$ ($q = 2$), leaving **uniquely** `axial-(r, 6, 1)` with $L = \min(2r, 6, r+1) = 6$ and $|\mathrm{Aut}| = 4p\gcd(2, q) = 8r$ (mass $1/(8r)$).
   - *Diagonal $(p, q, 0)$* (bipartite iff $p$ even; admissible iff $p \ge 6$ and $q \ge 3$): eliminates $p = 2$ ($p < 6$) and $p = 6r$ ($q = 1$), leaving **uniquely** `diagonal-(6, r, 0)` ($L = 6, |\mathrm{Aut}| = 24$, mass $1/24$) and `diagonal-(2r, 3, 0)` ($L = 6, |\mathrm{Aut}| = 8r$, mass $1/(8r)$).
6. **Exact Klein share & thinness threshold**: $M_K = \frac{1}{8r} + \frac{1}{24} + \frac{1}{8r} = \frac{r + 6}{24r}$, $M_T + M_K = \frac{3r + 4}{24r}$, so $\frac{M_K}{M_T + M_K} = \frac{r + 6}{3r + 4} \to \frac{1}{3}$. Thinness $16 L^2 \le 9N \iff 576 \le 54r \iff r \ge 32/3 \iff r \ge 11$ for prime $r$. Boundary check confirms $r \in \{2, 3\}$ fail (`24` and `19` colliding ray pairs with $\det \mid 3r$, plus `axial-(r,6,1)` inadmissible).

**Independent numerical verification** across all `7` primes $r \in \{5, 7, 11, 13, 17, 19, 23\}$ via BOTH direct checkerboard HNF enumeration and full $\mathbb{Z}^2$ $D_4$-canonical `surface.Deck` enumeration:

| Prime $r$ | $N = 6r$ | CB HNFs `4(r+1)` | Bad (`=8`) | Admissible `4r-4` | Torus Mass `(r-1)/(12r)` | Exact Klein Classes (all $L = 6$) | Klein Mass `(r+6)/(24r)` | Exact Share `(r+6)/(3r+4)` | Thin? |
|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| `5` | `30` | `24` | `8` | `16` | `1/15` | `axial-5-6-1, diag-6-5-0, diag-10-3-0` | `11/120` | `11/19` (`57.89%`) | `False` |
| `7` | `42` | `32` | `8` | `24` | `1/14` | `axial-7-6-1, diag-6-7-0, diag-14-3-0` | `13/168` | `13/25` (`52.00%`) | `False` |
| `11` | `66` | `48` | `8` | `40` | `5/66` | `axial-11-6-1, diag-6-11-0, diag-22-3-0` | `17/264` | `17/37` (`45.95%`) | **`True`** |
| `13` | `78` | `56` | `8` | `48` | `1/13` | `axial-13-6-1, diag-6-13-0, diag-26-3-0` | `19/312` | `19/43` (`44.19%`) | **`True`** |
| `17` | `102` | `72` | `8` | `64` | `4/51` | `axial-17-6-1, diag-6-17-0, diag-34-3-0` | `23/408` | `23/55` (`41.82%`) | **`True`** |
| `19` | `114` | `80` | `8` | `72` | `3/38` | `axial-19-6-1, diag-6-19-0, diag-38-3-0` | `25/456` | `25/61` (`40.98%`) | **`True`** |
| `23` | `138` | `96` | `8` | `88` | `11/138` | `axial-23-6-1, diag-6-23-0, diag-46-3-0` | `29/552` | `29/73` (`39.73%`) | **`True`** |

**Binding Ruling on A01 Section 5**: **PASS — CERTIFIED `[DERIVED]` (Theorem 14)**. Zero algebraic gaps, zero hidden assumptions, `100%` numerically confirmed across all `7` primes.

### 5.2 Audit of A03 `SURVIVAL.md` — First-Branching Product Survival Law $(1 - p(1-p))^k$, Fixed-Mass Generating Function & Sharp Counterexample

**Line-by-line algebraic & scope verification**:
1. **Hypotheses & Local Derivative (Step 1)**: On any finite simple 4-regular graph ($L = 4N$ ports) with fixed local perfect matchings, the A02 collision rule exchanges matched pairs `(a, b, c, d) -> (b, a, d, c)` unless `(a == b) and (c == d) and (a != c)` (occupied ports are one matched pair, `1100` or `0011`), in which case it complements all 4 outputs. Exhaustive check over all `16` 4-bit inputs confirms exact bijection, exact mass conservation, and that toggling input $i$ produces Hamming-weight-`1` output at mate $j$ unless pre-collision `(j, c1, c2) in {100, 011}` (equivalently post-collision `(i, c1, c2) in {100, 011}`), which produces Hamming-weight-`3` output on the other 3 ports. Induction proves the first true indicator $I_r$ along the free path $v_1, \dots, v_k$ is the exact first split. Note that `2k <= L` is automatically satisfied by any simple $k$-vertex path ($k \le N \implies 2k \le 2N = L/2 < L$). Exact.
2. **Causal Independence & Joint Factorization (Step 2)**: Each tick is a mass-preserving bijection on $\{0, 1\}^L$, so every clean time slice $X^{(r)}$ retains iid $\mathrm{Bernoulli}(p)$ coordinates. On slice $r$, $I_r$ depends only on the `3` non-free-exit ports of $v_r$. Any later test $I_s$ ($s > r$) depends only on bits of $X^{(r)}$ able to reach $v_s$ by a walk of length $s - r$. Because every subpath of a unique shortest path $v_1 \dots v_k$ is uniquely shortest, no walk of length $s - r$ from $v_r$ to $v_s$ can begin with an edge other than $(v_r, v_{r+1})$ (and the initial entry vertex $u_0 \ne v_2$ cannot equal any $v_s$ for $s \ge 3$ without creating a length-1 shortcut). Hence $I_r$ is independent of $(I_{r+1}, \dots, I_k)$ for each $r = 1, \dots, k-1$, which inductively yields joint independence of $(I_1, \dots, I_k)$ and $P(\text{survive}) = (1 - q)^k$ with $q = p(1-p)^2 + (1-p)p^2 = p(1-p)$. Exact.
3. **Fixed-Mass Generating Function (Step 3)**: Substituting $p = z/(1+z)$ ($z > 0$) into $\sum_{m=0}^L a_m p^m (1-p)^{L-m} = (1 - p(1-p))^k$ and multiplying by $(1+z)^L$ gives $\sum_{m=0}^L a_m z^m = (1+z)^{L-2k}(1+z+z^2)^k$. Coefficient equality yields $P_m(\text{survive}) = [z^m](1+z)^{L-2k}(1+z+z^2)^k / \binom{L}{m}$ (including $m = 0, L$, and $k = 1$ split probability $\binom{L-2}{m-1}/\binom{L}{m} = \frac{m(L-m)}{L(L-1)}$). Exact.
4. **Intrinsic Flat-Surface Range (Step 4)**: On an A01 closed flat unit-square surface of systole $g$, a straight segment of $k$ sites has length $k - 1$. If $2(k-1) < g$ (i.e., $k \le \lceil g/2 \rceil$), any competing walk of length $\le k - 1$ forms a closed walk of length $< g$, hence contractible, lifting to a closed loop in $\mathbb{Z}^2$ where straight segments are uniquely shortest. Exact.
5. **Weaker Cross-Port Sufficient Condition & Sharp Distinguished-Port Counterexample**:
   - Allowing at most one port of $I_r$ to reach later tests — provided it is a **cross port** $c_1$ — preserves exact conditional split probability $P(I_r = 1 \mid c_1, \text{other bits}) = p(1-p) = q$ for both $c_1 \in \{0, 1\}$, preserving exact joint independence and the fixed-mass law.
   - When the shared bit is instead the **distinguished port** at both ends (`A -> B -> C` entering `A` from north with pairings `N-E` at `A`, `W-N` at `B`, `S-W` at `C`, `S-E` at `D` on $C_6 \square C_6$), `E[I_1 | X] = p^2 + (1-2p)X`, `E[I_3 | Y] = p^2 + (1-2p)Y`, $\mathrm{Cov}(X, Y) = q(1-q)$, and independence of $I_2$ gives exact excess survival $q(1-q)^2(1-2p)^2$ (`507/16384` at $p = 1/4$; exact mass-count difference polynomial $z(1-z)^2(1+z+z^2)^2(1+z)^{136}$; `+1/144` at $m = 1$; vanishing at $p = 1/2$).

**Independent full numerical verification** (written from scratch without importing Astra's `survival.py`):
- **Local collision rule**: All `16/16` inputs verified bijective, mass-conserving, and matching exact `{100, 011}` pre- and post-collision split patterns.
- **Full $K_5$ enumeration (`L = 20`, all $2^{20} = 1,048,576$ clean backgrounds, $k = 2$)**: Exact survivor count **`589,824`** (matches `SURVIVAL.md` verbatim), and **all `21/21` fixed-mass counts $a_m$ (`m = 0..20`)** match $[z^m](1+z)^{16}(1+z+z^2)^2$ with `0` discrepancies.
- **$C_6 \square C_6$ weaker-condition bent example (`2^17 = 131,072` support states on post-collision-1 slice)**: **All `145/145` fixed-mass coefficients (`m = 0..144`)** match $[z^m](1+z)^{138}(1+z+z^2)^3$ identically (`0` discrepancies).
- **$C_6 \square C_6$ bent counterexample (`2^17 = 131,072` support states)**: Verified exact single-port overlap `{A(N)}` between `E1` and `D_in`, **all `145/145` fixed-mass difference coefficients** match $z(1-z)^2(1+z+z^2)^2(1+z)^{136}$ identically, exact excess at $p = 1/4$ is **`507/16384`**, and exact excess at $m = 1$ is **`+1/144`**.

**Binding Ruling on A03 `SURVIVAL.md`**: **PASS — CERTIFIED `[DERIVED]` (Theorem 15)**. Every assumption, scope restriction, derivation step, and counterexample identity is rigorously proved and independently verified.

---

## 6. Part 5 — Binding Ledger Verdict

1. **`H080a` (`H080a_g1_single_rule_multi_size_crystallization`)**: **FAIL -> `[REFUTED]`** (passes every `N = 36` sub-gate with `5/8` exact flat 2D manifolds and `0/16` null, but fails `N = 48` at `0/8` perfect, `5/8` bipartite, `rms = 0.084`).
2. **`H080b` (`H080b_g2_non_pinched_2d_geometry_and_eta_comparison`)**: **FAIL -> `[REFUTED]`** (passes 3-connectivity `16/16`, certified exact MILP bisection `>= 8`, size growth, anti-1D `ds15 = 1.724` / `rw = 5.75`, and `eta = 1.0` `5/8` `N = 36` crystallization including two `L_sys = 8` tori, but fails `r3b_48 = 1.128 < 1.14` and `eta10_gt2sq_48 = 0.05057 > 0.05`).
3. **`H080_astra_spin_blind_advantage`**: **FAIL -> `[REFUTED]`** (passes `N = 36` cleanly at `5/8 vs 0/8, p = 0.03125`, fails `N = 48` at `0/8 vs 0/8, p = 1.0`).
4. **Stage 2 `SPACE` & Total Evidence Ledger**: **STAGE 2 `SPACE` STAYS `2/4`; TOTAL SCORE STAYS `13/28`** (`METRIC: 3/4`, `SPACE: 2/4`, `LOCALITY: 2/4`, `TIME: 2/4`, `OBJECTS: 2/4`, `SCALE: 2/4`, `REALITY: 0/4`).
5. **Certified `proved_theorems` Count**: Both **Astra A01 Section 5** and **Astra A03 `SURVIVAL.md`** receive binding **PASS `[DERIVED]`** rulings, advancing certified `proved_theorems` from **`13 -> 15`** upon integration of `A01–A03` onto `main` (following restoration of Proofs #11 & #13 via `proof_reaudit_ff09fd3.md`; local `project-emergence-neon` stays at `13` until `A01–A03` are merged onto `main`).
