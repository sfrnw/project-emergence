# Adversarial Audit (Role 6) — Independent Skeptical Review of `EXP-066c` (`H100d`, `H100e`, `H100f`), `FlatSheetLocalBarrier.lean`, and Stage 3 `LOCALITY` Governance

**Reviewer**: Role 6 (Independent Hostile Skeptical Reviewer)  
**Date**: 2027-01-02  
**Audited HEAD**: `daac8f1` (local `EXP-066c` locality-closure branch)  
**Audited Commits & Artifacts**:
- `9cdc8cc` (`2027-01-02 01:37:13 UTC`): Frozen pre-registration `experiments/EXP-066c/SPECIFICATION.md` (`87` lines), `mathematics/lean/EmergenceProofs/FlatSheetLocalBarrier.lean` (`160` lines), `CheckAxioms.lean`, `EmergenceProofs.lean`, `tests/test_lean_proofs.py`
- `dd0873a` (`2027-01-02 01:41:28 UTC`): Pre-data runner `experiments/EXP-066c/run_exp066c.py` (`1,005` lines), `tests/test_exp066c.py` (`190` lines), `reports/verification/check_066c.py` (`252` lines)
- `7c45204` (`2027-01-02 01:46:06 UTC`): Pre-data 1-line key fix (`sh1_b["squares"]` -> `sh1_b["sq"]`) in `experiments/EXP-066c/run_exp066c.py:629`
- `daac8f1` (`2027-01-02 02:09:40 UTC`): Primary data `results/EXP-066c/{runs.csv, summary.json, final_graphs.npz}`, `mathematics/proofs/flat_sheet_local_barrier_theorem.md` (`104` lines), and `reports/verification/check_066c.py` Reeb-width verifier fix

---

## 1. Executive Summary & Binding Rulings

| Target | Binding Verdict | Epistemic / Ledger Ruling | Mandatory Conditions & Disclosures |
|---|---|---|---|
| **`H100d`** (Beyond-`N=64` scaling to `N=80` & mesoscopic memory) | **PASS (`8/8` checks)** | **`[OBSERVED]`** | Disclose honestly that `af_ablate_b0_cool` ALSO develops strong 2D geometry during Phase 2; $P_3(W)$ Phase 1's causal role is specifically Phase-1 pre-wiring + Phase-2 microscopic (`50.1%` vs `28.4%`) and mesoscopic (`rho_S = +0.436` vs `+0.148`) memory retention. |
| **`H100e`** (Strictly-local zero-target-4 exact flat closure) | **PASS (`4/4` checks)** | **`[OBSERVED]`** | Disclose that `N = 48` cleared on the **exact boundary** (`4/8 >= 4/8`), and that the secondary `af_plaq_heal` (`9/16`) vs `af_ablate_b0_heal` (`5/16`) closure difference is **non-significant** (paired one-sided `p = 0.1094`, Fisher two-sided `p = 0.2852`). Do NOT claim Phase 1 increases closure rate. |
| **`H100f`** (Defect-healing memory-erasure wall) | **PASS (`4/4` checks)** | **`[OBSERVED]`** | Disclose the **bipartition-cut confound** in the global `w0_welch_p` test (which explains `af_ablate_b0_heal N=64 s=5` `p = 2.13e-5` at exact chance retention) and the real residual-memory outlier `af_plaq_heal N=64 s=7` (`17.2%` retention, `rho_S = +0.133`, within-bipartition `p = 7.78e-3`). |
| **Stage 3 `LOCALITY` Ledger** | **HOLD AT `3/4`** | **`LOCALITY = 3/4` (Total `18/28`)** | Strictly NO promotion to `4/4` (`settled`). `EXP-066c` resolves `N = 80` scaling and strictly-local zero-target-4 exact closure, while `H100f` quantitatively proves that memoryless thermal healing erases Phase-1 memory upon closure. |
| **`FlatSheetLocalBarrier.lean` & Proof Note** | **PASS WITH MANDATORY PATCHES; NO NEW THEOREM CREDIT** | **Lean library `102 -> 109` (`+7` arithmetic/list identities); `proved_theorems` HELD AT `28`** | **REQUIRED PATCH 1**: Downgrade proof note status from `[FORMALLY VERIFIED]` to `[DERIVED]` with `[FORMALLY VERIFIED]` arithmetic/list core in Lean 4. **REQUIRED PATCH 2**: Fix the inaccurate local-3-ball and `C_6 \square C_6` / `C_8 \square C_8` `LS` spectrum claims in Theorem 3 & Concrete Evaluation. |

---

## 2. Check 1 — Strict Provenance, Zero Tampering, Budgets & Hygiene

### 2.1 Linear Chronological Ancestry & Pre-Data Freeze
Linear Git ancestry verified via `git merge-base --is-ancestor`:
- `9cdc8cc -> dd0873a`: `True` (`+4m 15s`)
- `dd0873a -> 7c45204`: `True` (`+4m 38s`)
- `7c45204 -> daac8f1`: `True` (`+23m 34s`)

Audit of every commit diff:
1. **`9cdc8cc`** froze `experiments/EXP-066c/SPECIFICATION.md` and `FlatSheetLocalBarrier.lean` strictly before any simulation code or data existed.
2. **`7c45204`** modified exactly **1 line** in `experiments/EXP-066c/run_exp066c.py:629`:
   ```diff
   -        "p1_sq_bip_shuf": float(sh1_b["squares"]),
   +        "p1_sq_bip_shuf": float(sh1_b["sq"]),
   ```
   Verified strictly pre-data (`23.5 min` before `daac8f1`), with **zero** threshold, parameter, seed, or gate-logic modifications.
3. **Zero post-data tampering of spec, runner, tests, or Lean**: `git diff --stat 7c45204..daac8f1 -- experiments/EXP-066c/ tests/test_exp066c.py mathematics/lean/` returned **empty output** (`0` lines changed).
4. **Transparent provenance note on `reports/verification/check_066c.py`**: Commit `daac8f1` updated `independent_reeb_1width()` (`+32/-7` lines) in `check_066c.py` post-data because the pre-data verifier draft erroneously took the maximum over sources of layer-subgraph component size instead of `EXP-066`/`EXP-066c`'s actual definition (minimum over sources of maximum graph diameter of distance-$\le 2$-connected BFS layer components). Because neither `SPECIFICATION.md` nor `run_exp066c.py` changed and all 80 runs matched identically under independent recomputation, this is a benign verifier bugfix rather than data tampering.

### 2.2 Compute Budget, Archive Budget, Unit Tests & Text Hygiene
- **Wall-clock runtime**: **`1071.28 s <= 1500 s`** (`jit_seconds = 21.96 s`, `MAX_WORKERS = 4`, margin `+428.72 s`) — **PASS**.
- **Archive size (`results/EXP-066c/`)**: **`467,521 bytes = 0.446 MB <= 15 MB`** (`final_graphs.npz`: `403,408 B`, `runs.csv`: `51,689 B`, `summary.json`: `12,424 B`) — **PASS**.
- **Automated test suite** (`pytest -v tests/test_exp066c.py tests/test_lean_proofs.py`): **`8 passed in 16.80 s`** (`5/5` EXP-066c frozen-constant, AST zero-global-move, `C_6 \square C_6` barrier, exact 728-graph $N=5$ Boltzmann, and vertex-reversal equivariance tests + `3/3` Lean 4.37.1 build, zero-`sorry`, `109/109` `#print axioms`, and frozen Q4 challenge tests).
- **English-only & model-name hygiene**: Regex scans across all 8 EXP-066c/proof files (`SPECIFICATION.md`, `run_exp066c.py`, `test_exp066c.py`, `check_066c.py`, `FlatSheetLocalBarrier.lean`, `flat_sheet_local_barrier_theorem.md`, `summary.json`, `runs.csv`) found **`0` Cyrillic characters** and **`0` model names in prose, specs, proofs, or data** (the only regex hit is the preexisting `A01` surface-classifier module directory path imported in `run_exp066c.py` and `check_066c.py`).

---

## 3. Check 2 — Independent Data Audit, Closed-Sheet Census, Unaudited Replay & Hostile Forensics

### 3.1 Independent Audit of All `14` Exact Closed Flat 2D Sheets (`9` `af_plaq_heal` + `5` `af_ablate_b0_heal`)

Every closed flat surface in `results/EXP-066c/final_graphs.npz` was independently checked from scratch for exact 4-regularity, zero triangles, `squares == N`, `sum_cong == 0`, `node_connectivity == 4`, **exact SciPy HiGHS LP lazy ($\alpha = 1/2$) Ollivier–Ricci curvature (`rms_kappa == 0.0`, `max_err = 0.000e+00` across all `14/14` graphs)**, exact `A01` classification, and exact $\mathrm{GF}(2)$ homology systole $L_{\mathrm{sys}}$ (shortest non-contractible loop):

| Arm | `N` | Seed | `A01` Class | Orient. | $L_{\mathrm{sys}}$ (Category) | `nc` | LP `rms_k` | Closed Step | `acc_ls` | `ret` | `rho_S` | `w0_welch_p` |
|---|---:|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `af_plaq_heal` | 48 | 1 | `torus-16-5-3` | `T2` | `8` (compact) | `4` | `0.0` | `3,128,141` | `980` | `21.88%` | `-0.0126` | `2.04e-02` |
| `af_plaq_heal` | 48 | 4 | `diagonal-8-6-0` | `K2` | `8` (compact) | `4` | `0.0` | `1,891,703` | `3,631` | `16.67%` | `-0.0071` | `4.52e-01` |
| `af_plaq_heal` | 48 | 6 | `torus-48-5-1` | `T2` | `6` (intermediate) | `4` | `0.0` | `2,994,017` | `2,299` | `22.92%` | `+0.0545` | `1.29e-01` |
| `af_plaq_heal` | 48 | 7 | `diagonal-6-8-0` | `K2` | `6` (intermediate) | `4` | `0.0` | `4,065,309` | `7,691` | `20.83%` | `+0.0245` | `2.87e-02` |
| `af_plaq_heal` | 64 | 0 | `diagonal-8-8-0` | `K2` | `8` (compact) | `4` | `0.0` | `9,359,772` | `148,796` | `13.28%` | `-0.0040` | `1.97e-01` |
| `af_plaq_heal` | 64 | 1 | `torus-8-4-8` | `T2` | `8` (compact) | `4` | `0.0` | `6,374,160` | `9,808` | `13.28%` | `-0.0196` | `4.67e-01` |
| `af_plaq_heal` | 64 | 2 | `diagonal-8-8-0` | `K2` | `8` (compact) | `4` | `0.0` | `9,474,607` | `12,420` | `10.94%` | `-0.0117` | `3.91e-01` |
| `af_plaq_heal` | 64 | 5 | `torus-8-2-8` | `T2` | `8` (compact) | `4` | `0.0` | `9,873,772` | `1,532` | `10.94%` | `+0.0392` | `7.19e-01` |
| `af_plaq_heal` | 64 | 7 | `diagonal-8-8-0` | `K2` | `8` (compact) | `4` | `0.0` | `4,830,481` | `10,511` | **`17.19%`** | **`+0.1334`** | **`6.17e-04`** |
| `af_ablate_b0_heal` | 48 | 2 | `diagonal-6-8-0` | `K2` | `6` (intermediate) | `4` | `0.0` | `3,783,207` | `6,743` | `8.33%` | `-0.0275` | `9.17e-01` |
| `af_ablate_b0_heal` | 48 | 7 | `torus-16-7-3` | `T2` | `8` (compact) | `4` | `0.0` | `976,205` | `1,493` | `15.62%` | `+0.0016` | `1.76e-01` |
| `af_ablate_b0_heal` | 64 | 1 | `diagonal-8-8-0` | `K2` | `8` (compact) | `4` | `0.0` | `9,079,338` | `15,670` | `10.94%` | `-0.0058` | `1.30e-01` |
| `af_ablate_b0_heal` | 64 | 5 | `torus-64-7-1` | `T2` | `8` (compact) | `4` | `0.0` | `6,943,890` | `8,013` | `12.50%` | `+0.0142` | **`2.13e-05`** |
| `af_ablate_b0_heal` | 64 | 7 | `torus-64-19-1` | `T2` | `10` (compact) | `4` | `0.0` | `4,555,894` | `7,610` | `16.41%` | `+0.0405` | `1.33e-02` |

- **Summary of geometric quality**: `11/14` strictly compact ($L_{\mathrm{sys}} \ge 8$, including `8/8` at `N = 64`), `3/14` intermediate ($L_{\mathrm{sys}} = 6$), **`0/14` thin ($L_{\mathrm{sys}} \le 4$)**. All `14/14` have exact `degs = [4]`, `tri = 0`, `sq = N`, `sum_cong = 0`, `node_connectivity = 4`, and exact HiGHS LP `rms_kappa = 0.0`.
- **Note on non-closed `af_plaq_heal` traps**: `3/4` non-closed `N = 48` runs (`s0, s3, s5`) terminated in ultra-deep 4-regular dislocation traps at exact $\Delta H = +3.75$ (`6` curved edges, `frac_d4 = 1.0`, `sq = 47`, `rms_kappa = 0.0625`), and all `3/3` non-closed `N = 64` runs (`s3, s4, s6`) terminated at exact $\Delta H = +5.00$ (`8` curved edges, `frac_d4 = 1.0`, `sq = 62`, `rms_kappa = 0.0625`).

### 3.2 Independent Unaudited Bit-Exact From-Scratch Trajectory Replay
Distinct from `check_066c.py`'s `N = 80 s = 0` and `N = 48 s = 0` replays, Role 6 independently replayed the full **`af_plaq N = 48 s = 1`** bundle from scratch from `SeedSequence([660663, 149])` — including the `3,128,141`-step healing trajectory closing into `torus-16-5-3` (`46.48 s` wall time). Every archived array matched **bit-for-bit (`np.array_equal == True`)**:
- `A1_af_plaq_N48_s1`, `S1_af_plaq_N48_s1` (`bit_exact = True`)
- `A_af_plaq_cool_N48_s1`, `S_af_plaq_cool_N48_s1` (`bit_exact = True`)
- `A_af_plaq_heal_N48_s1`, `S_af_plaq_heal_N48_s1` (`bit_exact = True`)

### 3.3 Forensic Finding 1 — The Bipartition-Cut Confound in `w0_welch_p` (Explaining `af_ablate_b0_heal N = 64 s = 5`)

Inspecting `af_ablate_b0_heal N = 64 s = 5` reveals a striking anomaly: despite **exact chance edge retention** (`16/128 = 12.50%`) and near-zero metric correlation (`rho_S = +0.0142`), its archived `w0_welch_p` is **`2.131e-05`**. Independent decomposition across all `80/80` runs uncovered a systematic methodological confound in the global `W0(on A)` vs `W0(off A)` test:

1. **100% bipartition lock-in (`80/80` runs)**: In **every single run** across all four arms, Phase 2 preserves the exact spin bipartition produced by Phase 1 (`S == S1` or `S == -S1`). Because antiferromagnetic Phase 1 aligns $S_1$ with a high-weight bipartite cut of the dense initial matrix $W_0$, opposite-spin pairs (`bip_S`) have systematically higher initial weight (`mean = 0.5045–0.5054`) than same-spin pairs (`mean = 0.4936–0.4942`) — a permanent `~+0.011` offset (`p = 2.49e-5` on `af_ablate_b0_heal N=64 s=5` alone!). Because `w0_off_A` mixes `bip_S \setminus E(A)` with `same_S`, even a completely edge-scrambled bipartite graph receives a spurious upward bias on `w0_welch_p`.
2. **Exact breakdown of `af_ablate_b0_heal N = 64 s = 5`**:
   - Bipartition-cut baseline: `W0(bip_S all) = 0.50417` vs `W0(same_S all) = 0.49353` (`p = 2.49e-5`).
   - Retained overlap (`16/128` edges, exact chance): Because $\beta_1 = 0$ Phase 1 greedily picks the heaviest bipartite edges, those `16` coincidentally overlapping edges average `W0(retained) = 0.58101` (`+0.079` above `bip_S off A = 0.50202`, contributing `+0.0099` to `W0(on A)`).
   - Newly formed edges (`112/128`): `W0(new) = 0.51040` vs `W0(bip_S off A) = 0.50202` (`p = 0.0643`, non-significant sampling noise).
   Together these yield `W0(on A) = 0.51923` vs `W0(off A) = 0.49756` (`p = 2.13e-5`, and `p = 7.46e-4` vs `bip_S off A`) with zero above-chance edge survival.
3. **Robustness check across all 80 runs under the stricter within-bipartition comparator (`W0(on A)` vs `W0(bip_S off A)`)**:

| Arm (`n`) | `same_bip(S1, S)` | Mean `W0(bip)` vs `W0(same)` | `p_all < 0.05` (pre-reg.) | **`p_vs_bip_off < 0.05`** (strict) | `p_new_vs_bip_off < 0.05` |
|---|---:|---:|---:|---:|---:|
| `af_plaq_cool` (`24`) | `24/24` | `0.50486` vs `0.49420` | `24/24` (`max = 1.68e-6`) | **`24/24` (`max = 1.07e-5`)** | `7/24` |
| `af_ablate_b0_cool` (`24`) | `24/24` | `0.50544` vs `0.49361` | `24/24` | `21/24` | `0/24` |
| `af_plaq_heal` (`16`) | `16/16` | `0.50453` vs `0.49390` | `4/16` | **`1/16`** (`N=64 s=7`) | `0/16` |
| `af_ablate_b0_heal` (`16`) | `16/16` | `0.50478` vs `0.49365` | `6/16` | `2/16` (`N=48 s=5`, `N=64 s=5`) | `0/16` |

- **Verdict**: `H100d`'s `24/24` $W_0$ memory survival is **100% genuine** (`24/24`, `max_p = 1.07e-5` even against `bip_S off A`), AND removing the bipartition confound **sharpens** `H100f`'s memory-erasure wall (`af_plaq_heal` falls from `4/16` to **`1/16`**). Future locality experiments MUST report the within-bipartition comparator `W0(on A)` vs `W0(bip_S off A)` alongside `W0(off A)`.

### 3.4 Forensic Finding 2 — `af_plaq_heal N = 64 s = 7` Residual Memory Outlier
`af_plaq_heal N = 64 s = 7` closed into `diagonal-8-8-0` at step `4,830,481` (`10,511` accepted `LS` moves) with `edge_retention = 17.19%` (`22/128`, `+6` edges above `12.50%` chance), `rho_S = +0.1334` (`p = 1.84e-9`), and `w0_welch_p = 6.17e-4` (strict within-bipartition `p = 7.78e-3`). On its `106` non-retained edges, `W0(new) = 0.50200` vs `W0(bip_S off A) = 0.50191` (`p = 0.493`, zero excess), confirming that its residual $W_0$ signal comes purely from the `22` surviving Phase-1 edges (`W0 = 0.57395`). This proves the `H100f` erasure wall is a **statistical thermal mixing wall**, not an absolute zero-memory impossibility on every individual run (though even this outlier lost `28.9 pp` of retention and `0.275` of `rho_S` relative to its paired cool run `46.1%, +0.408`).

### 3.5 Forensic Finding 3 — Honest Causal Scope of `af_plaq_cool` vs `af_ablate_b0_cool`
Comparing terminal cool Phase-2 geometries side by side exposes a critical scope boundary that MUST be stated honestly in every public summary:

| Size | `drB` (`plaq` vs `b0`) | `d_s_loc_15` (`plaq` vs `b0`) | `lambda2` (`plaq` vs `b0`) | `rms_kappa` (`plaq` vs `b0`) | **`edge_retention`** (`plaq` vs `b0`) | **`rho_S_D1_D2`** (`plaq` vs `b0`) |
|---:|---:|---:|---:|---:|---:|---:|
| `N = 48` | `1.124` vs `1.108` | `1.751` vs `1.786` | `0.502` vs `0.544` | `0.118` vs `0.132` | **`57.91%`** vs `37.55%` | **`+0.446`** vs `+0.184` |
| `N = 64` | `1.135` vs **`1.143`** | `1.985` vs `1.960` | `0.450` vs **`0.419`** | `0.142` vs `0.140` | **`51.52%`** vs `29.54%` | **`+0.385`** vs `+0.132` |
| `N = 80` | `1.186` vs `1.177` | `2.014` vs `2.006` | `0.298` vs `0.325` | `0.148` vs `0.154` | **`50.12%`** vs `28.43%` | **`+0.436`** vs `+0.148` |

`af_ablate_b0_cool` ALSO develops strong 2D locality during Phase 2 (`drB = 1.108 -> 1.143 -> 1.177`, `d_s = 2.006`, `lambda2 = 0.544 -> 0.419 -> 0.325`, slightly edging `af_plaq_cool` on `drB` and `lambda2` at `N = 64`). Therefore, $P_3(W)$ Phase 1 is **NOT** what creates terminal Phase-2 2D geometry in isolation; its verified causal role (`24/24` wins, `p = 5.96e-8` on every comparison) is specifically **(i) Phase-1 spatial self-wiring from dense all-to-all couplings** (`p1_drB = 1.107 -> 1.124 -> 1.143` vs random-bipartite `0.995–1.003`; `p1_squares = 45.8 -> 78.9` vs `20.8–22.0`) and **(ii) Phase-2 microscopic (`50.1%` vs `28.4%`) and mesoscopic (`rho_S = +0.436` vs `+0.148`) geometric memory retention**.

### 3.6 Forensic Finding 4 — Secondary `H100e` Closure Comparison & Tight Sub-Check Margins
1. **Secondary closure comparison (`af_plaq_heal` vs `af_ablate_b0_heal`) is NON-SIGNIFICANT**: `9/16` (`4/8` at `N = 48`, `5/8` at `N = 64`) vs `5/16` (`2/8` at `N = 48`, `3/8` at `N = 64`), paired one-sided sign/McNemar test **`5W / 1L / 10T, p = 0.1094`** (unpaired Fisher exact one-sided `p = 0.1426`, two-sided `p = 0.2852`). Reports MUST explicitly note non-significance and never claim that $P_3(W)$ Phase 1 increases exact closure yield.
2. **Tightest margins across all `16/16` passing sub-checks**:
   - **`H100e.c2` (EXACT BOUNDARY)**: `N = 48` closures = **`4/8`** vs `>= 4/8` (`margin = 0` runs).
   - **`H100d.c3` (modest intermediate step)**: `dist_ratio_bip` rises `1.1242 -> 1.1354 -> 1.1864` (`N=48 -> N=64` increment is `+0.0113` before jumping `+0.0509` at `N = 80`).
   - **`H100d.c7` (individual spread)**: Ensemble means `rho_S = 0.446 / 0.385 / 0.436 >= 0.30` clear cleanly, though `4/24` individual runs fall in `[0.230, 0.288]` (`N=64 s1, s2, s5`, `N=80 s6`).
   - **`H100f.c4` (`N = 48` closed retention)**: Mean `20.57% <= 25.00%` (`margin = 4.43 pp`), with closed `rho_S = +0.0148 <= 0.15`; at `N = 64`, `13.12% <= 18.75%` and `rho_S = +0.0275 <= 0.15`.

---

## 4. Check 3 — Ruthless Audit of `FlatSheetLocalBarrier.lean` & `flat_sheet_local_barrier_theorem.md`

### 4.1 Lean 4 Kernel Audit (`FlatSheetLocalBarrier.lean`)
- `lake build` and `CheckAxioms.lean` pass cleanly (`109/109` audited statements, zero `sorry`, zero `native_decide`, standard axioms only).
- **Exact formalization boundary (strict separation of Lean vs prose/Python)**:
  Every one of the 7 theorems in `FlatSheetLocalBarrier.lean` is a **pure integer-arithmetic (`omega`) or `List Nat` induction identity**. Zero graph types, zero bipartite 4-regular $(0,2)$-graph predicates, zero Ollivier–Ricci transport definitions, and zero `L2`/`L3`/`LS` graph transitions appear anywhere in the Lean file:
  1. `l2_add_barrier_lower_bound`, `l3_add_barrier_lower_bound`, `l3_del_barrier_lower_bound`: linear `omega` bounds on `dH := ±absJ + alpha * (2 * ΔC(d,2)) + dCurv + dCong`.
  2. `single_edge_stability_gap_unique_max_at_r7`: 2-line `omega` identity `min (8*alpha - absJ) (absJ - 6*alpha) <= alpha` with equality iff `absJ = 7*alpha`.
  3. `l3_del_flat_surface_exact_curv_jump`: verifies `4*(-2)^2 + 2*(1)^2 + 2*(-3)^2 = 36` and `36 / 36 = 1`.
  4. `ls_flat_sheet_twist_eight_edges_exact`: verifies `8*(-2)^2 = 32` and `2*32 = 64`.
  5. `ls_flat_4reg_curvature_quantization_lower_bound`: 10-line induction on `List Nat` showing `countCurved cs <= sumK2Scaled16 cs` and `8 <= countCurved cs -> 8 <= sumK2Scaled16 cs`.

  All actual graph-theoretic arguments (color parity of `L2`/`L3`, exact 8-edge incidence counting for `L3-del` and the `LS` twist, mixed-degree ORC curvature via Theorem #19, and exhaustive 34-move minimality) live **entirely outside Lean** (in prose and `tests/test_exp066c.py`).

### 4.2 Concrete Errors & Overclaims Caught in `flat_sheet_local_barrier_theorem.md` (Mandatory Patches)

1. **MANDATORY PATCH 1 — Overclaimed `[FORMALLY VERIFIED]` Header (Line 4)**:
   - Line 4 labels the entire graph-theoretic proof note `**Status:** [FORMALLY VERIFIED]`. Per Golden Library Rule 6 (`AGENTS.md`), `[FORMALLY VERIFIED]` is reserved strictly for claims machine-checked by the Lean 4 kernel.
   - **Required fix**: Downgrade line 4 to **`[DERIVED]` (graph-theoretic derivation in prose + exhaustive Python verification; 7 underlying integer-arithmetic and list-quantization identities `[FORMALLY VERIFIED]` in Lean 4.37.1)**, and state explicitly in Section 3 that graph-level incidence counting and 34-move minimality are NOT formalized in Lean.

2. **MANDATORY PATCH 2 — Factual Error on Local 3-Ball Injectivity & `LS` Spectra of `C_6 \square C_6` vs `C_8 \square C_8` (Lines 64 & 74)**:
   - Line 64 groups `C_6 \square C_6`, `C_6 \square C_8`, and `C_8 \square C_8` under *"whose local 3-ball around $z$ is isomorphic to the flat $\mathbb{Z}^2$ 3-ball"*, and Line 74 claims *"all 34 `LS` moves on $C_6 \square C_6$ and $C_8 \square C_8$ take values in $\{5.0, 7.5, 10.75, 11.5, 12.0, 12.5\}$"*.
   - **Independent verification disproves both exact statements**:
     - `C_6 \square C_6`: `|B_3| = 23 < 25` (NOT $\mathbb{Z}^2$-isomorphic; wraps around at distance 3), `34` moves, exact spectrum **`{5.0, 7.5, 10.75, 11.5, 12.5}`** (`12.0` is absent; `10.75` is a distance-3 wrap-around value).
     - `C_6 \square C_8`: `|B_3| = 24 < 25` (NOT $\mathbb{Z}^2$-isomorphic), `34` moves, exact spectrum **`{5.0, 7.5, 10.75, 11.5, 12.0, 12.5}`**.
     - `C_8 \square C_8` and `C_{10} \square C_{10}`: `|B_3| = 25 = |B_3(\mathbb{Z}^2)|`, `34` moves, exact spectrum **`{5.0, 7.5, 11.5, 12.0, 12.5}`** (`10.75` disappears once wrap-around is gone!).
   - Furthermore, `tests/test_exp066c.py` only tests `C_6 \square C_6` (not `C_6 \square C_8` or `C_8 \square C_8`), and Theorem 3's prose proves attainment (`Delta H = (1/2) * gamma`) for the twist move while relying on computational enumeration (not an analytic case-by-case proof over all 34 move types) for global minimality `Delta H_LS^min = (1/2) * gamma` — and exact local curvature invariance of all edges incident to `{a, b, c, d}` requires a $\mathbb{Z}^2$-isomorphic 4-ball around $z$ (equivalently a 2-ball around `{a, b, c, d}`).
   - **Required fix**: Correct the exact torus spectra, remove the false claim that `C_6 \square C_6` and `C_6 \square C_8` have $\mathbb{Z}^2$-isomorphic 3-balls, state accurately which tori are checked in `tests/test_exp066c.py`, and clarify that minimality over all 34 `LS` move types is computationally verified rather than proved by analytic case exhaustion.

### 4.3 Binding Ruling on `proved_theorems` (`28` Held — Do NOT Increment to `29`)
Consistent with Project Emergence's strict theorem-credit standard (`reports/negative_results/adversarial_review_lean_travelers.md`):
- **Withhold a new credited theorem (`proved_theorems` MUST STAY AT `28`)**. Propositions 1–2 and Theorem 3 are clean, useful, elementary arithmetic and local-patch corollaries of already-certified Theorem #19 (`WedgeRicciQuantization.lean`) and Theorem #20 (`StrictlyLocalConservation.lean`), and the 7 Lean theorems check only elementary `omega` arithmetic and a 10-line list-sum bound.
- **Accept the 7 audited statements into the Lean library inventory (`102 -> 109` audited statements across `20` modules)** with an honest description ("7 arithmetic and list-quantization identities supporting the flat-sheet local barrier note"), without inflating `proved_theorems` or authoring a numbered standalone AMS theorem paper.

---

## 5. Summary of Required Patches & Framing Disclosures Before Sync

1. **Patch `mathematics/proofs/flat_sheet_local_barrier_theorem.md`**:
   - Downgrade line 4 status from `[FORMALLY VERIFIED]` to `[DERIVED]` (with `[FORMALLY VERIFIED]` arithmetic/list core in Lean 4) and state clearly that graph-level incidence counting and 34-move minimality are outside Lean.
   - Fix lines 64 and 74 to state the exact verified `LS` spectra (`C_6 \square C_6`: `{5.0, 7.5, 10.75, 11.5, 12.5}`, `|B_3| = 23`; `C_8 \square C_8` / `C_{10} \square C_{10}`: `{5.0, 7.5, 11.5, 12.0, 12.5}`, `|B_3| = 25`), note that `tests/test_exp066c.py` covers `C_6 \square C_6` (extend `test_exp066c.py` to `C_8 \square C_8` if citing it), and state that `min = 5.0` is computationally verified over all 34 moves.
2. **Keep Counters & Stage Ledger Honest**:
   - Stage 3 **`LOCALITY` stays at `3/4`** (total **`18/28`**).
   - **`proved_theorems` stays at `28`**; Lean library count updates honestly to **`109` statements across `20` modules**.
3. **Mandatory Disclosures in Daily Report, Notebook & Public Summaries**:
   - State clearly that `af_ablate_b0_cool` also develops 2D locality during Phase 2, so $P_3(W)$ Phase 1's causal advantage is Phase-1 pre-wiring + Phase-2 microscopic/mesoscopic memory retention.
   - State clearly that `H100e` `N = 48` cleared on the exact boundary (`4/8 >= 4/8`) and that `af_plaq_heal` (`9/16`) vs `af_ablate_b0_heal` (`5/16`) closure count is **non-significant (`p = 0.1094`)**.
   - State clearly the bipartition-cut confound in global `w0_welch_p` (and report the stricter within-bipartition results: `24/24` `af_plaq_cool` `max_p = 1.07e-5` vs `1/16` `af_plaq_heal` `N=64 s=7`).
