# EXP-085 Specification — Unselected Fixed-Deadline Multi-Size Scaling (`N = 64, 100, 144, 256`), Schedule-Length Convergence, and Defect-Matched Shortcut-Torus Rivals (`SCALE 2/4 -> 3/4` Adjudication)

**Date**: 2027-01-02  
**Author**: Aleksandr Safronov, in collaboration with AI  
**Experiment ID**: `EXP-085` *(originally frozen and executed as `EXP-082` at commit `3f2f91d` with seed stream `[82082, 431]`; renumbered to `EXP-085` prior to publication so `EXP-082` remains reserved for the five-color study frozen earlier at `803ca40`. Zero changes to seeds, protocol, estimators, or thresholds.)*  
**Status**: `PRE-REGISTERED` (frozen and committed at `3f2f91d` strictly before runner, verifier, and unit tests were implemented)  
**Predecessor & Referee Mandates Addressed**:
- [EXP-073 review](../../reports/negative_results/adversarial_review_exp073.md) and [EXP-075 review](../../reports/negative_results/adversarial_review_exp075.md) kept Stage 6 `SCALE` at `2/4` because:
  1. In `EXP-073` (`64 -> 144`), mean distance grew with slope `0.361` (near 3D `1/3`), flat-link share drifted downward with size (`0.893 -> 0.781`), and a defect-matched shortcut torus reproduced the same 2D susceptibility exponent `y ~ 0.84–0.85` while collapsing large-scale distance slope to `0.32`.
  2. A quick 10-network reviewer check at `N = 256` saw `y` fall to `0.727–0.767` and distance slope fall to `0.255`.
  3. Both reviews set the exact terms for a decisive `SCALE` test: keep **every** network at a fixed deadline (zero winner selection), include **`N = 64, 100, 144, 256`**, test **longer schedules**, **gate the distance slope together with the spin susceptibility exponent `y`**, and run **defect-matched shortcut tori, 3D diamond blocks, 2D diamond slabs, and degree-matched shuffled twins** under the identical estimator.

---

## 1. Strictly Disjoint Seed Streams & Sample Sizes

- **Development benchmark stream (already run, NEVER reused)**: `np.random.SeedSequence([820820, 101])`.
- **Unit test stream (pre-data tests only, NEVER intersects evaluation)**: `np.random.SeedSequence([820829, 77])`.
- **Primary evaluation stream (unseen before freeze)**: `np.random.SeedSequence([82082, 431])`.
- **Unselected sample sizes per schedule (`60` paired starts $\times 2$ schedules $= 120$ grown networks)**:
  - `N = 64`: `16` independent paired starts (`seed_idx = 0..15`)
  - `N = 100`: `16` independent paired starts (`seed_idx = 0..15`)
  - `N = 144`: `16` independent paired starts (`seed_idx = 0..15`)
  - `N = 256`: `12` independent paired starts (`seed_idx = 0..11`)
  - **Zero selection**: Every single network grown is kept and measured. No classifier filters or replaces runs.

---

## 2. Growth Law & Two Paired Schedule Lengths (`Short 1×` vs. `Long 4×`)

- **Exact unchanged energy & move law**: `EXP-048` / `EXP-075` fixed-sign balanced-spin rule (`J = -3.0`, `gamma = 10.0`, `lam = 7.5`, `eta = 2.0`, `p_add_del = 0.005`, `p_local = 0.96`), executed along the exact path via `src/emergence/fast_growth.py` (`sparse=True`).
- **Paired initial starts**: For each `(N, seed_idx)`, generate one connected Erdős–Rényi initial graph (`law.make_initial_connected_er`) and balanced fixed signs (`N/2` each of `±1`), followed by the exact `p0` hot start (`steps * N // 64`).
- **Two cooling schedule lengths (4× ratio, calibrated on disjoint DEV stream)**:
  - **`Short` (`1×`, total `20,000 * N` holding steps)**: `cool_ramp` stages `(T=0.43, 10k*N) -> (0.37, 5k*N) -> (0.31, 3.4k*N) -> (0.25, 1.6k*N)`.
  - **`Long` (`4×`, total `80,000 * N` holding steps)**: `cool_ramp` stages `(T=0.43, 40k*N) -> (0.37, 20k*N) -> (0.31, 13.6k*N) -> (0.25, 6.4k*N)`.
  - In DEV benchmarking, `cool_ramp` achieved higher flatness, lower `k2`, larger mean distance, and 3–6× faster runtime than constant-$T$ holding (`T = 0.43`).

---

## 3. Registered Rival & Reference Families (Identical Estimator)

All five comparator families are evaluated with the exact same graph-distance and 3-rule spin estimator:
1. **Defect-matched shortcut square tori (`shortcut_torus`)**: Starting from canonical flat square tori (`8×8`, `10×10`, `12×12`, `16×16`), perform random connectivity-preserving 2-edge swaps (`u-v, x-y -> u-x, v-y`, maintaining simple 4-regularity) until the fraction of nonzero-curvature (bent) edges matches the **observed mean bent-link fraction of the `Long` grown networks at size $N$** (matched sample counts `16, 16, 16, 12`).
2. **3D periodic diamond lattice blocks (`diamond_3d`)**: `2·4·4` (`64`), `3·4·6` (`144`), `4·4·8` (`256`) — exact mean-distance slope `0.3508`, `4` independent spin chains per block.
3. **2D periodic diamond slabs (`slab_2d`)**: `2·4·4` (`64`), `2·6·6` (`144`), `2·8·8` (`256`) — exact mean-distance slope `0.4577`, `4` independent spin chains per slab.
4. **Degree-matched shuffled twins (`shuffled_twin`)**: One exact degree-preserving shuffled twin per `Long` grown network (`16, 16, 16, 12`).
5. **Exact flat square tori (`flat_torus`, positive reference, no credit)**: `8×8`, `10×10`, `12×12`, `16×16` — exact mean-distance slope `0.4916`, `4` independent spin chains per torus.

---

## 4. Spin Universality Estimator & Bootstrap Inference

- **Spin rules**: All three rules of `EXP-072`/`EXP-073` (`Ising`, `3-state Potts`, `Majority`) at `T = (0.70, 0.76, 0.82, 0.88, 0.94, 1.00, 1.06)` with `BURN = 6,000` sweeps and `SWEEPS = 60,000` measured sweeps in `8` blocks on all `Long` grown networks (`60`), `shortcut_torus` (`60`), `shuffled_twin` (`60`), and the lattice rivals/references (`4` repeats each).
- **Crossing & exponent estimation**: Identical quartic interpolation (`run_exp073.points`) on size-mean Binder cumulant `U` and log susceptibility `ln X`, evaluated on **both** `64 -> 144` and **`144 -> 256`**.
- **Uncertainty**: `20,000` whole-network bootstrap resamples within each size for distance slopes (`OLS(64, 100, 144, 256)`, `64 -> 144`, `144 -> 256`, and paired `Long - Short` slope delta) and for `(t*, y, U*)`.

---

## 5. Pre-Registered Primary Hypotheses & Strict Pass/Fail Gates (`H121a`, `H121b`, `H121c`)

All subchecks inside a gate must pass for that gate to be `OBSERVED`; any single failing subcheck renders that gate `REFUTED`.

### `H121a` — Large-Scale 2D Distance Scaling & Convergence Under Longer Cooling
1. **`s1_ols_and_large_slope`**: On `Long` unselected grown networks, OLS log-log mean-distance slope across `{64, 100, 144, 256}` is **`>= 0.42`** AND large-size slope `144 -> 256` is **`>= 0.40`**.
2. **`s2_beats_3d_and_shortcut_slope`**: The lower bound of the 95% bootstrap CI on `Long` OLS distance slope strictly exceeds **both** 3D diamond blocks (`0.3508`) AND the upper bound of the 95% bootstrap CI on `shortcut_torus` OLS distance slope.
3. **`s3_cooling_lifts_slope`**: Increasing cooling budget 4× (`Long` vs. `Short`) raises OLS distance slope by **`>= +0.02`** with paired 95% bootstrap CI strictly above `0`.

### `H121b` — Three-Rule Spin Susceptibility Exponent $y$ & Crossing $U^*$ Through $N = 256$
1. **`s1_pair_64_144`**: On `Long` unselected networks (`64 -> 144`), all 3 rules (`Ising`, `Potts`, `Majority`) have a unique crossing, `|y - 0.875| <= 0.06`, `|U* - 0.611| <= 0.05`, and 95% CI lower bounds on `y` and `U*` strictly exceed 3D diamond (`2·4·4 -> 3·4·6`) and `shuffled_twin`.
2. **`s2_pair_144_256`**: On `Long` unselected networks (`144 -> 256`), all 3 rules have a unique crossing, `|y - 0.875| <= 0.06`, and 95% CI lower bounds on `y` strictly exceed 3D diamond (`3·4·6 -> 4·4·8`) and `shuffled_twin`.

### `H121c` — Cure of Quality-vs-Size Drift & Large-Scale Separation From Defect-Matched Shortcut Tori
1. **`s1_flatness_at_256`**: Mean flat-link fraction of `Long` unselected networks at `N = 256` reaches **`>= 0.90`**.
2. **`s2_144_256_beats_shortcut`**: The `144 -> 256` distance slope of `Long` unselected networks has a 95% bootstrap CI strictly above the 95% bootstrap CI of `shortcut_torus` (non-overlapping CIs).

---

## 6. Pre-Declared Stage 6 `SCALE` Ledger Rule

- Stage 6 **`SCALE: 2/4 -> 3/4`** may be recommended for independent referee adjudication **ONLY IF** all `3/3` primary gates (`H121a`, `H121b`, `H121c`) pass with `0` independent verifier mismatches and `2/2` bit-exact replays.
- If `H121a` or `H121c` fails (e.g., if the unselected distance slope remains near `1/3` and indistinguishable from defect-matched shortcut tori even under 4× longer cooling), **`SCALE` remains strictly `2/4`** and the result is archived as a pre-registered negative finding establishing the **Shortcut-Torus Scaling Wall** of this growth law at `N = 64..256`.
