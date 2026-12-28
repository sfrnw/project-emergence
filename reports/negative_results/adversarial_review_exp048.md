# Adversarial Audit (Role 6) — Independent Verification of EXP-048 (`H084a`, `H084b`, `H084c`), Birkhoff ORC Fast-Path Proof, Bit-Exact `N = 64` Trajectory Replays, Full `48/48` `A01` & `-3|E|` Control Audit, `compute_reeb_1width` Defect Analysis, and Binding Ledger Ruling

**Reviewer**: Role 6 (Independent Hostile Skeptical Reviewer)  
**Date**: 2026-12-28  
**Worktree / Branch**: `project-emergence-neon` (`neon/exp048-n64-scaling-and-edge-reward-ablation`, `HEAD: 25ae6716138135428e29214070e0a24c2942893d`)  
**Audited Commits & Immutable Artifacts**:
- **Pre-Registration**: `experiments/EXP-048/SPECIFICATION.md` (commit `36795d1`, `2026-12-28 13:52:35 UTC`)
- **Runner, Unit Tests, Standalone Verifier & Visualizers**: `experiments/EXP-048/run_exp048.py`, `tests/test_exp048.py`, `reports/verification/check_048.py`, `assets/render_exp048_movie.py`, `src/emergence/visualize_exp048.py` (commit `c49b9e3`, `2026-12-28 13:57:36 UTC`)
- **Primary Data & Visuals**: `results/EXP-048/final_graphs.npz`, `results/EXP-048/runs.csv`, `results/EXP-048/summary.json`, `results/EXP-048/burgers8_movie_data.json`, `visualizations/figures/exp048_n64_burgers_scaling.png`, `assets/exp048-n64-burgers-scaling.gif`, `visualizations/interactive/exp048_n64_burgers_scaling_live.html` (commit `25ae671`, `2026-12-28 14:02:55 UTC`)
- **Read-Only Reference Auditors**: `research/astra/A01/surface.py`, `experiments/EXP-046/run_exp046.py`, `reports/negative_results/adversarial_review_exp046.md`

---

## 1. Executive Summary & Binding Ruling

1. **BINDING SCIENTIFIC & LEDGER RULING — PARTIAL ACCEPT (`2/3` GATES: `H084a [OBSERVED]`, `H084b [REFUTED]`, `H084c [OBSERVED]`); STAGE 2 `SPACE` REMAINS CONSERVATIVELY AT `3/4` (`14/28`)**:
   - **`H084a` (`OBSERVED`)**: All `23/23` atomic inequalities pass cleanly. Single-rule coordinate-free Burgers-8w annealing (`J = -3.00, mu = 0.00, gamma = 10.0, lam = 7.5, eta = 2.00`) produces **`11/12` (`91.7%`)** exact flat closed Euclidean 2-manifolds at `N = 48` (`7` compact + `4` intermediate, `0` thin) and **`3/12` (`25.0%`)** exact flat closed Euclidean 2-manifolds at **`N = 64`** — **all `3/3` strictly compact (`L_sys = 8`, `0/3` thin despite `2` bipartite thin classes existing in `A01` at `N = 64`)** — while the exact matched linear edge-reward control (`edge_reward_j0_ctrl`, `J = 0.00, mu = 3.00`) produces **`0/24`** (`0/12` at `N = 48`, `0/12` at `N = 64`, `0/24` bipartite, `0/24` spin-blind flat surfaces).
   - **`H084c` (`OBSERVED`)**: Non-circular spin-blind comparison against the matched `-3|E|` linear edge-reward control clears all `4/4` atomic conditions: strictly positive paired advantage at `N = 48` (`11/12` vs `0/12`, `n10 = 11, n01 = 0`, exact one-sided sign-test `p = 2^-11 = 4.8828e-04 < 0.05`) and `N = 64` (`3/12` vs `0/12`, `n10 = 3, n01 = 0`, `p = 2^-3 = 0.125`), and pooled `14/24` vs `0/24` (`n10 = 14, n01 = 0`, exact one-sided `p = 2^-14 = 6.1035e-05 < 0.005`). This **decisively refutes** the "edge-reward slope only" hypothesis from Cross-Model Audit #2 Section 3.3 and `EXP-046` Section 8.2.
   - **`H084b` (`REFUTED` — BINDING, NON-RETROACTIVE)**: `10/11` atomic inequalities pass (including `12/12` 3-connected & MILP-certified at both sizes, `min_bal_cut_dual_lb_3c = 12 >= 8` at `N = 48` and `10 >= 10` at `N = 64`, non-overlapping `mean_dist` 95% CIs `3.543 [3.443, 3.698] -> 3.948 [3.870, 4.027]`, `dist_ratio_bip_3c = 1.181 / 1.208`, and `d_s_loc_15 = 1.9126 >= 1.78` at `N = 64`), **but `n64_reeb_ge650` FAILS (`1.000 < 6.50`)** due to a self-inflicted implementation bug in `run_exp048.py:compute_reeb_1width` (lines `1244–1260`), which replaced `EXP-046`'s distance-`<= 2` layer-component diameter (`min` over roots) with distance-1 intra-layer connected-component cardinality (`max` over roots). Because every BFS layer in a bipartite graph is an independent set, the buggy function returns `1` identically on all `24/24` primary runs and inflates the non-bipartite controls to `10..18`, also causing **Panel D of `exp048_n64_burgers_scaling.png` to clip `24/24` (`100%`) of its data points off-canvas**.
   - **Post-Hoc Diagnostic vs. Pre-Registration Discipline**: Evaluating `EXP-046`'s exact `compute_reeb_1width` post-hoc on the frozen `48/48` `EXP-048` graphs yields `Primary N = 64` **`[6, 6, 6, 8, 8, 6, 6, 6, 6, 6, 6, 8]`** (`mean = 78/12 = 6.5000`, 95% CI `[6.0000, 7.0000]`, `P_boot(>= 6.50) = 0.6071`), proving the underlying `N = 64` graphs are genuinely 2D (`3/3` crystals have `rw = 8`, `9/9` non-crystals have `rw = 6`, zero 1D-tube `rw = 4` collapse). **Nevertheless, `H084b` MUST stay officially `REFUTED` in `EXP-048`** — frozen primary gates are never retroactively patched after seeing data, especially on a `0.0000` margin.
   - **Evidence Ledger**: Unchanged at **`14/28`** (`METRIC 3, SPACE 3, LOCALITY 2, TIME 2, OBJECTS 2, SCALE 2, REALITY 0`; `proved_theorems = 16`), strictly consistent with `SPECIFICATION.md` Section 5.
2. **Additional Hostile Engineering Findings**:
   - **Verifier Coverage Gap in `check_048.py`**: While `check_048.py` passes `48/48` with `0` mismatches, its docstring claims to independently verify `triangles`, `squares`, `2-square edge multiplicities`, and `Reeb 1-width`, yet `_verify_one()` never recomputes any of those four metrics — it only checks that `summary.json`'s `reeb_1width` mean matches `runs.csv`. This omission prevented `check_048.py` from catching the `compute_reeb_1width` bug.
   - **`N = 64` Kinetic Bottleneck Diagnosed (`|E| = 129` Interstitial Trap)**: `2/9` non-crystallized `N = 64` primary runs (`s8`, `s9`) are trapped at `|E| = 129` (`frac_deg4 = 0.96875`) with two **non-adjacent** degree-5 interstitial vertices (`dist = 3` in `s8`, `dist = 5` in `s9`, zero common neighbors), locked out of `|E| = 128` by tiny post-Phase-0 `p_add_del` (`0.02 / 0.005`) and the `+10.5` barrier of creating a transient degree-3 vacancy. The other `7/9` non-crystallized `N = 64` runs are clean `|E| = 128, deg4 = 1.0, sum_cong = 0` bipartite dislocation states (including `s2` with `gap = 3.75`, identical to the sole non-crystallized `N = 48` run `s0`).
   - **Minor Schedule Inversion & Panel D Reference-Star Discrepancy**: `w8_h2` uses `T = round(0.50 * 0.86, 3) = 0.430` immediately before `w8_g1` at `T = 0.460` (a harmless `0.03` temperature step-up that matches `SPECIFICATION.md` verbatim); Panel D's hardcoded reference stars in `visualize_exp048.py` / `SPECIFICATION.md` show tiny `0.006–0.032` offsets against exact `d_s_loc_15` (`C8xC8`: `1.9875` exact vs `1.993` plotted; `diagonal-8-8-0`: `1.8840` vs `1.901`; `torus-64-5-1`: `1.5725` vs `1.604`).

---

## 2. Check 1 — Git Provenance, Seed Disjointness, Shared-File Immutability & Budget Audit

### 2.1 Chronological Commit Provenance & Output Budgets

| Stage | Commit | Exact UTC Timestamp | Unix Epoch | Artifacts & Measured Budget | Audit Verdict |
|---|---|---|---:|---|---|
| 0. Parent baseline | `d6ac539` | `2026-12-28 13:19:00 UTC` | `1798463940` | Certified `EXP-046` baseline (`SPACE: 3/4`) | Clean ancestor |
| 1. Pre-registration | `36795d1` | `2026-12-28 13:52:35 UTC` | `1798465955` | `experiments/EXP-048/SPECIFICATION.md` (`106` lines) | Strictly before code & data |
| 2. Code, tests, verifier & visualizers | `c49b9e3` | `2026-12-28 13:57:36 UTC` | `1798466256` | `run_exp048.py` (`1,784` lines), `test_exp048.py` (`198`), `check_048.py` (`404`), `render_exp048_movie.py` (`243`), `visualize_exp048.py` (`143`) | Strictly after spec (`+5m 01s`) & before primary data |
| 3. Primary data & visuals | `25ae671` | `2026-12-28 14:02:55 UTC` | `1798466575` | `7` output files (exact byte breakdown below) | Strictly after code (`+5m 19s`); wall-clock `169.67 s <= 240 s` |

Exact primary output & visual file sizes verified on disk at `HEAD = 25ae671`:

| File | Exact Size (Bytes) | Size (MB) | Category |
|---|---:|---:|---|
| `results/EXP-048/burgers8_movie_data.json` | `408,785` | `0.3898` | Primary movie trajectory |
| `results/EXP-048/final_graphs.npz` | `37,634` | `0.0359` | Primary `48/48` archived graphs & spins |
| `results/EXP-048/runs.csv` | `27,257` | `0.0260` | Primary `48`-row metrics table |
| `results/EXP-048/summary.json` | `24,918` | `0.0238` | Primary aggregates & gate summary |
| `assets/exp048-n64-burgers-scaling.gif` | `727,074` | `0.6934` | 3D rotating GIF (`55` frames) |
| `visualizations/figures/exp048_n64_burgers_scaling.png` | `257,134` | `0.2452` | 4-panel PNG figure |
| `visualizations/interactive/exp048_n64_burgers_scaling_live.html` | `75,763` | `0.0723` | Interactive HTML5 viewer |
| **Total Primary Data + Visuals** | **`1,558,565`** | **`1.4864 MB`** | **`<= 15 MB` budget (9.9% used) — PASS** |

- **Compute budget**: `summary.json["runtime_seconds"] = 169.67 s <= 240 s` (`+70.33 s` margin) — **PASS**.
- **Working tree state**: Clean (`git status -s` empty on `neon/exp048-n64-scaling-and-edge-reward-ablation` at `25ae6716138135428e29214070e0a24c2942893d`).

### 2.2 Seed Stream Disjointness & Shared-File Immutability

- **Seed disjointness**: Full repository grep of all `SeedSequence(...)` declarations across `experiments/EXP-001e..048` confirms `np.random.SeedSequence([48048, 101])` is **strictly disjoint** from every prior experiment (`EXP-032 [32032, 61]`, `EXP-034 [34034, 67]`, `EXP-036 [36036, 71]`, `EXP-038 [38038, 73]`, `EXP-040 [40040, 79]`, `EXP-042 [42042, 83]`, `EXP-044 [44044, 89]`, `EXP-046 [46046, 97]`, and all earlier `EXP-001e..030` streams) as well as calibration diagnostics `[99048, 1..10]`.
- **Shared library & `A01` immutability**: `git diff --stat d6ac539..25ae671 -- src/emergence/compute.py src/emergence/layout3d.py research/astra/A01/surface.py` returned **empty output** (`0` files changed, `0` insertions, `0` deletions) — **PASS**.
- **Specification-to-code fidelity**: Hamiltonian couplings, `66`-stage `2,016,000`-step Burgers-8w schedule, move probabilities, paired ER initialization (`p = 4/(N-1)`, `RuntimeError` after `1,000` misses), and all gate thresholds match `SPECIFICATION.md` verbatim. The sole spec-vs-code violation is the semantic defect in `compute_reeb_1width` (Section 6).

---

## 3. Check 2 — Independent Unit Tests, `48/48` Standalone Verifier & Birkhoff ORC Fast-Path Proof

### 3.1 Re-Execution of Unit Tests & Standalone Verifier

1. **Unit Tests (`pytest -q -p no:cacheprovider --capture=sys tests/test_exp048.py`)**:
   ```text
   ....                                                                     [100%]
   4 passed in 24.72s
   PYTEST_EXIT=0
   ```
   All `4/4` tests pass: (i) exact `66`-stage (`2,016,000`-step) schedule lock, (ii) `0.0` Birkhoff ORC fast-path vs MCF and `< 1e-12` vs HiGHS LP across 50 graphs, (iii) exact `N = 5` `728`-graph ($K_{2,3}$-inclusive) Boltzmann convergence for BOTH `J = -0.80, mu = 0.00` (`wolff_every = 80`) AND `J = 0.00, mu = 0.80` (`wolff_every = 0`) at BOTH `(0.50, 0.35, 0.15)` and `(0.005, 0.960, 0.035)`, and (iv) Astra's 36-vertex MILP bisection counterexample (`exact_cut = dual_lb = 6 < 8`).
2. **`48/48` Zero-Import Standalone Verifier (`python -B reports/verification/check_048.py`)**:
   ```text
   EXP-048 FULL 48/48 standalone check (60.8s): 48/48 graphs HiGHS-LP + MILP-bisection + 2-manifold + A01 verified (perfect=14, spin_blind=14) | max_raw_diff=1.388e-17 | max_reagg=0.000e+00 | gates_indep=(True, False, True) | mismatches=0
   CHECK048_EXIT=0
   ```
   **Hostile Auditor Note on `check_048.py`**: Although `check_048.py` cleanly verifies the exact `48`-key NPZ set, all edge curvatures via HiGHS LP, total energy, `sum_cong`, `rms_kappa`, `frac_flat_edges`, `mean_deg`, `mean_dist`, `odd_cycle_free`, `node_connectivity`, `d_s_loc_15`, status-aware MILP min-bisection, opposite-pair 2-manifold classification, and `A01` Deck classification (`0` mismatches, `max_raw_diff = 1.388e-17`), its docstring (lines `6–8`) overstates its coverage: `_verify_one()` does **NOT** independently recompute `reeb_1width`, `triangles`, `squares`, `frac_edges_in_2sq`, or `frac_edges_in_gt2_sq`. Because `main()` only compares `summary.json`'s mean of `reeb_1width` against `runs.csv["reeb_1width"].mean()`, the verifier passed with `0` mismatches despite `runs.csv["reeb_1width"]` being mathematically broken.

### 3.2 Mathematical Proof & Hostile Edge-Case Verification of `_exact_orc_edge_lazy_ultra`

**Theorem (Exact Equal-Degree Birkhoff–von Neumann Reduction for $\alpha = 1/2$ Ollivier–Ricci Curvature)**:  
Let $G = (V, E)$ be any finite simple undirected graph, and let $e = \{u, v\} \in E$ have equal endpoint degrees $d_u = d_v = d \ge 1$. Under laziness $\alpha = 1/2$, the probability measures $\mu_u, \mu_v$ have net signed mass $\nu = \mu_u - \mu_v$:
- $\nu(u) = \frac{1}{2} - \frac{1}{2d} = +\frac{d-1}{2d}$ (supply at $u$),
- $\nu(v) = \frac{1}{2d} - \frac{1}{2} = -\frac{d-1}{2d}$ (demand at $v$),
- $\nu(w) = \frac{1}{2d} - \frac{1}{2d} = 0$ for every common neighbor $w \in N(u) \cap N(v)$,
- $\nu(x) = +\frac{1}{2d}$ for every $x \in L' := N(u) \setminus (N(v) \cup \{v\})$,
- $\nu(y) = -\frac{1}{2d}$ for every $y \in R' := N(v) \setminus (N(u) \cup \{u\})$,
where $|L'| = |R'| = k = d - 1 - |N(u) \cap N(v)| \in \{0, 1, \dots, d-1\}$.

*Proof*: Since $u$ and $v$ are adjacent ($d(u, v) = 1$), every $x \in L'$ is adjacent to $u$ and non-adjacent to $v$, so $d(x, v) = 2$. Symmetrically, every $y \in R'$ is adjacent to $v$ and non-adjacent to $u$, so $d(u, y) = 2$. By the triangle inequality along the path $x - u - v - y$, every pair $(x, y) \in L' \times R'$ satisfies $d(x, y) \le 3$. Therefore, on **every** simple graph:
$$d(x, y) \le 3 = 2 + 2 - 1 = d(x, v) + d(u, y) - d(u, v) \iff d(u, v) + d(x, y) \le d(u, y) + d(x, v).$$
Now let $\pi$ be any optimal transport plan from $\nu_+$ to $\nu_-$. If $\pi(u, y) > 0$ for some $y \in R'$, then because total supply at $u$ equals total demand at $v$ ($\frac{d-1}{2d}$), some $x \in L'$ must satisfy $\pi(x, v) > 0$. Rerouting mass $\delta = \min(\pi(u, y), \pi(x, v)) > 0$ from $\{(u, y), (x, v)\}$ to $\{(u, v), (x, y)\}$ preserves all marginals and changes total transport cost by $\delta [d(u, v) + d(x, y) - d(u, y) - d(x, v)] = \delta [d(x, y) - 3] \le 0$. Iterating finitely many times yields an optimal plan with $\pi(u, v) = \frac{d-1}{2d}$ (contributing $\frac{d-1}{2d}$ to $W_1$), leaving a balanced transport problem between $k$ equal point supplies of mass $\frac{1}{2d}$ on $L'$ and $k$ equal point demands of mass $\frac{1}{2d}$ on $R'$. By the Birkhoff–von Neumann theorem, every extreme point of the scaled doubly stochastic polytope is a permutation matrix, so:
$$W_1(\mu_u, \mu_v) = \frac{1}{2d}\left((d - 1) + \min_{\sigma \in S_k} \sum_{i=1}^k d(x_i, y_{\sigma(i)})\right), \qquad \kappa_{\mathrm{OR}}(u, v) = 1 - W_1(\mu_u, \mu_v).$$
Furthermore, because $L' \cap R' = \emptyset$ and $d(x, y) \in \{1, 2, 3\}$, the distance oracle `1 if A[x,y]!=0 else (2 if A2[x,y]>0 else 3)` is exact on every simple graph. For $d \le 4$, $k \le 3$, so checking all $k! \le 6$ permutations in `_exact_orc_edge_lazy_ultra` (`run_exp048.py`, lines `374–452`) is **algebraically exact** (including $d = 1, k = 0$, where `tot = 0` gives $\kappa = 1.0$). $\blacksquare$

**Independent Hostile Empirical Stress Test**: We independently tested `_exact_orc_edge_lazy_ultra` against BOTH `_exact_orc_edge_int_mcf` and SciPy HiGHS LP across **`97` graphs (`2,240` edges, `912` equal-degree $d \le 4$ edges)** covering $K_2, P_4, K_3, C_4, C_5, K_4, K_4-e, K_5, K_5-e, K_{3,3}, K_{4,4}$, octahedron, triangular prism, Petersen, $Q_3, Q_4$, bowtie, $K_4$-bridge-$K_4$, circulants $C_8(1,2)$ & $C_{10}(1,2)$, wheel $W_5$, and 76 random ER and $d$-regular graphs:
- All `10` possible $(d, k)$ strata covered: `{(1,0): 1, (2,0): 6, (2,1): 25, (3,0): 17, (3,1): 106, (3,2): 258, (4,0): 14, (4,1): 82, (4,2): 199, (4,3): 204}`.
- `max_err_vs_mcf = 0.000e+00`, `max_err_vs_highs_lp = 4.441e-16`, `ineq_violations = 0` — **PASS (100% mathematically and numerically airtight)**.

---

## 4. Check 3 — Independent Bit-Exact From-Scratch Trajectory Replay (`N = 64` Compact Crystals)

Both compact `N = 64` crystals `local_zsw_b8w_eta20_N64_s3` (`diagonal-8-8-0`, Klein bottle) and `local_zsw_b8w_eta20_N64_s11` (`torus-64-23-1`, torus) were independently reconstructed from `np.random.SeedSequence([48048, 101])` and replayed in memory for all `66` stages (`2,016,000` MC steps, terminating at `q_3, T = 0.04`):

| Replayed Key | Initial Paired ER State (`|E|`, deg range, `bip`) | First Ground-State Hit (`stage`, `step`, `T`, `H`) | Remelted Later? | Ground Stages | Terminal Step & `T` | Bit-Exact `A` | Bit-Exact `S` | Replay Wall Time |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `local_zsw_b8w_eta20_N64_s3` (`diagonal-8-8-0`, `L=8`, `compact`) | `|E| = 130`, `deg in [1, 8]`, `bip = False` | `w6_g2` (`1,394,000`, `T = 0.41`, `H = -384.0`) | `False` | `21` | `2,016,000`, `T = 0.04` | **`True`** | **`True`** | `49.44 s` |
| `local_zsw_b8w_eta20_N64_s11` (`torus-64-23-1`, `L=8`, `compact`) | `|E| = 121`, `deg in [1, 9]`, `bip = False` | `w4_g4` (`1,002,000`, `T = 0.31`, `H = -384.0`) | **`True`** (transient) | `32` | `2,016,000`, `T = 0.04` | **`True`** | **`True`** | `27.89 s` |

**Notable Physical Observation from `s11` Stage Trace**: `s11` first locks into `torus-64-23-1` (`H = -384.0`) at `w4_g4` (`step = 1,002,000, T = 0.310`), sustains `gap = 0.00` through `w4_g5`, undergoes a **single reversible thermal excitation (`gap = 5.00`)** during the Wave 5 sector-resetting pulse `w5_h1` (`step = 1,060,000, T = 0.580`), and immediately re-heals back into `torus-64-23-1` at `w5_h2` (`step = 1,078,000, T = 0.499`), remaining at `H = -384.0` through all `25` remaining stages (`w5_h2..q_3`) to `step = 2,016,000`. Both trajectories confirm **zero early stopping, zero best-of-trajectory selection, and 100% deterministic bit-exact reproducibility**.

---

## 5. Check 4 — Full `48/48` `A01` Deck Classification, Non-Crystallized `N = 64` Defects & Matched `-3|E|` Control Audit

### 5.1 Full `48/48` `A01` Classification (`14/24` Primary Crystals, `0/24` `-3|E|` Control, `0` Mismatches)

Independent classification of all `48/48` graphs in `results/EXP-048/final_graphs.npz` via `research/astra/A01/surface.py:classify()` agrees `48/48` (`0` mismatches) with both `spin_blind_flat_surface` and `perfect_flat_surface`.

| # | Run Key | `N` | Canonical `A01` Deck Class | Orientability | `|Aut|` | `L_sys` | Aspect | `A01` Shape | MILP `cut` (`lb`) | `<d>` | `d_s_loc_15` | `r3b` | Buggy `rw` | Exact `EXP-046` `rw` |
|---:|---|---:|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `local_zsw_b8w_eta20_N48_s1` | `48` | `axial-8-6-0` | `klein` | `64` | `6` | `2.6667` | `intermediate` | `12` (`12`) | `3.5177` | `1.8143` | `1.1697` | `1` | **`6`** |
| 2 | `local_zsw_b8w_eta20_N48_s2` | `48` | `diagonal-8-6-0` | `klein` | `32` | `8` | `1.3333` | `compact` | `16` (`16`) | `3.4539` | `1.8402` | `1.1497` | `1` | **`6`** |
| 3 | `local_zsw_b8w_eta20_N48_s3` | `48` | `diagonal-16-3-0` | `klein` | `64` | `6` | `5.3333` | `intermediate` | `12` (`12`) | `4.2553` | `1.2330` | `1.4195` | `1` | **`6`** |
| 4 | `local_zsw_b8w_eta20_N48_s4` | `48` | `diagonal-8-6-0` | `klein` | `32` | `8` | `1.3333` | `compact` | `16` (`14`) | `3.4539` | `1.8402` | `1.1527` | `1` | **`6`** |
| 5 | `local_zsw_b8w_eta20_N48_s5` | `48` | `diagonal-12-4-0` | `klein` | `48` | `8` | `3.0000` | `compact` | `16` (`16`) | `3.4894` | `1.7678` | `1.1584` | `1` | **`6`** |
| 6 | `local_zsw_b8w_eta20_N48_s6` | `48` | `diagonal-8-6-0` | `klein` | `32` | `8` | `1.3333` | `compact` | `16` (`16`) | `3.4539` | `1.8402` | `1.1459` | `1` | **`6`** |
| 7 | `local_zsw_b8w_eta20_N48_s7` | `48` | `diagonal-8-6-0` | `klein` | `32` | `8` | `1.3333` | `compact` | `16` (`16`) | `3.4539` | `1.8402` | `1.1520` | `1` | **`6`** |
| 8 | `local_zsw_b8w_eta20_N48_s8` | `48` | `axial-8-6-0` | `klein` | `64` | `6` | `2.6667` | `intermediate` | `12` (`12`) | `3.5177` | `1.8143` | `1.1707` | `1` | **`6`** |
| 9 | `local_zsw_b8w_eta20_N48_s9` | `48` | `diagonal-6-8-0` | `klein` | `24` | `6` | `1.3333` | `intermediate` | `12` (`12`) | `3.7074` | `1.5583` | `1.2373` | `1` | **`6`** |
| 10 | `local_zsw_b8w_eta20_N48_s10` | `48` | `torus-48-7-1` | `torus` | `192` | `8` | `1.0000` | `compact` | `16` (`16`) | `3.4468` | `1.9133` | `1.1489` | `1` | **`6`** |
| 11 | `local_zsw_b8w_eta20_N48_s11` | `48` | `torus-8-4-6` | `torus` | `192` | `8` | `1.0000` | `compact` | `16` (`16`) | `3.3191` | `1.9473` | `1.1179` | `1` | **`4`** |
| 12 | `local_zsw_b8w_eta20_N64_s3` | `64` | `diagonal-8-8-0` | `klein` | `32` | `8` | `1.0000` | `compact` | `16` (`16`) | `4.1429` | `1.8840` | `1.2669` | `1` | **`8`** |
| 13 | `local_zsw_b8w_eta20_N64_s4` | `64` | `axial-8-8-0` | `klein` | `64` | `8` | `2.0000` | `compact` | `16` (`16`) | `3.9683` | `1.9931` | `1.2154` | `1` | **`8`** |
| 14 | `local_zsw_b8w_eta20_N64_s11` | `64` | `torus-64-23-1` | `torus` | `128` | `8` | `1.9403` | `compact` | `16` (`16`) | `4.1905` | `1.8076` | `1.2781` | `1` | **`8`** |

**Ensemble Class & Shape Distribution Summary**:
- **`Primary N = 48`**: **`11/12` (`91.7%`, Clopper–Pearson 95% CI `[61.5%, 99.8%]`)** across `7` distinct `A01` classes (`2` torus + `9` Klein; `7` compact + `4` intermediate + **`0` thin**; `4x diagonal-8-6-0`, `2x axial-8-6-0`, `1x` each of `diagonal-16-3-0`, `diagonal-12-4-0`, `diagonal-6-8-0`, `torus-48-7-1`, `torus-8-4-6`). This improves `N = 48` crystallization from `7/12` (`58.3%`) in `EXP-046` to `11/12` (`91.7%`). All `12/12` runs are 4-connected (`is_3connected = True`), MILP-certified with `min_bal_cut_dual_lb = 12 >= 8` (range `12..16`).
- **`Primary N = 64`**: **`3/12` (`25.0%`, Clopper–Pearson 95% CI `[5.5%, 57.2%]`)** across `3` distinct `A01` classes (`1` torus + `2` Klein: `diagonal-8-8-0`, `axial-8-8-0`, `torus-64-23-1`), **`3/3` strictly compact (`L_sys = 8`, `bal_cut = dual_lb = 16`, `0` thin)** even though `A01`'s bipartite `N = 64` catalog contains `2` thin classes (`15` compact + `2` thin). All `12/12` runs are 4-connected (`is_3connected = True`), MILP-certified with `min_bal_cut_dual_lb = 10 >= 10` (range `10..18`).
- **Hostile Statistical Margin Note on `N = 64`**: While `H084a` (`>= 3/12`, `>= 2` compact) and `H084c` (pooled `p = 6.104e-05 < 0.005`, `N = 48` `p = 4.883e-04 < 0.05`, `N = 64` advantage `+0.25 > 0`) both pass their pre-registered thresholds cleanly, `N = 64` hits the exact floor (`3/12`) and does **not** reach `p < 0.05` on its own (`p = 2^-3 = 0.125`). Lifting `N = 64` crystallization to `>= 6/12` (`p <= 0.0156`) is a clear priority for `EXP-050`.

### 5.2 Audit of the `9` Non-Crystallized `N = 64` Primary Runs (and Sole Non-Crystallized `N = 48` Run)

| Run Key | `|E|` | Degree Histogram | `frac_deg4` | `H_gap` | `rms_kappa` | `frac_flat` | Squares | `sum_cong` | MILP `cut` (`lb`) | `d_s_loc_15` | Exact `EXP-046` `rw` | Defect Diagnosis |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `N48_s0` | `96` | `{4: 48}` | `1.00000` | `3.75` | `0.0625` | `0.9375` | `47` | `0` | `12` (`12`) | `1.7741` | `6` | Isolated 6-cycle Burgers dislocation (`5x -0.25, 1x +0.25`) |
| `N64_s2` | `128` | `{4: 64}` | `1.00000` | `3.75` | `0.0541` | `0.9531` | `63` | `0` | `12` (`12`) | `1.7758` | `6` | Isolated 6-cycle Burgers dislocation (`5x -0.25, 1x +0.25`) |
| `N64_s0` | `128` | `{4: 64}` | `1.00000` | `6.25` | `0.0699` | `0.9219` | `62` | `0` | `18` (`10`) | `1.9639` | `6` | Double dislocation (`9x -0.25, 1x +0.25`) |
| `N64_s10` | `128` | `{4: 64}` | `1.00000` | `6.25` | `0.0699` | `0.9219` | `62` | `0` | `14` (`14`) | `1.9599` | `6` | Double dislocation (`9x -0.25, 1x +0.25`) |
| `N64_s6` | `128` | `{4: 64}` | `1.00000` | `8.75` | `0.0827` | `0.8906` | `61` | `0` | `16` (`16`) | `2.0006` | `6` | Multi-dislocation (`13x -0.25, 1x +0.25`) |
| `N64_s5` | `128` | `{4: 64}` | `1.00000` | `10.00` | `0.0884` | `0.8750` | `62` | `0` | `14` (`14`) | `1.7736` | `6` | Multi-dislocation (`12x -0.25, 4x +0.25`) |
| `N64_s7` | `128` | `{4: 64}` | `1.00000` | `11.25` | `0.0938` | `0.8828` | `61` | `0` | `18` (`18`) | `1.9348` | `6` | Multi-dislocation (`1x -0.5, 12x -0.25, 2x +0.25`) |
| `N64_s1` | `128` | `{4: 64}` | `1.00000` | `13.75` | `0.1036` | `0.8281` | `60` | `0` | `20` (`10`) | `1.9327` | `6` | Dense dislocation network (`19x -0.25, 3x +0.25`) |
| **`N64_s8`** | **`129`** | **`{4: 62, 5: 2}`** | **`0.96875`** | **`18.00`** | `0.0682` | `0.8760` | `63` | `0` | `18` (`18`) | `1.9510` | `6` | **Excess-edge interstitial pair: `v=14,43` non-adjacent (`dist=3`, `cn=0`)** |
| **`N64_s9`** | **`129`** | **`{4: 62, 5: 2}`** | **`0.96875`** | **`23.45`** | `0.0942` | `0.8217` | `63` | `0` | `17` (`17`) | `1.9739` | `6` | **Excess-edge interstitial pair: `v=30,43` non-adjacent (`dist=5`, `cn=0`)** |

**Key Structural Diagnosis**: All `9/9` non-crystallized `N = 64` runs are strictly bipartite (`odd_cycle_free = True`), `zero_mag = True`, `sum_cong = 0`, 4-connected, and deeply 2D (`d_s_loc_15 in [1.7736, 2.0006]`, exact `EXP-046` `rw = 6`). Crucially, `s8` and `s9` reveal a **distinct kinetic failure mode at `N = 64`**: once Phase 0 terminates with `|E| = 129` and two **non-adjacent** degree-5 vertices (`dist = 3` and `dist = 5`), neither 2-edge switch kernel can change `|E|`, and deleting any non-bridge edge creates a degree-3 vertex (`+7.5` valence cost + `+3.0` spin loss before curvature). With `p_add_del` throttled to `0.02` in `w_h1` and `0.005` during glide, the excess edge cannot recombine and annihilate.

### 5.3 Audit of the Matched `-3|E|` Linear Edge-Reward Control (`edge_reward_j0_ctrl`, `J = 0.0, mu = 3.0`)

1. **Exact Ground-State Slope & Degeneracy Match**: On every 4-regular graph ($|E| = 2N$), $-\mu |E| = -3(2N) = -6N$, matching $-J \sum_{\{i,j\}\in E} S_i S_j = -6N$ on perfectly staggered bipartite 4-regular graphs with the exact same $-3$ per-edge addition slope. Moreover, independent enumeration of `A01`'s admissible flat 2-manifolds shows that `edge_reward_j0_ctrl` actually has **MORE** exact global ground states at $H = -6N$ than the AF-spin arm — because non-bipartite flat surfaces also attain $H = -6N$ when $J = 0$:
   - **`N = 48`**: `41` exact `-288` flat-manifold ground-state classes (`20` bipartite + `21` non-bipartite).
   - **`N = 64`**: `33` exact `-384` flat-manifold ground-state classes (`17` bipartite [`15` compact, `2` thin] + `16` non-bipartite [`8` compact, `3` intermediate, `5` thin]).
2. **Complete `0/24` Crystallization Failure & Mechanism**:

| Control Cell (`J = 0, mu = 3.0`) | `deg4 = 1.0` | `sum_cong = 0` | Bipartite | Flat Surfaces | 3-Conn | `bal_lb` Range (`min_3c`) | Mean Triangles `[range]` | Mean Squares `[range]` | Mean Pentagons `[range]` | Mean `H_gap` `[range]` | Mean `frac_flat` | Mean `frac_2sq` |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| `edge_reward_j0_ctrl_N48` (`n=12`) | `12/12` | `12/12` | **`0/12`** | **`0/12`** | `5/12` | `[4..16]` (`6`) | `5.17` `[4..8]` | `27.08` `[23..37]` | **`46.75` `[24..67]`** | `7.643` `[6.250..9.688]` | `57.38%` | `29.43%` |
| `edge_reward_j0_ctrl_N64` (`n=12`) | `12/12` | `12/12` | **`0/12`** | **`0/12`** | `8/12` | `[4..16]` (`6`) | `8.83` `[3..18]` | `37.83` `[25..47]` | **`47.33` `[34..69]`** | `11.523` `[7.344..16.719]` | `52.28%` | `34.64%` |

Every single control run (`24/24`) cleanly reaches 4-regularity (`|E| = 2N`) and zero common-neighbor congestion (`sum_cong = 0`), proving `-3|E|` works exactly as intended as an edge-density driver. Yet **all `24/24` freeze into non-bipartite odd-cycle glassy tangles** riddled with `3–18` triangles and `24–69` pentagons, only `~52–57%` flat edges, only `~29–35%` 2-square edges, and frequent 1- and 2-vertex pinches (`11/24` fail 3-connectivity, `bal_lb` down to `4`). **Scientific Verdict**: Antiferromagnetic spins ($J = -3.0$) are **causally indispensable** not as a mere edge-addition reward, but as an active **odd-cycle frustration filter** that clears triangles and pentagons out of the energy landscape so Ricci-flat square tiling can crystallize.

---

## 6. Check 5 — Hostile Audit of the `H084b` `compute_reeb_1width` Implementation Defect

### 6.1 Exact Root Cause in `experiments/EXP-048/run_exp048.py`

Direct comparison of `experiments/EXP-046/run_exp046.py:1039–1081` vs `experiments/EXP-048/run_exp048.py:1244–1260` reveals **three simultaneous implementation regressions** introduced when rewriting `compute_reeb_1width` for `EXP-048`:

1. **Distance-1 induced subgraph instead of distance-`<= 2` layer connectivity**: `EXP-048` computes `sub = G.subgraph(vs)` inside each single BFS shell `vs = {v : d(src, v) == r}`. In **any** bipartite graph, vertices at the same distance `r` from `src` share the same bipartition color, so `G.subgraph(vs)` has **zero edges** and every connected component is an isolated singleton (`len(comp) == 1`).
2. **Vertex count (`len(comp)`) instead of component graph diameter (`cd`)**: In `EXP-046`, each `<= 2`-connected layer component is measured by its maximum pairwise graph distance `cd = max_{u, v in comp} d_G(u, v)`. In `EXP-048`, `len(comp)` counts vertices, which collapses to `1` on bipartite graphs and explodes to `10..18` on non-bipartite control graphs (where odd cycles induce intra-layer edges).
3. **`max` over source vertices `src` instead of `min` over `src`**: Discrete Urysohn/Reeb 1-width minimizes the worst-case fiber diameter over distance-function roots (`best = min_s w_s`), as implemented in `EXP-046`, whereas `EXP-048` takes `max_s max_w`.

### 6.2 Post-Hoc Exact `EXP-046` `compute_reeb_1width` Across All `48/48` Frozen Graphs & Reference Graphs

Running `EXP-046`'s exact `compute_reeb_1width` unchanged on all `48/48` frozen graphs in `results/EXP-048/final_graphs.npz` (and on the reference graphs cited in `SPECIFICATION.md` / Panel D):

| Cell / Reference Graph | Archived Buggy `EXP-048` `rw` (mean) | Exact `EXP-046` `rw` Values | Exact `EXP-046` Mean (10k Boot 95% CI) | Min / Max |
|---|---:|---|---:|---:|
| `local_zsw_b8w_eta20_N48` (`n=12`) | `[1]*12` (`1.000`) | `[6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 4]` | **`5.8333`** (`[5.5000, 6.0000]`) | `4 / 6` |
| **`local_zsw_b8w_eta20_N64` (`n=12`)** | **`[1]*12` (`1.000`)** | **`[6, 6, 6, 8, 8, 6, 6, 6, 6, 6, 6, 8]`** | **`6.5000`** (`[6.0000, 7.0000]`) | **`6 / 8`** |
| `edge_reward_j0_ctrl_N48` (`n=12`) | `[11..15]` (`12.417`) | `[4, 4, 4, 4, 3, 6, 4, 4, 4, 5, 4, 4]` | **`4.1667`** (`[3.8333, 4.5833]`) | `3 / 6` |
| `edge_reward_j0_ctrl_N64` (`n=12`) | `[10..18]` (`13.833`) | `[5, 6, 6, 5, 5, 5, 5, 6, 5, 6, 4, 5]` | **`5.2500`** (`[4.9167, 5.5833]`) | `4 / 6` |
| Reference: $C_8 \square C_8$ (`d_s_loc_15 = 1.9875`) | `1` | `8` | `8.0000` | `8 / 8` |
| Reference: `diagonal-8-8-0` (`N64 s3`, `d_s = 1.8840`) | `1` | `8` | `8.0000` | `8 / 8` |
| Reference: `axial-8-8-0` (`N64 s4`, `d_s = 1.9931`) | `1` | `8` | `8.0000` | `8 / 8` |
| Reference: `torus-64-23-1` (`N64 s11`, `d_s = 1.8076`) | `1` | `8` | `8.0000` | `8 / 8` |
| Reference: `torus-64-5-1` thin (`d_s = 1.5725`) | `1` | `8` | `8.0000` | `8 / 8` |
| Reference: $C_{32}[2K_1]$ 1D tube (`d_s = 0.9870`) | `1` | `4` | `4.0000` | `4 / 4` |

*(Note: `N48 s11` (`torus-8-4-6`, `diam = 5`) has exact `rw = 4`, identical in mechanism to `N36 s2` (`torus-12-5-3`) in `EXP-046`. At `N = 64`, all `3/3` compact crystals hit `rw = 8` and all `9/9` non-crystals hit `rw = 6`, giving `(3*8 + 9*6)/12 = 78/12 = 6.5000`, with 50k-rep bootstrap `P_boot(mean >= 6.50) = 0.6071` and `P_boot(mean > 6.50) = 0.3493`.)*

### 6.3 Binding Gate Ruling for `EXP-048`

- **`H084b` MUST REMAIN OFFICIALLY `REFUTED` IN `EXP-048`**: Under strict pre-registration governance, frozen code (`c49b9e3`) defines the operational metric of record, and its primary execution (`25ae671`) failed `n64_reeb_ge650` (`1.000 < 6.50`). Retroactively patching a failing gate after data unblinding is prohibited — doubly so because the post-hoc corrected mean lands with literally `0.0000` margin (`6.5000` vs `6.50`) and `exp048_n64_burgers_scaling.png` Panel D is visibly broken (`0/24` points shown). The post-hoc `6.5000` result is recorded strictly as a diagnostic confirming there is **no physical 1D collapse** in the `N = 64` graphs, and must be re-tested prospectively on fresh disjoint seeds in `EXP-050`.
- **`H084a` and `H084c` STAND CLEANLY AS `OBSERVED`**: Neither `H084a` nor `H084c` depends on `reeb_1width`, and both are independently verified `48/48` bit-exact.

---

## 7. Check 6 — Bit-Exact Visual Verification & Panel D Clipping Defect

1. **`results/EXP-048/burgers8_movie_data.json` vs `final_graphs.npz` — BIT-EXACT PASS**:
   - Both arms contain `11` stage snapshots (`init`, `p0_7`, `w1_g5..w8_g5`, `q_3`) for `N = 64, seed = 0`.
   - Final frames (`stage = q_3`, `step = 2,016,000`, `T = 0.04`) match `final_graphs.npz` **bit-for-bit** on `A`, `S`, `edges`, `edge_flat`, `sum_cong`, and `is_bipartite` for BOTH `local_zsw_b8w_eta20` (`eq_A = eq_S = eq_edges = eq_edge_flat = eq_cong = eq_bip = True`) and `edge_reward_j0_ctrl` (`all True`).
   - Note that `N = 64, seed = 0` is a **non-crystallized** near-flat defective primary run (`gap = 6.25`, `92.2%` flat edges), confirming zero cherry-picking of the archived movie seed.
2. **`visualizations/interactive/exp048_n64_burgers_scaling_live.html` — BIT-EXACT PASS**:
   - Extracted `const DATA = ...;` payload (`70,389` bytes) matches `json.dumps(data, separators=(",", ":"))` **byte-for-byte (`bit_exact = True`, `json_equal = True`)**.
3. **`assets/exp048-n64-burgers-scaling.gif` — BYTE-FOR-BYTE SHA-256 PASS**:
   - Independent in-memory re-render from `burgers8_movie_data.json` produces `55` frames, `727,074` bytes, **100% byte-for-byte identical** to the committed GIF:
     - Archived `SHA-256`: `6d49e8f189b9af3c75be650a9d2354611d939b0b401dbf519ef149fefbdafe2d`
     - Re-render `SHA-256`: `6d49e8f189b9af3c75be650a9d2354611d939b0b401dbf519ef149fefbdafe2d`
4. **FLAGGED DEFECT — `visualizations/figures/exp048_n64_burgers_scaling.png` Panel D (`0/24` Data Points Visible)**:
   - Visual inspection and quantitative check of `src/emergence/visualize_exp048.py` (line `117`, `ax.set_xlim(3.2, 8.8)`) confirm that **ALL `24/24` `N = 64` runs are clipped completely off-screen** (`12/12` primary runs sit at buggy `x = 1.0 < 3.2`; `12/12` `-3|E|` control runs sit at buggy `x in [10, 18] > 8.8`). Panel D displays only the 4 hardcoded reference stars while its legend claims to show `Primary N=64 runs (n=12)` and `-3|E| Ctrl N=64 (n=12)`.
   - Minor secondary note: Panel D's hardcoded reference star coordinates (`C8xC8` `1.993`, `diag-8-8-0` `1.901`, `torus-64-5-1` `1.604`) deviate slightly (`+0.006` to `+0.032`) from exact `exact_local_spectral_dims` (`1.9875`, `1.8840`, `1.5725`), which should be computed programmatically from the reference graphs in `EXP-050` rather than hardcoded.

---

## 8. Check 7 — Binding Ledger Verdict & Concrete Recommendations for `EXP-050`

### 8.1 Binding Ledger & Scientific Summary

- **Evidence Ledger**: Stage 2 `SPACE` stays conservatively at **`3/4` (`14/28`)**.
- **Official `EXP-048` Hypothesis Record**:
  - `H084a` (`N = 48, 64` single-rule crystallization + compact `N = 64` crystals + `-3|E|` control failure): **`OBSERVED`** (`23/23` checks).
  - `H084b` (`N = 64` non-pinched 2D geometry & Reeb 1-width): **`REFUTED`** (`10/11` checks; `n64_reeb_ge650` failed due to `compute_reeb_1width` bug; post-hoc diagnostic with exact `EXP-046` function gives `6.5000`, recorded strictly as non-retroactive diagnostic).
  - `H084c` (non-circular spin-blind advantage over matched `-3|E|` control): **`OBSERVED`** (`4/4` checks; pooled `14/24 vs 0/24`, `p = 6.104e-05`).
- **What `EXP-048` genuinely establishes**:
  1. Single-rule coordinate-free crystallization under the constant Theorem 1 Hamiltonian scales prospectively to **`N = 64`**, producing `3/12` strictly **compact** (`L_sys = 8`, `0` thin) exact flat 2D manifolds across both $T^2$ and $K^2$ while lifting `N = 48` yield to `11/12` (`91.7%`).
  2. Replacing AF spins with an exact matched linear edge reward `-3|E|` (`J = 0, mu = 3.0`) collapses flat-surface formation from `14/24` to **`0/24`** (even though `41` / `33` exact `-6N` flat-manifold ground states exist), closing the "edge-reward slope only" objection decisively.

### 8.2 High-Impact Recommendations for `EXP-050`

1. **Mandatory Engineering Hygiene Fixes (Zero-Cost, Non-Negotiable)**:
   - Restore `EXP-046`'s exact `compute_reeb_1width` (distance-`<= 2` layer-component diameter, `min` over source vertices) and add a **dedicated unit test** in `tests/test_exp050.py` locking exact values on $C_8 \square C_8$ (`rw == 8`), `diagonal-8-8-0` (`rw == 8`), and $C_{32}[2K_1]$ (`rw == 4`), explicitly asserting bipartite non-degeneracy (`rw > 1`).
   - Require `reports/verification/check_050.py` to independently recompute **every** metric listed in its docstring (including `reeb_1width`, `triangles`, `squares`, `frac_edges_in_2sq`, `frac_edges_in_gt2_sq`).
   - Add a clipping guard (`assert all points inside xlim/ylim`) and programmatic reference-graph computation to the 4-panel figure generator, and remove the minor `w8_h2 (0.43) -> w8_g1 (0.46)` temperature inversion.
2. **Lift `N = 64` Crystallization Rate Above `50%` (`>= 6/12`, Standalone `p < 0.02`)**:
   - Directly fix the `|E| = 129` interstitial trap diagnosed in `N = 64` `s8`/`s9` by slightly extending Phase-0 edge-count relaxation near `T ~ 0.84–0.56` and raising `p_add_del` during the hot pulses `w{i}_h1` (e.g., `0.02 -> 0.08`) while keeping `p_add_del = 0.005` during glide, enabling separated degree-5 pairs to recombine and annihilate without adding any new Hamiltonian terms or biases.
   - Re-test `H084b`'s `N = 64` geometry gate cleanly on a fresh disjoint seed stream (`[50050, ...]`) with the repaired `compute_reeb_1width` (targeting `rw >= 6.8` or `>= 7.0` once crystallization exceeds `50%`).
3. **Target the Highest-Leverage Promotion Frontier (`SPACE: 4/4` or `LOCALITY: 3/4`)**:
   - **Path A — `SPACE: 3/4 -> 4/4` (Fundamental Removal of Scoped Assumptions)**: The biggest remaining theoretical barriers to `SPACE: 4/4` (per Cross-Model Audit #2 and `EXP-046` Section 8) are: (i) **soft degree-4 valence prior** ($\lambda \sum (d_i - 4)^2$) and **hard connectivity constraint** — test whether weakening/removing $\lambda$ (or replacing it with a purely topological/curvature-driven mechanism) still yields flat 2D manifolds without a hand-coded target valence `4`; and (ii) **equilibrium vs. finite-time annealing selection** — run replica-exchange / parallel-tempering MCMC on `N = 36, 48` (with Sokal `T_eff` certificates) to test whether compact flat 2D surfaces survive true thermodynamic equilibrium rather than only finite-time kinetic annealing, and measure the empirical thin-vs-compact equilibrium mass ratio against `A01`'s exact `1/|Aut|` prediction.
   - **Path B — `LOCALITY: 2/4 -> 3/4` (Bridge Emergent Space to Emergent Causal Locality)**: On the **emergently crystallized** `N = 48, 64` compact 2D manifolds (rather than hand-built lattices), disable nonlocal moves (`Wolff = 0`, `p_global_sw = 0`) and test whether purely local spin/excitation dynamics exhibit a sharp **emergent 2D Lieb–Robinson light cone** ($v_{\mathrm{LR}} < \infty$, radial ballistic wavefront scaling with graph distance $r$ and 2D perimeter growth $\sim r$) vs. an instantaneous-mixing rewired bipartite control.
