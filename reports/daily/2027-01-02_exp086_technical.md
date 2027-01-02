# EXP-086 Technical Report: L1 V-Funnel vs Quadratic L2 Ricci Flatness Scaling on Unselected 64-to-256-Node Networks

**Author:** Aleksandr Safronov, in collaboration with AI  
**Date:** 2027-01-02  
**Protocol Commit (Frozen Pre-Data):** `da21e60` (`SPECIFICATION.md` + `L1RicciFunnelGap.lean` + `l1_ricci_funnel_gap_theorem.md`)  
**Implementation Commit (Pre-Data):** `0979bb7` (`run_exp086.py`, `check_086.py`, `visualize_exp086.py`, `test_exp086.py`, `5/5` unit tests + `4/4` Lean tests = `9/9` combined)  
**Unseen Seed Stream:** `SeedSequence([86086, 521])`  
**Total Runtime:** `5,651.45 s` (`36.14 s` Numba JIT warm-up; 6 worker processes; `128` networks + `132` three-rule spin bundles = `2,772` spin chains)  
**Pre-Registered Verdict:** **`0/3` composite gates passed (`2/7` subchecks passed)** — `H122a`, `H122b`, `H122c` all **REFUTED**. `SCALE` remains `2/4` (`18/28` overall); `proved_theorems` remains `29` while the Lean 4.37.1 library expands to `142` audited statements across `24` modules.

---

## 1. Scientific Motivation and Formal Grounding

`EXP-085` (Notebook 109) showed that under the quadratic Ollivier–Ricci flatness Hamiltonian
$$H_{L_2}(G, s) = -J \sum_{\{u,v\} \in E} s_u s_v + \gamma \sum_{e \in E} \kappa(e)^2 + \lambda \sum_{v \in V} (d_v - 4)^2 + \eta \sum_{u < v} (\mathrm{cn}(u, v) - 2)_+^2$$
with frozen couplings $(J, \gamma, \lambda, \eta) = (-3.0, 10.0, 7.5, 2.0)$ (so $-J = +3.0$ enforces antiferromagnetic bipartition, $\mathrm{cn}(u,v)$ counts common neighbors of unordered vertex pairs $u < v$, and $\kappa(e)$ is lazy $\alpha = 1/2$ Ollivier–Ricci curvature), unselected growing networks at $N = 256$ stall in a **Shortcut-Torus Wall**: in `EXP-085`'s `grown_long` (`80k·N`) arm, flat-link share dropped to `78.0%`, `10/12` graphs kept degree-5 hubs, the `144 -> 256` distance slope collapsed to `0.261` (`OLS = 0.315`), and three-rule spin universality collapsed (`y ≈ 0.76–0.79`, `U* ≈ 0.50`).

To test whether the flatness penalty's quadratic shape near $\kappa = 0$ causes this collapse, we formalized **`mathematics/lean/EmergenceProofs/L1RicciFunnelGap.lean`** (8 pure Lean 4.37.1 algebraic/design lemma statements; prose bridge in `mathematics/proofs/l1_ricci_funnel_gap_theorem.md`, bringing the audited Lean library to **142 statements across 24 modules**, zero `sorry`, zero `native_decide`, standard axioms `[propext, Classical.choice, Quot.sound]` only; `proved_theorems` remains `29`). The exact 8 machine-checked statements in `Emergence.L1RicciFunnelGap` are:

1. `unit_curvature_matching`: On quarter-integer curvatures $\kappa = k/4$ with $|k| \le 4$, $4|k| = k^2 \iff |k| \in \{0, 4\}$ ($|\kappa| \in \{0, 1\}$).
2. `strict_fractional_dominance`: $k^2 < 4|k|$ for all fractional curvatures $1 \le |k| \le 3$ ($|\kappa| \in \{1/4, 1/2, 3/4\}$).
3. `exact_shallow_amplification_4x`: $k^2 \le 4|k|$ everywhere on $|k| \le 4$, exact $4\times$ amplification at $|k| = 1$ ($|\kappa| = 1/4$), and $4|k| \le 4k^2$ for all $1 \le |k| \le 4$.
4. `list_l1_dominates_l2_and_4x_defect_floor`: Universal list induction establishing `sumL2_16 ks <= sumL1_16 ks`, `countCurved ks <= sumL2_16 ks`, and `4 * countCurved ks <= sumL1_16 ks`.
5. `l1_l2_ground_state_invariance`: `sumL1_16 ks = 0 <-> sumL2_16 ks = 0 <-> (∀ k ∈ ks, k = 0)` — identical zero-curvature flat 2D ground-state manifold.
6. `l1_flat_move_4x_gap_amplification`: Exact $4\times$ barrier amplification on any 4-edge quarter-integer patch `[1, 1, 1, 1]` ($\gamma/4 \to \gamma$) and minimal 4-regular 8-edge `LS` twist `[1, 1, 1, 1, 1, 1, 1, 1]` ($\gamma/2 \to 2\gamma$, i.e. $5 \to 20$ at $\gamma = 10$), with exact $1\times$ match on unit-curvature deep defects `[4]` ($\gamma \to \gamma$). *(Derived `[DERIVED]` / independent SciPy HiGHS LP check on $C_6 \times C_6$: non-regular `L3` edge deletion creates mixed degree-3/4 spectrum $\{-1/4 (\times 2), -1/6 (\times 4), +1/12 (\times 2)\}$, raising $\gamma \sum \kappa^2 = 2.5$ to $\gamma \sum |\kappa| = 40/3 \approx 13.333$, an exact $16/3 = 5.33\times$ amplification.)*
7. `simultaneous_fluidity_and_shallow_suppression`: For any $\gamma > 0$ and $\beta_2 / 4 < \beta_1 < \beta_2$, simultaneous $\beta_1 \gamma < \beta_2 \gamma$ (softer deep-defect barrier) and $\beta_2 \gamma < 4 \beta_1 \gamma$ (stronger shallow-flaw suppression).
8. `concrete_exp086_operating_point`: Cross-multiplied integer certification at $\gamma = 10$, $T_{\mathrm{L1}} = 1.40$ vs $T_{\mathrm{L2}} = 0.43$ (`4300 * 10 < 14000 * 10 < 4 * 4300 * 10`, giving $\sim 10^7\times$ higher deep-defect escape factor $\exp(-10/1.40) \approx 7.90\times 10^{-4}$ vs $\exp(-10/0.43) \approx 7.95\times 10^{-11}$, while simultaneously delivering $\sim 14.3\times$ stronger 8-edge `LS` suppression $\exp(-20/1.40) \approx 6.25\times 10^{-7}$ vs $\exp(-5/0.43) \approx 8.92\times 10^{-6}$).

---

## 2. Experimental Design and Pre-Registered Controls

- **Unseen Paired Growth (`64` networks):** For each $N \in \{64, 100, 144, 256\}$ and `seed_idx in 0..7` from the unseen stream `SeedSequence([86086, 521])`, a paired **connected Erdős–Rényi** start graph ($p = 4/(N-1)$) with fixed balanced signs ($N/2$ `+1`, $N/2$ `-1`) and identical couplings $(J, \gamma, \lambda, \eta) = (-3.0, 10.0, 7.5, 2.0)$ was evolved independently under both arms at a matched total budget of `160,000 * N` proposals (`2×` `EXP-085`'s Long budget, early-stopping on exact flat 2D sheet closure):
  - **`grown_L1` ($H_{L_1} = \dots + \gamma \sum_e |\kappa(e)|$)**: Frozen 3-stage schedule across all four sizes — `5%` hot start ($T = 2.50$, `p_add_del = 0.04, p_local = 0.85`), `75%` main hold ($T = 1.40$, `p_add_del = 0.012, p_local = 0.95`), and `20%` cool finish ($T = 1.15$, `p_add_del = 0.008, p_local = 0.96`).
  - **`grown_L2` ($H_{L_2} = \dots + \gamma \sum_e \kappa(e)^2$)**: Identical `EXP-085` 5-stage cooling ramp (`5%` hot start at $T = 1.20$, then `95%` across $T \in (0.43, 0.37, 0.31, 0.25)$ with weights `(0.50, 0.25, 0.17, 0.08)`, `p_add_del = 0.005, p_local = 0.96`) on the exact same starting graphs and matched `160,000 * N` budget.
  - Exact Boltzmann detailed balance and zero incremental drift for both engines were verified pre-data over all 728 labeled connected graphs at $N = 5$ in `tests/test_exp086.py` (`5/5` tests passed; `9/9` combined with `tests/test_lean_proofs.py`'s `4/4`).
- **Matched Topological Rivals (`64` networks):**
  - `shortcut_torus_L1` (`32` graphs): canonical flat square torus (`8x8, 10x10, 12x12, 16x16`) perturbed with connected bipartite 2-switches to match each `grown_L1` graph's curved-edge count `n_curved`.
  - `shuffled_twin_L1` (`32` graphs): degree- and bipartition-preserving Maslov–Sneppen shuffled twin of each `grown_L1` graph.
- **Canonical Lattice Benchmarks:** `flat_torus` (`8x8, 10x10, 12x12, 16x16`), `slab_2d` (`2x4x4, 2x6x6, 2x8x8`), and `diamond_3d` (`2x4x4, 3x4x6, 4x4x8`).
- **Three-Rule Spin Universality Protocol (`132` bundles / `2,772` chains):** Ising (`r = 0`), Noisy Majority (`r = 1`), and **Three-State spin-1 (zero-field Blume–Capel, $\{-1, 0, +1\}$, `r = 2`)** evaluated across the 7-point coupling ratio grid $t = K / K_c^{\mathrm{2D}} \in \{0.70, 0.76, 0.82, 0.88, 0.94, 1.00, 1.06\}$ (`BURN = 6,000`, `SWEEPS = 60,000`, `BLOCKS = 8`), with PCHIP Binder crossing interpolation (`64 -> 144` and `144 -> 256`) and 4,000 paired bootstrap draws.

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
- Non-bipartite exception: `grown_L1` $N = 256$, `seed_idx = 3` (`H_final = -1394.0`, `sum_l1 = 13.0`) retained **exactly two frustrated same-spin edges** (`(81, 185)` on an odd cycle of length 9 and `(115, 189)`) out of 512 (`3 * (2 - 510) + 10 * 13 = -1394.0`), because $-J = +3.0$ at $T = 1.40$ has single-edge flip Boltzmann weight $\exp(-6/1.40) \approx 0.0138$.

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

| Family | Pair | Ising $(t^*, y, U^*)$ | Noisy Majority $(t^*, y, U^*)$ | Three-State spin-1 $(t^*, y, U^*)$ |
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

Inspecting the raw `spin_moments.npz` Binder cumulant curves $U_N(t)$ using `spins.curves()`'s exact per-graph mean-of-ratios estimator $\langle 1 - \langle m^4 \rangle_{\text{blocks}} / (3 \langle m^2 \rangle_{\text{blocks}}^2) \rangle_{\text{graphs}}$ shows why all 6 `grown_L1` crossings returned `NaN`:
- `grown_L1` Ising $U_N(t)$ at $t = [0.70, 0.76, 0.82, 0.88, 0.94, 1.00, 1.06]$:
  - $N = 64$: `[0.1960, 0.2766, 0.3663, 0.4605, 0.5413, 0.5965, 0.6281]`
  - $N = 144$: `[0.0991, 0.1481, 0.2178, 0.3388, 0.4741, 0.5661, 0.6206]`
  - $N = 256$: `[0.0564, 0.0821, 0.1344, 0.2327, 0.3605, 0.5019, 0.5709]`
- Thus $U_{144}(t) - U_{64}(t) < 0$ and $U_{256}(t) - U_{144}(t) < 0$ at every grid point through $t = 1.06$ (similarly for Noisy Majority: $U_{256}(1.06) = 0.5619$ vs $U_{144}(1.06) = 0.6035$, diff $-0.0416$; and Three-State spin-1: $U_{256}(1.06) = 0.6110$ vs $U_{144}(1.06) = 0.6296$, diff $-0.0186$). By contrast, `flat_torus` crosses at $t^* \approx 0.994$, `shortcut_torus_L1` crosses at $t^* \approx 0.987$, and `grown_L2` crosses early at $t^* = 0.896$.

---

## 4. Post-Hoc Forensic Audit: The Weak-Neck / Connected-Sum Pinch Wall

To diagnose why `grown_L1` failed to order by $t = 1.06$ despite having `94.46%` flat links (virtually identical to `shortcut_torus_L1`'s `94.53%`, which crossed cleanly at $t^* = 0.987$ with 2D Ising $y = 0.872$), we computed the combinatorial Laplacian algebraic connectivity $\lambda_2$, the **min-conductance Fiedler sweep cut** (edge cut of the minimum-conductance partition in $[1/6, 5/6]$), the raw **min-edge Fiedler sweep cut** in $[1/6, 5/6]$, and the exact Stoer–Wagner global minimum cut on all archived graphs in `final_graphs.npz`:

| Family | $N$ | Mean $\lambda_2$ (Range) | Ratio to $C_L \times C_L$ | Min-Conductance Fiedler Cut `[min, max]` | Min-Edge Fiedler Cut `[min, max]` | Conductance $\phi$ |
|---|---:|---:|---:|---:|---:|---:|
| `flat_torus` ($C_L \times C_L$) | 64 | `0.5858` | `1.000x` | `28.0` | `16.0` | `0.2188` |
| `flat_torus` ($C_L \times C_L$) | 144 | `0.2679` | `1.000x` | `28.0` | `24.0` | `0.0972` |
| `flat_torus` ($C_L \times C_L$) | 256 | `0.1522` | `1.000x` | `44.0` | `28.0` | `0.1134` |
| `shortcut_torus_L1` | 144 | `0.2614 [0.2518, 0.2679]` | `0.975x` | `33.5 [22, 42]` | `22.5 [20, 24]` | `0.1175` |
| `shortcut_torus_L1` | 256 | `0.1496 [0.1481, 0.1514]` | `0.982x` | `42.5 [36, 52]` | `30.3 [28, 32]` | `0.0845` |
| `grown_L2` | 144 | `0.1411 [0.0769, 0.2099]` | `0.526x` | `19.1 [14, 28]` | `16.4 [14, 20]` | `0.0687` |
| `grown_L2` | 256 | `0.1291 [0.1034, 0.1660]` | `0.848x` | `31.9 [18, 43]` | `25.0 [18, 32]` | `0.0705` |
| **`grown_L1`** | **144** | **`0.1080 [0.0838, 0.1617]`** | **`0.403x`** | **`9.00 [4, 24]`** | **`8.00 [4, 16]`** | **`0.0415`** |
| **`grown_L1`** | **256** | **`0.0464 [0.0139, 0.0755]`** | **`0.305x`** | **`7.50 [2, 14]`** | **`6.00 [2, 10]`** | **`0.0190`** |

**Per-graph anatomy of `grown_L1` at $N = 256$:**

| `seed_idx` | `mean_dist` | `diam` | `flat_frac` | $\lambda_2$ | Min-Conductance Fiedler Cut (`k / 256`) | Stoer–Wagner Min-Cut (Split) | Ising $U_{256}(1.06)$ |
|---:|---:|---:|---:|---:|---|---|---:|
| 0 | `6.7211` | 13 | `0.9375` | `0.0755` | `14` (`108/256`) | `4` (`1, 255`) | `0.6147` |
| 1 | `7.2215` | 14 | `0.9492` | `0.0568` | `12` (`109/256`) | `4` (`1, 255`) | `0.5683` |
| 2 | `7.0682` | 15 | `0.9473` | `0.0432` | `4` (`49/256`) | `4` (`1, 255`) | `0.6065` |
| 3 (non-bip) | `7.1478` | 14 | `0.9492` | `0.0505` | `10` (`145/256`) | `4` (`1, 255`) | `0.5473` |
| 4 | `7.1157` | 15 | `0.9414` | `0.0414` | `6` (`90/256`) | `4` (`1, 255`) | `0.5814` |
| **5** | **`7.9912`** | **18** | `0.9375` | **`0.0139`** | **`2` (`86/256`)** | **`2` (`86, 170`)** | **`0.5274`** |
| 6 | `6.9977` | 13 | `0.9531` | `0.0591` | `8` (`133/256`) | `4` (`1, 255`) | `0.6080` |
| 7 | `7.3129` | 15 | `0.9414` | `0.0309` | `4` (`158/256`) | `4` (`1, 255`) | **`0.5132`** |

### 4.1 Sensitivity Analysis and Spin-Bottleneck Correlations (Referee Cross-Check)

1. **Distance-slope sensitivity to weak necks:** Excluding the 2-edge dumbbell `s5` lowers `grown_L1`'s 4-size OLS slope from `0.4290` to `0.4178 [0.4002, 0.4338]` (excluding `s5 & s3`: `0.4167 [0.3970, 0.4342]`; restricting to the top-4 well-connected `N = 256` graphs with min-conductance cut $\ge 8$: `0.4116 [0.3888, 0.4318]`) — confirming that **`grown_L1`'s OLS advantage over `grown_L2` (`0.3278`) and `3D diamond` (`0.3508`) is robust**. However, the top-decade `144 -> 256` slope drops from `0.4228` to `0.3952 [0.3512, 0.4384]` without `s5`, and to **`0.3800 [0.3216, 0.4324]`** on the top-4 well-connected subset (tying `3D diamond`'s `0.3800`), demonstrating that weak necks inflated the `144 -> 256` slope by `+0.028` to `+0.043`.
2. **Direct correlation between bottlenecks and spin suppression:** Across the 8 `grown_L1` $N = 256$ graphs, algebraic connectivity $\lambda_2$ correlates strongly and positively with $U_{256}(1.06)$ across all three spin rules (Ising Pearson $r = +0.7415, p = 0.0353$; Spearman $\rho = +0.7857, p = 0.0208$; Noisy Majority $\rho = +0.8333, p = 0.0102$; Three-State $r = +0.7649, p = 0.0270$). Conversely, mean shortest-path distance $\langle \ell \rangle$ correlates **strongly negatively** with Ising $U_{256}(1.06)$ (**Spearman $\rho = -0.9524, p = 0.0003$**; Noisy Majority $\rho = -0.8095, p = 0.0149$; Three-State $\rho = -0.7143, p = 0.0465$).
3. **Population-wide nature of the Weak-Neck Wall:** Even selecting the single best-connected `N = 256` graph (`s0`, min-conductance cut `14`, $\lambda_2 = 0.0755 = 0.50\times$ torus) yields Ising $U_{256}(1.06) = 0.6147 < U_{144}(1.06) = 0.6206$ (`diff = -0.0058`). Thus the missing spin crossing is a population-wide consequence of L1's pinched connectivity rather than an outlier effect from `s5`.

**Physical mechanism:**
Under the 3-stage `L1` schedule (`2.50 -> 1.40 -> 1.15`), locally flat 2D pockets nucleate rapidly while the $4\times$ stiffer flat-sheet `LS` barrier (`+20` vs `+5`) arrests global sheet merging once curvature defects concentrate into narrow seams. A connected-sum neck joining two locally flat 2D lobes by 2–6 edges (`s5`: exact `(86, 170)` two-edge bridge; `s2, s7`: 4-edge bottlenecks) leaves `94–95%` of edges flat with zero degree-5 hubs, incurring minimal local `L1` curvature energy while decoupling spin domains across lobes and inflating cross-lobe shortest paths.

---

## 5. Pre-Registered Gate Adjudication (Exact `SPECIFICATION.md` Criteria)

| Gate / Subcheck | Frozen Pre-Registered Criterion (`SPECIFICATION.md`) | Observed Value | Status |
|---|---|---|---|
| `H122a.s1` | `flat(256) >= 0.92`, lift `>= +0.10` over `L2`, `8/8` wins at `256`, **`>= 30/32` pooled** | `0.9446` (`+0.1480`), `8/8` at `256` (`p=0.00391`), **`28/32` pooled** (`p=9.65e-6`) | **FAIL** |
| `H122a.s2` | `d5_mean(256) <= 0.5`, `>= 6/8` with `d5 == 0`, **`32/32` connected & bipartite** | `d5_mean=0.00`, `8/8` with `d5 == 0`, `32/32` conn, **`31/32` bipartite** (`7/8` at `256`) | **FAIL** |
| `H122a.s3` | `8/8` paired wins at `256`, `mean_dist(256) >= 6.95`, lift `>= +0.50` over `L2` | `8/8` (`p=0.00391`), `7.1970`, lift **`+0.8193`** | **PASS** |
| **`H122a` Composite** | All 3 subchecks pass | `1/3` | **REFUTED** |
| `H122b.s1` | `OLS >= 0.40`, `CI_lo > 3D (0.351)`, `> L2`, `> shuffled`, paired `L1 - L2 >= +0.06` (`CI_lo > 0`) | `0.4290 [0.4053, 0.4562]`, paired delta **`+0.1011 [+0.0735, +0.1341]`** | **PASS** |
| `H122b.s2` | `mean_dist >= Lean 4 floor` at `64, 100, 144` AND paired `144 -> 256` slope lift `> 0` (`95% CI > 0`) | `s(144->256)` lift `+0.1951 [+0.1079, +0.2943]` PASS; floors: `64` PASS (`3.947`), `100` PASS (`4.912`), **`144` FAIL (`5.6430 < 5.6503`)** | **FAIL** |
| **`H122b` Composite** | Both subchecks pass | `1/2` | **REFUTED** |
| `H122c.s1` | `64->144` all 3 rules `|y - 0.875| <= 0.06` AND `|U* - 0.611| <= 0.05` (`[0.561, 0.661]`) | All 3 rules `NaN` (`U_144 < U_64` on `[0.70, 1.06]`) | **FAIL** |
| `H122c.s2` | `144->256` all 3 rules `>= +0.04` over `L2` on `y, U*`, inside 2D band, cleanly above `3D` & `shuffled` | All 3 rules `NaN` (`U_256 < U_144` on `[0.70, 1.06]`) | **FAIL** |
| **`H122c` Composite** | Both subchecks pass | `0/2` | **REFUTED** |

---

## 6. Independent Verification Summary

- `reports/verification/check_086.py` (zero imports from `run_exp086.py`):
  - `128/128` archive geometry checks PASSED (`0` mismatches, `max_dist_err = 0.000e+00`).
  - `16/16` independent SciPy HiGHS LP exact Ollivier–Ricci curvature and Hamiltonian checks PASSED (`max_lp_err = 0.000e+00`), supplemented by referee LP audits on `s3`, `s5`, and $C_6 \times C_6$ `L3`-del (`err = 0.000e+00`).
  - `4/4` independent OLS distance slopes PASSED (`diff < 1e-12`).
  - `42/42` independent PCHIP three-rule spin crossing checks PASSED (`max_spin_err = 0.000e+00`).
  - `3/3` bit-exact fresh subprocess trajectory replays PASSED (`grown_L1` and `grown_L2` at $N = 64, \text{seed\_idx} = 0$ in `check_086.py`, plus independent referee replay of `grown_L1` at $N = 64, \text{seed\_idx} = 1$).
- `tests/test_exp086.py`: `5/5` pre-data unit and exact detailed-balance tests PASSED (`9/9` combined with `tests/test_lean_proofs.py`).
- `tests/test_lean_proofs.py`: `4/4` tests PASSED (`142` machine-checked statements across `24` modules, zero `sorry`, zero `native_decide`, standard axioms only).
- Independent adversarial audit: `reports/negative_results/adversarial_review_exp086.md`.

---

## 7. Scientific Implications and Next Direction

Together, `EXP-085` and `EXP-086` map out a **two-sided topological phase barrier** for local Ricci-flat self-assembly at $N = 256$:

- **Quadratic `L2` (`EXP-085`, `grown_L2`):** Over-connected **Shortcut-Torus Wall** ($\lambda_2 = 0.129$, min-conductance Fiedler cut `31.9`, `flat = 79.7%`, `d5 = 0.75`, early spin ordering $t^* = 0.896$, distance slope collapse `0.228`).
- **3-stage Linear `L1` (`EXP-086`, `grown_L1`):** Under-connected **Weak-Neck / Connected-Sum Pinch Wall** ($\lambda_2 = 0.046$, min-conductance Fiedler cut `7.5` [`2..14`], `flat = 94.5%`, `d5 = 0.00`, delayed spin ordering $t^* > 1.06$, `144->256` slope `0.423` partly inflated by necks).

Any future protocol aiming to advance `SCALE` from `2/4` to `3/4` must clear **both** walls simultaneously: eliminate hubs and shortcuts (`flat >= 0.95`, `d5 = 0`) while preventing or fusing connected-sum necks ($\lambda_2 / \lambda_2^{\text{torus}}$ and balanced Fiedler cut approaching the isotropic 2D sheet regime) — for instance via a two-stage `L1 -> L2` anneal (clearing hubs and shortcuts under `L1`, then dropping the `LS` barrier $4\times$ under `L2` so seams and necks can fuse) with stronger antiferromagnetic $J$ and a pre-registered balanced-cut / spectral-gap gate.
