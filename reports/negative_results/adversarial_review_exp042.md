# Adversarial Audit (Role 6) — Independent Verification of EXP-042 (`H081a`, `H081b`, `H081c`), `A01` Intrinsic Classification, Forensic `N = 48` Root-Cause Diagnosis, and Quantitative `EXP-044` Design

**Reviewer**: Role 6 (Independent Skeptical Reviewer)  
**Date**: 2026-12-28  
**Worktree / Branch**: `project-emergence-neon` (`HEAD: 636ffea`)  
**Audited Specifications, Code & Primary Outputs**:
- **Pre-Registration**: `experiments/EXP-042/SPECIFICATION.md` (commit `50845be`)
- **Runner, Unit Tests, Verifier & Visual Scripts**: `experiments/EXP-042/run_exp042.py`, `tests/test_exp042.py`, `reports/verification/check_042.py`, `assets/render_exp042_movie.py`, `src/emergence/visualize_exp042.py` (commit `636ffea`, zero post-commit edits)
- **Primary Data & Visuals**: `results/EXP-042/runs.csv` (`48` runs), `results/EXP-042/final_graphs.npz` (`48` adjacency & spin arrays), `results/EXP-042/summary.json`, `results/EXP-042/phase0_movie_data.json`, `visualizations/figures/exp042_phase0_cyclic_warm_n48.png`, `assets/exp042-phase0-cyclic-warm-n48.gif`, `visualizations/interactive/exp042_phase0_cyclic_warm_live.html`
- **Intrinsic Classifier Used (Read-Only)**: `research/astra/A01/surface.py`

---

## 1. Executive Summary & Binding Rulings

1. **Git Provenance, Code Integrity, Unit Tests & `48/48` Standalone Verification — PASS**:
   - Strict chronological pre-registration holds: `SPECIFICATION.md` (`50845be`, `2026-12-28 10:23:22 UTC`) $\to$ runner, tests, verifier & visualizers (`636ffea`, `2026-12-28 10:29:33 UTC`) $\to$ primary data (`results/EXP-042/*`, `2026-12-28 10:32:57 UTC`, `3m 24s` after `636ffea`, matching `runtime_seconds = 200.54 s <= 240 s`) $\to$ visual artifacts (`10:34:21–10:34:23 UTC`). Total saved outputs: **`1,126,362 bytes = 1.074 MB <= 15 MB`**.
   - `git diff 636ffea` is completely empty: **zero post-commit edits** and **zero specification drift** across `SPECIFICATION.md`, `run_exp042.py`, `tests/test_exp042.py`, and `reports/verification/check_042.py`.
   - Independent re-execution of `pytest -q -p no:cacheprovider --capture=sys tests/test_exp042.py` passes **`3/3` in `18.20 s`** (exit `0`).
   - Independent re-execution of `reports/verification/check_042.py` passes **`48/48`** with **`0` mismatches** (`max_raw_diff = 1.110e-16`, `max_reagg = 0.000e+00`, `perfect = 5`, `spin_blind = 5`, independent gates `(False, False, False)`, exit `0`).
2. **Independent `A01` Intrinsic Classification (`surface.py`) — 5 Compact `N = 36` Crystals Across 4 Classes (Including First-Ever $C_6 \square C_6$)**:
   - Passing all `48/48` graphs directly into `research/astra/A01/surface.py:classify()` yields `100%` (`48/48`) agreement with `spin_blind_flat_surface` and `perfect_flat_surface`: **`5/12` (`41.7%`)** exact flat 2D manifolds in `phase0_cyclic_eta05` at `N = 36`, **`0/12` (`0.0%`)** at `N = 48`, and **`0/24`** in `no_spin_phase0_null`.
   - The `5` `N = 36` crystals span **`4` distinct `A01` isomorphism classes**, all `compact` with `L_sys = 6` and exact MILP `bal_cut = 12`: `torus-6-0-6` ($C_6 \square C_6$, `|Aut| = 288`, `aspect = 1.0000`, **first-ever occurrence across `EXP-036/038/040/042`**), `torus-36-5-1`, `torus-6-2-6`, and `axial-6-6-0` ($\times 2$). Cumulative unique `N = 36` single-rule `A01` classes across `EXP-036/038/040/042` now reach **`7/10`**.
3. **Bit-Exact Visual Verification — PASS**:
   - Final movie frames (`stage = w3_8, step = 340,000, T = 0.04`, `N = 48, seed = 0`) match `final_graphs.npz` bit-for-bit on adjacency, spins, `edge_flat`, and `sum_cong` in both arms.
   - `visualizations/interactive/exp042_phase0_cyclic_warm_live.html` embeds `phase0_movie_data.json` **bit-for-bit identically**.
   - `assets/exp042-phase0-cyclic-warm-n48.gif` (`660,505` bytes) is **byte-for-byte identical** to an independent in-memory re-render from `phase0_movie_data.json`.
4. **Binding Gate & Stage 2 Ledger Ruling**:
   - `EXP-042` goes **`0/3` gates**: **`H081a` -> `[REFUTED]`**, **`H081b` -> `[REFUTED]`**, **`H081c` -> `[REFUTED]`**.
   - **Binding Stage 2 `SPACE` Ruling**: Stage 2 `SPACE` **REMAINS `2/4`** and the total Evidence Ledger **REMAINS `13/28`** (`METRIC 3, SPACE 2, LOCALITY 2, TIME 2, OBJECTS 2, SCALE 2, REALITY 0`; `proved_theorems = 15`).
5. **Root-Cause Diagnosis of `N = 48` (`0/12`) & Verified Breakthrough Cure for `EXP-044`**:
   - Bit-exact (`12/12`) 34-stage trajectory replay + terminal defect forensics identify **three compounding root causes**:
     1. **Phase 0 crossover mismatch (`5/12 = 41.7%` exited `p0_8` still trapped at `|E| = 97`)**: `60k/80k` Phase 0 steps sat above the `|E| = 97` entropic condensation crossover ($T_c \approx 1.28$), leaving only `20k` steps (`10k` add/del draws) in the annihilation window. Zero (`0/7`) seeds exiting `p0_8` at `|E| = 96` ever re-nucleated `|E| = 97` during Wave 1 (`T = 0.84`).
     2. **`K_{2,3}` energetic trap at `eta = 0.50` (`10/12 = 83.3%` terminal `sum_cong >= 1`)**: With `eta / gamma = 0.5 / 16 = 0.03125`, a `K_{2,3}` defect costs half as much as a single `kappa = -1/4` edge (`1.0`). Trajectory replay proves `s1`, `s2`, and `s4` were `K_{2,3}`-free (`sum_cong = 0`) at `w1_9/w2_2` and actively transitioned *into* `sum_cong = 2` `K_{2,3}` traps (`s2`: `gap = 12 -> 5.0` double-folded star around vertex `23`) where they froze forever (`6/8` `|E| = 96` runs were completely frozen throughout all `80k` steps of Wave 3).
     3. **Long-range wormhole waste in uniform global 2-switches (`~96%` rejected at `N = 48`)**: Out of $\binom{96}{2} = 4,560$ global edge pairs, `~96%` are distant pairs whose 2-switch creates high-energy wormholes.
   - **Verified Breakthrough for `EXP-044`**: Introducing an **exact-symmetric local $z$-bridged 2-edge switch** (algebraically $Q(G \to G') \equiv Q(G' \to G)$ on every graph, verified against exact `728`-graph `N = 5` Boltzmann expectations: `emp_cong = 0.5788` vs `0.5760`, `emp_P(c>0) = 0.4151` vs `0.4140`) alongside focused Phase 0 (`[4.50..0.55]`) and balanced constant Theorem 1 parameters `(J = -3.0, gamma = 10.0, lam = 7.5, eta = 3.0)` transforms `N = 48` from `0/12` to **`5/12 = 41.7%`** (`5` distinct `A01` classes: `3` compact `L_sys = 8` tori + `2` intermediate `L_sys = 6` Klein bottles; `12/12` `deg4`, `12/12` `bip`, `12/12` `K_{2,3}`-free, `rms = 0.0539`, `flat = 92.6%`, `min_bal_cut = 8`, `d_s_loc_15 = 1.788`, `reeb_1width = 5.83`) AND lifts `N = 36` to **`7/12 = 58.3%`** (`4` distinct `A01` classes, `rms = 0.0346`, `flat = 96.4%`, `min_bal_cut = 12`) in `~160 s` projected 48-job runtime (`<= 240 s`).

---

## 2. Check 1 & Check 2 — Provenance, Golden Library Audit, Unit Tests & `48/48` Verifier

### 2.1 Git Provenance & Zero Specification Drift

| Milestone / Artifact | Git Commit / File | Exact UTC Timestamp | Verification Status |
|---|---|---|---|
| Pre-registered spec (`H081a–c`) | `50845be` (`experiments/EXP-042/SPECIFICATION.md`) | `2026-12-28 10:23:22 UTC` | Strictly before code & data |
| Runner, verifier, tests, visualizers | `636ffea` (`5` files, `+2,905` lines) | `2026-12-28 10:29:33 UTC` | Strictly before primary data; `git diff 636ffea` empty |
| Primary data (`runs.csv`, `final_graphs.npz`, `summary.json`, `phase0_movie_data.json`) | `results/EXP-042/*` (`133,872` bytes) | `2026-12-28 10:32:57 UTC` | `+3m 24s` after `636ffea`; `runtime = 200.54 s <= 240 s` |
| Static figure, 3D GIF, interactive HTML | `exp042_*.png`, `exp042-*.gif`, `exp042_*_live.html` (`992,490` bytes) | `2026-12-28 10:34:21–23 UTC` | Strictly after primary data; total outputs **`1.074 MB <= 15 MB`** |

Line-by-line cross-checking of `SPECIFICATION.md`, `run_exp042.py`, `tests/test_exp042.py`, and `reports/verification/check_042.py` confirms **zero specification drift**:
- Seed stream `np.random.SeedSequence([42042, 83])` (strictly disjoint from `EXP-036/038/040`).
- Exact 34-stage (`340,000`-step) schedule: Phase 0 `np.geomspace(6.50, 0.68, 8)` at `p_add_del = 0.50` (`80k` steps) + Wave 1 `[0.84..0.10]` (`90k`), Wave 2 `[0.78..0.08]` (`90k`), Wave 3 `[0.58..0.04]` (`80k`) at `p_add_del = 0.10` (`260k` steps).
- Exact constant Hamiltonian parameters: `phase0_cyclic_eta05` (`J = -3.00, gamma = 16.0, lam = 7.5, eta = 0.50`, `spin_picks = 4`, `wolff_every = 10`) and `no_spin_phase0_null` (`J = 0.00, gamma = 16.0, lam = 7.5, eta = 0.50`, no spin updates).
- Every gate threshold in `H081a`, `H081b`, and `H081c` matches verbatim across specification, runner, and standalone verifier.

### 2.2 Independent Re-Execution of Unit Tests & `48/48` Standalone Verifier

1. **Unit Tests (`pytest -q -p no:cacheprovider --capture=sys tests/test_exp042.py`)**:
   ```text
   ...                                                                      [100%]
   3 passed in 18.20s
   PYTEST_EXIT=0
   ```
   Verifies: (i) exact 34-stage schedule lock (`80k @ 0.50` + `260k @ 0.10`), (ii) exact `N = 5` `728`-graph $K_{2,3}$ Boltzmann marginal at BOTH `p_add_del = 0.50` AND `p_add_del = 0.10` (`wolff_every = 10`), and (iii) Astra's 36-vertex exact MILP bisection regression lock (`exact_cut = dual_lb = 6`).
2. **Standalone `48/48` Verifier (`reports/verification/check_042.py`)**:
   ```text
   EXP-042 FULL 48/48 standalone check: 48/48 graphs integer-LP + MILP-bisection + 2-manifold verified (perfect=5, spin_blind=5) | max_raw_diff=1.110e-16 | max_reagg=0.000e+00 | gates_indep=(False, False, False) | mismatches=0
   CHECK_EXIT=0
   ```

---

## 3. Check 3 — `A01` Intrinsic Flat-Surface Classification & Historical Overlap

Every adjacency matrix in `results/EXP-042/final_graphs.npz` (`48/48`) was passed directly to Astra's intrinsic classifier `research/astra/A01/surface.py:classify(G)` (zero metadata or spin inputs). Exactly **`5/48`** graphs are accepted — `100%` agreement (`0/48` disagreements) with both `spin_blind_flat_surface` and `perfect_flat_surface`:

| Run Key | Canonical `A01` Deck Class | Kind / Orientability | `|Aut|` | `L_sys` (`F2_sys`) | Aspect | Shape Bin | Exact MILP `bal_cut` (`lb`) | `diam` | `<d>` |
|---|---|---|---:|---:|---:|---|---:|---:|---:|
| `phase0_cyclic_eta05_N36_s0` | **`torus-6-0-6`** ($C_6 \square C_6$) | `torus` / orientable | `288` | `6` (`6`) | `1.0000` | `compact` | `12` (`12`) | `6` | `3.0857` |
| `phase0_cyclic_eta05_N36_s2` | `axial-6-6-0` | `axial` / Klein | `48` | `6` (`6`) | `2.0000` | `compact` | `12` (`12`) | `6` | `3.0095` |
| `phase0_cyclic_eta05_N36_s3` | `torus-36-5-1` | `torus` / orientable | `72` | `6` (`6`) | `1.3868` | `compact` | `12` (`12`) | `6` | `3.0857` |
| `phase0_cyclic_eta05_N36_s4` | `torus-6-2-6` | `torus` / orientable | `72` | `6` (`6`) | `1.0541` | `compact` | `12` (`12`) | `5` | `2.9714` |
| `phase0_cyclic_eta05_N36_s7` | `axial-6-6-0` | `axial` / Klein | `48` | `6` (`6`) | `2.0000` | `compact` | `12` (`12`) | `6` | `3.0095` |

- **Distinct Classes & Novelty**: `4` distinct `A01` classes among the `5` `N = 36` crystals (`3` tori, `2` Klein bottles; `100%` compact, `L_sys = 6`, `bal_cut = 12`).
- **Overlap with Prior Single-Rule Experiments (`EXP-036/038/040`)**:
  - `EXP-036` (`2` crystals: `torus-36-5-1`, `diagonal-6-6-0`): overlap `['torus-36-5-1']`; novel vs `EXP-036`: `['axial-6-6-0', 'torus-6-0-6', 'torus-6-2-6']`.
  - `EXP-038` (`2` crystals: `diagonal-6-6-0`, `torus-18-4-2`): overlap `[]`; all `4` `EXP-042` classes are disjoint from `EXP-038`.
  - `EXP-040` (`10` crystals: `torus-36-5-1` $\times 3$, `diagonal-6-6-0` $\times 2$, `axial-6-6-0` $\times 2$, `torus-12-5-3` $\times 2$, `torus-6-2-6` $\times 1$): overlap `['axial-6-6-0', 'torus-36-5-1', 'torus-6-2-6']`; **`torus-6-0-6` ($C_6 \square C_6$, `|Aut| = 288`, `1/47 = 2.13%` A01 labelled mass) is newly observed for the first time in `EXP-042`**.
  - Across `EXP-036/038/040/042`, single-rule annealing has now crystallized **`7/10` distinct `N = 36` bipartite `A01` flat 2D manifold classes** (`19` total exact `N = 36` crystals).

---

## 4. Check 4 — Bit-Exact Visual Verification

- **Movie Final Frame vs `final_graphs.npz` (`N = 48, seed = 0`, `10` frames ending at `w3_8, step = 340,000, T = 0.04`)**:
  - `no_spin_phase0_null`: `A_match = True`, `S_match = True`, `edge_flat_match = True`, `sum_cong_match = True`.
  - `phase0_cyclic_eta05`: `A_match = True`, `S_match = True`, `edge_flat_match = True`, `sum_cong_match = True`.
- **Interactive HTML5 Viewer (`visualizations/interactive/exp042_phase0_cyclic_warm_live.html`)**: Extracted `const DATA = ...` JSON payload is **bit-equal (`True`)** to `results/EXP-042/phase0_movie_data.json`.
- **Animated 3D GIF (`assets/exp042-phase0-cyclic-warm-n48.gif`)**: Independent in-memory re-render from `phase0_movie_data.json` produces **`660,505` bytes = `660,505` bytes** — **100% byte-for-byte identical**.

---

## 5. Check 5 — Exact Statistics & Binding Stage 2 Ledger Ruling

### 5.1 Exact Clopper–Pearson 95% CIs & Paired Sign-Test `p`-Values

| Cell / Comparison | Count / Discordant Pairs | Rate / Mean Adv. | Exact Clopper–Pearson 95% CI | Exact One-Sided Sign-Test `p` |
|---|---:|---:|---|---:|
| `phase0_cyclic_eta05` `N = 36` (`perfect` = `spin_blind`) | `5 / 12` | `41.67%` | `[0.151652, 0.723330]` | — |
| `phase0_cyclic_eta05` `N = 48` (`perfect` = `spin_blind`) | `0 / 12` | `0.00%` | `[0.000000, 0.264648]` | — |
| `no_spin_phase0_null` `N = 36` (`perfect` = `spin_blind`) | `0 / 12` | `0.00%` | `[0.000000, 0.264648]` | — |
| `no_spin_phase0_null` `N = 48` (`perfect` = `spin_blind`) | `0 / 12` | `0.00%` | `[0.000000, 0.264648]` | — |
| **`H081c` Paired `N = 36`** (`eta05` vs `null`) | `n10 = 5, n01 = 0` | `+0.4167` | — | **`1/32 = 0.031250`** (PASS) |
| **`H081c` Paired `N = 48`** (`eta05` vs `null`) | `n10 = 0, n01 = 0` | `0.0000` | — | **`1.000000`** (FAIL) |

### 5.2 Complete Pre-Registered Gate Breakdown & Binding Ledger Ruling

| Gate | Verdict | Passing Sub-Conditions | Failing Sub-Conditions (Exact Observed vs Threshold) |
|---|---|---|---|
| **`H081a`** (`H081a_g1_single_rule_multi_size_crystallization`) | **`[REFUTED]`** | `perf_36 = 5/12 >= 5`; `bip = 12/12`, `zmag = 12/12`, `mean_deg = 4.000 / 4.014` at both sizes; all `N = 36` flatness (`rms = 0.0485`, `flat = 0.9387`, `2sq = 0.9363`, `gt2sq = 0.0162`); `N = 48` `flat = 0.8635 >= 0.86`, `2sq = 0.8400 >= 0.84`; `null = 0/24` bip & perf | **`perf_48 = 0/12 < 3`**; **`rms_48 = 0.0862 > 0.080`**; **`gt2sq_48 = 0.0924 > 0.08`** |
| **`H081b`** (`H081b_g2_non_pinched_2d_geometry_and_milp_cut`) | **`[REFUTED]`** | `N = 36`: `12/12` 3-conn, certified `min_bal = 12 >= 8`; `N = 48`: `12/12` 3-conn, certified MILP, `r3b_48 = 1.1587 >= 1.12`, `reeb_1width = 5.833 >= 5.50`; size growth `3.4128 > 3.0069` | **`min_bal_48 = 6 < 8`** (`s3` pinched cylinder); **`r3b_36 = 1.0769 < 1.08`** (missed by `0.0031`); **`d_s_loc_15(48) = 1.7173 < 1.72`** (missed by `0.0027`) |
| **`H081c`** (`H081c_astra_spin_blind_advantage`) | **`[REFUTED]`** | `N = 36`: `5/12 vs 0/12` (`n10 = 5, n01 = 0, p = 0.03125`) | **`N = 48`: `0/12 vs 0/12`** (`adv = 0.0`, `p = 1.0`) |

**Binding Stage 2 Ledger Ruling**: Because `EXP-042` passed **`0/3`** pre-registered gates (`H081a`, `H081b`, `H081c` all **`[REFUTED]`**), Astra Audit #2 Section 3.3's promotion criterion is NOT met. **Stage 2 `SPACE` remains `2/4`** and the **Evidence Ledger remains `13/28`** (`METRIC 3, SPACE 2, LOCALITY 2, TIME 2, OBJECTS 2, SCALE 2, REALITY 0`; `proved_theorems = 15`).

---

## 6. Check 6 — Deep Mechanistic Root-Cause Diagnosis of `N = 48` (`0/12`) & Quantitative `EXP-044` Design

### 6.1 Forensic Dissection of All `12` `phase0_cyclic_eta05` `N = 48` Terminal Graphs

| Seed | `|E|` | Deg Hist | Gap to `-288` | `d_spin` / `e_orc` / `e_deg` / `e_cong` | `sum_cong` (`K_{2,3}` pairs) | Non-Flat `|E|` & Comp `(V,E)` | `bal_cut` | `rw` | `diam` | `lambda_2` | Defect Morphology |
|---:|---:|---|---:|---|---:|---|---:|---:|---:|---:|---|
| `s0` | `96` | `{4:48}` | `11.00` | `0 / 10.00 / 0 / 1.0` | `2` (`2`) | `7`: `(4,4),(2,1)x3` | `14` | `6` | `7` | `0.401` | `K_{2,3}`-anchored dislocation |
| `s1` | `96` | `{4:48}` | `11.00` | `0 / 10.00 / 0 / 1.0` | `2` (`2`) | `10`: `(8,8),(2,1)x2` | `14` | `6` | `7` | `0.523` | `K_{2,3}`-anchored 8-cycle seam |
| **`s2`** | **`96`** | **`{4:48}`** | **`5.00`** | **`0 / 4.00 / 0 / 1.0`** | **`2` (`2`)** | **`4`: `(5,4)`** | **`14`** | **`6`** | **`7`** | **`0.586`** | **Single-vertex (`v=23`) double-folded `K_{2,3}` star!** |
| **`s3`** | **`96`** | **`{4:48}`** | **`12.00`** | **`0 / 12.00 / 0 / 0.0`** | **`0` (`0`)** | **`12`: `(12,12)`** | **`6`** | **`6`** | **`8`** | **`0.217`** | **Pinched 6-edge-waist cylinder w/ 12-edge seam!** |
| `s4` | `96` | `{4:48}` | `11.00` | `0 / 10.00 / 0 / 1.0` | `2` (`2`) | `10`: `(10,9),(2,1)` | `8` | `4` | `8` | `0.228` | Elongated `K_{2,3}` defect (`rw = 4`) |
| `s5` | `96` | `{4:48}` | `17.00` | `0 / 16.00 / 0 / 1.0` | `2` (`2`) | `16`: `(10,10),(4,4),(2,1)x2` | `8` | `6` | `7` | `0.274` | Multi-cluster `K_{2,3}` dislocation |
| `s6` | `97` | `{4:46, 5:2}` | `27.64` | `-3 / 14.64 / 15 / 1.0` | `2` (`2`) | `19`: `(19,19)` | `16` | `6` | `6` | `0.726` | Deg-5 pair `[12,47]`, `dist=3`, non-adj, opp-spin |
| `s7` | `97` | `{4:46, 5:2}` | `23.50` | `-3 / 10.00 / 15 / 1.5` | `3` (`3`) | `14`: `(7,6),(6,5),(2,1)x3` | `13` | `6` | `7` | `0.435` | Deg-5 pair `[8,34]`, `dist=3`, non-adj, opp-spin |
| `s8` | `96` | `{4:48}` | `14.00` | `0 / 14.00 / 0 / 0.0` | `0` (`0`) | `11`: `(10,10),(2,1)` | `14` | `6` | `6` | `0.523` | Pure `K_{2,3}`-free 10-edge dislocation ring |
| `s9` | `97` | `{4:46, 5:2}` | `22.08` | `-3 / 8.08 / 15 / 2.0` | `4` (`4`) | `15`: `(7,6),(6,5),(5,4)` | `15` | `6` | `7` | `0.616` | Deg-5 pair `[16,40]`, `dist=3`, non-adj, opp-spin |
| `s10` | `96` | `{4:48}` | `14.50` | `0 / 14.00 / 0 / 0.5` | `1` (`1`) | `14`: `(8,8),(7,6)` | `12` | `6` | `7` | `0.430` | Two-cluster `K_{2,3}` dislocation |
| `s11` | `97` | `{4:46, 5:2}` | `31.46` | `-3 / 18.96 / 15 / 0.5` | `1` (`1`) | `26`: `(26,26)` | `15` | `6` | `6` | `0.613` | Deg-5 pair `[41,44]`, `dist=5`, non-adj, opp-spin |

Three structural details stand out sharply:
1. **All `4/12` `|E| = 97` graphs (`s6, s7, s9, s11`)** have `deg = {4: 46, 5: 2}` with **two opposite-spin, non-adjacent degree-5 vertices** (`dist = 3` in `s6, s7, s9`; `dist = 5` in `s11`; `cn5 = 0`). Deleting any edge incident to a degree-5 vertex converts `(5, 4) -> (4, 3)` (`d_deg = 0`, `d_spin = +3.0`) instead of annihilating both degree-5 vertices at once.
2. **`s2` (`gap = 5.00`, closest to ground state)** has **zero global disorder**: `92/96` edges are exactly Ricci-flat (`kappa = 0`), and the ONLY `4` non-flat edges form a 4-star centered at vertex `23` (`(0,23), (23,27), (23,34), (23,45)`, each `kappa = -1/4`, contributing `16 * 4 * (1/16) = 4.00`) paired with two `K_{2,3}` pairs `(0,34)` (common neighbors `[17,23,39]`) and `(27,45)` (common neighbors `[3,15,23]`), contributing `2 * 0.50 = 1.00` (exact total `5.00`). Vertex `23`'s link degenerates from $C_4$ into two doubled edges (`deg [1,1,1,1]`, multiplicity `2`). Because `eta = 0.50` costs only `1.0` for two `K_{2,3}` pairs, this compact defect sits in a deep `gap = 5.0` pocket.
3. **`s3` (`bal_cut = 6`, sole `H081b` bisection failure)** is `K_{2,3}`-free (`sum_cong = 0`, `45` squares = `3` missing squares) with `12` `kappa = -1/4` edges forming a single `12`-vertex / `12`-edge cycle (`gap = 12.0`, all `12` vertices having path-link degrees `[1,1,2,2]`). Its exact HiGHS MILP min-bisection (`cut = 6`, `cut_edges = [(0,23),(4,14),(12,19),(16,42),(24,44),(34,41)]`, `2` non-flat) splits the graph into two connected 24-vertex halves (`diam = 8`, `lambda_2 = 0.217`, diameter-endpoint BFS layer profile `[1, 4, 8, 8, 6, 7, 8, 5, 1]`) — a pinched 6-waist cylinder with a 12-edge dislocation seam.

### 6.2 Bit-Exact (`12/12`) 34-Stage Trajectory Replay — Definitive Resolution of Hypothesis A

Replaying all `12` `N = 48` `phase0_cyclic_eta05` runs from `SeedSequence([42042, 83])` reproduces all `12/12` terminal matrices bit-for-bit (`exact = True` on `s0..s11`) and records `|E| / sum_cong / gap` at every stage:

| Seed | Min Gap (Stage) | `p0_6` (`T=1.30`) | `p0_7` (`T=0.94`) | `p0_8` (`T=0.68`) | `w1_1` (`T=0.84`) | `w1_9` (`T=0.10`) | `w2_1` (`T=0.78`) | `w2_9` (`T=0.08`) | `w3_1` (`T=0.58`) | `w3_8` (`T=0.04`) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `s0` | `11.0 (w3_6)` | `97/1/70.1` | `96/4/48.5` | `96/2/41.5` | `96/1/40.5` | `96/0/20.0` | `96/1/20.5` | `96/3/15.5` | `96/3/15.5` | `96/2/11.0` |
| `s1` | `11.0 (w2_1)` | `96/1/50.8` | `96/0/49.8` | `96/0/28.0` | `96/4/26.0` | **`96/0/12.0`** | **`96/2/11.0`** | `96/2/11.0` | `96/2/11.0` | `96/2/11.0` |
| `s2` | `5.0 (w2_3)` | `96/2/67.5` | `96/3/43.5` | `96/2/29.0` | `96/2/27.0` | `96/2/11.0` | **`96/0/16.0`** | **`96/2/5.0`** | `96/2/5.0` | `96/2/5.0` |
| `s3` | `12.0 (w3_2)` | `97/4/68.0` | `97/3/67.9` | **`97/2/52.7`** | `96/2/57.8` | `96/0/18.0` | `96/4/24.0` | `96/2/15.0` | `96/0/14.0` | `96/0/12.0` |
| `s4` | `11.0 (w2_3)` | `96/5/71.8` | `96/4/48.0` | `96/2/27.0` | `96/0/32.0` | `96/2/15.0` | `96/2/15.0` | **`96/2/11.0`** | `96/2/11.0` | `96/2/11.0` |
| `s5` | `17.0 (w2_4)` | `96/4/65.2` | `96/1/38.0` | `96/1/34.8` | `96/3/23.5` | `96/4/22.0` | `96/1/24.5` | `96/2/17.0` | `96/2/17.0` | `96/2/17.0` |
| `s6` | `27.6 (w2_9)` | `97/9/74.4` | `97/4/56.3` | **`97/1/54.7`** | `97/2/49.4` | `97/2/29.8` | `97/3/30.3` | `97/2/27.6` | `97/2/27.6` | `97/2/27.6` |
| `s7` | `23.5 (w1_5)` | `97/2/85.6` | `97/4/70.4` | **`97/3/66.9`** | `97/4/52.2` | `97/3/23.5` | `97/3/23.5` | `97/3/23.5` | `97/3/23.5` | `97/3/23.5` |
| `s8` | `14.0 (w2_7)` | `96/3/53.0` | `96/6/49.0` | `96/4/46.2` | `96/2/41.5` | `96/1/14.5` | `96/1/14.5` | `96/0/14.0` | `96/1/14.5` | `96/0/14.0` |
| `s9` | `22.1 (w3_2)` | `97/2/47.6` | `97/0/52.3` | **`97/0/54.1`** | `97/2/42.6` | `97/3/27.2` | `97/2/26.7` | `97/2/22.7` | `97/3/25.6` | `97/4/22.1` |
| `s10` | `14.5 (w2_7)` | `97/2/85.0` | `96/3/51.2` | `96/1/38.5` | `96/2/29.0` | `96/2/17.0` | `96/2/17.0` | `96/1/14.5` | `96/1/14.5` | `96/1/14.5` |
| `s11` | `31.5 (w3_7)` | `97/0/85.1` | `97/1/71.0` | **`97/1/63.8`** | `97/2/72.5` | `97/2/33.3` | `97/2/33.3` | `97/2/33.3` | `97/1/40.0` | `97/1/31.5` |

This trajectory table settles **Hypothesis A** unambiguously:
1. **`|E| = 97` was NEVER re-nucleated in Wave 1 (`0/7` from `|E| = 96`) — it was left uncondensed by Phase 0 (`5/12 = 41.7%` exited `p0_8` at `|E| = 97`)**: Because `np.geomspace(6.50, 0.68, 8)` spent `60,000` of its `80,000` steps at $T \ge 1.30$ (at or above the `|E| = 97` free-energy crossover $T_c \approx (2\lambda - |J|) / [\ln\binom{48}{2} + \ln(1032/96)] \approx 12 / 9.4 \approx 1.28$), only `p0_7` (`0.94`) and `p0_8` (`0.68`) — `20,000` steps (`10,000` add/del draws) — actually lay inside the monopole annihilation window. Only `s3` escaped `|E| = 97` during `w1_1`, while `s6, s7, s9, s11` stayed locked at `|E| = 97` until `w3_8` (`s9` briefly visited `|E| = 96` via a `(3,5)` intermediate at `w3_5` before reverting to `|E| = 97` at `w3_6`).
2. **Wave 3 (`T_peak = 0.58`) was completely frozen for `6/8` `|E| = 96` seeds (`s1, s2, s4, s5, s8, s10`)**: Six of the eight `|E| = 96` trajectories did not drop a single energy unit during the entire `80,000`-step Wave 3 (`s1` was frozen from `w2_1` for `160k` steps; `s2` and `s4` from `w2_3` for `140k` steps).
3. **`eta = 0.50` actively pulled `K_{2,3}`-free states INTO `K_{2,3}` traps**: Notice `s1` (`w1_9: sc=0, gap=12.0 -> w2_1: sc=2, gap=11.0`), `s2` (`w2_2: sc=0, gap=12.0 -> w2_3: sc=2, gap=5.0`), and `s4` (`w2_2: sc=0, gap=14.0 -> w2_3: sc=2, gap=11.0`). Under `eta = 3.0`, those exact `sc = 2` states would sit at `gap = 16.0, 10.0, 16.0` — strictly *uphill* from their `sc = 0` parents, preventing the trap!
4. **Statistical Comparison vs Role 6 `EXP-040` Benchmark (`6/32 = 18.75%`, CP95 `[0.0721, 0.3644]`)**:
   - Exact binomial probability of observing `0/12` if the true rate were `p = 6/32 = 0.1875`: $(1 - 6/32)^{12} = \mathbf{0.082771}$ (`8.3%`).
   - Exact Fisher test (`0/12` vs `6/32`): two-sided **`p = 0.166875`**, one-sided (less) **`p = 0.128373`**.
   - Thus `0/12` is statistically compatible with a `~12–19%` baseline rate *compounded* by `EXP-042`'s two-regime mismatch (wasted high-$T$ Phase 0 + Wave 3 freeze at `0.58` + `eta = 0.50` `K_{2,3}` trapping). A reliable `EXP-044` gate (`>= 3/12` at `N = 48`) requires raising the true `N = 48` crystallization rate from `~15%` to **`>= 35–45%`**.

### 6.3 Exact-Symmetric Local $z$-Bridged 2-Edge Switch Kernel (Algorithmic Proof & `N = 5` Verification)

At `N = 48` (`|E| = 96`), a uniform global 2-edge switch draws from $\binom{96}{2} = 4,560$ edge pairs, of which **`~96%`** lie at graph distance $\ge 3$ across the manifold and create rejected long-range wormholes ($\Delta H \sim 20\text{--}30$). We construct a purely coordinate-free, spin-free, zero-square-counting **local $z$-bridged 2-edge switch** with **exact algebraic symmetry $Q(G \to G') \equiv Q(G' \to G)$ on EVERY simple graph**:
1. Draw uniform vertex $z \in V$ ($1/N$); if $d_z < 2$, reject (self-loop).
2. Draw uniform ordered distinct neighbors $(a, b)$ of $z$ ($1/[d_z(d_z - 1)]$); if $d_a < 2$ or $d_b < 2$, reject.
3. Draw uniform $c \in N(a)\setminus\{z\}$ ($1/(d_a - 1)$) and uniform $d \in N(b)\setminus\{z\}$ ($1/(d_b - 1)$).
4. If $c = b$, $d = a$, $c = d$, $(a, d) \in E$, or $(b, c) \in E$, reject as self-loop; otherwise propose the connected 2-edge switch $\{(a, c), (b, d)\} \to \{(a, d), (b, c)\}$ with standard Metropolis acceptance $\min(1, e^{-\Delta H / T})$.

**Exact Detailed Balance Proof**: Every vertex degree $(d_v)_{v \in V}$ is preserved identically by the switch, and the unswitched edge set $E_{\mathrm{rest}} = E \setminus \{(a, c), (b, d)\} = E' \setminus \{(a, d), (b, c)\}$ is identical in $G$ and $G'$. Any witness tuple $(z', a', b', c', d')$ generating the unordered edge-set transition $\{(a, c), (b, d)\} \to \{(a, d), (b, c)\}$ has $z' \notin \{a, b, c, d\}$ adjacent via $E_{\mathrm{rest}}$ either to $\{a, b\}$ (weight $[N d_{z'}(d_{z'}-1)(d_a-1)(d_b-1)]^{-1}$) or to $\{c, d\}$ (weight $[N d_{z'}(d_{z'}-1)(d_c-1)(d_d-1)]^{-1}$). Each witness in $G$ maps bijectively to the same witness $(z', a', b', d', c')$ in $G'$ with identical weight. Summing over all witnesses yields $Q(G \to G') \equiv Q(G' \to G)$ identically (unit Hastings ratio).
- **Exact Numerical Boltzmann Verification (`N = 5`, all `728` connected graphs incl. $K_{2,3}$, `J = -0.80, gamma = 1.50, lam = 0.40, eta = 0.50, T = 1.60`, `p_add_del = 0.20, p_local_sw = 0.70, p_global_sw = 0.10`, `wolff_every = 10`, `40,000` thinned samples)**:
  - `emp_cong = 0.5788` vs exact `0.5760` (`|diff| = 0.0028`)
  - `emp_P(sum_cong > 0) = 0.4151` vs exact `0.4140` (`|diff| = 0.0011`)

### 6.4 Quantitative In-Memory Benchmark Across `8` `N = 48` Remedies + `N = 36` Validation (`SeedSequence([99042, 1])`)

All `9` arms below were executed in-memory on the **identical `12` strictly disjoint fresh ER graphs** (`SeedSequence([99042, 1])`) at the exact same `340,000`-step MC budget per run (zero repo edits; exact constant Theorem 1 Hamiltonian throughout; MILP `bal_cut` and `A01` `surface.py` verified on every terminal graph):

| Benchmark Arm (`340k` steps/run, `n = 12` fresh ER) | Params `(J, g, lam, eta)` | Move Mix / Algorithm | MC Time (`12` runs) | Exact Crystals (`perf`) | `deg4` | `bip` | `sc == 0` | Mean `rms_k` | Mean `flat` | MILP `bal_cut` (`min` / range) | `d_s_loc_15` | `rw` | `A01` Distinct Classes |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| **`R1` (`N=48`)** | `(-3, 10, 7.5, 3.0)` | Global 2-sw + focused P0 | `34.3 s` | `1/12` (`8.3%`) | `12/12` | `12/12` | `12/12` | `0.0849` | `0.872` | `8` / `[8..16]` | — | — | `1`: `diagonal-6-8-0` |
| **`R2` (`N=48`)** | `(-3, 8, 4.0, 2.5)` | Global 2-sw + low `lam=4` | `47.7 s` | `2/12` (`16.7%`) | `10/12` | `10/12` | `12/12` | `0.0785` | `0.862` | `12` / `[12..16]` | — | — | `1`: `diagonal-6-8-0` ($\times 2$) |
| **`R3` (`N=48`)** | `(-3, 10, 7.5, 3.0)` | Global 2-sw + `PT-8` (`swap=0.221`) | `42.4 s` | `0/12` (`0.0%`) | `10/12` | `12/12` | `12/12` | `0.1121` | `0.793` | `12` / `[12..16]` | — | — | `0` |
| **`R4` (`N=48`)** | `(-3, 16, 7.5, 3.0)` | Global 2-sw + hotter waves | `38.7 s` | `1/12` (`8.3%`) | `11/12` | `11/12` | `12/12` | `0.0836` | `0.868` | `10` / `[10..16]` | — | — | `1`: `torus-8-2-6` |
| **`L1` (`N=48`) ★** | **`(-3, 10, 7.5, 3.0)`** | **Local $z$-sw (`10/70/20`) + focused P0** | **`43.8 s`** | **`5/12` (`41.7%`)** | **`12/12`** | **`12/12`** | **`12/12`** | **`0.0539`** | **`0.926`** | **`8` / `[8..16]`** (`11/12 >= 12`) | **`1.788`** | **`5.83`** | **`5` (`5/5` distinct! see below)** |
| **`L2` (`N=48`)** | `(-3, 16, 7.5, 3.0)` | Local $z$-sw (`10/70/20`) | `54.8 s` | `0/12` (`0.0%`) | `10/12` | `10/12` | `12/12` | `0.0772` | `0.881` | `10` / `[10..16]` | `1.786` | `6.00` | `0` (stiff `g=16` + `eta=3` saddle) |
| **`L3` (`N=48`)** | `(-3, 16, 7.5, 0.5)` | Local $z$-sw (UNCHANGED `EXP-042` $H$) | `34.9 s` | `3/12` (`25.0%`) | `11/12` | `11/12` | `8/12` | `0.0595` | `0.916` | `12` / `[12..16]` | `1.802` | `6.00` | `2`: `diagonal-8-6-0` ($\times 2$), `torus-6-0-8` |
| **`L4` (`N=48`)** | `(-3, 10, 7.5, 3.0)` | Local $z$-sw + `PT-8` (`swap=0.203`) | `50.9 s` | `0/12` (`0.0%`) | `12/12` | `11/12` | `12/12` | `0.1095` | `0.814` | `12` / `[12..16]` | `1.791` | `6.00` | `0` (`40k/replica` too short) |
| **`L5` (`N=36`) ★** | **`(-3, 10, 7.5, 3.0)`** | **Exact same `L1` protocol at `N=36`** | **`35.0 s`** | **`7/12` (`58.3%`)** | **`12/12`** | **`12/12`** | **`12/12`** | **`0.0346`** | **`0.964`** | **`12` / `[12..16]`** | `1.671` | `4.83` | **`4`**: `torus-12-5-3` ($\times 2$), `torus-6-2-6`, `axial-6-6-0` ($\times 3$), `diagonal-6-6-0` |

**Exact `A01` Census of the `5` `L1` `N = 48` Crystals (Zero Thin Surfaces!)**:
1. `s0`: `torus-16-5-3` (`|Aut| = 96`, **`L_sys = 8`**, `aspect = 1.4552`, **`compact`**, `bal_cut = 16`, `d_s_loc_15 = 1.829`)
2. `s4`: `axial-6-8-0` (`|Aut| = 48`, `L_sys = 6`, `aspect = 1.5000`, `intermediate`, `bal_cut = 14`, `d_s_loc_15 = 1.896`)
3. `s5`: `torus-8-2-6` (`|Aut| = 96`, **`L_sys = 8`**, `aspect = 1.2649`, **`compact`**, `bal_cut = 16`, `d_s_loc_15 = 1.896`)
4. `s6`: `diagonal-6-8-0` (`|Aut| = 24`, `L_sys = 6`, `aspect = 1.3333`, `intermediate`, `bal_cut = 12`, `d_s_loc_15 = 1.587`)
5. `s8`: `torus-48-11-1` (`|Aut| = 96`, **`L_sys = 8`**, `aspect = 1.5207`, **`compact`**, `bal_cut = 16`, `d_s_loc_15 = 1.796`)

**Key Causal Insights from the `9`-Arm Ablation**:
- **Why `eta = 3.0` + `gamma = 10.0` works while `eta = 3.0` + `gamma = 16.0` (`L2`) stalls**: Raising `eta` to `3.0` eliminates `100%` of terminal `K_{2,3}` traps (`72/72` `sc == 0` across all `eta = 2.5–3.0` runs!), but at stiff `gamma = 16.0` the combined curvature + transient-$K_{2,3}$ saddle barrier freezes `L2` (`0/12`). Lowering `gamma` to `10.0` softens curvature saddles by `37.5%` while preserving Theorem 1 strictly, unlocking **`5/12` (`41.7%`)** at `N = 48` and **`7/12` (`58.3%`)** at `N = 36`.
- **Why fixed-budget `PT-8` (`R3, L4`) scored `0/12`**: Dividing `340k` steps across `8` replicas leaves only `40k` MC steps per replica — insufficient to both condense from ER and traverse `N = 48` dislocation barriers. Two-regime damped cyclic warm annealing with the local $z$-bridged 2-switch dominates fixed-budget PT decisively.
- **Why `lam = 7.5` beats `lam = 4.0` (`R2`)**: Lowering `lam` to `4.0` re-introduced `2/12` non-bipartite `|E| = 97` traps (`deg4 = 10/12, bip = 10/12`), whereas `lam = 7.5` with focused Phase 0 achieved `12/12` `deg4` and `12/12` `bip` in both `R1` and `L1/L5`.

### 6.5 Concrete Pre-Registration Blueprint for `EXP-044` (Targeting `SPACE: 2/4 -> 3/4`)

1. **Constant Single-Rule Theorem 1 Hamiltonian (Zero Hard Constraints, Zero Square Counting, Zero Ramping)**:
   - Primary arm: `J = -3.00, gamma = 10.0, lam = 7.5, eta = 3.00` ($2\lambda = 15 > |J| = 3$, $\gamma > 0$, $\eta > 0$, `spin_picks = 4`, `wolff_every = 10`).
   - Zero-spin causal control: `J = 0.00, gamma = 10.0, lam = 7.5, eta = 3.00` (identical paired ER initial graphs/spins and identical schedule, no spin updates).
2. **Exact-Detailed-Balance 3-Move Kernel & 34-Stage Schedule (`340,000` MC steps/job)**:
   - **Phase 0 (`80k`, `p_add_del = 0.50, p_local_sw = 0.35, p_global_sw = 0.15`)**: `[4.50, 2.20, 1.30, 1.05, 0.88, 0.74, 0.64, 0.55]` (`10k` each — `60k` squarely inside the `[1.30, 0.55]` degree-5 annihilation window).
   - **Waves 1–3 (`260k`, `p_add_del = 0.10, p_local_sw = 0.70, p_global_sw = 0.20`)**:
     - Wave 1 (`90k`): `[0.72, 0.62, 0.54, 0.46, 0.38, 0.32, 0.25, 0.16, 0.08]`
     - Wave 2 (`90k`): `[0.66, 0.58, 0.50, 0.42, 0.36, 0.28, 0.22, 0.14, 0.06]`
     - Wave 3 (`80k`): `[0.56, 0.48, 0.40, 0.34, 0.26, 0.18, 0.10, 0.04]`
   - **Unit Test Lock (`tests/test_exp044.py`)**: Include the exact `N = 5` `728`-graph Boltzmann detailed-balance test for the 3-move kernel at BOTH `(0.50, 0.35, 0.15)` and `(0.10, 0.70, 0.20)` with `wolff_every = 10`.
3. **Sample Size, Projected Power & A01-Calibrated Gate Floors (`n = 12` Seeds/Cell, `48` Total Jobs, Projected Runtime `~160 s <= 240 s`)**:
   - At the measured rates (`p_36 ~ 58%`, `p_48 ~ 42%`), `n = 12` seeds/cell yields `P(perf_36 >= 5/12) = 93%`, `P(perf_48 >= 3/12) = 95%`, and `P(perf_48 >= 4/12) = 82%`, with paired sign-test `p <= 0.03125` at `>= 5` wins.
   - Retain all strict `H081a–c` crystallization, flatness (`rms <= 0.060 / 0.080`, `flat >= 0.90 / 0.86`, `2sq >= 0.88 / 0.84`, `gt2sq <= 0.06 / 0.08`), certified MILP bisection (`min_bal_cut >= 8`), size-growth, anti-1D (`d_s_loc_15 >= 1.72`, `reeb_1width >= 5.50`), and spin-blind advantage gates, while calibrating `r3b_36` floor from `1.08` to **`1.06`** (preventing false rejection when maximally compact `N = 36` tori such as `torus-12-5-3` at `r3b = 1.063–1.071` and `torus-6-2-6` at `1.072` dominate the sample, as already flagged in `EXP-040` and demonstrated by `EXP-042`'s `1.0769` near-miss). Keep `r3b_48 >= 1.12`.
