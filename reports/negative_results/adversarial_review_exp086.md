# Independent Adversarial Review of EXP-086 and `L1RicciFunnelGap.lean`

**Date**: 2027-01-02  
**Author**: Aleksandr Safronov, in collaboration with AI  
**Target Package**: `EXP-086` (`experiments/EXP-086/`, `results/EXP-086/`, `reports/verification/check_086.py`, `reports/daily/2027-01-02_exp086_summary.md`, `reports/daily/2027-01-02_exp086_technical.md`, `src/emergence/visualize_exp086.py`, `assets/exp086-l1-ricci-scaling-256.png`) and `L1RicciFunnelGap.lean` (`mathematics/lean/EmergenceProofs/L1RicciFunnelGap.lean`, `mathematics/proofs/l1_ricci_funnel_gap_theorem.md`)  
**Audited Revision**: commit `bc5d7ce` (preceded by `5ca1861` -> `da21e60` -> `0979bb7`)

---

## Executive Verdicts & Binding Governance Rulings

1. **Pre-Registered Experimental Gates (`EXP-086`) — `0/3` Composite Gates (`2/7` Subchecks), All Strictly `REFUTED`**:
   - **`H122a` (L1 Cures the `N = 256` Flatness & Hub Collapse): `REFUTED` (`1/3` subchecks: `s3` PASS; `s1, s2` FAIL)** — independently confirmed from archived raw data (`flat(256) = 0.9446`, `8/8` paired wins at `N = 256` with `+14.80 pp` lift, `0/32` degree-5 hubs, `8/8` distance wins at `N = 256` with `+0.8193` hops; failed `s1` on pooled `L1 > L2` flatness `28/32 < 30/32` due to `4/8` exact `L2` closures at `N = 64`, and failed `s2` on `100%` bipartiteness due to `seed_idx = 3` at `N = 256` retaining `2` frustrated same-spin edges).
   - **`H122b` (Unselected 2D Distance Scaling Through `N = 256`): `REFUTED` (`1/2` subchecks: `s1` PASS; `s2` FAIL)** — independently confirmed (`OLS = 0.4290 [0.4053, 0.4562]`, paired `L1 − L2 = +0.1011 [+0.0735, +0.1341]`, `144→256 = 0.4228 [0.3626, 0.4919]`, paired `144→256` lift `+0.1951 [+0.1079, +0.2943]`; failed `s2` because `N = 144` mean distance `5.6430` missed the Lean 4 universal flat-2D floor `808/143 ≈ 5.6503` by `0.0073`). Independent sensitivity analysis further proves that while `grown_L1`'s OLS advantage over `grown_L2` (`0.3278`) and `3D diamond` (`0.3508`) is robust to excluding weak-neck outliers, the top-decade `144→256` slope is inflated by `+0.028` (`s5` alone) to `+0.043` (bottom-4 cut graphs, pulling the top-4 well-connected subset down to `0.3800`, tying `3D diamond`).
   - **`H122c` (Three-Rule 2D Spin Universality Rescue Through `N = 256`): `REFUTED` (`0/2` subchecks: `s1, s2` FAIL)** — independently confirmed across all three spin rules (`ising`, `majority`, `three_state`) on both `64→144` and `144→256` (`6/6` crossings `NaN` because $U_{256}(t) < U_{144}(t) < U_{64}(t)$ throughout $t \in [0.70, 1.06]$). Independent spectral forensics confirm a **population-wide Weak-Neck / Connected-Sum Pinch Wall**: algebraic connectivity $\lambda_2$ correlates strongly with $U_{256}(1.06)$ across all three spin rules (Ising `r = +0.742, p = 0.035; ρ = +0.786, p = 0.021`), `mean_dist` correlates **negatively** with Ising $U_{256}(1.06)$ (`ρ = −0.952, p = 0.0003`), and **not even selecting the single best-connected `N = 256` graph (`s0`, $\lambda_2 = 0.0755$) crosses $U_{144}(1.06)$**.
2. **Stage 6 `SCALE` Ledger Ruling**:
   - **HOLD STRICTLY AT `2/4` (`18/28` overall)**. `EXP-086` establishes an authentic, independently verified negative result — the **Weak-Neck / Connected-Sum Pinch Wall** under L1 Ricci flatness — that cleanly brackets `EXP-085`'s over-connected Shortcut-Torus Wall from the opposite topological side.
3. **Formal Lean 4 Audit & Strict Theorem-Credit Adjudication (`L1RicciFunnelGap.lean`)**:
   - **ACCEPT INTO LEAN INDEX (`134 → 142` audited statements across `24` theorem modules); DO NOT INCREMENT CREDITED THEOREMS (`proved_theorems` HELD STRICTLY AT `29`, NOT `30`)**.
   - All `8` new Lean 4.37.1 statements compile cleanly (`lake build` exit `0`, `142/142` `CheckAxioms.lean` standard axioms only, zero `sorry`, zero `native_decide`, `4/4` `test_lean_proofs.py` pass) and are mathematically non-vacuous. However, `L1RicciFunnelGap.lean` is an elementary integer/list algebraic and operating-point design lemma module (formalizing $k^2 \le 4|k|$ on $|k| \le 4$, list inductions, and cross-multiplied integer inequalities for `T_L1 = 1.40` vs `T_L2 = 0.43`, with no graph or optimal-transport types inside Lean). By exact project precedent (`FlatSheetLocalBarrier.lean`, `FlatSurfaceDistanceBound.lean`, `SynapticInertiaFlatBarrier.lean`), it advances the Lean library to `142` statements across `24` modules without incrementing `proved_theorems`.
4. **Publication Gate**:
   - **`REVISE BEFORE PUBLICATION`**. The archived dataset, pre-registered runner (`run_exp086.py`), zero-import verifier (`check_086.py`), and `0/3` gate verdict are 100% sound and reproducible. However, **`reports/daily/2027-01-02_exp086_technical.md` contains multiple critical factual misstatements** (wrong Hamiltonian sign/couplings, wrong annealing schedules and initial graph model, four fabricated Lean theorem names, misquoted pre-registered gate thresholds, and misattributed `EXP-085` baseline numbers), alongside minor defects in `2027-01-02_exp086_summary.md`, `src/emergence/visualize_exp086.py`, `L1RicciFunnelGap.lean` (Theorem 8 docstring), and `tests/test_exp086.py` (docstring). All items in Section 5 MUST be fixed before merging to `origin/main`.

---

## 1. Git Pre-Registration Integrity & Provenance Audit

Direct inspection of `git log --stat -n 5` (`5ca1861 -> da21e60 -> 0979bb7 -> bc5d7ce`) and `git diff da21e60..HEAD` confirms clean pre-registration discipline in code and data:

- **Pre-registration freeze (`da21e60`, `2027-01-02 12:49:34Z`)**: Froze `experiments/EXP-086/SPECIFICATION.md` (`67` lines), `mathematics/lean/EmergenceProofs/L1RicciFunnelGap.lean` (`187` lines), `mathematics/proofs/l1_ricci_funnel_gap_theorem.md` (`44` lines), `CheckAxioms.lean`, `EmergenceProofs.lean`, and `tests/test_lean_proofs.py` strictly prior to runner implementation or data generation.
- **Pre-data implementation (`0979bb7`, `12:54:56Z`)**: Implemented `run_exp086.py`, `check_086.py`, `visualize_exp086.py`, and `tests/test_exp086.py`. That same pre-data commit applied a single-line mathematical erratum in the motivation paragraph of `SPECIFICATION.md`, Theorem 6 of `L1RicciFunnelGap.lean`, and `l1_ricci_funnel_gap_theorem.md`: correcting non-regular `L3` edge deletion on a flat sheet from `4×` (`2.5 → 10`) to its exact mixed degree-3/4 ratio `16/3×` (`2.5 → 40/3`), while retaining the exact `4×` proof for any 4-edge quarter-integer patch (`[1, 1, 1, 1]`) and minimal 8-edge 4-regular `LS` switch (`[1, 1, 1, 1, 1, 1, 1, 1]`).
- **Zero threshold changes or post-data tampering (`bc5d7ce`, `14:40:49Z`)**: `git diff da21e60..HEAD -- experiments/EXP-086/SPECIFICATION.md` confirms **zero edits** to seed streams (`[86086, 521]` primary unseen, `[860869, 77]` unit test, `[860866, 101..105]` dev), sample sizes (`8` paired seeds across `N ∈ {64, 100, 144, 256}`), move budgets (`160,000 · N`), annealing schedules, or any pre-registered threshold in `H122a/b/c`. Line-by-line inspection of `run_exp086.py:evaluate_exp086` confirms `100%` exact implementation of `SPECIFICATION.md`.
- **Documentation drift isolated to post-data reports**: Although `SPECIFICATION.md`, `run_exp086.py`, and `results/EXP-086/summary.json` are completely consistent, `reports/daily/2027-01-02_exp086_technical.md` (and one line of `summary.md`) misquoted multiple frozen parameters and thresholds (itemized in Section 4).

---

## 2. Formal Lean 4.37.1 & Proof-Bridge Audit (`L1RicciFunnelGap.lean`)

### 2.1 Compilation, Axiom Audit, and Test Execution
- **`pytest tests/test_lean_proofs.py -v`**: **`4/4` PASSED** (`3.61 s`). Clean `lake build`, `142/142` statements in `CheckAxioms.lean` audited across `24` distinct theorem namespaces (`26` file imports in `EmergenceProofs.lean`, including `Q4PinchOffDefs` and `ConnectedQ4HandleDefs`), zero `sorry`, zero `admit`, zero `native_decide`, zero `unsafe`/`implemented_by`, standard axioms only (`propext`, `Classical.choice`, `Quot.sound`).
- **`pytest tests/test_exp086.py -v`**: **`5/5` PASSED** (`6.91 s`), verifying frozen constants, disjoint test stream, $C_6 \times C_6$ `L3`-deletion and `LS` switch energy ratios, exact Boltzmann detailed balance and zero incremental drift across all `728` connected graphs at `N = 5`, PCHIP crossing accuracy, and bipartite rival invariants. *(Note: `technical.md` inaccurately reports "`9/9` tests" for `tests/test_exp086.py` alone; `5 + 4 = 9` is the combined count of `test_exp086.py` and `test_lean_proofs.py`.)*

### 2.2 Mathematical Soundness, Non-Vacuity, and Prose-Bridge Fidelity
All `8` theorems in `Emergence.L1RicciFunnelGap` are mathematically valid and non-vacuous:
1. `unit_curvature_matching`: exact equivalence $4|k| = k^2 \iff |k| \in \{0, 4\}$ on $|k| \le 4$.
2. `strict_fractional_dominance`: $k^2 < 4|k|$ for $1 \le |k| \le 3$.
3. `exact_shallow_amplification_4x`: $k^2 \le 4|k|$, exact $4\times$ at $|k| = 1$, and $4|k| \le 4k^2$ for $1 \le |k| \le 4$.
4. `list_l1_dominates_l2_and_4x_defect_floor`: universal induction over `ks : List Int` with $|k| \le 4$ establishing `sumL2_16 ks <= sumL1_16 ks`, `countCurved ks <= sumL2_16 ks`, and `4 * countCurved ks <= sumL1_16 ks`.
5. `l1_l2_ground_state_invariance`: `sumL1_16 ks = 0 <-> sumL2_16 ks = 0 <-> (∀ k ∈ ks, k = 0)`.
6. `l1_flat_move_4x_gap_amplification`: exact `4×` ratio on 4-edge quarter-integer patches `[1, 1, 1, 1]` and 8-edge `LS` twists `[1, 1, 1, 1, 1, 1, 1, 1]`, and exact `1×` match on unit-curvature deep defects `[4]`.
7. `simultaneous_fluidity_and_shallow_suppression`: for $\gamma > 0$ and $\beta_2/4 < \beta_1 < \beta_2$, simultaneous $\beta_1 \gamma < \beta_2 \gamma$ and $\beta_2 \gamma < 4 \beta_1 \gamma$.
8. `concrete_exp086_operating_point`: exact cross-multiplied arithmetic for $\gamma = 10$, $T_{\mathrm{L2}} = 43/100$, $T_{\mathrm{L1}} = 140/100$ (`4300 * 10 < 14000 * 10 < 4 * 4300 * 10`), plus exact 16-scaled gaps (`160`, `320`, `80`).

**Independent numerical & LP cross-checks of the prose bridge (`l1_ricci_funnel_gap_theorem.md`)**:
- **Exact `L3`-deletion spectrum on $C_6 \times C_6$ (independent SciPy HiGHS LP)**: Removing one edge from $C_6 \times C_6$ yields exactly `8` curved edges with lazy ($\alpha = 1/2$) Ollivier–Ricci curvatures `[-1/4, -1/4, -1/6, -1/6, -1/6, -1/6, +1/12, +1/12]`. At $\gamma = 10$, $\gamma \sum |\kappa| = 40/3 \approx 13.3333$ and $\gamma \sum \kappa^2 = 2.5000$, confirming the exact ratio $16/3 \approx 5.3333\times$.
- **Exact `LS` 8-edge twist on $C_6 \times C_6$**: Minimal curvature energy among all `34` valid local 2-switches around a vertex jumps from `5.0` (`L2`) to `20.0` (`L1`), exact $4\times$.
- **Concrete Boltzmann weights at `T_L1 = 1.40` vs `T_L2 = 0.43`**: Deep defect ($|\kappa| = 1$, $\gamma = 10$): $\exp(-10/1.40) = 7.90\times 10^{-4}$ vs $\exp(-10/0.43) = 7.95\times 10^{-11}$ (`9.94×10^6× ≈ 10^7×` boost); 8-edge `LS` flaw: $\exp(-20/1.40) = 6.25\times 10^{-7}$ vs $\exp(-5/0.43) = 8.92\times 10^{-6}$ (`14.3× ≈ 14×` stronger suppression). All values in `l1_ricci_funnel_gap_theorem.md` are verified accurate, and its `[DERIVED]` vs `[FORMALLY VERIFIED]` boundary is honestly scoped.

**Minor Lean/test docstring errata & critical prose fabrication**:
- `L1RicciFunnelGap.lean:174` (Theorem 8 docstring) still contains the stale pre-erratum text `L2 gives L3-del = 5/2, LS = 5, while L1 gives L3-del = 10, LS = 20` (should say `4-edge quarter-integer patch = 5/2 -> 10`, matching Theorem 6).
- `tests/test_exp086.py:40` docstring similarly still reads `(L3-del: 2.5 -> 10.0; LS: 5.0 -> 20.0)` even though lines `62–64` correctly assert `40.0 / 3.0` and `16.0 / 3.0`.
- **CRITICAL (`reports/daily/2027-01-02_exp086_technical.md`, Section 1)**: Cites four **non-existent** Lean theorem names (`l1_ge_l2_unit`, `ls_switch_l1_eq_4_times_l2`, `l3_del_l1_over_l2_ratio`, `operating_temp_ratio_bounds`) and falsely presents the `16/3` `L3`-deletion ratio as a Lean-verified theorem (in `L1RicciFunnelGap.lean`, `16/3` appears only in a docstring remark on Theorem 6, not in any theorem statement).

### 2.3 Binding Theorem-Credit Ruling
- **Keep `proved_theorems` strictly at `29`** (`142` Lean statements across `24` modules). `L1RicciFunnelGap.lean` formalizes elementary integer-scaled inequalities and finite list inductions without graph or optimal-transport formalization, serving as a clean algebraic/design lemma module supporting `EXP-086` (precisely as `l1_ricci_funnel_gap_theorem.md` already acknowledges).

---

## 3. Independent Verification & Forensic Cross-Check

### 3.1 Zero-Import Verifier (`check_086.py`) & Additional Independent Replays / LP Checks
Running `reports/verification/check_086.py` independently exited `0` with `100%` pass:
- `128/128` archive geometry checks: `0` mismatches, `max_dist_err = 0.000e+00`.
- `16/16` independent SciPy HiGHS LP curvature + exact `H_final` checks: `max_lp_err = 0.000e+00`.
- `4/4` independent OLS distance slopes: diff `< 1e-12`.
- `42/42` independent PCHIP three-rule spin crossings: `max_spin_err = 0.000e+00`.
- `2/2` bit-exact fresh subprocess replays (`grown_L1` and `grown_L2`, `N = 64, seed_idx = 0`): exact match.

**Additional independent checks beyond `check_086.py`**:
1. **Extra fresh subprocess trajectory replay (`grown_L1`, `N = 64`, `seed_idx = 1`)**: Bit-exact SHA-256 match on both final adjacency matrix `A` and sign vector `S` (`H_diff = 0.000e+00`, `steps_done = 10,240,000`).
2. **Independent SciPy HiGHS LP + frustrated-edge audit on `grown_L1 N = 256 seed_idx = 3` (non-bipartite exception)**: Confirmed `same_spin = 2` (`(81, 185)` and `(115, 189)`), `opp_spin = 510`, `cong = 0`, `n_curved = 26`, `sum_l1 = 13.000000000000`, `H_exact = 3(2 − 510) + 10(13) = −1394.000000000000` (`err = 0.000e+00`, archived `inc_err = 2.338e-12`). Removing edge `(81, 185)` leaves shortest alternate path `8` (an odd cycle of length `9`).
3. **Independent SciPy HiGHS LP audit on `grown_L1 N = 256 seed_idx = 5` (2-edge dumbbell)**: Confirmed `same_spin = 0`, `opp_spin = 512`, `cong = 0`, `n_curved = 32`, `sum_l1 = 13.000000000000`, `H_exact = −1406.000000000000` (`err = 0.000e+00`, archived `inc_err = 2.913e-13`).

### 3.2 Independent Spectral & Cut Forensics (`N = 144` and `N = 256`)

Independent recomputation of the combinatorial Laplacian algebraic connectivity $\lambda_2$, exact Stoer–Wagner global minimum cut, and Fiedler sweep cuts constrained to partition fractions $k/N \in [1/6, 5/6]$ from `final_graphs.npz` reproduces `technical.md` Section 4 exactly and clarifies one subtle definition point: `technical.md`'s "Balanced Fiedler Cut" is specifically the edge cut of the **minimum-conductance** Fiedler sweep partition in $[1/6, 5/6]$ (`mean 7.50, range [2, 14]`), whereas the raw **minimum-edge** Fiedler sweep cut over $[1/6, 5/6]$ is even smaller (`mean 6.00, range [2, 10]`):

| Family | $N$ | Mean $\lambda_2$ `[min, max]` | Ratio to $C_L \times C_L$ | Min-Conductance Fiedler Cut `[min, max]` | Min-Edge Fiedler Cut `[min, max]` | Min Conductance $\phi$ |
|---|---:|---:|---:|---:|---:|---:|
| `flat_torus` | 144 | `0.2679` | `1.000×` | `28.0` | `24.0` | `0.0972` |
| `flat_torus` | 256 | `0.1522` | `1.000×` | `44.0` | `28.0` | `0.1134` |
| `shortcut_torus_L1` | 144 | `0.2614 [0.2518, 0.2679]` | `0.975×` | `33.5 [22, 42]` | `22.5 [20, 24]` | `0.1175` |
| `shortcut_torus_L1` | 256 | `0.1496 [0.1481, 0.1514]` | `0.982×` | `42.5 [36, 52]` | `30.3 [28, 32]` | `0.0845` |
| `grown_L2` | 144 | `0.1411 [0.0769, 0.2099]` | `0.526×` | `19.1 [14, 28]` | `16.4 [14, 20]` | `0.0687` |
| `grown_L2` | 256 | `0.1291 [0.1034, 0.1660]` | `0.848×` | `31.9 [18, 43]` | `25.0 [18, 32]` | `0.0705` |
| **`grown_L1`** | **144** | **`0.1080 [0.0838, 0.1617]`** | **`0.403×`** | **`9.00 [4, 24]`** | **`8.00 [4, 16]`** | **`0.0415`** |
| **`grown_L1`** | **256** | **`0.0464 [0.0139, 0.0755]`** | **`0.305×`** | **`7.50 [2, 14]`** | **`6.00 [2, 10]`** | **`0.0190`** |

**Exact Stoer–Wagner global minimum cuts**:
- On `grown_L1 N = 256 seed_idx = 5`, exact Stoer–Wagner min-cut is **`2` edges** splitting the graph into an **`(86, 170)`** two-lobe connected-sum dumbbell ($\lambda_2 = 0.0139$, `0.091×` torus).
- On all other `7/8` `grown_L1 N = 256` graphs and all `8/8` `N = 144` graphs, the global Stoer–Wagner min-cut is `4` (trivial single-vertex isolation `(1, N − 1)`), while non-trivial balanced bottlenecks drop as low as `4` edges (`s2, s7` at `N = 256`; `s5` at `N = 144`) and `6` edges (`s4` at `N = 256`; `s2, s3, s6, s7` at `N = 144`).

### 3.3 Sensitivity Analysis: Does `grown_L1`'s Distance Scaling Survive Excluding Weak Necks?

Independent 20,000-resample referee bootstraps (fresh seed `99086`) recomputed `grown_L1`'s `N = 256` mean distance, 4-size OLS slope, and top-decade `144→256` slope after excluding the 2-edge dumbbell `s5`, non-bipartite `s3`, and progressively stronger bottleneck subsets:

| `grown_L1` Sensitivity Subset | Mean $\langle \ell \rangle_{256}$ | 4-Size OLS Slope `[95% CI]` | `144 → 256` Slope `[95% CI]` | Beats `L2` (`0.328`) & `3D` (`0.351`) OLS? | `144→256` vs `3D` (`0.380`) |
|---|---:|---:|---:|---|---|
| **Full unselected (`8/8` seeds)** | `7.1970` | **`0.4290`** `[0.4052, 0.4561]` | **`0.4228`** `[0.3634, 0.4915]` | **YES** (CI lo `0.405 > 0.351`) | `+0.0428` (CI overlaps `0.380`) |
| Excl. `N = 256 s5` (2-edge dumbbell) | `7.0835` | **`0.4178`** `[0.4002, 0.4338]` | `0.3952` `[0.3512, 0.4384]` | **YES** (CI lo `0.400 > 0.351`) | `+0.0152` (CI overlaps `0.380`) |
| Excl. `N = 256 s3` (non-bipartite) | `7.2040` | **`0.4296`** `[0.4033, 0.4599]` | `0.4245` `[0.3593, 0.4996]` | **YES** (CI lo `0.403 > 0.351`) | `+0.0445` (CI overlaps `0.380`) |
| Excl. `N = 256 s5 & s3` | `7.0728` | **`0.4167`** `[0.3970, 0.4342]` | `0.3925` `[0.3429, 0.4388]` | **YES** (CI lo `0.397 > 0.351`) | `+0.0125` (CI overlaps `0.380`) |
| Excl. `s5` paired across all 4 sizes | `7.0835` | **`0.4155`** `[0.3972, 0.4323]` | `0.4019` `[0.3560, 0.4460]` | **YES** (CI lo `0.397 > 0.351`) | `+0.0219` (CI overlaps `0.380`) |
| Excl. `s3, s5` paired across all 4 sizes | `7.0728` | **`0.4136`** `[0.3931, 0.4327]` | `0.4001` `[0.3472, 0.4516]` | **YES** (CI lo `0.393 > 0.351`) | `+0.0201` (CI overlaps `0.380`) |
| Excl. `N = 256` min-cond cut $\le 4$ (`s2, s5, s7`) | `7.0407` | **`0.4135`** `[0.3932, 0.4310]` | `0.3846` `[0.3345, 0.4309]` | **YES** (CI lo `0.393 > 0.351`) | `+0.0046` (effectively tied) |
| **Top-4 best-connected `N = 256` (`s0, s1, s3, s6`; cut $\ge 8$)** | `7.0220` | **`0.4116`** `[0.3888, 0.4318]` | **`0.3800`** `[0.3216, 0.4324]` | **YES** (CI lo `0.389 > 0.351`) | **`0.0000` (ties `3D diamond`)** |

**Sensitivity Verdict**:
- **OLS advantage is real and robust**: Excluding `s5`, `s3`, or even the four weakest-cut `N = 256` networks leaves `grown_L1`'s 4-size OLS slope at `0.4116–0.4178` with 95% CI strictly above both `grown_L2` (`0.3278`) and `3D diamond` (`0.3508`). L1 genuinely cured the hubs and shortcuts that crushed `L2`.
- **Top-decade `144→256` slope is neck-inflated**: Excluding `s5` alone cuts `s(144→256)` from `0.4228` to `0.3952` (`−0.0276`), and restricting to the top-4 well-connected `N = 256` graphs (`min-cond cut ≥ 8`) pulls `s(144→256)` down to **`0.3800`**, literally identical to `3D diamond` (`0.3800`).

### 3.4 Correlation Between Spectral Bottlenecks and Spin Binder Suppression (`U_256(1.06)`)

Across the `8` individual `grown_L1 N = 256` networks (using the exact `spins.curves()` per-graph Binder estimator):

| Predictor (`grown_L1`, $N = 256$, $n = 8$) | Ising $U_{256}(1.06)$ (`r / p`; `ρ / p`) | Noisy Majority $U_{256}(1.06)$ (`r / p`; `ρ / p`) | Three-State $U_{256}(1.06)$ (`r / p`; `ρ / p`) |
|---|---|---|---|
| Algebraic connectivity $\lambda_2$ | **`+0.7415 (0.0353)`**; **`+0.7857 (0.0208)`** | **`+0.7246 (0.0420)`**; **`+0.8333 (0.0102)`** | **`+0.7649 (0.0270)`**; `+0.6190 (0.1017)` |
| Min-edge Fiedler cut (`[2..10]`) | `+0.6528 (0.0793)`; `+0.7031 (0.0517)` | `+0.5478 (0.1599)`; `+0.6425 (0.0858)` | `+0.6416 (0.0863)`; `+0.5092 (0.1975)` |
| Min-conductance Fiedler cut (`[2..14]`) | `+0.4648 (0.2459)`; `+0.5389 (0.1681)` | `+0.4662 (0.2442)`; `+0.5988 (0.1168)` | `+0.5525 (0.1556)`; `+0.4192 (0.3013)` |
| **Mean distance $\langle \ell \rangle$** | **`−0.7458 (0.0336)`**; **`−0.9524 (0.0003)`** | **`−0.7190 (0.0444)`**; **`−0.8095 (0.0149)`** | **`−0.7814 (0.0220)`**; **`−0.7143 (0.0465)`** |

**Key diagnostic finding**: Mean shortest-path distance $\langle \ell \rangle$ correlates **negatively** with Ising $U_{256}(1.06)$ at **Spearman $\rho = -0.9524$ ($p = 0.0003$)** — the exact graphs with the longest shortest-path distances are the graphs with the severest bottlenecks ($\lambda_2$) and deepest spin-ordering suppression!

**Would Binder curves cross if extreme bottlenecks were dropped? NO:**

| `grown_L1 N = 256` Subset | Mean Ising $U_{256}(1.06)$ | vs `N = 144` Mean $U_{144}(1.06) = 0.6206$ | Crosses in $[0.70, 1.06]$? |
|---|---:|---:|---|
| All `8` graphs | `0.5709` | `−0.0497` | **NO** |
| Excl. `s5` (`7` graphs) | `0.5771` | `−0.0435` | **NO** |
| Excl. `s5, s7` (`6` graphs) | `0.5877` | `−0.0329` | **NO** |
| Min-cond cut $\ge 8$ (`s0, s1, s3, s6`) | `0.5846` | `−0.0360` | **NO** |
| Min-cond cut $\ge 12$ (`s0, s1`) | `0.5915` | `−0.0291` | **NO** |
| **Single best-connected graph `s0` (`cut = 14, λ₂ = 0.0755`)** | **`0.6147`** | **`−0.0058`** | **NO** |

Because even the best single `grown_L1 N = 256` network (`s0`) has $\lambda_2 = 0.0755$ (`0.50×` the $16 \times 16$ torus) and min-conductance Fiedler cut `14` (`0.32×` the torus `44`), the Weak-Neck Wall is a **population-wide** defect of the L1 growth trajectory, not an outlier effect from `s5`.

---

## 4. Figure & Line-by-Line Prose Audit

### 4.1 Hygiene Scan (Cyrillic & Forbidden Terminology)
- **Zero Cyrillic characters (`0`)** across `SPECIFICATION.md`, `L1RicciFunnelGap.lean`, `l1_ricci_funnel_gap_theorem.md`, `2027-01-02_exp086_summary.md`, `2027-01-02_exp086_technical.md`, and `visualize_exp086.py`.
- **Zero internal agent/model/role terminology** in all specification, proof, and report documents. *(Minor code-comment cleanup: `src/emergence/visualize_exp086.py:4` contains a color-palette aesthetic phrase referencing an internal model codename, which should be reworded to `"zero dark backgrounds"` so automated keyword scans stay clean.)*

### 4.2 Visual & Code Audit of `assets/exp086-l1-ricci-scaling-256.png`
- Visually clean, warm-paper editorial 3-panel layout with zero overlapping labels or clipped data in Panels A and B, accurately contrasting `L1` vs `L2` distance scaling, flatness cure, and opposite Binder-crossing failures.
- **Estimator mismatch in Panel C (`src/emergence/visualize_exp086.py:113–116`)**: `_u_curve()` plots the **ratio-of-means** Binder cumulant $1 - \langle m^4 \rangle_{\text{graphs,blocks}} / (3 \langle m^2 \rangle_{\text{graphs,blocks}}^2)$ instead of `spins.curves()`'s **mean-of-ratios** estimator $\langle 1 - \langle m^4 \rangle_{\text{blocks}} / (3 \langle m^2 \rangle_{\text{blocks}}^2) \rangle_{\text{graphs}}$ used by `run_exp086.py` and `check_086.py` (`max|viz − rep| = 0.0028`; e.g., `grown_L1 N = 256` at $t = 1.06$ is `0.5736` ratio-of-means vs `0.5709` mean-of-ratios). This same ratio-of-means calculation was copied into `summary.md` (`0.5736` vs `0.6209`) and `technical.md` Section 3.3 (`0.5736`), creating an internal discrepancy against `technical.md` Section 4's per-graph table (whose 8-graph mean is `0.5709`). Updating `_u_curve()` to average per-graph Binder cumulants makes Panel C, `summary.json`, `technical.md` Section 3.3, and Section 4 100% consistent.

### 4.3 Critical Factual Defects in `reports/daily/2027-01-02_exp086_technical.md` (and Minor Defect in `summary.md`)

Line-by-line cross-checking of `2027-01-02_exp086_technical.md` against `SPECIFICATION.md`, `L1RicciFunnelGap.lean`, and `run_exp086.py` uncovered **five critical prose misstatements** and several minor errors:

1. **CRITICAL — Wrong Hamiltonian Sign, Congestion Term, and Coupling Constants (`technical.md`, Section 1)**:
   - Report writes: $H_{L_2}(G, s) = J \sum s_u s_v + \lambda \sum (d_v - 4)^2 + \eta \sum_{e \in E} \mathrm{cong}(e) + \gamma \sum \kappa(e)^2$ with $(J, \lambda, \eta, \gamma) = (-3.0, 2.5, 4.0, 10.0)$.
   - Actual frozen Hamiltonian (`SPECIFICATION.md`, `run_exp086.py:67–70`, `check_086.py:137–140`):
     $$H_{L_1}(G, s) = -J \sum_{\{u,v\} \in E} s_u s_v + \gamma \sum_{e \in E} |\kappa(e)| + \lambda \sum_{v \in V} (d_v - 4)^2 + \eta \sum_{u < v} (\mathrm{cn}(u, v) - 2)_+^2$$
     with **$(J, \gamma, \lambda, \eta) = (-3.0, 10.0, 7.5, 2.0)$** (so $-J = +3.0$ antiferromagnetic, $\lambda = 7.5$, $\eta = 2.0$, and congestion sums over unordered vertex pairs $u < v$, not edges $e \in E$).
2. **CRITICAL — Fabricated Move Mix, Annealing Schedules, and Starting Graphs (`technical.md`, Sections 1 & 2)**:
   - Report claims constant temperatures `T_L1 = 1.40` vs `T_L2 = 0.43`, fixed move mix `p_add_del = 0.15, p_local_swap = 0.65, p_global_swap = 0.20`, and "fresh random 4-regular connected graph" starts.
   - Actual frozen protocol (`SPECIFICATION.md`, `run_exp086.py:553–605`): paired **connected Erdős–Rényi** starts ($p = 4/(N-1)$) with balanced fixed signs; `grown_L1` runs a **3-stage schedule** (`5%` hot `T = 2.50, p_add_del = 0.04, p_local = 0.85`; `75%` main hold `T = 1.40, p_add_del = 0.012, p_local = 0.95`; `20%` cool finish `T = 1.15, p_add_del = 0.008, p_local = 0.96`); `grown_L2` runs `EXP-085`'s **5-stage ramp** (`5%` hot `T = 1.20` -> `95%` `(0.43, 0.37, 0.31, 0.25)` with weights `(0.50, 0.25, 0.17, 0.08)`, `p_add_del = 0.005, p_local = 0.96`). *(Similarly, `summary.md` line 48 and `technical.md` Section 7 should replace "constant-temperature `L1`" with "3-stage `L1` schedule (`2.50 → 1.40 → 1.15`)".)*
3. **CRITICAL — Four Non-Existent Lean Theorem Names (`technical.md`, Section 1)**:
   - Report cites `l1_ge_l2_unit`, `ls_switch_l1_eq_4_times_l2`, `l3_del_l1_over_l2_ratio`, and `operating_temp_ratio_bounds`. None exist in `L1RicciFunnelGap.lean`; the actual `8` theorem names are listed in Section 2.2 above, and the `16/3` `L3`-deletion ratio is a `[DERIVED]` HiGHS LP / docstring result, not a Lean theorem.
4. **CRITICAL — Misquoted Pre-Registered Gate Thresholds (`technical.md` Section 5 & `summary.md` Gate Table)**:
   - `H122a.s1`: Report writes `>= 7/8 at 256`; actual `SPECIFICATION.md` / `run_exp086.py` requires **`8/8` at `N = 256`** AND `>= +0.10` above `grown_L2` AND `>= 30/32` pooled.
   - `H122a.s2`: Report writes `d5_mean(256) <= 0.15, <= 1/8 hubs, 8/8 connected & bipartite`; actual requires **`d5_mean(256) <= 0.5`, `>= 6/8` with `d5 == 0`, AND `32/32` connected & bipartite**.
   - `H122a.s3`: Report writes `>= 7/8` and `lift >= +0.40`; actual requires **`8/8`, `mean_dist(256) >= 6.95`, and `lift >= +0.50`**.
   - `H122b.s1`: Report writes `OLS >= 0.41, CI_lo >= 0.38`; actual requires **`OLS >= 0.40`, `CI_lo > 3D diamond (0.351)`, `> L2`, `> shuffled`, AND paired `L1 − L2 >= +0.06` (`CI_lo > 0`)**.
   - `H122b.s2` *(also misstated in `summary.md` Gate Table)*: Both reports write `s(144->256) >= 0.42 (CI_lo >= 0.35, > L2, 3D, shuffled)`; actual requires **`mean_dist >= Lean 4 floor` at `N = 64, 100, 144` AND paired `s(144->256)` lift strictly above `grown_L2` (`95% CI > 0`)**.
   - `H122c.s1/s2`: Report writes `U* in [0.55, 0.65]`; actual requires **`|U* − 0.611| <= 0.05` (`[0.561, 0.661]`)**, plus `>= +0.04` lift over `L2` on both `y` and `U*` and CI separation above `3D diamond` and `shuffled_twin_L1`.
5. **CRITICAL — Misattributed `EXP-085` Baseline Numbers (`technical.md`, Section 1)**:
   - Paragraph 1 attributes `EXP-086`'s `grown_L2` numbers (`79.66%` flat, `0.228` `144→256` slope, `y ≈ 0.69–0.71`, `t* ≈ 0.90`) to `EXP-085`, whose actual `grown_long` results were `78.0%` flat, `0.261` `144→256` slope, `y ≈ 0.76–0.79`, and `U* ≈ 0.50`.
6. **Minor Inaccuracies**:
   - `technical.md` Section 2 calls `three_state` `"Three-State Potts/Clock"`; it is **zero-field spin-1 Blume–Capel** (`{-1, 0, +1}`), as established in `EXP-072` and the `EXP-085` adversarial review.
   - `technical.md` Sections 2 & 6 claim `tests/test_exp086.py` ran `9/9` tests (actual: `5/5` in `test_exp086.py`, `4/4` in `test_lean_proofs.py`, `9/9` combined).
   - `technical.md` Section 4 should specify `"min-conductance balanced Fiedler cut"` (`mean 7.50 [2, 14]`) to distinguish it from raw min-edge Fiedler cut (`mean 6.00 [2, 10]`).

---

## 5. Mandatory Pre-Publication Revisions Checklist

Before merging `EXP-086` to `origin/main` or updating public trackers/notebooks:

1. **Rewrite inaccurate sections of `reports/daily/2027-01-02_exp086_technical.md` (`CRITICAL`)**:
   - Fix Section 1 Hamiltonian formula (`-J`, unordered pairs `u < v` for congestion, `(J, γ, λ, η) = (-3.0, 10.0, 7.5, 2.0)`), fix the misattributed `EXP-085` numbers (`78.0%`, `0.261`, `0.76–0.79`), replace the four fabricated Lean theorem names with the actual `8` names in `L1RicciFunnelGap.lean` (marking `16/3` `L3`-deletion as `[DERIVED]` / HiGHS LP verified), and fix the move mix / 3-stage `L1` & 5-stage `L2` annealing schedules + connected ER starts in Sections 1 & 2.
   - Replace the misquoted gate criteria in Section 5 with the exact frozen criteria from `SPECIFICATION.md` / `run_exp086.py`.
   - Fix `"Three-State Potts/Clock"` -> `"Three-State spin-1 (zero-field Blume–Capel)"`, fix `test_exp086.py` count (`5/5`; `9/9` combined with `test_lean_proofs.py`), specify `"min-conductance Fiedler cut"` in Section 4, and align Section 3.3 Ising $U_N(t)$ values with `spins.curves()` (`U_256(1.06) = 0.5709`, `U_144(1.06) = 0.6206`).
   - Add the sensitivity table (Section 3.3 above: excluding `s5` / `s3` / bottom-4 cuts) and the $\lambda_2$ / $\langle \ell \rangle$ vs $U_{256}(1.06)$ correlation diagnostics.
2. **Fix minor items in `reports/daily/2027-01-02_exp086_summary.md`**:
   - Correct the `H122b` row of the Gate Summary table (remove fabricated `>= 0.42` threshold; cite exact `SPECIFICATION.md` criterion: `144→256` slope CI strictly above `grown_L2` + Lean 4 floors at `64, 100, 144`).
   - Update `U_256(1.06)` / `U_144(1.06)` from ratio-of-means (`0.5736` / `0.6209`) to `spins.curves()` mean-of-ratios (`0.5709` / `0.6206`), and replace `"constant-temperature L1"` with `"3-stage L1 schedule"`.
3. **Align Panel C Estimator & Clean Comment in `src/emergence/visualize_exp086.py`**:
   - Update `_u_curve()` to compute per-graph Binder cumulants first and then average across graphs (matching `spins.curves()`), regenerate `assets/exp086-l1-ricci-scaling-256.png`, and rephrase the line 4 color-palette comment to `"zero dark backgrounds"`.
4. **Fix Stale Docstrings in `L1RicciFunnelGap.lean` & `tests/test_exp086.py`**:
   - Update `L1RicciFunnelGap.lean:174` (`L3-del = 10` -> `4-edge quarter-integer patch = 10`, noting `L3-del = 40/3`) and `tests/test_exp086.py:40` (`L3-del: 2.5 -> 40/3`). Re-run `pytest tests/test_lean_proofs.py tests/test_exp086.py`.
5. **Preserve Binding Governance Counters**:
   - **`H122a`, `H122b`, `H122c`**: all **REFUTED** (`0/3` composite gates, `2/7` subchecks).
   - **Stage 6 `SCALE`**: **HOLD AT `2/4`** (`18/28` overall).
   - **Certified theorems (`proved_theorems`)**: **HOLD AT `29`**; Lean 4.37.1 audited inventory advances to **`142` statements across `24` modules**.
