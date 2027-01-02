# EXP-086 Technical Report: L1 V-Funnel vs Quadratic L2 Ricci Flatness Scaling on Unselected 64-to-256-Node Networks

**Author:** Aleksandr Safronov, in collaboration with AI  
**Date:** 2027-01-02  
**Protocol Commit (Frozen Pre-Data):** `da21e60` (`SPECIFICATION.md` + `L1RicciFunnelGap.lean` + `l1_ricci_funnel_gap_theorem.md`)  
**Implementation Commit (Pre-Data):** `0979bb7` (`run_exp086.py`, `check_086.py`, `visualize_exp086.py`, `test_exp086.py`, `9/9` pre-data tests)  
**Unseen Seed Stream:** `SeedSequence([86086, 521])`  
**Total Runtime:** `5,651.45 s` (`36.14 s` Numba JIT warm-up; 6 worker processes; `128` networks + `132` three-rule spin bundles = `2,772` spin chains)  
**Pre-Registered Verdict:** **`0/3` composite gates passed (`2/7` subchecks passed)** — `H122a`, `H122b`, `H122c` all **REFUTED**. `SCALE` remains `2/4` (`18/28` overall).

---

## 1. Scientific Motivation and Formal Grounding

`EXP-085` (Notebook 109) showed that under the quadratic Ollivier–Ricci flatness Hamiltonian
$$H_{L_2}(G, s) = J \sum_{\{u,v\} \in E} s_u s_v + \lambda \sum_{v \in V} (d_v - 4)^2 + \eta \sum_{e \in E} \mathrm{cong}(e) + \gamma \sum_{e \in E} \kappa(e)^2$$
with $(J, \lambda, \eta, \gamma) = (-3.0, 2.5, 4.0, 10.0)$ at $T = 0.43$, unselected growing networks at $N = 256$ stall in a **Shortcut-Torus Wall**: flat-link share drops to `79.66%`, degree-5 hubs survive, the `144 -> 256` distance slope collapses to `0.228`, and three-rule spin universality breaks (`y ≈ 0.69–0.71` at early crossing $t^* \approx 0.90$).

To test whether the flatness penalty's quadratic shape near $\kappa = 0$ causes this collapse, we formalized **`mathematics/lean/EmergenceProofs/L1RicciFunnelGap.lean`** (8 pure Lean 4.37.1 statements; prose bridge in `mathematics/proofs/l1_ricci_funnel_gap_theorem.md`, bringing the audited library to **142 statements across 24 modules**, zero `sorry`, standard axioms `[propext, Classical.choice, Quot.sound]` only). The key exact identities are:

1. **Pointwise V-Funnel Dominance (`l1_ge_l2_unit`):** On the discrete curvature lattice $\kappa = k/4 \in [-1, 1]$ of 4-regular bipartite $(0, 2)$-graphs, $|\kappa| \ge \kappa^2$ everywhere, with equality only at $\kappa = 0$ and $|\kappa| = 1$, and strict amplification on all intermediate defects:
   - $|\kappa| = 1/4$: $|\kappa| = 4 \kappa^2$ ($4\times$ amplification).
   - $|\kappa| = 1/2$: $|\kappa| = 2 \kappa^2$ ($2\times$ amplification).
   - $|\kappa| = 3/4$: $|\kappa| = \tfrac{4}{3} \kappa^2$ ($1.33\times$ amplification).
2. **Exact Flat-Sheet `LS` 2-Switch Barrier (`ls_switch_l1_eq_4_times_l2`):** On a flat 2D sheet, an elementary `LS` 2-switch creates eight $|\kappa| = 1/4$ edges, raising $\Delta E_{L_2} = 5$ to $\Delta E_{L_1} = 20$ (exact $4\times$ ratio).
3. **Exact Non-Regular `L3`-Deletion Amplification (`l3_del_l1_over_l2_ratio`):** Deleting one edge on $C_6 \times C_6$ creates eight curved edges with degree-3/4 spectrum $\{-1/4, -1/4, -1/6 (\times 4), +1/12 (\times 2)\}$, raising $\gamma \sum \kappa^2 = 2.5$ to $\gamma \sum |\kappa| = 40/3 \approx 13.333$ (exact $16/3 = 5.33\times$ ratio).
4. **Simultaneous Operating-Temperature Window (`operating_temp_ratio_bounds`):** Running $H_{L_1}$ at $T_{L_1} = 1.40$ vs $H_{L_2}$ at $T_{L_2} = 0.43$ simultaneously lowers the deep-defect Boltzmann barrier ($|\kappa| = 1$: $\Delta E/T = 7.14$ vs $23.26$, $\sim 10^7\times$ higher escape factor) while raising the shallow-defect suppression factor on `LS` switches ($\Delta E/T = 14.29$ vs $11.63$, $\sim 14\times$ stronger suppression).

`EXP-086` replaced $\sum \kappa^2$ with $\sum |\kappa|$ (`H_L1`, keeping identical $(J, \lambda, \eta, \gamma) = (-3.0, 2.5, 4.0, 10.0)$ and move mix `p_add_del = 0.15`, `p_local_swap = 0.65`, `p_global_swap = 0.20`, matched budget `160,000 * N` proposals, `T_L1 = 1.40` vs `T_L2 = 0.43`) on paired unseen random 4-regular starts across $N \in \{64, 100, 144, 256\}$ (`8` paired seeds per size).

---

## 2. Experimental Design and Pre-Registered Controls

- **Unseen Paired Growth (`64` networks):** For each $N \in \{64, 100, 144, 256\}$ and `seed_idx in 0..7`, a fresh random 4-regular connected graph was evolved independently under `grown_L1` ($T = 1.40$, exact L1 Boltzmann MH) and `grown_L2` ($T = 0.43$, exact L2 Boltzmann MH) for `160,000 * N` proposals (or early stop on exact flat closure). Exact detailed balance and zero-drift invariance of both engines were verified pre-data over all 728 labeled connected graphs at $N = 5$ in `tests/test_exp086.py` (`9/9` tests passed).
- **Matched Topological Rivals (`64` networks):**
  - `shortcut_torus_L1` (`32` graphs): $L \times L$ flat torus perturbed with edge-swapped shortcuts to match each `grown_L1` graph's curved-edge count `n_curved`.
  - `shuffled_twin_L1` (`32` graphs): degree- and bipartiteness-preserving randomized twin of each `grown_L1` graph (expander control).
- **Exact Lattice Benchmarks:** `flat_torus` ($C_L \times C_L$, $N \in \{64, 100, 144, 256\}$), `slab_2d` ($N \in \{64, 144, 256\}$), and `diamond_3d` ($N \in \{64, 144, 256\}$).
- **Three-Rule Spin Universality Protocol (`132` bundles / `2,772` chains):** Ising, Noisy Majority, and Three-State Potts/Clock spin dynamics evaluated across the 7-point coupling ratio grid $t = K / K_c^{\mathrm{2D}} \in \{0.70, 0.76, 0.82, 0.88, 0.94, 1.00, 1.06\}$ with PCHIP Binder cumulant crossing interpolation (`64 -> 144` and `144 -> 256`) and 4,000 paired bootstrap draws.

---

## 3. Primary Quantitative Results

### 3.1 Geometry, Flatness, Hubs, and Exact Closure

| Family | $N$ | Mean $\langle \ell \rangle$ | Range $\langle \ell \rangle$ | $\ge$ Lean 4 Floor | Flat Share | `d5_mean` | Exact Closed | Bipartite |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| `grown_L1` | 64 | `3.9469` | `[3.8651, 4.1032]` | `8/8` | `0.9629` | `0.00` | `0/8` | `8/8` |
| `grown_L1` | 100 | `4.9117` | `[4.6808, 5.0549]` | `7/8` | `0.9725` | `0.00` | `0/8` | `8/8` |
| `grown_L1` | 144 | `5.6430` | `[5.3704, 5.8471]` | `4/8` | `0.9562` | `0.00` | `0/8` | `8/8` |
| `grown_L1` | 256 | **`7.1970`** | `[6.7211, 7.9912]` | `1/8` | **`0.9446`** | **`0.00`** | `0/8` | `7/8` |
| `grown_L2` | 64 | `4.0706` | `[3.8730, 4.1617]` | `8/8` | `0.9659` | `0.25` | `4/8` | `8/8` |
| `grown_L2` | 100 | `4.7975` | `[4.6149, 5.1931]` | `4/8` | `0.9032` | `0.25` | `0/8` | `8/8` |
| `grown_L2` | 144 | `5.5945` | `[5.3184, 6.3613]` | `1/8` | `0.8820` | `0.25` | `0/8` | `8/8` |
| `grown_L2` | 256 | `6.3777` | `[6.1500, 6.6776]` | `0/8` | `0.7966` | `0.75` | `0/8` | `7/8` |
| `shortcut_torus_L1` | 64 | `4.0635` | `[4.0635, 4.0635]` | `8/8` | `1.0000` | `0.00` | `8/8` | `8/8` |
| `shortcut_torus_L1` | 100 | `5.0162` | `[4.9067, 5.0505]` | `8/8` | `0.9831` | `0.00` | `6/8` | `8/8` |
| `shortcut_torus_L1` | 144 | `5.8361` | `[5.6997, 6.0420]` | `8/8` | `0.9579` | `0.00` | `1/8` | `8/8` |
| `shortcut_torus_L1` | 256 | `7.4338` | `[7.3088, 7.5971]` | `2/8` | `0.9453` | `0.00` | `0/8` | `8/8` |
| `shuffled_twin_L1` | 256 | `4.4960` | `[4.3990, 4.5202]` | `0/8` | `0.0042` | `0.00` | `0/8` | `7/8` |
| `flat_torus` | 256 | `8.0314` | — | `1/1` | `1.0000` | `0.00` | `1/1` | `1/1` |
| `slab_2d` | 256 | `6.3529` | — | `0/1` | `0.0000` | `0.00` | `0/1` | `1/1` |
| `diamond_3d` | 256 | `5.4824` | — | `0/1` | `0.0000` | `0.00` | `0/1` | `1/1` |

*Exact Lean 4 flat-2D distance floors (`FlatSurfaceDistanceBound.lean`):* $238/63 \approx 3.7778$ ($N=64$), $469/99 \approx 4.7374$ ($N=100$), $808/143 \approx 5.6503$ ($N=144$), $1925/255 \approx 7.5490$ ($N=256$).

**Paired `L1` vs `L2` comparisons:**
- $N = 256$ flatness: `grown_L1` beat `grown_L2` **`8/8`** ($p = 0.00391$, `+14.80 pp`).
- Pooled flatness ($N \in \{64, 100, 144, 256\}$): `grown_L1` beat `grown_L2` **`28/32`** ($p = 9.65 \times 10^{-6}$). All 4 losses occurred at $N = 64$, where `grown_L2` closed `4/8` exact `flat_frac = 1.000` flat tori while `grown_L1` froze at `0.9531–0.9688` (`0/8` exact closures). Across $N \in \{100, 144, 256\}$, `grown_L1` swept `24/24`.
- $N = 256$ mean distance: `grown_L1` beat `grown_L2` **`8/8`** ($p = 0.00391$, `+0.8193` hops).
- Non-bipartite exception: `grown_L1` $N = 256$, `seed_idx = 3` (`H_final = -1394.0`, `sum_l1 = 13.0`) retained **exactly two frustrated same-spin edges** out of 512 (`-3 * 512 + 10 * 13 + 2 * 6 = -1394.0`), because $J = -3.0$ at $T = 1.40$ has single-edge flip Boltzmann factor $\exp(-6/1.40) \approx 0.0138$.

### 3.2 Unselected Distance-Scaling Slopes

| Family | 4-Size OLS Slope `[95% CI]` | `144 -> 256` Slope `[95% CI]` |
|---|---:|---:|
| `flat_torus` | `0.4916` | `0.4947` |
| `slab_2d` | `0.4577` | `0.4731` |
| `shortcut_torus_L1` | `0.4336 [0.4272, 0.4405]` | `0.4206 [0.3947, 0.4461]` |
| **`grown_L1`** | **`0.4290 [0.4053, 0.4562]`** | **`0.4228 [0.3626, 0.4919]`** |
| `diamond_3d` | `0.3508` | `0.3800` |
| `grown_L2` | `0.3278 [0.3088, 0.3481]` | `0.2277 [0.1466, 0.2925]` |
| `shuffled_twin_L1` | `0.2338 [0.2280, 0.2389]` | `0.2052 [0.1902, 0.2182]` |
| **Paired Delta (`L1 - L2`)** | **`+0.1011 [+0.0735, +0.1341]`** | **`+0.1951 [+0.1079, +0.2943]`** |

### 3.3 Three-Rule Spin Universality Results (`64 -> 144` and `144 -> 256`)

| Family | Pair | Ising $(t^*, y, U^*)$ | Noisy Majority $(t^*, y, U^*)$ | Three-State $(t^*, y, U^*)$ |
|---|---|---|---|---|
| `flat_torus` | `144->256` | `(0.994, 0.868, 0.606)` | `(0.993, 0.872, 0.607)` | `(1.016, 0.904, 0.627)` |
| `shortcut_torus_L1` | `144->256` | `(0.987, 0.872, 0.604)` | `(0.983, 0.861, 0.602)` | `(0.983, 0.848, 0.591)` |
| `slab_2d` | `144->256` | `(0.926, 0.843, 0.591)` | `(0.936, 0.884, 0.617)` | `(0.929, 0.807, 0.573)` |
| `diamond_3d` | `144->256` | `(0.855, 0.774, 0.521)` | `(0.825, 0.778, 0.536)` | `(0.884, 0.763, 0.529)` |
| `grown_L2` | `64->144` | `(1.007, 0.891, 0.609)` | `(0.992, 0.869, 0.591)` | `(0.986, 0.853, 0.583)` |
| `grown_L2` | `144->256` | `(0.896, 0.709, 0.416)` | `(0.890, 0.692, 0.434)` | `(0.917, 0.688, 0.430)` |
| `shuffled_twin_L1` | `144->256` | `(0.799, 0.617, 0.393)` | `(0.750, 0.618, 0.392)` | `(0.835, 0.634, 0.391)` |
| **`grown_L1`** | **`64->144`** | **`(NaN, NaN, NaN)`** (`nan_frac=0.867`) | **`(NaN, NaN, NaN)`** (`0.894`) | **`(NaN, NaN, NaN)`** (`0.556`) |
| **`grown_L1`** | **`144->256`** | **`(NaN, NaN, NaN)`** (`nan_frac=1.000`) | **`(NaN, NaN, NaN)`** (`0.999`) | **`(NaN, NaN, NaN)`** (`0.995`) |

Inspecting the raw `spin_moments.npz` Ising Binder cumulant curves $U_N(t)$ directly shows why all 6 `grown_L1` crossings returned `NaN`:
- `grown_L1` Ising $U_N(t)$ at $t = [0.70, 0.76, 0.82, 0.88, 0.94, 1.00, 1.06]$:
  - $N = 64$: `[0.1960, 0.2769, 0.3667, 0.4616, 0.5426, 0.5977, 0.6287]`
  - $N = 144$: `[0.0990, 0.1479, 0.2176, 0.3391, 0.4748, 0.5672, 0.6209]`
  - $N = 256$: `[0.0561, 0.0819, 0.1338, 0.2327, 0.3611, 0.5035, 0.5736]`
- Thus $U_{144}(t) - U_{64}(t) < 0$ and $U_{256}(t) - U_{144}(t) < 0$ at every grid point through $t = 1.06$ (similarly for Noisy Majority: $U_{256}(1.06) - U_{144}(1.06) = -0.0417$; and Three-State: $-0.0183$). By contrast, `flat_torus` crosses at $t^* \approx 0.994$, `shortcut_torus_L1` crosses at $t^* \approx 0.987$, and `grown_L2` crosses early at $t^* = 0.896$.

---

## 4. Post-Hoc Forensic Audit: The Weak-Neck / Connected-Sum Pinch Wall

To diagnose why `grown_L1` failed to order by $t = 1.06$ despite having `94.46%` flat links (virtually identical to `shortcut_torus_L1`'s `94.53%`, which crossed cleanly at $t^* = 0.987$ with 2D Ising $y = 0.872$), we computed the combinatorial Laplacian algebraic connectivity $\lambda_2$, the balanced Fiedler sweep cut (constrained to partition fractions $[1/6, 5/6]$), and the exact Stoer–Wagner global minimum cut on all archived graphs in `final_graphs.npz`:

| Family | $N$ | Mean $\lambda_2$ (Range) | Ratio to $C_L \times C_L$ | Mean Balanced Fiedler Cut (Range) | Conductance $\phi$ |
|---|---:|---:|---:|---:|---:|
| `flat_torus` ($C_L \times C_L$) | 64 | `0.5858` | `1.00x` | `28.0` | `0.2188` |
| `flat_torus` ($C_L \times C_L$) | 144 | `0.2679` | `1.00x` | `28.0` | `0.0972` |
| `flat_torus` ($C_L \times C_L$) | 256 | `0.1522` | `1.00x` | `44.0` | `0.1134` |
| `shortcut_torus_L1` | 144 | `0.2614 [0.2518, 0.2679]` | `0.98x` | `33.5 [22, 42]` | `0.1175` |
| `shortcut_torus_L1` | 256 | `0.1496 [0.1481, 0.1514]` | `0.98x` | `42.5 [36, 52]` | `0.0845` |
| `grown_L2` | 144 | `0.1411 [0.0769, 0.2099]` | `0.53x` | `19.1 [14, 28]` | `0.0687` |
| `grown_L2` | 256 | `0.1291 [0.1034, 0.1660]` | `0.85x` | `31.9 [18, 43]` | `0.0705` |
| **`grown_L1`** | **144** | **`0.1080 [0.0838, 0.1617]`** | **`0.40x`** | **`9.0 [4, 24]`** | **`0.0415`** |
| **`grown_L1`** | **256** | **`0.0464 [0.0139, 0.0755]`** | **`0.30x`** | **`7.5 [2, 14]`** | **`0.0190`** |

**Per-graph anatomy of `grown_L1` at $N = 256$:**

| `seed_idx` | `mean_dist` | `diam` | `flat_frac` | $\lambda_2$ | Balanced Fiedler Cut (`k / 256`) | Stoer–Wagner Min-Cut (Split) | Ising $U_{256}(1.06)$ |
|---:|---:|---:|---:|---:|---|---|---:|
| 0 | `6.7211` | 13 | `0.9375` | `0.0755` | `14` (`108/256`) | `4` (`1, 255`) | `0.6147` |
| 1 | `7.2215` | 14 | `0.9492` | `0.0568` | `12` (`109/256`) | `4` (`1, 255`) | `0.5683` |
| 2 | `7.0682` | 15 | `0.9473` | `0.0432` | `4` (`49/256`) | `4` (`1, 255`) | `0.6065` |
| 3 (non-bip) | `7.1478` | 14 | `0.9492` | `0.0505` | `10` (`145/256`) | `4` (`1, 255`) | `0.5473` |
| 4 | `7.1157` | 15 | `0.9414` | `0.0414` | `6` (`90/256`) | `4` (`1, 255`) | `0.5814` |
| **5** | **`7.9912`** | **18** | `0.9375` | **`0.0139`** | **`2` (`86/256`)** | **`2` (`86, 170`)** | **`0.5274`** |
| 6 | `6.9977` | 13 | `0.9531` | `0.0591` | `8` (`133/256`) | `4` (`1, 255`) | `0.6080` |
| 7 | `7.3129` | 15 | `0.9414` | `0.0309` | `4` (`158/256`) | `4` (`1, 255`) | **`0.5132`** |

**Physical mechanism:**
1. Under $H_{L_1}$ at $T = 1.40$, locally flat 2D pockets nucleate rapidly while the $4\times$ stiffer flat-sheet `LS` barrier (`+20` vs `+5`) arrests global sheet merging once defects concentrate into narrow seams.
2. A **connected-sum neck** joining two locally flat 2D lobes by 2–6 edges (exemplified by `seed_idx = 5`, an exact `(86, 170)` two-edge bridge with $\lambda_2 = 0.0139$, and `seed_idx = 2, 7` with balanced 4-edge cuts) has almost all edges flat (`flat_frac = 0.94–0.95`) and zero degree-5 hubs, so $H_{L_1}$ incurs only a tiny local curvature cost for the pinch.
3. Because ferromagnetic spin domains fluctuate independently across a 2-to-14-edge bottleneck at $K \approx K_c^{\mathrm{2D}}$, the global Binder cumulant $U_{256}(t)$ is severely suppressed (lowest on `seed_idx = 7` at `0.5132` and `seed_idx = 5` at `0.5274`), delaying the $144 \to 256$ Binder crossing above $t = 1.06$.
4. Crucially, this same bottleneck effect **partially inflates** `grown_L1`'s $N = 256$ mean distance (`seed_idx = 5` reaches `7.9912`, `diam = 18` precisely because paths between the 86-vertex and 170-vertex lobes must cross a 2-edge bridge). Thus high `flat_frac` and high distance slope alone are insufficient diagnostics of isotropic 2D manifold emergence without spectral-gap / balanced-cut controls.

---

## 5. Pre-Registered Gate Adjudication

| Gate / Subcheck | Pre-Registered Criterion | Observed Value | Status |
|---|---|---|---|
| `H122a.s1` | `flat(256) >= 0.92`, `L1 > L2` `>= 7/8` at 256, `>= 30/32` pooled | `0.9446`, `8/8` at 256 (`p=0.00391`), **`28/32` pooled** (`p=9.65e-6`) | **FAIL** |
| `H122a.s2` | `d5_mean(256) <= 0.15`, `<= 1/8` hubs, `8/8` connected & bipartite | `d5_mean=0.00`, `0/8` hubs, `8/8` conn, **`7/8` bipartite** | **FAIL** |
| `H122a.s3` | `dist(256)` `L1 > L2` `>= 7/8` and lift `>= +0.40` | `8/8` (`p=0.00391`), lift **`+0.8193`** | **PASS** |
| **`H122a` Composite** | All 3 subchecks pass | `1/3` | **REFUTED** |
| `H122b.s1` | `OLS >= 0.41`, `CI_lo >= 0.38`, `L1 > L2` & `> 3D` & `> shuffled` | `0.4290 [0.4053, 0.4562]`, delta `+0.1011 [+0.0735, +0.1341]` | **PASS** |
| `H122b.s2` | `s(144->256) >= 0.42` (`CI_lo >= 0.35`, `> L2, 3D, shuffled`) & `dist >= Lean floor` at `64, 100, 144` | `s(144->256) = 0.4228 [0.3626, 0.4919]` PASS; floors: `64` PASS (`3.947`), `100` PASS (`4.912`), **`144` FAIL (`5.6430 < 5.6503`)** | **FAIL** |
| **`H122b` Composite** | Both subchecks pass | `1/2` | **REFUTED** |
| `H122c.s1` | `64->144` all 3 rules `y in [0.815, 0.935]`, `U* in [0.55, 0.65]` | All 3 rules `NaN` (`U_144 < U_64` on `[0.70, 1.06]`) | **FAIL** |
| `H122c.s2` | `144->256` all 3 rules `y in [0.815, 0.935]`, `> L2`, `> 3D` | All 3 rules `NaN` (`U_256 < U_144` on `[0.70, 1.06]`) | **FAIL** |
| **`H122c` Composite** | Both subchecks pass | `0/2` | **REFUTED** |

---

## 6. Independent Verification Summary

- `reports/verification/check_086.py` (zero imports from `run_exp086.py`):
  - `128/128` archive geometry checks PASSED (`0` mismatches, `max_dist_err = 0.000e+00`).
  - `16/16` independent SciPy HiGHS LP exact Ollivier–Ricci curvature and Hamiltonian checks PASSED (`max_lp_err = 0.000e+00`).
  - `4/4` independent OLS distance slopes PASSED (`diff < 1e-12`).
  - `42/42` independent PCHIP three-rule spin crossing checks PASSED (`max_spin_err = 0.000e+00`).
  - `2/2` bit-exact fresh subprocess trajectory replays (`grown_L1` and `grown_L2`, $N = 64$, `seed_idx = 0`) PASSED.
- `tests/test_exp086.py`: `9/9` pre-data unit and exact detailed-balance tests PASSED.
- `tests/test_lean_proofs.py`: `4/4` tests PASSED (`142` machine-checked statements across `24` modules, zero `sorry`, standard axioms only).

---

## 7. Scientific Implications and Next Direction

Together, `EXP-085` and `EXP-086` map out a **two-sided topological phase barrier** for local Ricci-flat self-assembly at $N = 256$:

- **Quadratic `L2` (`EXP-085`, `grown_L2`):** Over-connected **Shortcut-Torus Wall** ($\lambda_2 = 0.129$, Fiedler cut `31.9`, `flat = 79.7%`, `d5 = 0.75`, early spin ordering $t^* = 0.90$, distance slope collapse `0.228`).
- **Linear `L1` (`EXP-086`, `grown_L1`):** Under-connected **Weak-Neck / Connected-Sum Pinch Wall** ($\lambda_2 = 0.046$, Fiedler cut `7.5` [`2..14`], `flat = 94.5%`, `d5 = 0.00`, delayed spin ordering $t^* > 1.06$, distance slope `0.423` partly inflated by necks).

Any future protocol aiming to advance `SCALE` from `2/4` to `3/4` must clear **both** walls simultaneously: eliminate hubs and shortcuts (`flat >= 0.95`, `d5 = 0`) while preventing or fusing connected-sum necks ($\lambda_2 / \lambda_2^{\text{torus}}$ and balanced Fiedler cut approaching the isotropic 2D sheet regime) — for instance via a two-stage `L1 -> L2` anneal (clearing hubs and shortcuts under `L1`, then dropping the `LS` barrier $4\times$ under `L2` so seams and necks can fuse) with stronger antiferromagnetic $J$ and a pre-registered balanced-cut / spectral-gap gate.
