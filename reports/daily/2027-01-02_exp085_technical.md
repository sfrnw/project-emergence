# EXP-085 · Unselected Fixed-Deadline Multi-Size Scaling (`N = 64, 100, 144, 256`), Schedule-Length Convergence, Defect-Matched Shortcut Tori, and Shape-Independent Lean 4 Lower Bounds

**Date**: 2027-01-02  
**Author**: Aleksandr Safronov, in collaboration with AI  
**Verdict**: **`H121a REFUTED (0/3)` · `H121b REFUTED (0/2)` · `H121c REFUTED (0/2)` · Overall `0/3` primary gates (`0/7` subchecks) — Stage 6 `SCALE` remains `2/4`**  
**Provenance Note**: Originally pre-registered and executed under ID `EXP-082` (freeze commit `3f2f91d`, runner/tests commit `775b508`, primary seed stream `[82082, 431]`); renumbered to `EXP-085` before publication so `EXP-082` remains reserved for the five-color study frozen earlier at `803ca40`. Zero changes were made to seeds, data, protocol, estimators, or pass/fail thresholds.

[Protocol](../../experiments/EXP-085/SPECIFICATION.md) · [Runner](../../experiments/EXP-085/run_exp085.py) · [Seed rows](../../results/EXP-085/runs.csv) · [Summary](../../results/EXP-085/summary.json) · [Zero-import verifier](../verification/check_085.py) · [Lean 4 proof](../../mathematics/lean/EmergenceProofs/FlatSurfaceDistanceBound.lean) · [Proof note](../../mathematics/proofs/flat_surface_universal_distance_bound.md)

---

## 1. Pre-Registration, Seed Separation, and Verification

- **Disjoint seed streams**: Development pilots used `[820820, 101]` (`40` runs calibrating `cool_ramp`); pre-data unit tests (`tests/test_exp085.py`, `5/5 PASS`) used `[820829, 77]`; primary unseen evaluation used `[82082, 431]` (`16, 16, 16, 12` paired starts across `N = 64, 100, 144, 256`, `60` Short `20,000·N` + `60` Long `80,000·N` unselected grown networks = `120` grown graphs, plus `60` defect-matched shortcut tori, `60` degree-exact shuffled twins, and `168` 3-rule spin chains at `N ∈ {64, 144, 256}`).
- **Zero winner picking**: All `120` grown networks were retained and evaluated regardless of closure or bipartiteness.
- **Independent zero-import verification (`check_085.py`)**: All `240/240` archived graphs verified connected, simple, symmetric, with exact degree-sequence match on all `60/60` shuffled twins and `max_dist_err = 0.0`; full-graph HiGHS LP Ollivier–Ricci curvature audit across `8/8` stratified graphs (`seed_idx = 0`, all 4 sizes, `grown_long` and `shortcut_torus`) yielded `max_flat_err = 0.0`; `ols_slope_err = 0.0`; `2/2` fresh subprocess replays (`short N = 64 s0`, `short N = 100 s0`) matched bit-for-bit (`mismatches = 0`).

---

## 2. Unselected Graph Geometry, Flatness Drift, and Lean 4 Universal Floor Violations

| Family | $N$ | Count | Mean $\langle \ell \rangle$ (SD) | Lean 4 Flat-2D Floor | Below Floor | Flat Share | Closed | Bipartite | $\langle B_2 \rangle$ | $\langle B_3 \rangle$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `grown_short` (`20k·N`) | 64 | 16 | `3.9648` (`0.1775`) | `3.7778` | `0/16` | `0.9045` | `1/16` | `15/16` | `13.18` | `25.37` |
| `grown_short` (`20k·N`) | 100 | 16 | `4.6544` (`0.1185`) | `4.7374` | `11/16` | `0.8344` | `0/16` | `16/16` | `13.31` | `26.68` |
| `grown_short` (`20k·N`) | 144 | 16 | `5.2509` (`0.1118`) | `5.6503` | **`16/16`** | `0.7772` | `0/16` | `9/16` | `13.42` | `27.33` |
| `grown_short` (`20k·N`) | 256 | 12 | `6.1543` (`0.1072`) | `7.5490` | **`12/12`** | `0.7149` | `0/12` | `5/12` | `13.54` | `28.33` |
| `grown_long` (`80k·N`) | 64 | 16 | `4.0642` (`0.3345`) | `3.7778` | `0/16` | `0.9536` | `5/16` | `16/16` | `13.06` | `24.95` |
| `grown_long` (`80k·N`) | 100 | 16 | `4.8486` (`0.1733`) | `4.7374` | `1/16` | `0.8988` | `0/16` | `16/16` | `13.18` | `25.85` |
| `grown_long` (`80k·N`) | 144 | 16 | **`5.4326`** (`0.1445`) | `5.6503` | **`14/16`** | `0.8444` | `0/16` | `13/16` | `13.30` | `26.60` |
| `grown_long` (`80k·N`) | 256 | 12 | **`6.3146`** (`0.0810`) | `7.5490` | **`12/12`** | **`0.7797`** | `0/12` | `8/12` | `13.42` | `27.57` |
| `shortcut_torus` | 64 | 16 | `4.0563` (`0.0288`) | `3.7778` | `0/16` | `0.9946`* | `15/16` | `16/16` | `13.01` | `25.05` |
| `shortcut_torus` | 100 | 16 | `4.8001` (`0.0537`) | `4.7374` | `1/16` | `0.9188` | `0/16` | `4/16` | `13.18` | `26.03` |
| `shortcut_torus` | 144 | 16 | `5.4195` (`0.1079`) | `5.6503` | **`16/16`** | `0.8444` | `0/16` | `2/16` | `13.33` | `26.93` |
| `shortcut_torus` | 256 | 12 | `6.4118` (`0.0962`) | `7.5490` | **`12/12`** | `0.7821` | `0/12` | `0/12` | `13.51` | `28.08` |
| `shuffled_twin` | 64 / 100 / 144 / 256 | 60 | `3.15 / 3.55 / 3.88 / 4.39` | — | **`60/60`** | `0.06–0.004` | `0/60` | `0/60` | `16.0–16.8` | `39.0–49.5` |
| `flat_torus` (ref) | 64 / 100 / 144 / 256 | 4 | `4.06 / 5.05 / 6.04 / 8.03` | — | `0/4` | `1.0000` | `4/4` | `4/4` | `13.00` | `25.00` |
| `slab_2d` / `diamond_3d` | 64 / 144 / 256 | 6 | `3.37 / 4.84 / 6.35` · `3.37 / 4.41 / 5.48` | — | — | `0.0000` | `0/6` | `6/6` | `16–17` | `34–41` |

*\*At `N = 64`, a single 2-edge swap on an `8×8` torus creates `~12.5%` bent links, exceeding `2 × 4.64%`; the greedy matcher therefore stopped at `0` swaps on `15/16` `N = 64` shortcut tori (`bent_frac = 0.0054` vs. `0.0464`). At `N = 100, 144, 256`, bent-link fractions matched closely (`0.081 vs. 0.101`, `0.156 vs. 0.156`, `0.218 vs. 0.220`), and all `144 → 256` comparisons are unaffected by `N = 64`.*

---

## 3. Distance Scaling Slopes (`20,000` Whole-Network Bootstrap Resamples)

| Family | OLS Slope (`64..256`) | 95% Bootstrap CI | `64 → 144` Slope (`95% CI`) | `144 → 256` Slope (`95% CI`) |
|---|---:|---|---:|---:|
| `flat_torus` (exact) | **`0.4916`** | fixed | `0.4892` | `0.4947` |
| `slab_2d` (exact) | **`0.4577`** | fixed | `0.4480` | `0.4731` |
| `diamond_3d` (exact) | **`0.3508`** | fixed | `0.3322` | `0.3800` |
| `shortcut_torus` | **`0.3291`** | `[0.3231, 0.3356]` | `0.3573` `[0.3449, 0.3696]` | **`0.2922`** `[0.2712, 0.3146]` |
| `grown_short` (`1×`) | **`0.3167`** | `[0.3002, 0.3312]` | `0.3464` `[0.3155, 0.3735]` | **`0.2759`** `[0.2515, 0.2997]` |
| `grown_long` (`4×`) | **`0.3154`** | **`[0.2877, 0.3386]`** | `0.3579` `[0.3036, 0.4038]` | **`0.2615`** **`[0.2359, 0.2858]`** |
| `shuffled_twin` | `0.2388` | `[0.2353, 0.2422]` | `0.2576` `[0.2504, 0.2648]` | `0.2138` `[0.2072, 0.2203]` |

- **Paired `Long − Short` OLS slope difference**: **`−0.0013`** (`95% CI [−0.0347, +0.0296]`). Quadrupling the cooling budget shifted `flat_frac` upward by `+0.049` to `+0.067` at every size uniformly, lifting $\langle \ell \rangle$ by a nearly constant multiplicative factor across sizes without repairing the size-dependent slope decay.

---

## 4. Three-Rule Spin Universality (`64 → 144` and `144 → 256`)

| Family & Window | Ising $y$ (`95% CI`) | Ising $U^*$ | 3-Potts $y$ (`95% CI`) | 3-Potts $U^*$ | Majority $y$ (`95% CI`) | Majority $U^*$ |
|---|---:|---:|---:|---:|---:|---:|
| `flat_torus` `64→144` | `0.8658` | `0.6073` | `0.8614` | `0.6048` | `0.8403` | `0.5975` |
| `flat_torus` `144→256` | **`0.8729`** | `0.6142` | **`0.8777`** | `0.6185` | **`0.8843`** | `0.6297` |
| `slab_2d` `144→256` | `0.8973` | `0.6232` | `0.8799` | `0.6190` | `0.8752` | `0.6122` |
| `grown_long` `64→144` | `0.8427` `[0.792, 0.879]` | `0.5675` | `0.8244` `[0.759, 0.870]` | `0.5589` | `0.8231` `[0.771, 0.857]` | `0.5568` |
| `grown_long` `144→256` | **`0.7802`** `[0.736, 0.819]` | **`0.5017`** | **`0.7604`** `[0.710, 0.806]` | **`0.4986`** | **`0.7877`** `[0.744, 0.818]` | **`0.5049`** |
| `shortcut_torus` `64→144` | `0.8512` `[0.847, 0.856]` | `0.5887` | `0.8428` `[0.837, 0.848]` | `0.5888` | `0.8403` `[0.836, 0.845]` | `0.5814` |
| `shortcut_torus` `144→256` | **`0.8364`** `[0.814, 0.855]` | `0.5621` | **`0.8230`** `[0.797, 0.841]` | `0.5495` | **`0.8159`** `[0.786, 0.837]` | `0.5384` |
| `diamond_3d` `64→144` | `0.7517` | `0.4962` | `0.7119` | `0.4618` | `0.7327` | `0.4810` |
| `diamond_3d` `144→256` | `NaN`* | `NaN`* | `NaN`* | `NaN`* | `0.8011` | `0.5409` |
| `shuffled_twin` `64→144` | `0.6992` `[0.687, 0.710]` | `0.4477` | `0.6558` `[0.638, 0.673]` | `0.4214` | `0.6762` `[0.662, 0.690]` | `0.4315` |
| `shuffled_twin` `144→256` | `NaN`* | `NaN`* | `0.5737` `[0.549, 0.598]` | `0.3494` | `NaN`* | `NaN`* |

*\*`NaN` denotes Binder crossings that shifted below the fixed measurement grid `T_GRID = [0.70, 1.06]` at `144 → 256` (3D diamond and random 4-regular graphs have lower `t* = K_c / K_c(2D)`). Every `grown_long` and `shortcut_torus` crossing had `nan_frac = 0.0` across all `20,000` bootstrap resamples.*

---

## 5. Pre-Registered Gate Scorecard (`0/3` Primary Gates Passed)

| Gate | Subcheck | Criterion | Observed | Verdict |
|---|---|---|---|---|
| **`H121a`** | `s1_ols_and_large_slope` | OLS `>= 0.42` AND `144→256 >= 0.40` | `0.3154` AND `0.2615` | **FAIL** |
| **`H121a`** | `s2_beats_3d_and_shortcut_slope` | `CI_lo > 0.3508` AND `CI_lo > shortcut CI_hi` | `0.2877` vs `0.3508` & `0.3356` | **FAIL** |
| **`H121a`** | `s3_cooling_lifts_slope` | Paired `Long − Short >= +0.02`, `CI_lo > 0` | `−0.0013` `[-0.0347, +0.0296]` | **FAIL** |
| **`H121b`** | `s1_pair_64_144` | All 3 rules `|y−0.875|<=0.06`, `|U*−0.611|<=0.05`, CI > 3D & twin | Potts3 `U*=0.5589`, Majority `U*=0.5568` (`< 0.561`) | **FAIL** |
| **`H121b`** | `s2_pair_144_256` | All 3 rules `|y−0.875|<=0.06`, CI > 3D & twin | `y = 0.780 / 0.760 / 0.788` (all `< 0.815`) | **FAIL** |
| **`H121c`** | `s1_flatness_at_256` | `Long` mean `flat_frac(256) >= 0.90` | `0.7797` | **FAIL** |
| **`H121c`** | `s2_144_256_beats_shortcut` | `Long` `144→256` CI strictly above `shortcut_torus` CI | `[0.2359, 0.2858]` vs `[0.2712, 0.3146]` | **FAIL** |

---

## 6. Companion Lean 4 Proof & Explicit Limitations

1. **Shape-Independent Non-Flatness Certificate (`FlatSurfaceDistanceBound.lean`)**: `EXP-083` and `EXP-084` demonstrated that aspect-ratio drift on *flat* sheets can imitate shortcut signals in low-mode spectral slopes, and that single swaps obscure original flat-sheet shapes. Our Lean 4.37.1 module proves `2 * (N - 1)^3 ≤ 9 * (sumDist ds)^2` for *all* $N \ge 1$ and *all* $\mathbb{Z}^2$-covered distance lists, plus exact concrete floors `238/63 ≈ 3.7778`, `469/99 ≈ 4.7374`, `808/143 ≈ 5.6503`, and `1925/255 ≈ 7.5490` across all flat 2D square tori and Klein bottles of **any aspect ratio or twist**. Because `14/16` (`N = 144`) and `12/12` (`N = 256`) `grown_long` networks fall strictly below these floors, aspect-ratio confounding cannot explain the `EXP-085` distance collapse.
2. **Equilibrium-vs-Kinetics Mixing Limit**: Independent thermodynamic integration (`research/astra/valence/limit/REPORT.md`) established that the coexistence temperature $T^*(N)$ between perfect sheets and flawed networks falls as $T^*(N) \approx 2.09 / \ln N$ (`0.5065` at `64`, `0.4506` at `100`, `0.4215` at `144`, `0.377 ± 0.003` at `256`), giving flawed networks an equilibrium weight advantage of $\approx e^{+21.6}$ over perfect sheets at `(N = 256, T = 0.43)`. Because `cool_ramp` spends its first 50% at `T = 0.43` (above $T^*(256)$) and its second 50% stepping rapidly through `0.37 → 0.31 → 0.25`, a fixed-deadline ramp mixes equilibrium defect proliferation at high $T$ with kinetic seam arrest at low $T$. This experiment therefore refutes fixed-schedule `EXP-048`/`EXP-075` scaling through `256` dots; it does not rule out size-scaled logarithmic cooling $T(N) < T^*(N)$ with slow annealing or modified local energies.
3. **Bipartiteness Breakdown**: At `N = 256`, `4/12` `grown_long` and `7/12` `grown_short` networks remained non-bipartite (retaining odd-cycle defects from the hot start), contributing additional frustration and shortcutting beyond bipartite seam flaws.
