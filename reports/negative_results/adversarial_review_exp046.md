# Adversarial Audit (Role 6) — Independent Verification of EXP-046 (`H083a`, `H083b`, `H083c`), Bit-Exact Trajectory Replay, Full `48/48` `A01` Classification, Hostile `d_s_loc_15` Margin Analysis, and Binding Stage 2 `SPACE` Promotion Ruling

**Reviewer**: Role 6 (Independent Hostile Skeptical Reviewer)  
**Date**: 2026-12-28  
**Worktree / Branch**: `project-emergence-neon` (`neon/exp046-8wave-local-zswitch-crystallization`, `HEAD: 1262385`)  
**Audited Commits & Immutable Artifacts**:
- **Pre-Registration**: `experiments/EXP-046/SPECIFICATION.md` (commit `1bff09f`, `2026-12-28 12:14:25 UTC`)
- **Runner, Unit Tests, Standalone Verifier & Visualizers**: `experiments/EXP-046/run_exp046.py`, `tests/test_exp046.py`, `reports/verification/check_046.py`, `assets/render_exp046_movie.py`, `src/emergence/visualize_exp046.py` (commit `3560b94`, `2026-12-28 12:36:03 UTC`)
- **Primary Data & Visuals**: `results/EXP-046/final_graphs.npz`, `results/EXP-046/runs.csv`, `results/EXP-046/summary.json`, `results/EXP-046/wave8_movie_data.json`, `visualizations/figures/exp046_8wave_local_zswitch.png`, `assets/exp046-8wave-local-zswitch.gif`, `visualizations/interactive/exp046_8wave_local_zswitch_live.html` (commit `1262385`, `2026-12-28 12:57:58 UTC`)
- **Read-Only Reference Auditors**: `research/astra/A01/surface.py`, `reports/negative_results/cross_model_audit_astra_exp020_038.md` (Section 3.3 & Section 4)

---

## 1. Executive Summary & Binding Ruling

1. **UNAMBIGUOUS BINDING RULING — ACCEPT Stage 2 `SPACE: 2/4 -> 3/4` (`13/28 -> 14/28`)**:
   - Every single pre-registered gate in `experiments/EXP-046/SPECIFICATION.md` (`H083a`, `H083b`, `H083c` — `3/3` gates, `33/33` atomic inequalities, identical unweakened thresholds to `EXP-044`) AND every binding promotion criterion in Astra Cross-Model Audit #2 Section 3.3 (`reports/negative_results/cross_model_audit_astra_exp020_038.md`) is **CLEANLY SATISFIED** with **zero defects, zero specification drift, zero seed leakage, zero thin-surface collapse (`0/15` thin), and zero data/visual mismatches**.
   - **Updated Evidence Ledger**: **`14/28`** (`METRIC 3, SPACE 3, LOCALITY 2, TIME 2, OBJECTS 2, SCALE 2, REALITY 0`; `proved_theorems = 16`).
   - **Exact Scoped Claim Certified**: Prospective multi-size (`N = 36, 48`) coordinate-free finite-time production of exact closed flat 2D Euclidean manifolds ($T^2$ and $K^2$) from a single constant Theorem 1 Hamiltonian (`J = -3.00, gamma = 10.0, lam = 7.5, eta = 2.00`; zero hard degree-4 constraints, zero hard bipartition constraints, zero explicit square counting, zero coordinates, zero parameter ramping), **explicitly scoped to a soft degree-4 valence prior, hard graph connectivity, nonlocal move components (`Wolff` + `p_global_sw`), and finite-time cyclic annealing**. All reservations required for `SPACE: 4/4` are explicitly preserved in Section 8.
2. **Git Provenance, Seed Disjointness, Golden Library & Budget Audit — PASS**:
   - Strict commit order verified: `1bff09f` (`12:14:25 UTC`, spec) $<$ `3560b94` (`12:36:03 UTC`, code/tests/verifier/visualizers) $<$ `1262385` (`12:57:58 UTC`, primary data & visuals).
   - Seed stream `np.random.SeedSequence([46046, 97])` is strictly disjoint from all prior experiments (`EXP-001e..044`) and all prior Role 6 benchmarks (`[99042, 1]`, `[99044, 1..4]`).
   - Shared helpers (`src/emergence/compute.py`, `src/emergence/layout3d.py`) and `research/astra/A01/surface.py` were completely untouched across `732531b..1262385`.
   - Runtime `212.81 s <= 240 s` (margin `+27.19 s`); total primary data + visuals = **`1,126,482 bytes = 1.0743 MB <= 15 MB`** (`results/EXP-046/*` subtotal = `138,546 bytes = 0.1321 MB`).
3. **Independent Unit Tests & `48/48` Zero-Import Standalone Verifier — PASS**:
   - `pytest -q -p no:cacheprovider --capture=sys tests/test_exp046.py` -> **`3 passed in 29.23 s`** (`exit = 0`).
   - `reports/verification/check_046.py` -> **`48/48` graphs integer-LP + MILP-bisection + 2-manifold verified** (`perfect = 15`, `spin_blind = 15`, `max_raw_diff = 0.000e+00`, `max_reagg = 0.000e+00`, `gates_indep = (True, True, True)`, `mismatches = 0`, `exit = 0`, `1m 31s`).
4. **Independent Bit-Exact From-Scratch Trajectory Replay (`N = 48` Compact Crystals `s5` & `s6`) — PASS**:
   - Replaying `local_zsw_8w_eta20_N48_s5` (`torus-48-7-1`, `L_sys = 8`, `|E|_0 = 113`, `deg_0 in [2, 12]`, `bip_0 = False`, first ground hit `w5_2` at step `310,000`) and `local_zsw_8w_eta20_N48_s6` (`diagonal-8-6-0`, `L_sys = 8`, `|E|_0 = 99`, `deg_0 in [1, 9]`, `bip_0 = False`, first ground hit `w8_3` at step `486,000`) from `SeedSequence([46046, 97])` for all `518,000` steps to `T = 0.04` reproduces `results/EXP-046/final_graphs.npz` **bit-for-bit (`np.array_equal == True` on BOTH `A` and `S`)**, proving zero early stopping and zero best-of-trajectory selection.
5. **Full `48/48` `A01` Intrinsic Classification — `15/24` Primary Crystals (`8/12` at `N = 36`, `7/12` at `N = 48`), `0/24` Null, ZERO Thin Surfaces (`0/15`)**:
   - `research/astra/A01/surface.py:classify()` agrees `48/48` (`0` mismatches) with both `spin_blind_flat_surface` and `perfect_flat_surface`.
   - `N = 36`: **`8/12` (`66.7%`)** across **`6` distinct `A01` classes** (`4` torus + `4` Klein; **`8/8` `compact`**, `0` thin), including the canonical square torus `torus-6-0-6` ($C_6 \square C_6$, `|Aut| = 288`) and `torus-12-5-3` (`L_sys = 8`, `bal_cut = 16`).
   - `N = 48`: **`7/12` (`58.3%`)** across **`4` distinct `A01` classes** (`2` torus + `5` Klein; **`3/7` `compact` (`L_sys = 8`, `bal_cut = 16`) + `4/7` `intermediate` (`L_sys = 6`, `bal_cut = 12`)**, **`0` `thin`**).
6. **Hostile Statistical Audit — Key Non-Blocking Caveat on `d_s_loc_15` Margin**:
   - `H083c` exact one-sided paired sign-test $p$-values clear `p < 0.01` at BOTH sizes individually: `N = 36` `8/12 vs 0/12` (`p = 2^-8 = 0.00390625`), `N = 48` `7/12 vs 0/12` (`p = 2^-7 = 0.0078125`), pooled `15/24 vs 0/24` (`p = 2^-15 = 3.0518e-05`).
   - **Tightest quantitative margin (explicitly flagged)**: `H083b` `d_s_loc_15` at `N = 48` passes at **`1.734979 >= 1.72`** (margin `+0.014979`, `+0.87%`; 20k bootstrap 95% CI `[1.6388, 1.8226]`, `P_boot(mean >= 1.72) = 0.6413`). Crucially, the `3` compact `L = 8` crystals average `1.8846` (`> 1.8337` of $C_6 \square C_8$), the `4` intermediate `L = 6` crystals average `1.5305` (boundary wrap at `t = 15`, especially `torus-12-2-4` at `1.3616`), so the 7-crystal mean is `1.6823` while the `5` non-crystallized bipartite 4-regular defective graphs average `1.8088`. This does **not** invalidate the pre-registered ensemble gate (nor indicate thin-tube collapse, since `0/15` crystals are thin and `12/12` have `reeb_1width = 6` and `bal_cut >= 12`), but it confirms Astra Audit #2's warning that fixed-`t` `d_s_loc_15` should be superseded by intrinsic `A01` `L_sys / sqrt(N)` and rescaled return curves in `EXP-048`.
7. **Bit-Exact Visual Verification — PASS**:
   - `wave8_movie_data.json` final frames (`w8_7, step = 518,000, T = 0.04`, `N = 48, seed = 0`) match `final_graphs.npz` bit-for-bit on `A`, `S`, `edge_flat`, `sum_cong`, and bipartiteness in both arms (`seed = 0` is a non-crystallized defective near-flat run with `89.6%` flat edges — confirming zero cherry-picking).
   - `visualizations/interactive/exp046_8wave_local_zswitch_live.html` embeds `wave8_movie_data.json` (`42,493` bytes) **bit-for-bit identically**.
   - `assets/exp046-8wave-local-zswitch.gif` (`654,848` bytes, `50` frames, `SHA-256 = 0234e4eef101d08a2c71bd5e02f80abbfc423fb6f72100737d849a6a5d1fdf52`) is **100% byte-for-byte identical** to an independent in-memory re-render.

---

## 2. Check 1 — Git Provenance, Specification Fidelity, Seed Disjointness & Golden Library Audit

### 2.1 Chronological Git Provenance & Output Budgets

| Stage | Git Commit | Exact UTC Timestamp | Files / Measured Budget | Audit Verdict |
|---|---|---|---|---|
| 1. Pre-registration | `1bff09f29c` | `2026-12-28 12:14:25 UTC` | `experiments/EXP-046/SPECIFICATION.md` (`95` lines) | Strictly before code & data |
| 2. Implementation & tests | `3560b948bb` | `2026-12-28 12:36:03 UTC` | `run_exp046.py`, `check_046.py`, `test_exp046.py`, `render_exp046_movie.py`, `visualize_exp046.py` (`5` files, `+2,982` lines) | Strictly before primary data (`+21m 38s` after spec) |
| 3. Primary data & visuals | `1262385979` | `2026-12-28 12:57:58 UTC` | `final_graphs.npz` (`32,809` B), `runs.csv` (`25,807` B), `summary.json` (`37,437` B), `wave8_movie_data.json` (`42,493` B), PNG (`284,847` B), GIF (`654,848` B), HTML (`48,241` B) | Runtime `212.81 s <= 240 s`; total **`1,126,482 B = 1.0743 MB <= 15 MB`** |

### 2.2 Zero Specification Drift & Detailed-Balance Code Audit

Line-by-line inspection across `experiments/EXP-046/SPECIFICATION.md`, `experiments/EXP-046/run_exp046.py`, `tests/test_exp046.py`, `reports/verification/check_046.py`, and `results/EXP-046/summary.json` confirms **zero drift**:
- **Hamiltonian constants**: `local_zsw_8w_eta20` uses constant `(J, gamma, lam, eta) = (-3.00, 10.0, 7.5, 2.00)` ($2\lambda = 15 > |J| = 3$, $\gamma > 0$, $\eta > 0$); `no_spin_8w_null` uses `(0.00, 10.0, 7.5, 2.00)` with identical paired connected ER initial states (`p = 4/(N-1)`, explicit `RuntimeError` after `1,000` misses, zero stitching) and zero spin updates.
- **Schedule lock**: Exact `63` stages (`518,000` MC steps/job): `7` Phase-0 stages $\times$ `10,000` steps at `(0.50, 0.35, 0.15)` (`70,000` steps) + `8` damped waves $\times$ `7` stages $\times$ `8,000` steps at `(0.01, 0.94, 0.05)` (`448,000` steps), ending at `w8_7` (`T = 0.04`).
- **Exact symmetry of the local $z$-bridged 2-edge switch (`run_exp046.py`, lines `706–747`)**: Given valid switch `{(a, c), (b, d)} -> {(a, d), (b, c)}` with `c != b, d != a, c != d` and `A[a, d] = A[b, c] = 0`, degrees of all vertices are invariant, and neither `N(a) \cap N(b)` nor `N(c) \cap N(d)` changes between $G$ and $G'$ (since `c \notin N(b), d \notin N(a)` in $G$ and `a \notin N'(c), b \notin N'(d)` in $G'$). Summing over all valid bridge vertices in $(N(a)\cap N(b)) \cup (N(c)\cap N(d))$, the forward and reverse proposal probabilities are algebraically identical, $Q(G \to G') \equiv Q(G' \to G)$, on every simple graph. No coordinates, spins, or explicit 4-cycle counts enter any graph proposal or acceptance probability.
- **Golden Library & `A01` immutability**: `git diff 732531b..1262385 -- src/emergence/compute.py src/emergence/layout3d.py research/astra/A01/surface.py` is completely empty. `layout3d.py` is called solely inside `_snap()` for `N = 48, seed = 0` movie rendering.

### 2.3 Seed Stream Disjointness

Full repository scan of every `SeedSequence(...)` call across `experiments/EXP-*/`, `reports/negative_results/adversarial_review_exp04*.md`, `tests/test_exp04*.py`, and `reports/verification/check_04*.py` confirms:
- `EXP-046` primary stream: **`SeedSequence([46046, 97])`** (verifier bootstrap: `[46046, 9999]`).
- Prior experiments: `EXP-036` (`[36036, 71]`), `EXP-038` (`[38038, 73]`), `EXP-040` (`[40040, 79]`), `EXP-042` (`[42042, 83]`), `EXP-044` (`[44044, 89]`), and all earlier experiments (`EXP-001e..034`) use strictly disjoint seeds.
- Prior Role 6 benchmarks: `EXP-042` (`[99042, 1]`), `EXP-044` (`[99044, 1..4]`). Although `adversarial_review_exp044.md` suggested `[46046, 97]` in prose as an example fresh seed stream for a future `EXP-046`, no benchmark or exploratory run ever sampled from `[46046, 97]` prior to `EXP-046` execution.

---

## 3. Check 2 — Independent Re-Execution of Unit Tests & `48/48` Standalone Verifier

1. **Unit Tests (`python -B -m pytest -q -p no:cacheprovider --capture=sys tests/test_exp046.py`)**:
   ```text
   ...                                                                      [100%]
   3 passed in 29.23s
   PYTEST_EXIT=0
   ```
   Verifies: (i) exact 63-stage (`518,000`-step) 8-wave schedule lock, (ii) exact `N = 5` `728`-graph ($K_{2,3}$-inclusive) Boltzmann marginal convergence for the 3-move kernel at BOTH `(0.50, 0.35, 0.15)` AND `(0.01, 0.94, 0.05)` with `wolff_every = 10`, and (iii) Astra's 36-vertex graph6 bisection counterexample certified to `exact_cut = dual_lb = 6 < 8`.
2. **Zero-Import `48/48` Standalone Verifier (`python -B reports/verification/check_046.py`)**:
   ```text
   EXP-046 FULL 48/48 standalone check: 48/48 graphs integer-LP + MILP-bisection + 2-manifold verified (perfect=15, spin_blind=15) | max_raw_diff=0.000e+00 | max_reagg=0.000e+00 | gates_indep=(True, True, True) | mismatches=0
   CHECK_EXIT=0
   ```
   Completed in `1m 31s` with `0` mismatches across all `48/48` adjacency and spin arrays, exact integer primal/dual HiGHS LP curvature certificates, independent status-aware HiGHS MILP min-bisection certificates, independent opposite-pair + oriented-boundary-kernel 2-manifold checks on all positives and negatives, and independent 10,000-rep bootstrap & 3-gate replay.

---

## 4. Check 3 — Independent Bit-Exact From-Scratch Trajectory Replay (`N = 48` Crystals)

Two crystallized `N = 48` primary runs (`s5` compact torus `torus-48-7-1` and `s6` compact Klein bottle `diagonal-8-6-0`) were independently replayed in memory directly from `np.random.SeedSequence([46046, 97])` through all `63` stages (`518,000` MC steps, terminating at `w8_7, T = 0.04`):

| Replayed Key | Initial ER State (`|E|`, deg range, `bip`) | First Ground-State Stage (`step`, `T`) | Remelted Later? | Terminal Step & `T` | Bit-Exact `A` Match | Bit-Exact `S` Match | Replay Wall Time |
|---|---|---|---:|---:|---:|---:|---:|
| `local_zsw_8w_eta20_N48_s5` (`torus-48-7-1`, `L=8`) | `|E| = 113`, `deg in [2, 12]`, `bip = False` | `w5_2` (`310,000`, `T = 0.46`) | `False` | `518,000`, `T = 0.04` | **`True`** | **`True`** | `30.40 s` |
| `local_zsw_8w_eta20_N48_s6` (`diagonal-8-6-0`, `L=8`) | `|E| = 99`, `deg in [1, 9]`, `bip = False` | `w8_3` (`486,000`, `T = 0.31`) | `False` | `518,000`, `T = 0.04` | **`True`** | **`True`** | `31.50 s` |

Both runs begin from genuinely non-bipartite, heterogeneous random ER graphs, evolve uninterrupted through all `518,000` MC steps (with `s6` crystallizing only in Wave 8 at step `486,000`, directly confirming the kinetic value of the 8-wave schedule), and match `results/EXP-046/final_graphs.npz` **bit-for-bit on both adjacency and spins**, proving zero early stopping and zero best-of-trajectory cherry-picking.

---

## 5. Check 4 — Full `48/48` Independent `A01` Intrinsic Flat-Surface Classification (`15` Crystals)

All `48/48` graphs in `results/EXP-046/final_graphs.npz` were classified directly via `research/astra/A01/surface.py:classify()` (zero metadata, spin, or face inputs). Agreement with `runs.csv` is **`48/48` (`0` mismatches)** across `spin_blind_flat_surface`, `perfect_flat_surface`, orientability, and `systole_f2`: **`8/12` at `N = 36`**, **`7/12` at `N = 48`**, and **`0/24` in `no_spin_8w_null`**.

| # | Run Key | `N` | Canonical `A01` Deck Class | Orientability | `|Aut|` | `L_sys` | Aspect | `A01` Shape Bin | MILP `bal_cut` (`lb`) | `d_s_loc_15` | `rw` | `r3b` |
|---:|---|---:|---|---|---:|---:|---:|---|---:|---:|---:|---:|
| 1 | `local_zsw_8w_eta20_N36_s2` | `36` | `torus-12-5-3` | `torus` | `72` | `8` | `1.0847` | `compact` | `16` (`16`) | `1.716405` | `4` | `1.058091` |
| 2 | `local_zsw_8w_eta20_N36_s3` | `36` | `torus-36-5-1` | `torus` | `72` | `6` | `1.3868` | `compact` | `12` (`12`) | `1.564145` | `6` | `1.133660` |
| 3 | `local_zsw_8w_eta20_N36_s4` | `36` | `diagonal-6-6-0` | `klein` | `24` | `6` | `1.0000` | `compact` | `12` (`12`) | `1.457147` | `6` | `1.138716` |
| 4 | `local_zsw_8w_eta20_N36_s5` | `36` | `torus-6-0-6` ($C_6 \square C_6$) | `torus` | `288` | `6` | `1.0000` | `compact` | `12` (`12`) | `1.678290` | `6` | `1.113657` |
| 5 | `local_zsw_8w_eta20_N36_s6` | `36` | `axial-6-6-0` | `klein` | `48` | `6` | `2.0000` | `compact` | `12` (`12`) | `1.706428` | `6` | `1.109810` |
| 6 | `local_zsw_8w_eta20_N36_s9` | `36` | `axial-6-6-0` | `klein` | `48` | `6` | `2.0000` | `compact` | `12` (`12`) | `1.706428` | `6` | `1.098748` |
| 7 | `local_zsw_8w_eta20_N36_s10` | `36` | `diagonal-6-6-0` | `klein` | `24` | `6` | `1.0000` | `compact` | `12` (`12`) | `1.457147` | `6` | `1.150895` |
| 8 | `local_zsw_8w_eta20_N36_s11` | `36` | `torus-18-4-2` | `torus` | `72` | `6` | `1.8439` | `compact` | `12` (`12`) | `1.356001` | `6` | `1.150895` |
| 9 | `local_zsw_8w_eta20_N48_s3` | `48` | `torus-12-2-4` | `torus` | `96` | `6` | `2.4083` | `intermediate` | `12` (`12`) | `1.361646` | `6` | `1.286219` |
| 10 | `local_zsw_8w_eta20_N48_s4` | `48` | `diagonal-6-8-0` | `klein` | `24` | `6` | `1.3333` | `intermediate` | `12` (`12`) | `1.586787` | `6` | `1.224239` |
| 11 | `local_zsw_8w_eta20_N48_s5` | `48` | `torus-48-7-1` | `torus` | `192` | `8` | `1.0000` | `compact` | `16` (`16`) | `1.929202` | `6` | `1.152751` |
| 12 | `local_zsw_8w_eta20_N48_s6` | `48` | `diagonal-8-6-0` | `klein` | `32` | `8` | `1.3333` | `compact` | `16` (`16`) | `1.862354` | `6` | `1.142522` |
| 13 | `local_zsw_8w_eta20_N48_s7` | `48` | `diagonal-8-6-0` | `klein` | `32` | `8` | `1.3333` | `compact` | `16` (`16`) | `1.862354` | `6` | `1.154576` |
| 14 | `local_zsw_8w_eta20_N48_s10` | `48` | `diagonal-6-8-0` | `klein` | `24` | `6` | `1.3333` | `intermediate` | `12` (`12`) | `1.586787` | `6` | `1.233628` |
| 15 | `local_zsw_8w_eta20_N48_s11` | `48` | `diagonal-6-8-0` | `klein` | `24` | `6` | `1.3333` | `intermediate` | `12` (`12`) | `1.586787` | `6` | `1.238304` |

- **Thin-Surface Loophole Check — ZERO THIN SURFACES (`0/15`)**: Under `A01`'s exact `shape(N, L)` rule (`compact` if $L^2 \ge N$; `thin` if $16 L^2 \le 9 N$; else `intermediate`), `N = 36` yields **`8/8` `compact`** across **`6` distinct classes**, and `N = 48` yields **`3/7` `compact` (`L_sys = 8`, `bal_cut = 16`) + `4/7` `intermediate` (`L_sys = 6`, `bal_cut = 12`)** across **`4` distinct classes**, with **`0/15` `thin` surfaces**.
- **Anisotropy Caveat Note**: `N = 48, s3` (`torus-12-2-4`) has aspect ratio `2.4083` (still `intermediate` since $16 \cdot 6^2 = 576 > 432$, with `bal_cut = 12` and `rw = 6`), which lowers its individual `d_s_loc_15` to `1.3616`. Meanwhile `s5`, `s6`, `s7` are high-systole compact `L = 8` quotients (`bal_cut = 16`, `aspect = 1.00–1.33`).

---

## 6. Check 5 — Hostile Audit of All `33` Atomic Gate Inequalities, `d_s_loc_15` Margin & Non-Crystallized Runs

### 6.1 Complete Atomic Gate Margin Ledger (`33/33` PASSED)

| Atomic Condition | Observed Value | Pre-Registered Rule | Signed Margin | Status |
|---|---:|---|---:|---|
| `H083a.1a` `perf_36` | `8` | `>= 5` | `+3` | PASS |
| `H083a.1b` `perf_48` | `7` | `>= 3` | `+4` | PASS |
| `H083a.2a` `bip_36` | `12` | `>= 10` | `+2` | PASS |
| `H083a.2b` `zmag_36` | `12` | `>= 10` | `+2` | PASS |
| `H083a.2c` `mean_deg_36` | `4.000000` | `in [3.98, 4.02]` | `+0.020000` | PASS |
| `H083a.2d` `bip_48` | `12` | `>= 10` | `+2` | PASS |
| `H083a.2e` `zmag_48` | `12` | `>= 10` | `+2` | PASS |
| `H083a.2f` `mean_deg_48` | `4.000000` | `in [3.98, 4.02]` | `+0.020000` | PASS |
| `H083a.3a` `rms_kappa_36` | `0.024987` | `<= 0.060` | `+0.035013` | PASS |
| `H083a.3b` `frac_flat_edges_36` | `0.976852` | `>= 0.90` | `+0.076852` | PASS |
| `H083a.3c` `frac_edges_in_2sq_36` | `0.976852` | `>= 0.88` | `+0.096852` | PASS |
| `H083a.3d` `frac_edges_in_gt2_sq_36` | `0.003472` | `<= 0.06` | `+0.056528` | PASS |
| `H083a.3e` `rms_kappa_48` | `0.031916` | `<= 0.080` | `+0.048084` | PASS |
| `H083a.3f` `frac_flat_edges_48` | `0.960069` | `>= 0.86` | `+0.100069` | PASS |
| `H083a.3g` `frac_edges_in_2sq_48` | `0.960069` | `>= 0.84` | `+0.120069` | PASS |
| `H083a.3h` `frac_edges_in_gt2_sq_48` | `0.009549` | `<= 0.08` | `+0.070451` | PASS |
| `H083a.4a–d` `no_spin_8w_null` (`bip`, `perf` at `36, 48`) | `0, 0, 0, 0` | `== 0` each | exact `0` | PASS |
| `H083b.1a–b` `n_3conn_36`, `all_bal_cert_36` | `12`, `True` | `== 12`, `== True` | exact | PASS |
| `H083b.1c` `min_bal_cut_dual_lb_36` | `12` | `>= 8` | `+4` | PASS |
| `H083b.1d–e` `n_3conn_48`, `all_bal_cert_48` | `12`, `True` | `== 12`, `== True` | exact | PASS |
| `H083b.1f` `min_bal_cut_dual_lb_48` | `12` | `>= 8` | `+4` | PASS |
| `H083b.2a` `mean_dist.ci_lo(48) - ci_hi(36)` | `3.4580 - 3.0788 = +0.3792` | `> 0` | `+0.379191` (`min48 - max36 = +0.2135`) | PASS |
| `H083b.2b` `r3b_36` (`denom = 12/12`) | `1.104769` (`50`-rewire `1.102727`) | `>= 1.06` | `+0.044769` (`+0.042727`) | PASS |
| `H083b.2c` `r3b_48` (`denom = 12/12`) | `1.177539` (`50`-rewire `1.177127`) | `>= 1.12` | `+0.057539` (`+0.057127`) | PASS |
| **`H083b.3a` `d_s_loc_15(48)`** | **`1.734979`** | **`>= 1.72`** | **`+0.014979` (tightest margin)** | **PASS** |
| `H083b.3b` `reeb_1width(48)` | `6.000000` (`12/12` exact `6`) | `>= 5.50` | `+0.500000` | PASS |
| `H083c.1a` `sb_adv_36` (`8/12` vs `0/12`) | `+0.666667` | `> 0` | `+0.666667` (`p = 0.00391`) | PASS |
| `H083c.1b` `sb_adv_48` (`7/12` vs `0/12`) | `+0.583333` | `> 0` | `+0.583333` (`p = 0.00781`) | PASS |

- **Independent `50`-rewire audit of `r3b`**: Replacing the runner's `5` bipartite rewires per graph with `50` fresh independent bipartite rewires (`SeedSequence([99046, 1])`) shifts `r3b_36` by only `-0.002042` (`1.102727 >= 1.06`) and `r3b_48` by only `-0.000412` (`1.177127 >= 1.12`), ruling out rewire-sampling noise.
- **Independent `20,000`-rep bootstrap of `mean_dist` growth**: `N = 36` CI `[2.9862, 3.0778]` (range `[2.9143, 3.1429]`) vs `N = 48` CI `[3.4572, 3.6348]` (range `[3.3564, 3.8723]`). Even the raw minimum at `N = 48` exceeds the raw maximum at `N = 36` by `+0.2135`.

### 6.2 Hostile Dissection of the Tightest Margin (`d_s_loc_15 = 1.734979 >= 1.72` at `N = 48`)

As hostile reviewer, I specifically attacked `d_s_loc_15` at `N = 48` (`mean = 1.734979`, `sd = 0.171350`, `min = 1.361646`, `max = 1.929202`):
1. **Narrow ensemble margin**: The margin above `1.72` is `+0.014979` (`+0.87%`); an independent 20,000-rep bootstrap yields 95% CI `[1.6388, 1.8226]` with `P_boot(mean >= 1.72) = 0.6413`. Leave-one-out sensitivity shows dropping `s5` (`1.9292`) or `s1` (`1.9041`) puts the remaining 11-run mean marginally below `1.72` (`1.7173` and `1.7196`, respectively), while dropping any of the other `10` seeds keeps it above `1.72`.
2. **Crystal vs non-crystal decomposition**:
   - `3` **compact `L_sys = 8` crystals** (`s5, s6, s7`): mean `d_s_loc_15 = 1.884636` (strictly exceeding the $C_6 \square C_8$ reference `1.8337`).
   - `4` **intermediate `L_sys = 6` crystals** (`s3, s4, s10, s11`): mean `d_s_loc_15 = 1.530502` (`1.3616` for `torus-12-2-4` and `1.5868` for `diagonal-6-8-0` $\times 3$).
   - Pooled `7` crystals: mean `1.682274 < 1.72`.
   - `5` **non-crystallized defective 4-regular bipartite runs** (`s0, s1, s2, s8, s9`): mean `1.808767`.
3. **Why this is NOT a veto**: (a) The pre-registered gate is the exact 12-run ensemble mean `>= 1.72`, which literally passes (`1.734979 >= 1.72`), and Astra Audit #2 Section 3.3 explicitly forbids moving registered thresholds after seeing data; (b) `d_s_loc_15` dips on `diagonal-6-8-0` and `torus-12-2-4` because a `t = 15` lazy random walk feels wraparound along `L_sys = 6` at `N = 48`, NOT because of 1D tube collapse (`0/15` thin surfaces; `12/12` `reeb_1width = 6.00`; `12/12` exact MILP `bal_cut >= 12`). Nonetheless, this finding must remain permanently visible in the record and motivates intrinsic `A01` geometry metrics in `EXP-048`.

### 6.3 Exact Clopper–Pearson 95% CIs & Exact One-Sided Paired Sign Tests (`H083c`)

| Comparison / Cell | Binary Count | Rate / Paired Adv. | Exact Clopper–Pearson 95% CI | Exact One-Sided Sign-Test `p` |
|---|---:|---:|---|---:|
| `local_zsw_8w_eta20` `N = 36` (`perfect` = `spin_blind`) | `8 / 12` | `66.67%` | `[0.348876, 0.900754]` | — |
| `local_zsw_8w_eta20` `N = 48` (`perfect` = `spin_blind`) | `7 / 12` | `58.33%` | `[0.276670, 0.848348]` | — |
| `local_zsw_8w_eta20` Pooled (`N = 36 + 48`) | `15 / 24` | `62.50%` | `[0.405936, 0.812007]` | — |
| `no_spin_8w_null` `N = 36` (`perfect` = `spin_blind`) | `0 / 12` | `0.00%` | `[0.000000, 0.264648]` | — |
| `no_spin_8w_null` `N = 48` (`perfect` = `spin_blind`) | `0 / 12` | `0.00%` | `[0.000000, 0.264648]` | — |
| `no_spin_8w_null` Pooled (`N = 36 + 48`) | `0 / 24` | `0.00%` | `[0.000000, 0.142474]` | — |
| **`H083c` Paired `N = 36`** (`n10 = 8, n01 = 0`) | `8 vs 0` | `+0.6667` | — | **`2^-8 = 0.00390625`** (PASS) |
| **`H083c` Paired `N = 48`** (`n10 = 7, n01 = 0`) | `7 vs 0` | `+0.5833` | — | **`2^-7 = 0.00781250`** (PASS) |
| **Pooled Paired `N = 36 + 48`** (`n10 = 15, n01 = 0`) | `15 vs 0` | `+0.6250` | — | **`2^-15 = 3.0518e-05`** |

### 6.4 Complete Audit of All `9` Non-Crystallized Primary Runs (`24/24` Clean Regularity & 4-Connectivity)

Across ALL `24/24` `local_zsw_8w_eta20` runs (both crystals and non-crystals): **`24/24` `frac_deg4 = 1.0`**, **`24/24` `odd_cycle_free = True`**, **`24/24` `zero_mag = True`**, **`24/24` `sum_cong = 0`**, **`24/24` `node_connectivity = 4`**, and **`24/24` exact MILP `bal_cut = bal_cut_dual_lb >= 12`**. Every single one of the `9` non-crystallized runs is a clean residual dislocation state:

| Run Key | `gap` to `-2\|J\|N` | Squares | Non-Flat Edges (`\kappa` histogram) | `frac_flat` | MILP `bal_cut` (`lb`) | `d_s_loc_15` | `rw` |
|---|---:|---:|---|---:|---:|---:|---:|
| `N36_s0` | `3.75` | `35/36` | `6` (`-0.25: 5, +0.25: 1`) | `0.9167` | `12` (`12`) | `1.6329` | `6` |
| `N36_s1` | `3.75` | `35/36` | `6` (`-0.25: 5, +0.25: 1`) | `0.9167` | `12` (`12`) | `1.6329` | `6` |
| `N36_s7` | `5.00` | `35/36` | `2` (`-0.50: 2`) | `0.9722` | `14` (`14`) | `1.6898` | `4` |
| `N36_s8` | `3.75` | `35/36` | `6` (`-0.25: 5, +0.25: 1`) | `0.9167` | `12` (`12`) | `1.6329` | `6` |
| `N48_s0` | `6.25` | `47/48` | `10` (`-0.25: 7, +0.25: 3`) | `0.8958` | `14` (`14`) | `1.7731` | `6` |
| `N48_s1` | `5.00` | `46/48` | `8` (`-0.25: 8`) | `0.9167` | `14` (`14`) | `1.9041` | `6` |
| `N48_s2` | `5.00` | `48/48` | `8` (`-0.25: 4, +0.25: 4`) | `0.9167` | `12` (`12`) | `1.7177` | `6` |
| `N48_s8` | `8.75` | `46/48` | `14` (`-0.25: 11, +0.25: 3`) | `0.8542` | `16` (`16`) | `1.8488` | `6` |
| `N48_s9` | `3.75` | `47/48` | `6` (`-0.25: 5, +0.25: 1`) | `0.9375` | `12` (`12`) | `1.8002` | `6` |

---

## 7. Check 6 — Bit-Exact Visual Verification

- **`results/EXP-046/wave8_movie_data.json` vs `final_graphs.npz` (`N = 48, seed = 0`, `10` frames ending at `w8_7, step = 518,000, T = 0.04`)**:
  - `local_zsw_8w_eta20`: `eq_A = True`, `eq_S = True`, `edge_flat_exact = True`, `sum_cong = 0 == 0`, `is_bipartite = True`, `rms = 0.081`, `frac_flat = 0.896`, `mean_dist = 3.43`. (Notably, pre-locked `seed = 0` is a non-crystallized near-flat defective run, confirming zero post-hoc visual cherry-picking.)
  - `no_spin_8w_null`: `eq_A = True`, `eq_S = True`, `edge_flat_exact = True`, `sum_cong = 0 == 0`, `is_bipartite = False`, `rms = 0.101`, `frac_flat = 0.438`, `mean_dist = 3.29`.
- **Interactive HTML5 Viewer (`visualizations/interactive/exp046_8wave_local_zswitch_live.html`)**: Extracted `const DATA = ...` JSON payload (`42,493` bytes) matches `results/EXP-046/wave8_movie_data.json` **bit-for-bit (`True`)**.
- **Animated 3D GIF (`assets/exp046-8wave-local-zswitch.gif`)**: Independent in-memory re-render from `wave8_movie_data.json` produces **`654,848` bytes = `654,848` bytes** (`50` frames, `SHA-256 = 0234e4eef101d08a2c71bd5e02f80abbfc423fb6f72100737d849a6a5d1fdf52`) — **100% byte-for-byte identical**.

---

## 8. Check 7 — Binding Stage 2 `SPACE` Promotion Ruling & Next-Frontier Recommendation (`EXP-048`)

### 8.1 Astra Cross-Model Audit #2 Section 3.3 & `SPECIFICATION.md` Section 5 Compliance Checklist

| Binding Promotion Requirement | Verified Evidence in `EXP-046` | Status |
|---|---|---|
| Pre-data reconciliation of kinetic & schedule definitions + `N = 5` $K_{2,3}$ Boltzmann test at actual `wolff_every = 10` & move mixes | `1bff09f` < `3560b94` < `1262385`; `tests/test_exp046.py` passes `3/3` testing BOTH `(0.50, 0.35, 0.15)` and `(0.01, 0.94, 0.05)` | **SATISFIED** |
| Exact HiGHS MILP min-bisection certificates replacing Fiedler heuristic + regression lock on Astra 36-vertex counterexample | `48/48` certified; Astra graph6 locked to `exact_cut = dual_lb = 6`; all `24/24` primary runs `bal_cut = dual_lb >= 12 >= 8` | **SATISFIED** |
| Complete `48/48` zero-import standalone verifier (exact integer LP + MILP + opposite-pair 2-manifold + independent gates) | `reports/verification/check_046.py`: `48/48`, `0` mismatches, `max_raw_diff = 0.000e+00`, `max_reagg = 0.000e+00` | **SATISFIED** |
| Unchanged, unweakened two-size hit thresholds (`>= 5/12` at `N = 36`, `>= 3/12` at `N = 48`) & full `H083a` + `H083b` pass on fresh terminal states | `8/12` (`N = 36`) and `7/12` (`N = 48`); `33/33` atomic inequalities passed; bit-exact replay proves zero early stopping | **SATISFIED** |
| Strictly positive paired mean advantage on spin-blind flat surfaces (`H083c`) at BOTH sizes with uncertainty disclosed | `N = 36`: `+0.6667` (`8/12 vs 0/12`, `p = 0.00391`); `N = 48`: `+0.5833` (`7/12 vs 0/12`, `p = 0.00781`); pooled `p = 3.05e-5` | **SATISFIED** |
| Independent Role 6 audit of `A01` Deck classifications (confirming zero thin-only collapse) & bit-exact visuals with zero defects | `48/48` `A01` exact match; **`0/15` thin** (`11/15` compact, `4/15` intermediate across `6` & `4` classes); bit-exact GIF/HTML/movie | **SATISFIED** |

### 8.2 Binding Ruling, Scoped Claim & Mandatory Reservations for `SPACE: 4/4`

- **Binding Ruling**: **ACCEPT** advancement of **Stage 2 `SPACE: 2/4 -> 3/4`** and **Evidence Ledger `13/28 -> 14/28`** (`METRIC 3, SPACE 3, LOCALITY 2, TIME 2, OBJECTS 2, SCALE 2, REALITY 0`; `proved_theorems = 16`).
- **Mandatory Reservations (Blocking `SPACE: 4/4` until resolved)**:
  1. **Larger-$N$ Scaling (`N >= 64`)**: `EXP-046` settles finite production only at `N = 36, 48`; `N = 64` (and ideally `N = 96`) scaling with non-vanishing systole ratio $L_{\mathrm{sys}} / \sqrt{N}$ remains open.
  2. **Finite-Time Kinetic Annealing vs Thermodynamic Equilibrium Selection**: Elementary move steps obey exact detailed balance at fixed $(T, p_{\mathrm{add\_del}}, p_{\mathrm{local}}, p_{\mathrm{global}})$, but the time-varying 8-wave annealer is finite-time optimization, NOT canonical equilibrium sampling.
  3. **Thin-Family Asymptotic Mass**: `A01` proved that labelled equilibrium mass inside the exact flat sector concentrates on thin surfaces asymptotically; `0/15` thin surfaces at `N = 36, 48` reflects finite-size kinetic annealing bias and does NOT refute thin-family asymptotic dominance without an additional geometric mechanism.
  4. **Prior & Locality Scope**: The rule retains a soft degree-4 valence penalty $\lambda \sum (d_i - 4)^2$, hard global connectivity, and nonlocal updates (`Wolff` cluster flips + `p_global_sw = 0.05`); it does not yet isolate AF spin-alternation from a `J = 0` `-3|E|` edge-reward control or factorize schedule vs move-kernel contributions.

### 8.3 Next-Frontier Recommendation (`EXP-048`)

Per Astra Cross-Model Audit #2 Section 3.2 & Section 4, the highest-value next experiment for Neon is **`EXP-048` (`N = 64` Scaling & Mechanism-Isolation Control)**:
1. Freeze the exact `EXP-046` Theorem 1 Hamiltonian (`J = -3.00, gamma = 10.0, lam = 7.5, eta = 2.00`) and 8-wave high-local $z$-switch kernel at **`N = 64`** (`n = 12` fresh paired seeds, matched steps per vertex) to test prospective crystallization beyond `N = 48`.
2. Include two decisive causal controls on identical paired ER starts: (i) a **`J = 0` edge-reward `-3|E|` control** (distinguishing AF bipartitioning from pure edge densification), and (ii) a **matched-step monotone-cooling vs 8-wave** (and/or local-vs-global switch) ablation isolating kinetic mechanism.
3. Replace fixed-`t` `d_s_loc_15` as the primary anti-tube gate with **intrinsic `A01` `L_sys / sqrt(N)`, shape-bin fractions (`compact`/`intermediate`/`thin`), exact MILP min-bisection, and time-rescaled return curves**, directly addressing the `N = 48` `d_s_loc_15` boundary-wrap caveat documented in Section 6.2.
