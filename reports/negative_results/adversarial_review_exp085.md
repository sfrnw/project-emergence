# Independent Adversarial Review of EXP-085 and `FlatSurfaceDistanceBound.lean`

**Date**: 2027-01-02  
**Author**: Aleksandr Safronov, in collaboration with AI  
**Target Package**: `EXP-085` (`experiments/EXP-085/`, `results/EXP-085/`, `reports/verification/check_085.py`, `reports/daily/2027-01-02_exp085_*.md`, `src/emergence/visualize_exp085.py`, `assets/exp085-scale-256-shortcut-wall.png`) and `FlatSurfaceDistanceBound.lean` (`mathematics/lean/EmergenceProofs/FlatSurfaceDistanceBound.lean`, `mathematics/proofs/flat_surface_universal_distance_bound.md`)  
**Audited Revision**: commit `ccdb0ec` (preceded by `3f2f91d` -> `775b508` -> `2fac957`)

---

## Executive Verdicts & Binding Governance Rulings

1. **Pre-Registered Experimental Gates (`EXP-085`) — `0/3` Primary Gates (`0/7` Subchecks), All Strictly `REFUTED`**:
   - **`H121a` (Large-Scale 2D Distance Scaling & 4× Cooling Lift): `REFUTED` (`0/3` subchecks)** — independently verified from `graphs.npz` and `runs.csv` with `0.00e+00` point-estimate discrepancy (`grown_long` OLS `0.3154`, `144→256` `0.2615`, paired `Long − Short = −0.0013`).
   - **`H121b` (Three-Rule Spin Universality Through `N = 256`): `REFUTED` (`0/2` subchecks)** — independently verified directly from `spin_moments.npz` (`max_err = 1.22e-15`), **subject to two mandatory critical corrections** uncovered during this audit:
     - **Critical Defect 1 (Spin-Rule Index Swap & Misnaming)**: `run_exp085.py` mapped raw moment axes `(r=0, 1, 2)` from `EXP-072`'s `("ising", "majority", "three_state")` onto `("ising", "potts3", "majority")`, **swapping Noisy Majority (`r=1`) and Three-State spin-1 Blume–Capel (`r=2`)** across `summary.json`, both daily reports, and Figure Panel C, while also misnaming zero-field spin-1 Blume–Capel as `"3-state Potts"`.
     - **Critical Defect 2 (False `NaN` Diagnosis + Missing `isnan` Guard)**: The technical report's footnote falsely claims that the four `NaN` entries on `diamond_3d` and `shuffled_twin` at `144→256` resulted from crossings shifting below `T_GRID = [0.70, 1.06]`. Direct inspection of `spin_moments.npz` proves that **all four curves cross uniquely inside `[0.80, 0.87]`** and returned `NaN` solely from **quartic polynomial Runge oscillation (`up = 2, dn = 1`)** in the flat ordered tail near `t ≈ 1.00–1.05`. In addition, `run_exp085.py:470` omits a `math.isnan(d3["y"])` guard in `H121b.s2_pair_144_256`. Neither bug changes the `REFUTED` verdict, because all three rules already fail `|y - 0.875| <= 0.06` decisively (`0.7802`, `0.7604`, `0.7877`).
   - **`H121c` (Flatness at `N = 256` & Large-Scale Separation From Shortcut Tori): `REFUTED` (`0/2` subchecks)** — independently confirmed (`grown_long` `flat_frac(256) = 0.7797 < 0.90`, `144→256` slope `0.2615` below `shortcut_torus` `0.2922`).
2. **Stage 6 `SCALE` Ledger Ruling**:
   - **HOLD STRICTLY AT `2/4` (`18/28` overall)**. `EXP-085` establishes an authentic, pre-registered negative finding — the fixed-schedule **Shortcut-Torus Scaling Wall** through `N = 256` — and rules out any claim of `SCALE 2/4 → 3/4` under the `EXP-048`/`EXP-075` fixed-deadline cooling rule.
3. **Formal Lean 4 Audit & Strict Theorem-Credit Adjudication (`FlatSurfaceDistanceBound.lean`)**:
   - **ACCEPT INTO LEAN INDEX (`119 → 127` audited statements across `22` modules); DO NOT INCREMENT CREDITED THEOREMS (`proved_theorems` HELD STRICTLY AT `29`, NOT `30`)**.
   - All `8` Lean 4.37.1 statements compile cleanly (`lake build` exit `0`, `127/127` `CheckAxioms.lean` standard axioms only, zero `sorry`, zero `native_decide`, `9/9` pytest pass) and are mathematically non-vacuous — indeed, independent enumeration over all 4-regular flat tori confirms all four concrete bounds (`238, 469, 808, 1925`) are **literally sharp**. However, Lean formalizes only the elementary discrete `List Nat` layer-cake rearrangement and algebraic identity (zero graph types or quotient covering maps), and the method is an elementary discrete packing/rearrangement corollary (as the proof note itself acknowledges). By the exact precedent applied to `FlatSheetLocalBarrier.lean`, `HistoryReversal.lean`, and `ShapeCounting.lean`, it belongs in the Lean inventory without adding a 30th credited theorem.
4. **Publication Gate**:
   - **`REVISE BEFORE PUBLICATION`**. The negative experimental conclusion is rock-solid, but `summary.json` (and label mapping in `run_exp085.py`), both daily reports, the figure (`assets/exp085-scale-256-shortcut-wall.png`), and the proof note header MUST be corrected for the concrete defects itemized in Section 5 before merging or publishing.

---

## 1. Git Provenance, Pre-Registration Honesty, and Seed-Hygiene Audit

Direct inspection of `git log` and `git diff` across `3f2f91d` -> `775b508` -> `2fac957` -> `ccdb0ec` confirms clean pre-registration discipline:

- **Pre-registration freeze (`3f2f91d`, `2027-01-02 03:55:41Z`)**: Froze `experiments/EXP-082/SPECIFICATION.md` (`81` lines) strictly prior to writing runner, verifier, or test code.
- **Pre-data implementation (`775b508`, `03:58:10Z`)**: Implemented `run_exp082.py`, `check_082.py`, `visualize_exp082.py`, and `tests/test_exp082.py` (unit tests using strictly disjoint seed stream `[820829, 77]`).
- **Lean module commit (`2fac957`, `05:34:06Z`)**: Added `FlatSurfaceDistanceBound.lean`, `flat_surface_universal_distance_bound.md`, and updated `CheckAxioms.lean`, `EmergenceProofs.lean`, and `tests/test_lean_proofs.py` (`127` statements across `22` modules).
- **Archive & renumbering (`ccdb0ec`, `06:59:37Z`)**: Archived primary data (`results/EXP-085/`), figure, and reports, and renumbered `EXP-082` -> `EXP-085` to preserve `EXP-082` for the earlier five-color freeze (`803ca40`).
- **Zero threshold relaxation or seed reuse**: `git diff 3f2f91d..ccdb0ec` on `SPECIFICATION.md` and `git diff 775b508..ccdb0ec` on `run_exp085.py` change **only** the experiment ID string (`EXP-082` -> `EXP-085`), output path (`results/EXP-085`), and provenance metadata (`original_prereg_id`, `original_prereg_commit`). Zero changes were made to seed streams (`[82082, 431]` primary, `[820820, 101]` dev, `[820829, 77]` unit test), cooling schedules, sample sizes, estimators, or pass/fail thresholds.

---

## 2. Independent Zero-Import Forensic Data Audit

A standalone zero-import Python script audited `results/EXP-085/runs.csv` (`250` rows), `graphs.npz` (`360` arrays: `240` adjacency matrices + `120` sign vectors), `spin_moments.npz` (`18` arrays), and `summary.json` without importing `run_exp085.py`, `run_exp073.py`, `run_exp072.py`, or `run_exp048.py`.

### 2.1 Zero-Import Graph Integrity & Extra HiGHS LP Curvature Audit
- **All `240/240` archived graphs** (`60` `grown_short`, `60` `grown_long`, `60` `shortcut_torus`, `60` `shuffled_twin`):
  - `0` non-simple, asymmetric, non-binary, or self-loop matrices; `0` disconnected graphs; `0` bipartiteness mismatches; `0` degree-sequence mismatches across all `60/60` `shuffled_twin` vs `grown_long` pairs.
  - `0` sign-vector mismatches between paired `Short` and `Long` runs (`S_short == S_long` on all `60/60` starts) and `0` sign imbalances (`sum(S) == 0` on all `120/120` grown graphs).
  - Exact all-pairs shortest-path and ball-volume recomputation matched `runs.csv` to **`max_err = 0.0`** across `mean_dist`, `B1`, `B2`, `B3`, and `frac_d4`.
- **Independent HiGHS LP Ollivier–Ricci audit (beyond `check_085.py`)**: Because `check_085.py` audited only `seed_idx = 0`, we ran an independent exact lazy ($\alpha = 1/2$) HiGHS LP curvature audit on `grown_long` **`seed_idx = 1`** across all four sizes (`N = 64, 100, 144, 256`; `1,128` edges total):
  - `N = 64 s1`: `flat_frac = 0.929688` (`err = 0.00e+00`), `k2 = 0.750000` (`err = 0.00e+00`).
  - `N = 100 s1`: `flat_frac = 0.880000` (`err = 0.00e+00`), `k2 = 1.500000` (`err = 0.00e+00`).
  - `N = 144 s1`: `flat_frac = 0.854671` (`err = 0.00e+00`), `k2 = 2.185000` (`err = 4.44e-16`).
  - `N = 256 s1`: `flat_frac = 0.777778` (`err = 0.00e+00`), `k2 = 6.671250` (`err = 8.88e-16`).

### 2.2 Per-Network Lean 4 Universal Floor & $\mathbb{Z}^2$ Ball-Volume Violations

Independent per-vertex evaluation of the Lean 4 floors (`238/63 ≈ 3.7778`, `469/99 ≈ 4.7374`, `808/143 ≈ 5.6503`, `1925/255 ≈ 7.5490`) and ball-volume ceilings (`B1 ≤ 5`, `B2 ≤ 13`, `B3 ≤ 25`) across all `240` archived networks:

| Family | $N$ | $\langle \ell \rangle$ `[min, max]` | Global `< Floor` | Any Vertex `< Floor` | $\max_v B_1 > 5$ | $\max_v B_2 > 13$ | $\max_v B_3 > 25$ | Triangles `> 0` |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| `grown_short` | 64 | `3.9648` `[3.8036, 4.4444]` | `0/16` | `14/16` | `3/16` | `15/16` | `15/16` | `1/16` |
| `grown_short` | 100 | `4.6544` `[4.4582, 4.8085]` | `11/16` | `16/16` | `6/16` | `16/16` | `16/16` | `0/16` |
| `grown_short` | 144 | `5.2509` `[5.0808, 5.5019]` | **`16/16`** | `16/16` | `11/16` | `16/16` | `16/16` | `7/16` |
| `grown_short` | 256 | `6.1543` `[5.9974, 6.3647]` | **`12/12`** | `12/12` | `8/12` | `12/12` | `12/12` | `4/12` |
| `grown_long` | 64 | `4.0642` `[3.7996, 4.8790]` | `0/16` | `8/16` | `0/16` | `8/16` | `8/16` | `0/16` |
| `grown_long` | 100 | `4.8486` `[4.5644, 5.4141]` | `1/16` | `15/16` | `2/16` | **`16/16`** | `16/16` | `0/16` |
| `grown_long` | 144 | `5.4326` `[5.2365, 5.7312]` | **`14/16`** | **`16/16`** | `7/16` | **`16/16`** | `16/16` | `1/16` |
| `grown_long` | 256 | `6.3146` `[6.1803, 6.4568]` | **`12/12`** | **`12/12`** | **`10/12`** | **`12/12`** | `12/12` | `4/12` |
| `shortcut_torus` | 64 | `4.0563` `[3.9484, 4.0635]` | `0/16` | `1/16` | `0/16` | `1/16` | `1/16` | `0/16` |
| `shortcut_torus` | 100 | `4.8001` `[4.6873, 4.9002]` | `1/16` | `16/16` | `0/16` | `16/16` | `16/16` | `0/16` |
| `shortcut_torus` | 144 | `5.4195` `[5.1886, 5.6208]` | **`16/16`** | `16/16` | `0/16` | `16/16` | `16/16` | `3/16` |
| `shortcut_torus` | 256 | `6.4118` `[6.3342, 6.5803]` | **`12/12`** | `12/12` | `0/12` | `12/12` | `12/12` | `3/12` |
| `shuffled_twin` | all | `3.15 / 3.55 / 3.88 / 4.39` | **`60/60`** | `60/60` | `19/60` | `60/60` | `60/60` | `60/60` |

**Key structural insight**: Every single `grown_long` network at `N = 100, 144, 256` (`44/44`) has $\max_v B_2(v) > 13$ (violating the $\mathbb{Z}^2$ 2-ball ceiling directly), and **`10/12` `grown_long` networks at `N = 256` contain degree-5 hubs ($\max_v B_1 > 5$)** whereas `shortcut_torus` is strictly 4-regular (`0/12`). At `N = 256`, every `grown_long` network sits at least `1.09` hops below the universal flat-2D floor (`max = 6.4568 < 7.5490`), certifying genuine non-flat shortcutting independently of aspect ratio.

### 2.3 Forensic Check on `grown_long` Thin Tubes at `N = 64` (Quantifying OLS Slope Depression)

The daily reports do not examine why `grown_long` at `N = 64` exhibits `sd_dist = 0.3345` (`4.1×` larger than at `N = 256`) and a mean (`4.0642`) slightly exceeding the canonical `8×8` square torus (`4.0635`). Individual inspection of all `16` `grown_long` `N = 64` networks reveals **two extreme thin-tube outliers**:

- **`N = 64 s1`**: near-flat elongated tube (`mean_dist = 4.8790`, `diam = 11`, `flat_frac = 0.9297`, `B3 = 23.25 < 25`).
- **`N = 64 s4`**: exact closed flat twisted thin torus (`mean_dist = 4.8571`, `S(u) = 306`, `diam = 9`, `flat_frac = 1.0000`, `is_closed = 1`, vertex-transitive with `B2 = 13.00`, `B3 = 22.00 < 25`, matching the twisted circumference-6 flat torus HNF `(16, 2, 4)`).

The remaining `14/16` `grown_long` `N = 64` networks span `[3.7996, 4.1905]` with mean **`3.9493`**. Quantifying the exact effect of those two `N = 64` thin tubes alone:

- **OLS (`64..256`) slope**: Removing `s1` and `s4` lifts `grown_long` OLS from **`0.3154` -> `0.3337` (`+0.0184`)**; using medians across all four sizes gives **`0.3349`**.
- **`64 → 144` slope**: Removing `s1` and `s4` lifts `64 → 144` from **`0.3579` -> `0.3932` (`+0.0353`)** (medians: `0.3870`).
- **Does removing `N = 64` thin tubes rescue 2D scaling? Strictly NO.** Removing `N = 64` altogether exposes an even steeper scaling collapse on the larger sizes: `grown_long` **`100 → 256` = `0.2810`** (`OLS(100, 144, 256) = 0.2793`) and **`144 → 256` = `0.2615`** (median `0.2744`). Moreover, `Long − Short` distance slope remains **negative** on both `100 → 256` (`−0.0161`) and `144 → 256` (`−0.0144`), proving that the failure of 4× cooling to lift the slope is **not** an artifact of `N = 64` thin tubes — rather, 4× cooling helps `N = 100` (`+4.2%`) and `N = 144` (`+3.5%`) slightly more than `N = 256` (`+2.6%`).

### 2.4 Forensic Check on `shortcut_torus` `N = 64` Defect-Matching Mismatch

At `N = 64`, `15/16` `shortcut_torus` networks terminated at `0` swaps (`bent_frac = 0.0`, exact `8×8` torus `mean_dist = 4.0635`) and only `1/16` (`s13`) accepted `1` swap (`bent_frac = 11/128 = 0.0859`, `mean_dist = 3.9484`), giving ensemble mean `bent_frac = 0.0054` vs `grown_long`'s `0.0464` (an `8.6×` under-match). At `N = 100`, `shortcut_torus` slightly under-matched (`0.0812` vs `0.1012`), while `N = 144` (`0.1556` vs `0.1556`) and `N = 256` (`0.2179` vs `0.2203`) matched tightly.

- **Quantified effect on `shortcut_torus` OLS slope**: Leaving `15/16` `N = 64` shortcut tori un-swapped inflated `mean_dist(64)` to `4.0563`, **depressing** `shortcut_torus`'s OLS slope. Had `N = 64` matched `bent_frac = 0.0464` via a `54%` 1-swap / `46%` 0-swap mixture (`mean_dist ≈ 4.0014`), `shortcut_torus` OLS would rise from **`0.3291` -> `0.3378` (`+0.0087`)** and `64 → 144` would rise from `0.3573` -> `0.3741` (`+0.0168`).
- **Clean comparison unaffected by `N = 64`**: On `100 → 256` (`0.3080` vs `0.2810`, `OLS(100..256) = 0.3066` vs `0.2793`) and `144 → 256` (`0.2922` vs `0.2615`), `shortcut_torus` outperforms `grown_long` by **`+0.027` to `+0.031`** in distance slope.
- **Minor footnote inaccuracy (`2027-01-02_exp085_technical.md`, line 36)**: States that *"a single 2-edge swap on an `8×8` torus creates `~12.5%` bent links, exceeding `2 × 4.64%`"*. Actually `s13` shows a single 2-edge swap can yield `11/128 = 8.59% < 9.28%` (which is why `1/16` accepted 1 swap while `15/16` yielded `≥ 12/128 = 9.375% > 9.28%`).

### 2.5 Independent Distance-Slope & Bootstrap Verification

Zero-import recomputation of all distance slopes and fresh 20,000-resample referee bootstraps (independent seed `999123`) confirmed `summary.json` to **`0.00e+00`** on every point estimate:

| Family | OLS (`64..256`) | Referee 95% CI | `100 → 256` | `144 → 256` | Referee `144→256` CI |
|---|---:|---|---:|---:|---|
| `grown_long` | `0.315382` | `[0.2878, 0.3386]` | `0.2810` | `0.261485` | `[0.2359, 0.2857]` |
| `grown_short` | `0.316705` | `[0.3006, 0.3313]` | `0.2971` | `0.275911` | `[0.2515, 0.2997]` |
| `shortcut_torus` | `0.329103` | `[0.3231, 0.3357]` | `0.3080` | `0.292225` | `[0.2713, 0.3145]` |
| `shuffled_twin` | `0.238788` | `[0.2352, 0.2422]` | `0.2250` | `0.213846` | `[0.2071, 0.2204]` |
| `Long − Short` (paired) | `−0.001322` | `[−0.0349, +0.0302]` | `−0.0161` | `−0.0144` | — |

Also note transparently that `slab_2d` and `diamond_3d` share the **exact same `2·4·4` graph at `N = 64`** (`mean_dist = 3.3651`) before diverging at `N = 144` (`2·6·6` vs `3·4·6`) and `N = 256` (`2·8·8` vs `4·4·8`).

### 2.6 Zero-Import Spin Binder-Crossing Audit — Two Critical Defects Exposed

Re-implementing `curves(m, n)` and quartic interpolation (`V = vander((T − 0.88)/0.18, 5)`) directly from `spin_moments.npz` reproduced every numerical entry of `summary.json` to **`max_err = 1.22e-15`** — and exposed **two critical defects**:

#### Critical Defect 1: Spin-Rule Index Swap (`r=1` vs `r=2`) & Wrong Model Name (`"3-Potts"`)
In `experiments/EXP-072/run_exp072.py:13-43` and `experiments/EXP-072/SPECIFICATION.md`, the three rules called by `spins.chain(*net, r, spins.K[r] * t, ...)` are:
- **`r = 0`**: Two-state equilibrium **Ising** (`K[0] = ln(1 + √2)/2 ≈ 0.4407`).
- **`r = 1`**: Non-equilibrium **Noisy Majority** (`K[1] = ln(0.925/0.075) ≈ 2.5123`).
- **`r = 2`**: **Three-state spin-1 equilibrium** (zero-field Blume–Capel `{-1, 0, +1}`, weights `exp(Kh), 1, exp(−Kh)`, `K[2] = 1/1.69378 ≈ 0.5904`) — **NOT** the 3-state Potts model (which has `q = 3` unordered states and 2D exponent `13/15 ≈ 0.8667`, whereas zero-field spin-1 Blume–Capel is in the 2D Ising class `y = 7/8 = 0.875`).

However, `experiments/EXP-085/run_exp085.py` (lines `387` and `432`) labeled axes `(0, 1, 2)` as **`("ising", "potts3", "majority")`**. Consequently, **every single `"potts3"`/`"3-Potts"` number in `summary.json`, both daily reports, and Figure Panel C is actually Noisy Majority (`r = 1`), and every single `"majority"`/`"Majority"` number is actually Three-State spin-1 (`r = 2`)**!

Correctly labeled `144 → 256` crossings and independent 20,000-resample bootstrap comparisons between `grown_long` and `shortcut_torus`:

| True Spin Rule (`EXP-072` axis) | Mislabeled in `summary.json` as | `grown_long` `y` (`95% CI`) | `shortcut_torus` `y` (`95% CI`) | `P(y_gl < y_st)` & `Δy` 95% CI | `grown_long` `U*` vs `shortcut` `U*` (`P(U_gl < U_st)`) |
|---|---|---:|---:|---|---|
| **Ising (`r = 0`)** | `ising` | **`0.7802`** `[0.735, 0.818]` | `0.8364` `[0.813, 0.855]` | **`99.51%`**, `[−0.105, −0.012]` | `0.5017` vs `0.5621` (**`99.87%`**) |
| **Noisy Majority (`r = 1`)** | `potts3` *(WRONG)* | **`0.7604`** `[0.710, 0.806]` | `0.8230` `[0.796, 0.842]` | **`99.02%`**, `[−0.117, −0.010]` | `0.4986` vs `0.5495` (**`98.25%`**) |
| **Three-State Spin-1 (`r = 2`)** | `majority` *(WRONG)* | **`0.7877`** `[0.743, 0.818]` | `0.8159` `[0.786, 0.837]` | `90.22%`, **`[−0.079, +0.014]`** *(NS)* | `0.5049` vs `0.5384` (`92.16%`, NS) |

**Statistical nuance on "below shortcut tori"**: While all three point estimates of `grown_long` fall below `shortcut_torus` at `144 → 256`, the difference is statistically separated at 95% for **Ising** (`p < 0.01`) and **Noisy Majority** (`p < 0.02`), but **does NOT reach 95% separation for Three-State spin-1** (`Δy` CI includes `0`, `P = 90.2%`; `ΔU*` CI `[−0.084, +0.011]`, `P = 92.2%`), and marginal `y` CIs overlap slightly on all three rules. Reports must state this accurately rather than implying strict CI separation across all three rules.

#### Critical Defect 2: False `NaN` Explanation (Quartic Runge Oscillation, Not Off-Grid Crossings) & Latent Gate Bug
In `2027-01-02_exp085_technical.md` (Section 4 footnote), the author claimed: *"`NaN` denotes Binder crossings that shifted below the fixed measurement grid `T_GRID = [0.70, 1.06]` at `144 → 256`."* **Direct inspection of `spin_moments.npz` disproves this on all four `NaN` entries:**

| Family (`144→256`) | True Rule | Raw Grid `U_256 − U_144` Crossings | Quartic Upward / Downward Zeros | Shape-Preserving PCHIP `(t*, y, U*)` |
|---|---|---:|---|---|
| `diamond_3d` | Ising (`r = 0`) | **`1`** (between `0.82` and `0.88`) | `up = [0.8656, 1.0520]`, `dn = [1.0058]` | `t* = 0.8588`, **`y = 0.7808`**, `U* = 0.5297` |
| `diamond_3d` | Noisy Majority (`r = 1`) | **`1`** (near `0.82`) | `up = [0.8292, 1.0482]`, `dn = [1.0072]` | `t* = 0.8196`, **`y = 0.7723`**, `U* = 0.5264` |
| `shuffled_twin` | Ising (`r = 0`) | **`1`** (between `0.76` and `0.82`) | `up = [0.8046, 1.0522]`, `dn = [0.9996]` | `t* = 0.8015`, `y = 0.6392`, `U* = 0.4010` |
| `shuffled_twin` | Three-State (`r = 2`) | **`1`** (between `0.82` and `0.88`) | `up = [0.8234, 1.0530]`, `dn = [1.0096]` | `t* = 0.8299`, `y = 0.6090`, `U* = 0.3784` |

Every single one of the four `NaN` cases has `gap(0.70) < 0`, `gap(1.06) > 0`, and a clean single crossing right in `[0.80, 0.87]`. The `EXP-073` quartic polynomial rings slightly below zero across the flat near-zero ordered tail (`t ∈ [0.94, 1.06]`), generating a spurious downward zero near `t ≈ 1.00` and second upward zero near `t ≈ 1.05` so `up.sum() == 2 != 1` triggers `NaN`. Notice also that under shape-preserving PCHIP interpolation, `grown_long` (`y = 0.780, 0.760, 0.788`) sits right on top of 3D diamond (`0.781, 0.772, 0.725`).

Additionally, `run_exp085.py:470` checks `g["y_ci95"][0] > d3["y"]` **without** a `math.isnan(d3["y"])` guard (unlike `tw["y"]`, which is guarded on the same line). Because `d3["y"]` is `NaN` for Ising and Noisy Majority at `144→256`, that comparison would falsely fail `H121b.s2` even if a future experiment achieved `y = 0.875`. This latent bug must be fixed or documented in any future reuse of the evaluator.

---

## 3. Formal Lean 4 & Proof-Note Audit (`FlatSurfaceDistanceBound.lean`)

### 3.1 Verification & Kernel Audit
- `lake build` (`53` jobs): **PASS** (exit `0`, zero errors; zero warnings in `FlatSurfaceDistanceBound.lean`).
- `lake env lean CheckAxioms.lean`: **PASS** (exit `0`). All **`127/127`** audited statements across `22` modules — including all `8` new statements in `Emergence.FlatSurfaceDistanceBound` — depend exclusively on standard kernel axioms (`propext`, `Classical.choice`, `Quot.sound`), with zero `sorry`, `admit`, `axiom`, `unsafe`, `implemented_by`, or `native_decide`.
- `pytest -v tests/test_lean_proofs.py tests/test_exp085.py`: **`9/9` PASSED** in `15.08s`.

### 3.2 Mathematical Soundness, Sharpness, Edge Cases, and Formalization Gap
- **Non-vacuity & exact sharpness**: None of the `8` Lean statements is vacuous. In fact, an independent exhaustive search over **all** simple 4-regular flat 2D square tori $\mathbb{Z}^2 / \Lambda$ (via Hermite Normal Form bases $(a, 0), (b, c)$ with $ac = N$) proves that **all four concrete Lean floors in Corollary 3 are literally sharp and attained by exact Ricci-flat twisted tori**:
  - `N = 64`: floor `S ≥ 238` (`3.7778`), **attained** by HNF `(64, 14, 1)` (`diam = 6`, `B(5) = 61`, exact Ricci-flat).
  - `N = 100`: floor `S ≥ 469` (`4.7374`), **attained** by HNF `(100, 18, 1)` (`diam = 7`, `B(6) = 85`, exact Ricci-flat).
  - `N = 144`: floor `S ≥ 808` (`5.6503`), **attained** by HNF `(18, 9, 8)` (`diam = 8`, `B(7) = 113`, exact Ricci-flat).
  - `N = 256`: floor `S ≥ 1925` (`7.5490`), **attained** by HNF `(256, 92, 1)` (`diam = 11`, `B(10) = 221`, exact Ricci-flat).
- **Edge-case audit**:
  - `N = 1`: Lean proves `2 * (1 - 1)^3 = 0 ≤ 9 * S^2` for `ds = [0]`; the prose correctly restricts `⟨ℓ⟩_u = S(u)/(N - 1)` to `N ≥ 2`.
  - Disconnected graphs: Excluded by the prose hypothesis *"connected graph"* (otherwise unreachable distances are $+\infty$ and outside `List Nat`).
  - Non-bipartite or degree-3 vertices: Neither bipartiteness nor 4-regularity is required by the Lean theorem. Non-bipartite flat surfaces (e.g., odd-circumference tori or Klein bottles) are still 1-Lipschitz quotients of $\mathbb{Z}^2$ and obey the exact same floor; graphs with degree-3 vertices obey the floor whenever $|B_G(u, k)| \le 1 + 2k(k+1)$ for all $k$ (whereas e.g. a 3-regular tree violates it at $k = 4$, since $46 > 41$). As a one-sided refutation test, falling below the floor certifies non-flatness across *all* flat 2D square surfaces (bipartite or non-bipartite, any aspect ratio or twist).
- **Formalization boundary (must be stated transparently)**:
  - Exactly as in `FlatSheetLocalBarrier.lean`, Lean 4 formalizes **only the abstract `List Nat` rearrangement inequality and exact integer/polynomial algebra** (`sumDistBall_closed_form`, `flat_2d_sqrt_scaling_identity`, `sumTailCounts_le_sumDist`, `sumBallDeficit_exact`, `flat_2d_universal_sumDist_lower_bound`, `flat_2d_piecewise_cube_square_le`, `flat_2d_universal_sqrt_bound`, `flat_2d_concrete_size_bounds`).
  - Lean does **NOT** formalize graph types, shortest-path metrics, flat 2D square surfaces (tori/Klein bottles), the 1-Lipschitz covering projection $\pi: \mathbb{Z}^2 \to G$ yielding $|B_G(u, k)| \le 1 + 2k(k+1)$, or vertex-averaging from $S(u)$ to $\langle \ell \rangle_G$.
  - Therefore, line 4 of `mathematics/proofs/flat_surface_universal_distance_bound.md` (and the daily summary) must be refined from blanket *"Machine-verified in pure Lean 4.37.1"* to **`[DERIVED]` graph-covering reduction + `[FORMALLY VERIFIED]` discrete `List Nat` rearrangement and all-$N$ algebraic floor (`8` Lean 4.37.1 statements)**.

### 3.3 Strict Theorem-Credit Adjudication (`29` Held — Do NOT Increment to `30`)
Consistent with Project Emergence's established theorem-credit bar (`FlatSheetLocalBarrier.lean`, `HistoryReversal.lean`, `ShapeCounting.lean`):
- **Record all `8` statements in the Lean library index (`119 → 127` statements across `22` modules)** as a verified elementary discrete packing/rearrangement corollary supporting `EXP-085`.
- **Do NOT increment `proved_theorems` (`29` stays `29`, NOT `30`)**. As `flat_surface_universal_distance_bound.md` candidly acknowledges, the layer-cake $\mathbb{Z}^2$-ball rearrangement is an elementary Moore-bound-type packing inequality, and Lean checks only the discrete `List Nat` and polynomial identities.

---

## 4. Audit of Daily Reports, Sibling Limitations, and Figure

1. **Sibling limitations accurately represented**:
   - **Equilibrium coexistence temperature $T^*(N)$**: Cross-checked directly against the sibling thermodynamic-integration report (`research/astra/valence/limit/REPORT.md` on `origin/main`). All quoted numbers match verbatim: $T^*(64) = 0.5065 \pm 0.0007$, $T^*(100) = 0.4506 \pm 0.0004$, $T^*(144) = 0.4215 \pm 0.0009$, $T^*(256) = 0.377 \pm 0.003$, $T^* \ln N \approx 2.09$, and $\ln(\text{flawed}/\text{perfect}) = +21.6$ at `(N = 256, T = 0.43)`. *(Minor note: that path exists on `origin/main` and is not yet merged into this worktree branch.)*
   - **`EXP-083` & `EXP-084` aspect-ratio non-uniqueness**: Cross-checked against `origin/main` (`experiments/EXP-083/SPECIFICATION.md` and `docs/notebook/108.html` for `EXP-084`). Both are accurately summarized: `EXP-083` showed flat-sheet aspect-ratio drift can mimic shortcut spectral slopes, and `EXP-084` showed single swaps obscure original flat-sheet shapes (`39/600` at `N = 100`).
2. **Visual audit of `assets/exp085-scale-256-shortcut-wall.png`**:
   - **Critical error in Panel C**: X-axis labels `3-Potts` and `Majority` are **swapped**, and `3-Potts` is the wrong model name (should be `Ising`, `Majority`, `3-State`).
   - **Minor ambiguity in Panel B**: Title reads `B. Flatness drift & closures (closed/N)`, where `N` collides with the X-axis variable `N` (network size `64..256`), whereas the denominators `(5/16)`, `(0/16)`, `(0/16)`, `(0/12)` are sample counts per size (`runs`), not network size `N`. Change to `(closed/runs)`. Also the `0.90` label above the `N = 64` `1× Short` bar touches the red dashed `0.90` gate line slightly.
   - **Panel A**: Visually clean, warm-paper editorial design, zero clipped points, clear separation below the Lean 4 universal floor at `N = 144, 256`.
3. **Minor wording slip in `2027-01-02_exp085_summary.md` (line 5)**: Calls `168` the number of `"three-rule spin chains"`; more accurately, `168` is the number of three-rule network evaluations (`132` random networks + `36` lattice runs, totaling `168 × 3 × 7 = 3,528` individual MCMC chains).

---

## 5. Mandatory Pre-Publication Revisions Checklist

Before merging `EXP-085` or updating public trackers/notebooks:

1. **Fix Spin-Rule Labels & Index Mapping (`CRITICAL`)**:
   - In `experiments/EXP-085/run_exp085.py` (lines `387`, `432`), fix `("ising", "potts3", "majority")` -> `("ising", "majority", "three_state")` and regenerate `results/EXP-085/summary.json` directly from the unchanged archived `runs.csv` and `spin_moments.npz` (zero new simulations required; add a provenance note documenting the label-mapping correction). Also add `math.isnan(d3["y"])` guarding or note the latent guard omission in `H121b.s2`.
   - Correct the rule names and swapped values in `reports/daily/2027-01-02_exp085_summary.md`, `reports/daily/2027-01-02_exp085_technical.md` (Sections 4 and 5), and `src/emergence/visualize_exp085.py` -> regenerate `assets/exp085-scale-256-shortcut-wall.png` (Panel C labels `Ising`, `Majority`, `3-State`, and Panel B title `(closed/runs)`).
   - Disclose that `EXP-085`'s pre-registered `SPECIFICATION.md` informally referred to `EXP-072`'s zero-field spin-1 Blume–Capel rule (`three_state`) as `"3-state Potts"`.
2. **Fix the False `NaN` Footnote in `2027-01-02_exp085_technical.md` (`CRITICAL`)**:
   - Replace the false claim that `diamond_3d` and `shuffled_twin` `144→256` crossings shifted below `T_GRID = 0.70` with the verified root cause: all four curves cross uniquely in `[0.80, 0.87]`, and `NaN` arose purely from quartic polynomial Runge ringing (`up = 2, dn = 1`) in the flat ordered tail near `t ≈ 1.00–1.05`.
3. **Add Required Statistical & Structural Nuances in the Daily Reports**:
   - Qualify the `grown_long` vs `shortcut_torus` `144→256` spin comparison: significant at 95% for Ising (`P = 99.5%`) and Noisy Majority (`P = 99.0%`), but **not** separated at 95% for Three-State spin-1 (`P = 90.2%`, `Δy` CI `[−0.079, +0.014]`).
   - Disclose the `N = 64` `grown_long` thin-tube outliers (`s1 = 4.879`, `s4 = 4.857`, depressing OLS by `−0.0184`) alongside the clean `100 → 256` (`0.2810` vs `shortcut_torus` `0.3080`) and `144 → 256` (`0.2615` vs `0.2922`) slopes, and correct the `N = 64` single-swap bent-fraction footnote (`11/128 = 8.59%` on `s13` vs `≥ 9.375%` on `15/16`).
   - Note that `slab_2d` and `diamond_3d` share the identical `2·4·4` graph at `N = 64`, and clarify `"168 three-rule network spin evaluations"` (`3,528` chains).
4. **Clarify Lean-vs-Prose Boundary & Keep Governance Counters Exact**:
   - Update `mathematics/proofs/flat_surface_universal_distance_bound.md` (Status line) and `2027-01-02_exp085_summary.md` to state clearly: `[DERIVED]` 1-Lipschitz flat-surface covering reduction + `[FORMALLY VERIFIED]` discrete `List Nat` rearrangement and all-$N$ algebraic floor (`8` audited Lean 4.37.1 statements).
   - Keep **Stage 6 `SCALE` at `2/4`** (`18/28` overall) and **`proved_theorems` at `29`** (`127` Lean statements across `22` modules).
