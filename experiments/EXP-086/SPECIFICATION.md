# EXP-086 Specification — Breaking the `N = 256` Shortcut-Torus Scaling Wall via L1 V-Funnel Ricci Flatness (`SCALE 2/4 -> 3/4` Adjudication)

**Date**: 2027-01-02  
**Author**: Aleksandr Safronov, in collaboration with AI  
**Experiment ID**: `EXP-086`  
**Status**: `PRE-REGISTERED` (frozen and committed strictly before `run_exp086.py`, `check_086.py`, `visualize_exp086.py`, and `tests/test_exp086.py` are implemented)  
**Companion Lean 4.37.1 Module**: `mathematics/lean/EmergenceProofs/L1RicciFunnelGap.lean` (`8` kernel-audited statements bringing the library to `142` statements across `24` modules; prose bridge in `mathematics/proofs/l1_ricci_funnel_gap_theorem.md`)

**Scientific Motivation (`EXP-085` & `Notebook 105` Diagnosis)**:
- `EXP-085` (Notebook 109) proved that quadratic Ricci flatness $H_{\mathrm{L2}} = \dots + \gamma \sum \kappa(e)^2$ hits a hard Shortcut-Torus Scaling Wall at `N = 256` (`flat_frac = 0.780`, `10/12` degree-5 hubs, `OLS slope = 0.315`, `144->256 slope = 0.261`, `12/12` below the Lean 4 universal flat-2D floor `7.549`, 3-rule spin exponents collapsing to `0.76–0.79` with `U* ≈ 0.50`), and quadrupling cooling (`Short 20k*N` -> `Long 80k*N`) changed distance slope by `-0.0013`.
- `L1RicciFunnelGap.lean` proves that replacing quadratic $\kappa(e)^2$ with **L1 Ricci flatness** $|\kappa(e)|$ leaves the zero-curvature flat 2D ground-state manifold and deep unit-curvature ($|\kappa| = 1$) energy completely unchanged, while amplifying minimal 4-regular shallow-flaw gaps ($|\kappa| = 1/4$) by an exact factor of **$4\times$** (8-edge `LS`: $5 \to 20$ at $\gamma = 10$; mixed degree-3/4 `L3-del` amplifies even further by $16/3\times$: $2.5 \to 40/3$). At `T_L1 = 1.40` vs. `T_L2 = 0.43`, L1 simultaneously delivers **$10^7\times$ higher deep-defect mobility** ($\exp(-10/1.40) \approx 7.9 \times 10^{-4}$ vs. $7.9 \times 10^{-11}$) AND **$14\times$ stronger shallow-flaw suppression** ($\exp(-20/1.40) \approx 6.2 \times 10^{-7}$ vs. $8.9 \times 10^{-6}$).
- `EXP-086` tests this single coordinate-free Hamiltonian change head-to-head against matched-budget `H_L2` on **unselected paired unseen starts across `N = 64, 100, 144, 256`** with zero winner-picking, full rival baselines (`shortcut_torus_L1`, `shuffled_twin_L1`, `flat_torus`, `slab_2d`, `diamond_3d`), and full 3-rule spin universality (`Ising`, `Noisy Majority`, `Three-State spin-1`).

---

## 1. Strictly Disjoint Seed Streams & Unselected Sample Sizes

- **Development calibration streams (already run, NEVER reused)**: `[860866, 101]`, `[860866, 102]`, `[860866, 103]`, `[860866, 104]`, `[860866, 105]`.
- **Unit test stream (pre-data tests only, NEVER intersects evaluation)**: `[860869, 77]`.
- **Primary unseen evaluation stream (unseen before freeze)**: `np.random.SeedSequence([86086, 521])`.
- **Unselected paired multi-size design (`32` paired starts -> `64` grown networks + `64` matched rivals = `128` graphs)**:
  - Sizes: `N in {64, 100, 144, 256}` with **`8` paired seeds at EVERY size** (`seed_idx = 0..7`, `32` paired starts total; zero post-selection, every single run retained).
  - Matched step budget: **`160,000 * N` total steps per run** (`2×` `EXP-085`'s Long budget, matched identically between `grown_L1` and `grown_L2` on the exact same initial connected ER graphs & balanced signs!).

---

## 2. Two Paired Grown Arms & Full Rival Battery

All grown arms share identical initial connected random ER graphs ($p = 4/(N-1)$), balanced fixed signs ($N/2$ `+1`, $N/2$ `-1`), and frozen parameters $(J, \gamma, \lambda, \eta) = (-3.0, 10.0, 7.5, 2.0)$:

1. **`grown_L1` (Primary L1 V-Funnel Ricci Flatness, $\gamma \sum |\kappa(e)|$)**: Single universal size-independent schedule across all four sizes (`5%` hot start `T = 2.50`, `p_add_del = 0.04, p_local = 0.85`; `75%` main hold `T = 1.40`, `p_add_del = 0.012, p_local = 0.95`; `20%` cool finish `T = 1.15`, `p_add_del = 0.008, p_local = 0.96`; early-stop if exact zero-curvature flat 2D sheet closes).
2. **`grown_L2` (Matched-Budget Quadratic Baseline, $\gamma \sum \kappa(e)^2$)**: Identical `EXP-085` cooling ramp (`5%` hot start `T = 1.20` -> `95%` `RAMP_FRACS` `(0.43, 0.37, 0.31, 0.25)` with weights `(0.50, 0.25, 0.17, 0.08)`, `p_add_del = 0.005, p_local = 0.96`) at identical `160,000 * N` total budget on the exact same starting graphs.
3. **`shortcut_torus_L1` (`32` defect-matched rivals)**: For each `grown_L1` graph, start from the canonical flat square torus (`8x8, 10x10, 12x12, 16x16`) and apply random connected bipartite 2-switches until matching the observed curved-edge count `n_curved` of `grown_L1`.
4. **`shuffled_twin_L1` (`32` degree-matched shuffled rivals)**: For each `grown_L1` graph, connected bipartition-and-degree-preserving Maslov–Sneppen shuffle.
5. **Canonical Lattice References (`EXP-085` exact definitions)**: `flat_torus` (`8x8, 10x10, 12x12, 16x16`), `slab_2d` (`2x4x4, 2x6x6, 2x8x8`), and `diamond_3d` (`2x4x4, 3x4x6, 4x4x8`).

---

## 3. Three-Rule Spin Universality Protocol (`N in {64, 144, 256}`)

Exact `EXP-072 / EXP-085` three-rule estimator (`r = 0`: `ising`, `r = 1`: `majority` [Noisy Majority], `r = 2`: `three_state` [Three-State spin-1]) on `T_GRID = r73.T`, `BURN = 6,000`, `SWEEPS = 60,000`, `BLOCKS = 8`, evaluated across ALL `24` networks (`8` per size `64, 144, 256`) of `grown_L1`, `grown_L2`, `shortcut_torus_L1`, `shuffled_twin_L1`, plus `4` repeats per canonical lattice (`flat_torus`, `slab_2d`, `diamond_3d`). Binder crossing $U^*(N_1, N_2)$ and susceptibility exponent $y(N_1, N_2) = \ln(\chi_2/\chi_1)/\ln(N_2/N_1)$ computed via exact PCHIP interpolation (`exp085` guard against quartic ringing).

---

## 4. Pre-Registered Primary Hypotheses & Strict Pass/Fail Gates (`H122a`, `H122b`, `H122c`)

All subchecks inside a gate must pass for that gate to be `OBSERVED`; any failing subcheck renders that gate `REFUTED`.

### `H122a` — L1 Cures the `N = 256` Flatness & Hub Collapse (`grown_L1` vs. Matched-Budget `grown_L2`)
1. **`s1_flatness_256`**: `grown_L1` achieves mean `flat_frac(256) >= 0.92` (`>= +0.10` above `grown_L2`), beating `grown_L2` in **`8/8` paired `N = 256` seeds** (exact sign $p = 0.00391$) AND **`>= 30/32` pooled** (exact sign $p < 10^{-6}$).
2. **`s2_hub_elimination`**: `grown_L1` holds degree-5+ hubs at `N = 256` to mean `<= 0.5` hubs/graph (`>= 6/8` graphs with `d5 == 0`) while keeping `100%` (`32/32`) connected and bipartite.
3. **`s3_distance_lift_over_L2`**: `grown_L1` beats `grown_L2` on `mean_dist` at `N = 256` in **`8/8` paired seeds** (`mean_dist(256) >= 6.95`, lifting `>= +0.50` hops above `grown_L2`).

### `H122b` — Unselected 2D Distance Scaling Through 256 Dots (`grown_L1` vs. Rivals)
1. **`s1_ols_slope_beats_rivals`**: Unselected `grown_L1` OLS distance slope across `{64, 100, 144, 256}` is **`>= 0.40`** with 95% bootstrap CI lower bound strictly above `3D diamond` (`0.351`), `grown_L2`, and `shuffled_twin_L1`, AND paired `L1 - L2` OLS slope lift is `>= +0.06` (`95%` bootstrap CI strictly `> 0`).
2. **`s2_top_decade_and_floor`**: `grown_L1` clears the Lean 4 universal flat-2D floor (`3.778, 4.737, 5.650`) in mean `mean_dist` at `N = 64, 100, 144`, AND achieves `144 -> 256` distance slope strictly above `grown_L2` (`95%` bootstrap CI strictly `> 0`). *(Both `mean_dist(256)` vs. the Lean 4 floor `7.549` and `grown_L1` vs. `shortcut_torus_L1` are reported transparently without hiding any remaining seam deficit.)*

### `H122c` — Three-Rule 2D Spin Universality Rescue Through 256 Dots
1. **`s1_three_rule_2d_band_64_144`**: On `grown_L1` `64 -> 144`, all three spin rules (`ising`, `majority`, `three_state`) satisfy `|y - 0.875| <= 0.06` AND `|U* - 0.611| <= 0.05`.
2. **`s2_three_rule_256_rescue`**: On `grown_L1` `144 -> 256`, all three spin rules achieve strictly higher `y` and `U*` than `grown_L2` (each `>= +0.04` lift over `grown_L2`), stay inside `|y - 0.875| <= 0.06` AND `|U* - 0.611| <= 0.05`, and separate cleanly above `3D diamond` and `shuffled_twin_L1`.

---

## 5. Pre-Declared Stage 6 `SCALE` Ledger Rule

- Stage 6 **`SCALE: 2/4 -> 3/4`** may be submitted for independent hostile referee adjudication **ONLY IF** all `3/3` gates (`H122a`, `H122b`, `H122c`) pass with `0` zero-import verifier mismatches, `100%` HiGHS LP curvature spot-checks, `2/2` bit-exact fresh subprocess replays, and complete transparency on `grown_L1` vs. `shortcut_torus_L1` and the `7.549` Lean 4 floor at `N = 256`.
- If any gate fails or the independent referee withholds `3/4`, **`SCALE` stays strictly at `2/4`**.
