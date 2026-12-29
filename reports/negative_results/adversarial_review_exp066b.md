# Adversarial Audit (Role 6) — Independent Skeptical Verification of `EXP-066b` (`H100a`, `H100b`, `H100c`) & Binding Stage 3 `LOCALITY: 2/4 -> 3/4` Adjudication

**Reviewer**: Role 6 (Hostile Independent Skeptical Referee & Stage 3 `LOCALITY` Adjudicator)  
**Date**: 2026-12-29  
**Audited Commit HEAD**: `5779559`  
**Audited Commits & Immutable Artifacts**:
- **Pre-Registration**: `experiments/EXP-066b/SPECIFICATION.md` (commit `11d27da`, `2026-12-29 09:04:20 UTC`)
- **Runner, Pre-Data Unit Tests, Standalone Verifier & Visualizer**: `experiments/EXP-066b/run_exp066b.py`, `tests/test_exp066b.py`, `reports/verification/check_066b.py`, `src/emergence/visualize_exp066b.py` (commit `7bf2f08`, `2026-12-29 09:07:15 UTC`)
- **Primary Data & Warm-Paper Figure**: `results/EXP-066b/final_graphs.npz`, `results/EXP-066b/runs.csv`, `results/EXP-066b/summary.json`, `assets/exp066b-locality-3of4.png` (commit `5779559`, `2026-12-29 09:38:41 UTC`)
- **Inherited Audited Engine & Companion Theorem**: `experiments/EXP-066/run_exp066.py` (untouched since commit `4d2c89d`), Theorem #26 (`mathematics/proofs/continuous_plaquette_locality_theorem.md`, certified `[DERIVED]` with `6` Lean 4.37.1 machine-verified core proofs in `mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean`, `50/50` total kernel-verified theorems)

---

## 1. Executive Summary & Binding Rulings

1. **Pre-Registered Gate Verdicts — `H100a [OBSERVED]`, `H100b [OBSERVED]`, `H100c [OBSERVED]` (`3/3 PASS`, `22/22` Sub-Checks, ZERO Threshold Relaxation)**:
   - **`H100a` (`OBSERVED`, `7/7` sub-checks PASS)**: Continuous all-to-all $P_3(W)$ plaquette Phase 1 ALONE (`A1`, zero MCMC, dense $W_0 \in [0.4, 0.6]$, interior coupling $J_1 = -108.0$) collapsed `16/16` runs to exact binary (`p1_max_nonbin = 0.0`), connected, bipartite, triangle-free, $|M(S^{(1)})| = 0$ graphs that beat bipartite-matched shuffled webs **`16/16`** on both `mean_dist` and `squares`, with growing spatial extension (`p1_dist_ratio_bip = 1.0981 -> 1.1311`, `p1_squares = 45.25 -> 61.38`, `p1_rms_kappa = 0.1820 / 0.1992`) and **`16/16` certified-optimal symmetric `150 s` HiGHS MILP** separation at `N = 48` (`12.875 vs 16.000`, **`8W/0L`, exact one-sided sign test `p = 0.00390625`**).
   - **`H100b` (`OBSERVED`, `10/10` sub-checks PASS)**: 100% strictly local radius-$\le 3$ Phase 2 (`A`, zero global moves, zero Wolff, zero Tarjan/BFS, zero target-degree `4`) preserved `16/16` connectivity, bipartiteness, zero triangles, and 3-vertex-connectivity (`frac_d4 = 0.8646 / 0.9063`, `rms_kappa = 0.1211 / 0.1344`, `squares = 45.50 / 59.13`), cleanly cured `EXP-066`'s `N64_s4` retention miss (**`56.76%` mean, `min = 42.71%`** at `N = 48` = `3.41x` random bipartite chance; **`52.83%` mean, `min = 43.85%`** at `N = 64` = `4.23x` chance; **`16/16` strictly above the `35.0%` floor by `+7.71` to `+8.85` percentage points**), retained initial $W_0$ memory on **`16/16`** runs (`pooled w0_on_A = 0.5389 vs w0_off_A = 0.4966`, individual Welch `t`-test `max_p = 2.84e-07`), beat BOTH bipartite-matched and general shuffled webs **`16/16`** on `mean_dist`, `diam`, and `lambda2` with strict size scaling (`dist_ratio_bip = 1.1268 -> 1.1805`, `mean_dist = 3.401 -> 3.852`, `lambda2 = 0.443 -> 0.321`), cleared **`32/32` certified-optimal symmetric `150 s` HiGHS MILP** Goldilocks 2D cuts at `N = 48` (`mean = 13.125`, `min = 12 >= 10` above 1D tube `8`, **`8W/0L` vs `bip_shuf = 16.313, p = 0.00391`**, **`7W/0L/1T` vs `gen_shuf = 15.375, p = 0.00781`**), and cleared anti-1D/anti-tube geometry (`d_s_loc_15 = 1.730 / 1.850`, `reeb_1width = 5.75 / 6.00`).
   - **`H100c` (`OBSERVED`, `5/5` sub-checks PASS)**: Paired dense-start causal controls confirm both mechanisms: (i) removing the continuous plaquette term (`af_ablate_b0`, $\beta = 0$) collapses Phase 1 back to random bipartite expanders (`p1_dist_ratio_bip = 1.0042 / 0.9965 <= 1.02`), losing `16/16` on `p1_dist_ratio_bip`, `p1_squares`, and `p1_rms_kappa`, and losing `15/16` on Phase-2 edge retention (`p = 2.59e-04`, means `38.56% / 30.89%`); (ii) flipping spin sign to Hebbian-positive (`hebb_pos_plaq`, $J > 0$) yields `0/16` bipartite graphs (`16/16` `triangles > 0`, `110` total terminal triangles) and loses `16/16` on terminal `squares` (`31.25 / 40.00` vs `45.50 / 59.13`).

2. **Binding Ledger Ruling on Stage 3 `LOCALITY` — `PROMOTE LOCALITY 2/4 -> 3/4` (Total Ledger `14/28 -> 15/28`)**:
   - Under Project Emergence's 4-check evidence rubric (`found`, `held`, `non-circular`, `settled`), `EXP-066b` unambiguously earns the **3rd check (`non-circular`)** for Stage 3 `LOCALITY`:
     - **Check 1 (`found`)**: Emergent locality from all-to-all couplings + formal obstructions & theorems (`EXP-008v`, `EXP-060`, `EXP-066`, Theorem #22, Theorem #26).
     - **Check 2 (`held`)**: Clean `3/3` pre-registered gates (`22/22` sub-checks, zero threshold loosening) on a fresh disjoint seed stream (`[660662, 137]`) inside both compute (`824.59 s <= 1500 s`) and archive (`0.589 MB <= 15 MB`) budgets, backed by certified Theorem #26 and `50/50` Lean 4.37.1 kernel-verified proofs.
     - **Check 3 (`non-circular`)**: Verified 100% free of hidden coordinates, 2D face lists, target-degree `4`, Wolff cluster flips, Tarjan/BFS connectivity guards, global MCMC moves, Phase-1 erasure, and asymmetric MILP or non-bipartite null leaks. Both Role 6 prescriptions from `adversarial_review_exp066.md` Section 5 (interior $J_1 = -108.0 \in (84, 112)$ and symmetric `150 s` certified MILP) succeeded prospectively without touching a single frozen threshold.
   - **Explicit Scope & Strict Reservation of `LOCALITY 4/4` (`settled`)**:
     - Stage 3 `LOCALITY` stops strictly at **`3/4`** (`non-circular`, near-flat emergent 2D bipartite sheets from continuous all-to-all couplings without Phase-1 erasure).
     - **`LOCALITY 4/4` (`settled`) remains explicitly open** and requires: (i) simultaneously achieving **exact defect-free `rms_kappa == 0` closed flat 2D manifolds** (`0/16` perfect flat surfaces crystallized under `EXP-066b`'s cool edge-retaining Phase-2 schedule, which terminates at `frac_d4 = 86.5%–90.6%, rms_kappa = 0.121–0.134`), (ii) certified sub-expander scaling beyond `N = 64`, and (iii) an independent cross-model audit of the full `EXP-066/066b` + Theorem #26 package.
   - **Two Required Public-Framing Disclosures** (Section 4): (a) `hebb_pos_plaq` ($J > 0$) is **not** a random expander — its $P_3$ plaquette term still induces non-expander spatial extension (`p1_dist_ratio_bip = 1.245` at `N = 64`), partly amplified by non-bipartite shuffled-null fallback (`3.15` vs `3.26`) and triangle-clustered narrow webs (`reeb_1width = 5.00 / 5.50`, `d_s_loc_15 = 1.743 < 1.82`), so AF ($J < 0$) is specifically necessary for **bipartite triangle-free 2D square-sheet geometry**, not for raw stretching alone; (b) `perfect_flat_surface_count == 0` across all `48/48` runs must always be stated openly alongside the near-flat `rms_kappa = 0.121 / 0.134` result.

---

## 2. Check 1 — Strict 3-Commit Provenance, Zero-Threshold-Relaxation & Budgets

### 2.1 Strict Linear Chronological Git Ancestry & Zero Post-Data Edits

Linear ancestry verified via `git merge-base --is-ancestor`:
- `11d27da < 7bf2f08`: exit code `0` (`True`)
- `7bf2f08 < 5779559`: exit code `0` (`True`)

| Stage | Commit | Exact UTC Timestamp | Touched Files | Audit Verdict |
|---|---|---|---|---|
| 1. Pre-Registration | `11d27da` | `2026-12-29 09:04:20 UTC` | `experiments/EXP-066b/SPECIFICATION.md` (`82` lines) | Frozen strictly before code & data |
| 2. Implementation, Tests, Verifier & Visualizer | `7bf2f08` | `2026-12-29 09:07:15 UTC` | `experiments/EXP-066b/run_exp066b.py` (`194`), `reports/verification/check_066b.py` (`363`), `src/emergence/visualize_exp066b.py` (`184`), `tests/test_exp066b.py` (`65`) | Strictly after spec (`+2m 55s`) & before data |
| 3. Primary Data & Figure | `5779559` | `2026-12-29 09:38:41 UTC` | `results/EXP-066b/final_graphs.npz` (`238,685 B`), `runs.csv` (`36,107 B`), `summary.json` (`13,836 B`), `assets/exp066b-locality-3of4.png` (`329,341 B`) | Strictly after code (`+31m 26s`); zero code/spec edits |

- **Zero post-data tampering**: `git diff --stat 7bf2f08..5779559 -- experiments/EXP-066b/SPECIFICATION.md experiments/EXP-066b/run_exp066b.py tests/test_exp066b.py reports/verification/check_066b.py src/emergence/visualize_exp066b.py` returned empty output (`0` lines modified).
- **Inherited engine immutability**: `git log -n 2 --oneline -- experiments/EXP-066/run_exp066.py` confirms `run_exp066.py` has NOT been modified since its pre-data `EXP-066` commit `4d2c89d`.

### 2.2 Exact 22-Sub-Check Diff (`H100a/b/c` vs `EXP-066`'s `H096a/b/c`) & Seed Disjointness

- **Programmatic zero-relaxation lock**: `experiments/EXP-066b/run_exp066b.py:evaluate_gates()` calls `base.evaluate_gates(df)` from immutable `experiments/EXP-066/run_exp066.py` verbatim and only renames the three top-level gate keys (`H096a/b/c -> H100a/b/c`). Line-by-line inspection of `experiments/EXP-066b/SPECIFICATION.md` vs `experiments/EXP-066/SPECIFICATION.md` and `reports/verification/check_066b.py` vs `check_066.py` confirms **all `22/22` pass/fail sub-check thresholds are 100% identical (zero threshold relaxation)**.
- **Seed stream disjointness**: Full repository scan of `experiments/EXP-*/run_exp*.py` confirms `SEED_STREAM = (660662, 137)` is strictly unique and disjoint from `EXP-066` `(66066, 131)`, all prior experiments `EXP-001e..068`, and all in-memory pilot runs `(990662, 7)`.
- **Compute & archive budgets**:
  - **Wall-clock runtime**: **`824.59 s <= 1500 s`** (`jit = 99.99 s`, `sim = 171.14 s`, `milp = 553.45 s`; margin **`+675.41 s`**) — **`PASS`**.
  - **Archive size**: Total across all `4` archived data + figure files is **`617,969 bytes = 0.5893 MB <= 15 MB`** (`results/EXP-066b/*` = `288,628 B = 0.2753 MB`; `assets/exp066b-locality-3of4.png` = `329,341 B = 0.3141 MB`) — **`PASS`**.
- **Text hygiene**: Regex scans across all `5` `EXP-066b` spec/code/test/verifier/visualizer files found **`0` Cyrillic characters** and **`0` model names**.

---

## 3. Check 2 — Zero-Circularity Lock, Unit Tests, Lean 4 Proofs & Independent Data / LP / MILP / Replay Verification

### 3.1 Zero-Circularity Engine & Automated Test Suite

- **Engine audit**: `run_exp066b.py` runs the exact pre-audited zero-coordinate, zero-target-4, zero-Wolff (`wolff_every = 0`), zero-Tarjan/BFS engine from `run_exp066.py`, with:
  - Phase 1 interior-band coupling `J1 = -108.0` strictly inside `(6*alpha1, 8*alpha1) = (84.0, 112.0)` (`r = |J1|/alpha1 = 7.714`, `alpha1 = 14.0`, `eta1 = 4.0`, `beta1 = 45.0`; `hebb_pos_plaq`: `+108.0`; `af_ablate_b0`: `-98.0, beta1 = 0.0`).
  - Symmetric `MILP_TIME_LIMIT = 150.0 s` (`mip_rel_gap = 0.0`), executed sequentially in the main process with zero thread contention across all `48` `N = 48` instances (`8` `A1`, `8` `sh1_bip`, `8` `A`, `16` `sh2_bip`, `8` `sh2_gen`).
- **Automated unit test & Lean 4.37.1 proof verification** (`pytest -v tests/test_exp066b.py tests/test_exp066.py tests/test_lean_proofs.py`):
  - **`10 passed in 7.25 s`** (`exit = 0`), verifying: (i) `EXP-066b` frozen interior band, `MILP_TIME_LIMIT = 150.0`, paired dense starts, disjoint seed stream, exact analytical gradient and $S_N$ equivariance at `J1 = -108.0`; (ii) `EXP-066` $P_3$ identity, ORC sandwich, Lyapunov hypercube collapse, strict-locality source lock, and exact all-728-graph $N = 5$ Boltzmann detailed balance; and (iii) **`50/50` Lean 4.37.1 kernel-verified theorems** (`lake build` + `#print axioms` audit: zero `sorry`, zero `native_decide`, zero custom axioms).

### 3.2 Independent Hostile Verification of All `48/48` Archived Runs, `20/20` HiGHS LPs & Unaudited Bit-Exact Replay

An independent zero-import scratch audit script verified every archived graph in `results/EXP-066b/final_graphs.npz` directly against `runs.csv` and `summary.json`:

1. **Full `48/48` `A1` and `A` topological, spectral, metric, retention & Lean-bound check**:
   - Checked symmetry, zero diagonal, binary domain `{0, 1}`, dense `W0 in [0.4, 0.6]`, connectivity, bipartiteness, `|M(S1)|`, `m_edges`, `frac_d4`, `triangles`, `squares`, `sum_cong`, `diam`, `mean_dist`, `lambda2`, `d_s_loc_15`, `reeb_1width`, `node_connectivity`, `inter_edges`, `edge_retention`, `w0_on_A_mean`, `w0_off_A_mean`, and the Lean 4 retention step-bound `inter_edges >= m1 - p2_acc_del - 2 * p2_acc_ls`.
   - Result: **`0` integer mismatches, `0` float mismatches (`max_non_f32_diff = 2.665e-15`), `0` Lean retention bound violations** across all `48/48` runs.
   - **Independent $W_0$ memory significance (`af_plaq_local`)**: One-sided Welch `t`-test comparing `W0` on terminal edges `A` vs non-edges passes **`16/16` individually at `p < 0.05`**, with **`max_p = 2.8443e-07`** (every single run clears `p < 1e-6`; pooled `w0_on_A = 0.5389` vs `w0_off_A = 0.4966`).
2. **Independent HiGHS LP `rms_kappa` spot-checks (`20` graphs)**:
   - Independently solved exact lazy ($\alpha = 1/2$) Wasserstein-1 transportation LPs via `scipy.optimize.linprog(..., method="highs")` across all `16/16` `af_plaq_local` terminal graphs (`N = 48, 64`) plus `4` additional graphs (`af_plaq_local_N48_s0 A1`, `af_plaq_local_N64_s4 A1`, `af_ablate_b0_N48_s0 A`, `hebb_pos_plaq_N64_s4 A`).
   - Result: **`20/20` exact agreement (`max_lp_diff = 2.776e-17`)**, `0` mismatches on `rms_kappa` and `frac_flat_edges`.
3. **Unaudited seed bit-exact trajectory replay**:
   - Independently replayed **`af_plaq_local_N48_s3`** (distinct from `check_066b.py`'s `s0` replays) from scratch from `SeedSequence([660662, 137])`: reproduced **`A1`, `S1`, `A`, `S`, and all `4` MILP shuffled graphs bit-for-bit (`np.array_equal == True`)**.
4. **Minor non-blocking verifier hygiene observation**:
   - In `reports/verification/check_066b.py:154`, the fallback branch for `not is_opt` computes `cut_lb` from `res.fun` (primal UB) instead of `res.mip_dual_bound`. Because `48/48` MILPs converge with `is_opt == True` (`primal == dual`) and `check_066b.py` asserts `ex_o == True` on every instance, this branch is dead code in `EXP-066b` and does not affect any verification result, but future verifiers should use `res.mip_dual_bound`.

### 3.3 Independent HiGHS MILP Re-Solves (`18/18` Certified Optimal, Covering All Tight Pairs)

Archived `runs.csv` reports **`48/48` `opt == True`** across all `N = 48` `af_plaq_local` MILPs. Using an independent MILP formulation (`scipy.optimize.milp`, `time_limit = 150.0 s`, `mip_rel_gap = 0.0`), we re-solved **`18` archived `N = 48` graphs** — specifically targeting **all tight pairs** (`s3` `A = 13` vs `sh2_bip = 14.5`, `s4` `A = 16` vs `sh2_bip = 17.5 / sh2_gen = 16` tie, `s4` `A1 = 15` vs `sh1_bip = 16`, `s1/s6/s7` `A` vs `sh2_gen` 1–2 edge margins, `s2` `A1 = 12` vs `sh1_bip = 14`, and `s3` `A1 = 14`):

| `N = 48` Seed | Archived `A1` (`opt`) | Archived `sh1_bip` (`opt`) | Archived `A` (`opt`) | Archived `sh2_bip` (`opt`) | Archived `sh2_gen` (`opt`) | Independent Role 6 Re-Solve (`ub=lb`, `opt`, Wall Time) |
|---|---:|---:|---:|---:|---:|---|
| `s0` | `13` (`T`) | `18.0` (`T`) | `14` (`T`) | `17.5` (`T`) | `17.0` (`T`) | — (archived `48/48` checked by `check_066b.py`) |
| `s1` | `11` (`T`) | `14.0` (`T`) | **`12`** (`T`) | `16.5` (`T`) | **`14.0`** (`T`) | `A=12` (`T, 4.19s`), `gen=14` (`T, 7.19s`) — **EXACT** |
| `s2` | **`12`** (`T`) | **`14.0`** (`T`) | `12` (`T`) | `15.0` (`T`) | `15.0` (`T`) | `A1=12` (`T, 4.82s`), `sh1_bip=14` (`T, 8.91s`) — **EXACT** |
| `s3` | **`14`** (`T`) | `16.0` (`T`) | **`13`** (`T`) | **`14.5`** (`T`) | `17.0` (`T`) | `A1=14` (`T, 4.64s`), `A=13` (`T, 3.69s`), `sh2_bip=(13,16)=14.5` (`T, 8.98s/16.69s`) — **EXACT** |
| `s4` | **`15`** (`T`) | **`16.0`** (`T`) | **`16`** (`T`) | **`17.5`** (`T`) | **`16.0`** (`T`) | `A1=15` (`T, 3.90s`), `sh1_bip=16` (`T, 8.67s`), `A=16` (`T, 4.87s`), `sh2_bip=(18,17)=17.5` (`T, 7.56s/5.36s`), `gen=16` (`T, 4.65s`) — **EXACT** |
| `s5` | `13` (`T`) | `17.0` (`T`) | `12` (`T`) | `16.0` (`T`) | `16.0` (`T`) | — (`rw=4` single outlier audited in Section 4.3) |
| `s6` | `12` (`T`) | `17.0` (`T`) | **`13`** (`T`) | `17.5` (`T`) | **`14.0`** (`T`) | `A=13` (`T, 6.14s`), `gen=14` (`T, 15.26s`) — **EXACT** |
| `s7` | `13` (`T`) | `16.0` (`T`) | **`13`** (`T`) | `16.0` (`T`) | **`14.0`** (`T`) | `A=13` (`T, 16.96s`), `gen=14` (`T, 13.60s`) — **EXACT** |
| **Mean / Wins** | **`12.875`** | **`16.000`** (`8W/0L`, `p=0.00391`) | **`13.125`** (`min=12`) | **`16.3125`** (`8W/0L`, `p=0.00391`) | **`15.375`** (`7W/0L/1T`, `p=0.00781`) | **`18/18` `opt == True`, `0` mismatches (`3.69–16.96 s`)** |

Every tight pair — including the 1-edge margins on `s4 A1` (`15 vs 16`), `s6 A vs gen` (`13 vs 14`), `s7 A vs gen` (`13 vs 14`), the `1.5`-edge margin on `s3 A vs bip` (`13 vs 14.5`, where `sh2_bip_0 = 13` ties `A` and `sh2_bip_1 = 16` breaks the tie), and the exact `16 vs 16` tie on `s4 A vs gen` — is **100% certified globally optimal (`primal == dual`)**.

---

## 4. Check 3 — Hostile Mechanistic Forensics & Required Honest Disclosures

### 4.1 Complete Margin Audit of All `22` Pre-Registered Sub-Checks (`22/22` PASS)

| Gate | Sub-Check | Observed (`EXP-066b`) | Frozen Threshold (`== EXP-066`) | Margin / Status |
|---|---|---|---|---|
| `H100a.1` | Dense `W0`, `max_nonbin`, conn, bip, `tri=0`, `|M|=0` | `16/16`, `max_nb=0.0` | `16/16`, `<= 1e-9` | **PASS** |
| `H100a.2` | `p1_mean_dist > bip_shuf` & `p1_squares > bip_shuf` | `16/16` & `16/16` | `16/16` & `16/16` | **PASS** |
| `H100a.3` | `p1_dist_ratio_bip` & `p1_mean_dist` growth | `1.0981 -> 1.1311`; `3.358 -> 3.678` | `>= 1.06`, `>= 1.08`, strict growth | **PASS** (`+0.038 / +0.051`) |
| `H100a.4` | `p1_squares` mean | `45.25` (`N=48`), `61.38` (`N=64`) | `>= 42.0`, `>= 56.0` | **PASS** (`+3.25 / +5.38`) |
| `H100a.5` | `p1_rms_kappa` mean | `0.1820` (`N=48`), `0.1992` (`N=64`) | `<= 0.22`, `<= 0.23` | **PASS** (`+0.038 / +0.031`) |
| `H100a.6` | Phase-1 symmetric `150s` MILP `opt == True` | `16/16` | `16/16` | **PASS** |
| `H100a.7` | `p1_bal_cut < p1_bal_cut_bip_shuf` | `12.875 vs 16.000`, `8W/0L`, `p=0.00391` | `<`, `>= 7/8`, `p < 0.05` | **PASS** |
| `H100b.1` | Conn, bip, `tri=0`, `node_connectivity >= 3` | `16/16` | `16/16` | **PASS** |
| `H100b.2` | `frac_d4`, `rms_kappa`, `squares` | `0.865/0.906`; `0.121/0.134`; `45.5/59.1` | `>=0.85`; `<=0.145/0.165`; `>=44/55` | **PASS** (tight: `d4_48 +0.015`) |
| `H100b.3` | Phase-1 -> Phase-2 `edge_retention` | `56.8%/52.8%`; `min=42.7%/43.8%` | `>=50%/45%`; `16/16 >= 35%` | **PASS** (`min +7.7% / +8.8%`) |
| `H100b.4` | Initial `W0` memory survival | `16/16` (`max_p=2.84e-7`), pooled `0.5389` | `16/16`, pooled `>= 0.520` | **PASS** (`+0.0189`) |
| `H100b.5` | Beat BOTH `bip_shuf` & `gen_shuf` (`md`, `diam`, `lam2`) | `16/16` on all `6` comparisons | `16/16` on all `6` | **PASS** |
| `H100b.6` | Size scaling (`drB`, `md`, `lam2`) | `1.127->1.181`, `3.40->3.85`, `0.443->0.321` | `>=1.09/1.12`, strict scaling | **PASS** (`+0.037 / +0.061`) |
| `H100b.7` | Terminal symmetric `150s` MILP `opt == True` | `32/32` | `32/32` | **PASS** |
| `H100b.8` | Non-pinched 2D lower bound (`N=48`) | `min = 12` (`8/8 >= 12`) | `8/8 >= 10` | **PASS** (`+2` edges) |
| `H100b.9` | Sub-expander MILP upper bound vs BOTH nulls | `8W/0L` bip (`p=0.00391`); `7W/0L/1T` gen (`p=0.00781`) | `<`, `>=7/8`, `p < 0.05` each | **PASS** (exact `7/8` on gen) |
| `H100b.10` | Intrinsic 2D geometry (`d_s_loc_15`, `reeb_1width`) | `N=48: 1.730, 5.75`; `N=64: 1.850, 6.00` | `>=1.72, 5.25`; `>=1.82, 5.50` | **PASS** (tight: `ds_48 +0.010`) |
| `H100c.1` | `af_ablate_b0` Phase-1 stays random-bipartite | `1.0042` (`N=48`), `0.9965` (`N=64`) | `<= 1.02` at both sizes | **PASS** |
| `H100c.2` | `af_plaq_local` beats `af_ablate_b0` (`p1_dr/sq/rms`) | `16/16`, `16/16`, `16/16` | `16/16` on all `3` | **PASS** |
| `H100c.3` | `af_plaq_local` beats `af_ablate_b0` on `edge_retention` | `56.8 vs 38.6%`; `52.8 vs 30.9%`; `15/16` (`p=2.59e-4`) | higher both sizes, `>=13/16, p<0.01` | **PASS** |
| `H100c.4` | `hebb_pos_plaq` yields `0/16` bipartite, `16/16` `tri > 0` | `0/16` bip, `16/16` `tri > 0` (`110` total) | `0/16` bip, `16/16` `tri > 0` | **PASS** |
| `H100c.5` | `af_plaq_local` beats `hebb_pos_plaq` on terminal `squares` | `16/16` (`45.5/59.1` vs `31.3/40.0`) | `16/16` | **PASS** |

### 4.2 Forensic Disclosure — Why `hebb_pos_plaq` ($J > 0$) Shows Higher `p1_dist_ratio_bip` (`1.245` at `N = 64`)

A skeptical reader inspecting `results/EXP-066b/summary.json` will immediately notice that the spin-sign control `hebb_pos_plaq` ($J = +108.0$) exhibits **higher** `p1_dist_ratio_bip` (`1.131` at `N = 48`, `1.245` at `N = 64`) and terminal `dist_ratio_bip` (`1.236` at `N = 64`) than primary `af_plaq_local` (`1.098 / 1.131` in Phase 1; `1.127 / 1.181` in Phase 2). Independent forensic inspection of all `16` `hebb_pos_plaq` graphs explains this cleanly and enforces strict framing honesty:

| Arm & Size | `p1_m` (`<d>`) | `p1_md` vs `shuf` (`drB`) | `P2 tri` (`cl`, `K4`) | `P2 sq` | `P2 md` vs `shufB` / `shufG` (`drB`) | `P2 lam2` | `P2 d_s_loc_15` | `P2 rw` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `af_plaq_local N=48` | `93.6` (`3.90`) | `3.358 / 3.058` (`1.098`) | `0` (`0.000`, `0`) | `45.5` | `3.401 / 3.018 / 2.915` (`1.127`) | `0.443` | `1.730` | `5.75` |
| `af_plaq_local N=64` | `128.4` (`4.01`) | `3.678 / 3.252` (`1.131`) | `0` (`0.000`, `0`) | `59.1` | `3.852 / 3.263 / 3.156` (`1.181`) | `0.321` | **`1.850`** | **`6.00`** |
| `hebb_pos_plaq N=48` | `95.6` (`3.98`) | `3.284 / 2.902` (`1.131`) | `40` (`0.050`, `0`) | `31.2` | `3.258 / 2.890 / 2.897` (`1.127`) | `0.457` | `1.740` | **`5.00`** |
| `hebb_pos_plaq N=64` | `123.9` (`3.87`) | `4.015 / 3.225` (`1.245`) | `70` (`0.066`, `0`) | `40.0` | `3.894 / 3.150 / 3.156` (`1.236`) | `0.250` | **`1.743`** | **`5.50`** |

1. **Non-bipartite shuffled-null fallback**: Because `hebb_pos_plaq` is `0/16` bipartite, its `"bip_shuf"` baseline falls back to general non-bipartite swaps (`mean_dist = 3.150` at `N = 64` vs `3.263` for true bipartite shuffled webs of `af_plaq_local`), boosting its ratio denominator by `~3.6%`.
2. **Real clustering + elongated non-bipartite pinching**: Even on raw `mean_dist` (`4.015` in Phase 1, `3.894` in Phase 2 at `N = 64`), `hebb_pos_plaq` genuinely stretches because the continuous $P_3(W)$ plaquette potential operates identically for $J > 0$ and $J < 0$. However, without AF odd-cycle frustration, `hebb_pos_plaq` packs **`40` (`N = 48`) and `70` (`N = 64`) triangles** (`clustering = 0.050–0.066`, zero $K_4$ cliques), **collapses squares by `31–32%`** (`31.2 / 40.0` vs `45.5 / 59.1`), and **narrows into elongated/bottlenecked geometries** (`N = 64` `s1, s4` hit `lambda2 = 0.177, 0.179`, `spec_cut_lb = 3`, `diam = 9, 8`, `rw = 5`; ensemble means **`reeb_1width = 5.00 / 5.50`** and **`d_s_loc_15 = 1.743 < 1.82`**, failing `H100b`'s 2D geometry checks at both sizes).
3. **Mandatory framing discipline**: Public reports must **never** describe `hebb_pos_plaq` as a random expander (only `af_ablate_b0` at $\beta = 0$ is a Phase-1 random expander). The exact scientifically honest causal split is: **the continuous $P_3(W)$ plaquette potential is causally necessary for non-expander spatial self-wiring from dense all-to-all couplings, while the antiferromagnetic spin sign ($J < 0$) is causally necessary to suppress triangles, enforce bipartition, preserve 2D square-plaquette density, and sustain isotropic 2D width (`rw = 6.00`, `d_s = 1.850`) rather than triangle-clustered narrow webs.**

### 4.3 Tight Margins, `N48_s5` Outlier & Zero Exact Flat Crystals (`0/16`)

1. **Tightest ensemble margins**: `af_plaq_local` at `N = 48` passes `d_s_loc_15.mean = 1.7303 >= 1.72` by `+0.0103` (`+0.60%`), `frac_d4.mean = 0.8646 >= 0.85` by `+0.0146`, and `bal_cut < bal_cut_gen_shuf` at exactly `7W/0L/1T` (`p = 0.00781`). One `N = 48` run (`s5`) has `reeb_1width = 4` (transparently visible in Panel D of the figure), though it remains 3-vertex-connected with exact MILP `bal_cut = 12` (vs `16.0` shuffled) and `d_s_loc_15 = 1.727`; at `N = 64`, `8/8` runs achieve exact `reeb_1width = 6` (`mean = 6.00`) and `d_s_loc_15 = 1.850`.
2. **Zero exact defect-free flat 2D manifolds (`perfect_flat_surface_count = 0/48`)**: Because Phase 2 runs a deliberately cool (`T = 0.14 -> 0.04`), short (`11,000 / 14,300` steps) strictly-local polish to avoid erasing Phase 1's edges and `W0` memory, terminal `af_plaq_local` graphs are **near-flat defective 2D bipartite sheets** (`frac_flat_edges = 58.5% / 60.5%`, `rms_kappa = 0.121 / 0.134`, `sum_cong = 0` on `16/16`), NOT exact `rms_kappa == 0` closed flat 2D crystals. As established in Section 1, this is **fully consistent with Stage 3 `LOCALITY: 2/4 -> 3/4` (`non-circular`)** — which specifically tests non-circular emergent locality from symmetric all-to-all couplings beating exact MILP and bipartite-matched shuffled webs without Phase-1 erasure — while cleanly defining the remaining gap required for **`LOCALITY: 4/4` (`settled`)**.

---

## 5. Check 4 — Visual Quality & Factual Accuracy Audit (`assets/exp066b-locality-3of4.png`)

Direct high-resolution visual inspection of `assets/exp066b-locality-3of4.png` (`329,341 bytes`) confirms:
- **Aesthetics & layout**: Warm-paper `#FAF7F0` canvas, zero overlapping text, zero clipped labels or legends, zero Cyrillic, zero model names.
- **100% numerical fidelity against `summary.json` and `runs.csv`**:
  - Suptitle (`H100a: PASS | H100b: PASS | H100c: PASS`): exact.
  - Panel A (`1.098 (sq 45)`, `1.004 (sq 21)`, `1.131 (sq 61)`, `0.997 (sq 24)`): exact.
  - Panel B (`48/48 opt=True, p_bip=0.004`; means `12.9`, `16.0`, `13.1`, `16.3`, `15.4`; y-axis *"Exact Certified HiGHS MILP Min-Bisection"*): exact and strictly earned (`48/48` certified `opt == True`).
  - Panel C (`56.8% (min 42.7%, W0=0.539)`, `38.6% (min 32.0%, W0=0.522)`, `52.8% (min 43.8%, W0=0.539)`, `30.9% (min 23.4%, W0=0.524)`): exact.
  - Panel D (`AF+Plaq N=48 drB=1.127, lam2=0.44`, `AF+Plaq N=64 drB=1.181, lam2=0.32`, `Hebb+Plaq N=64 (0/8 bip, triangles>0)`, `C8xC8 Torus`, `C32[2K1] 1D Tube`, including the single `N48_s5` point at `rw = 4`): exact and unhidden.

---

## 6. Final Binding Verdict Table

| Item | Binding Role 6 Verdict | Ledger / Governance Impact |
|---|---|---|
| **`H100a`** (Continuous Phase-1 spatial locality & exact binary collapse) | **`OBSERVED`** (`7/7` PASS; `16/16` `md/sq` wins, `p1_drB = 1.098 -> 1.131`, `16/16` `opt=True` MILP `8W/0L, p=0.00391`) | Confirmed non-circular continuous all-to-all locality |
| **`H100b`** (Strictly-local Phase-2 retention, exact MILP & 2D scaling) | **`OBSERVED`** (`10/10` PASS; `56.8%/52.8%` retention `min=42.7%/43.8%`, `16/16` `W0` memory `max_p=2.84e-7`, `32/32` `opt=True` MILP `min=12`, `8W/0L` bip `p=0.00391`, `7W/0L/1T` gen `p=0.00781`, `ds=1.730/1.850`, `rw=5.75/6.00`) | Unlocks Stage 3 `non-circular` check |
| **`H100c`** (Causal necessity of $P_3$ plaquette term & AF spin sign) | **`OBSERVED`** (`5/5` PASS; `16/16` vs `af_ablate_b0` on `p1_dr/sq/rms`, `15/16` retention `p=2.59e-4`; `0/16` bip & `16/16` `tri>0` in `hebb_pos_plaq`, `16/16` squares wins) | Confirmed dual causal mechanism (disclose `hebb_pos_plaq` triangle-clustered stretching) |
| **Stage 3 `LOCALITY` Frontier** | **`PROMOTE LOCALITY: 2/4 -> 3/4`** (`found`, `held`, `non-circular`) | **Ledger advances `14/28 -> 15/28`** (`METRIC 3, SPACE 3, LOCALITY 3, TIME 2, OBJECTS 2, SCALE 2, REALITY 0`) |
| **Stage 3 `LOCALITY 4/4` (`settled`)** | **Explicitly reserved / open** | Requires simultaneous exact `rms_kappa == 0` flat 2D crystallization with edge/$W_0$ retention, scaling beyond `N = 64`, and independent cross-model audit |
