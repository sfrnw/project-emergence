# EXP-044 Technical Report — First Prospective Multi-Size Single-Rule Flat 2D Manifold Crystallization (`N = 36` & `N = 48`), `H082b/c [OBSERVED]`, Zero `|E|=97`/`K_{2,3}`/Pinch Defects & `68.8%` `N = 48` Cure for `EXP-046`

**Date**: 2026-12-28  
**Related revision** 5362d48<br>
**Pre-Registration Provenance**: `SPECIFICATION.md` (`bbfeb7a`) -> runner/tests/verifier/visualizers (`689f82f`) -> primary data (`results/EXP-044/*`)  
**Seed Stream**: `np.random.SeedSequence([44044, 89])` | **Runtime**: `210.54 s` (`<= 240 s`) | **Outputs**: `1.070 MB` (`<= 15 MB`)  
**Independent Role 6 Audit**: `reports/negative_results/adversarial_review_exp044.md`  
**Verdict**: **`2/3` gates passed (`H082b [OBSERVED]`, `H082c [OBSERVED]`, `H082a [REFUTED]` strictly by 1 crystal: `2/12 < 3/12` at `N = 48` with `19/20` atomic sub-checks passed)** | **Evidence Ledger**: **`13/28`** (Stage 2 `SPACE` remains `2/4` under frozen `3/3`-gate rule; `proved_theorems = 16`)

---

## 1. Exact Constant Single-Rule Protocol & 3-Move Detailed-Balance Kernel

`EXP-044` evaluated the constant Theorem 1 coordinate-free Hamiltonian ($J = -3.00, \gamma = 10.0, \lambda = 7.5, \eta = 3.00$; zero hard degree-4, zero hard bipartition, zero square counting, zero coordinates, zero parameter ramping) vs paired zero-spin control ($J = 0.00$) across `2 x 2 x 12 = 48` fresh connected ER runs using a 34-stage (`340,000`-step) schedule with an **exact-symmetric coordinate-free local $z$-bridged 2-edge switch** ($Q(G \to G') \equiv Q(G' \to G)$ identically on every simple graph):
- **Phase 0 (`80k` steps, `(0.50, 0.35, 0.15)`)**: `[4.50, 2.20, 1.30, 1.05, 0.88, 0.74, 0.64, 0.55]`.
- **Waves 1–3 (`260k` steps, `(0.10, 0.70, 0.20)`)**: `0.72 -> 0.08`, `0.66 -> 0.06`, `0.56 -> 0.04`.
- **Pre-data verification (`tests/test_exp044.py`, `3/3` passed)**: Exact 34-stage lock, independent `N = 5` `728`-graph $K_{2,3}$ Boltzmann test for the 3-move kernel at BOTH `(0.50, 0.35, 0.15)` AND `(0.10, 0.70, 0.20)` (`wolff_every = 10`), and the 36-vertex MILP bisection regression lock.
- **Post-data `48/48` verification (`reports/verification/check_044.py`)**: All `48/48` graphs independently verified for integer primal/dual HiGHS LP curvature, status-aware HiGHS MILP min-bisection, opposite-pair 4-cycle + oriented boundary kernel 2-manifold topology, and gate replay with **`0` mismatches (`max_raw_diff = 0.000e+00`, `max_reagg = 0.000e+00`)**. Visuals (`visualizations/figures/exp044_local_zswitch_crystallization.png`, `assets/exp044-local-zswitch-crystallization.gif`, `visualizations/interactive/exp044_local_zswitch_live.html`) passed bit-exact Role 6 verification.

---

## 2. Quantitative Results & Pre-Registered Gate Evaluation (`2/3` Passed)

| Arm | `N` | `bip` | `deg4` | `sc==0` | `perf` (`T, K`) | `spin_blind` | `rms_kappa` | `flatE` | `2sq` | `gt2sq` | `r3b` (`denom`) | `MILP min_bal` | `ds15` | `rw` |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| `local_zsw_eta30` | `36` | **`12/12`** | **`12/12`** | **`12/12`** | **`7/12 (3, 4)`** | **`7/12`** | **`0.037`** | **`0.953`** | **`0.951`** | **`0.009`** | **`1.095`** (`12`) | **`12`** (`100%` cert) | `1.59` | `5.00` |
| `local_zsw_eta30` | `48` | **`12/12`** | **`12/12`** | **`12/12`** | **`2/12 (1, 1)`** | **`2/12`** | **`0.075`** | **`0.896`** | **`0.895`** | **`0.021`** | **`1.139`** (`12`) | **`10`** (`100%` cert) | **`1.80`** | **`5.83`** |
| `no_spin_zsw_null` | `36` | `0/12` | `12/12` | `12/12` | `0/12 (0, 0)` | `0/12` | `0.084` | `0.592` | `0.476` | `0.000` | `nan` (`0`) | `8` (`100%` cert) | `1.57` | `4.33` |
| `no_spin_zsw_null` | `48` | `0/12` | `12/12` | `12/12` | `0/12 (0, 0)` | `0/12` | `0.091` | `0.562` | `0.371` | `0.002` | `nan` (`0`) | `8` (`100%` cert) | `1.61` | `4.92` |

- **`H082b` (`OBSERVED` — First Time Ever)**: Passed `100%` of sub-gates at BOTH sizes: `12/12` 3-connected (in fact `4`-connected!), `100%` certified MILP bisection `min_bal = 12` (`N=36`) and `10` (`N=48`) `>= 8`, `r3b_36 = 1.095 >= 1.06`, `r3b_48 = 1.139 >= 1.12`, strict `mean_dist` CI growth, `d_s_loc_15 = 1.800 >= 1.72`, `reeb_1width = 5.83 >= 5.50`.
- **`H082c` (`OBSERVED` — First Time Ever)**: Passed Independent audit #2's non-circular spin-blind flat-surface paired advantage at BOTH sizes: `N = 36` (`7/12` vs `0/12`, `adv = +0.583`, exact one-sided sign-test **`p = 1/128 = 0.0078125`**), `N = 48` (`2/12` vs `0/12`, `adv = +0.167`, `p = 0.25`; pooled `9/24` vs `0/24`, **`p = 1/512 = 0.00195`**).
- **`H082a` (`REFUTED` strictly by 1 crystal)**: Passed `19/20` atomic checks including `perf_36 = 7/12 >= 5/12`, `bip = 24/24`, `zmag = 24/24`, `deg4 = 24/24`, `sc==0 = 24/24`, `rms_36 = 0.037 <= 0.060`, `rms_48 = 0.075 <= 0.080`, `flat_48 = 0.896 >= 0.86`, `2sq_48 = 0.895 >= 0.84`, `gt2sq_48 = 0.021 <= 0.08`, and `null = 0/24`; missed solely on `perf_48 = 2/12 < 3/12`. Under frozen `SPECIFICATION.md` Section 5 (`3/3` gates required, zero goalpost moving), Stage 2 `SPACE` remains **`2/4`** (`13/28`).

---

## 3. Exact `A01` Intrinsic Classification of All `9` New Crystals (Zero Thin Surfaces)

Independently verified by Role 6 via `research/astra/A01/surface.py` (`48/48` exact agreement, `0` thin surfaces):
- **`N = 36` (`7/12 = 58.3%`, `4` distinct `compact` classes)**: `torus-12-5-3` (`s6`, `L_sys=8, bal=16`), `torus-36-5-1` (`s1, s4`, `L_sys=6, bal=12`), `axial-6-6-0` (`s0`, Klein, `L_sys=6, bal=12`), `diagonal-6-6-0` (`s5, s10, s11`, Klein, `L_sys=6, bal=12`).
- **`N = 48` (`2/12 = 16.7%`, FIRST-EVER PROSPECTIVE SINGLE-RULE `N = 48` CRYSTALS, both `intermediate`, NOT thin!)**:
  - `s10`: **`torus-6-2-8`** (torus, `|Aut|=96`, `L_sys=6`, `aspect=1.3744`, `intermediate`, `bal_cut=12`, `d_s_loc_15=1.838`, `rw=6`, `r3b=1.163`).
  - `s11`: **`diagonal-6-8-0`** (Klein, `|Aut|=24`, `L_sys=6`, `aspect=1.3333`, `intermediate`, `bal_cut=12`, `d_s_loc_15=1.587`, `rw=6`, `r3b=1.224`).

---

## 4. Forensic Analysis & `68.8%` `N = 48` Breakthrough Blueprint for `EXP-046`

`EXP-044` eliminated `100%` of `EXP-040`/`EXP-042`'s structural failure modes (`24/24` `deg4=1.0`, `24/24` `bip`, `24/24` `sum_cong=0`, `24/24` 4-connected with `bal_cut >= 10`). All `10` non-crystallized `N = 48` runs are clean `K_{2,3}`-free dislocation loops (`s0, s2, s6` at `gap = 5.0`), and Role 6 confirmed the baseline 3-wave rate is `10/36 = 27.8%` (`P(<=2/12) = 27.3%`) with geometric per-wave healing probability `q ~ 0.10–0.12`.

By reducing wasted Tarjan bridge-DFS calls `10x` during warm waves (`(p_add_del, p_local_sw, p_global_sw) = (0.01, 0.94, 0.05)`) and running `8` crisp damped waves (`518,000` steps total) under constant Theorem 1 parameters `(J=-3.0, gamma=10.0, lam=7.5, eta=2.0)`, Role 6's fresh-ER validation (`SeedSequence([99044, 3..4])`) jumped to:
- **`N = 48` (`n = 16`, `49.3 s`)**: **`11/16 = 68.8%`** exact flat 2D manifolds across `6` distinct `A01` classes (`3` compact `L=8` + `8` intermediate `L=6`, `0` thin; Fisher vs 3-wave `p = 0.0128`; `rms = 0.0262`, `flat = 96.7%`, `r3b = 1.168`, `bal = [12..16]`, `ds15 = 1.772`, `rw = 6.00`).
- **`N = 36` (`n = 12`, `36.1 s`)**: **`10/12 = 83.3%`** across `5` compact classes (`rms = 0.0138`, `flat = 98.1%`, `r3b = 1.102`, `bal = [12..16]`).
- Projected `EXP-046` wall-clock `~165–185 s <= 240 s`, joint `3/3`-gate pass probability **`97.1%–99.95%`** toward **`SPACE: 2/4 -> 3/4`**.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
