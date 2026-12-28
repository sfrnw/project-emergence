# EXP-046 Technical Report — Stage 2 `SPACE: 2/4 -> 3/4` (`13/28 -> 14/28`): `3/3` Gates Passed with `8/12` (`N=36`) & `7/12` (`N=48`) Exact Single-Rule Closed Flat 2D Manifolds (`0/24` Null, `0/15` Thin)

**Date**: 2026-12-28  
**Branch / Worktree**: `neon/exp046-8wave-local-zswitch-crystallization` (`project-emergence-neon`)  
**Pre-Registration Provenance**: `SPECIFICATION.md` (`1bff09f`) -> runner/tests/verifier/visualizers (`3560b94`) -> primary data & visuals (`1262385`)  
**Seed Stream**: `np.random.SeedSequence([46046, 97])` | **Runtime**: `212.81 s` (`<= 240 s`) | **Outputs**: `1.074 MB` (`<= 15 MB`)  
**Independent Role 6 Audit**: `reports/negative_results/adversarial_review_exp046.md`  
**Verdict**: **`3/3` pre-registered gates PASSED (`H083a [OBSERVED]`, `H083b [OBSERVED]`, `H083c [OBSERVED]`; `33/33` atomic inequalities with identical unweakened thresholds as `EXP-044`)**  
**Binding Evidence Ledger Promotion**: **Stage 2 `SPACE: 2/4 -> 3/4` (`13/28 -> 14/28`)** for finite coordinate-free multi-size closed flat 2D manifold production (with soft valence prior, hard connectivity, and finite-time annealing; reserving `N >= 64` scaling, thermodynamic equilibrium selection, asymptotic thin-family mass, and `-3|E|` edge-reward isolation for `SPACE: 4/4`).

---

## 1. Constant Single-Rule Protocol & 63-Stage 8-Wave High-Local Kernel (`518,000` Steps/Job)

`EXP-046` evaluated the exact constant Theorem 1 coordinate-free Hamiltonian ($J = -3.00, \gamma = 10.0, \lambda = 7.5, \eta = 2.00$; zero hard degree-4, zero hard bipartition, zero square counting, zero coordinates, zero parameter ramping) against its paired zero-spin control ($J = 0.00$) across `2 x 2 x 12 = 48` fresh connected ER runs:
- **Phase 0 (`70k` steps, `7 x 10k`, `(0.50, 0.35, 0.15)`)**: `[4.50, 2.00, 1.25, 1.00, 0.84, 0.70, 0.56]`.
- **Waves 1–8 (`448k` steps, `8 x 7 x 8k`, `(0.01, 0.94, 0.05)`)**: `W1 [0.70..0.12]` down to `W8 [0.44..0.04]` using exact-Hastings add/del + exact-symmetric coordinate-free local $z$-bridged 2-edge switch ($Q(G \to G') \equiv Q(G' \to G)$ identically) + symmetric global 2-edge switch (`spin_picks = 4`, `wolff_every = 10`).
- **Pre-data verification (`tests/test_exp046.py`, `3/3` passed)**: Exact 63-stage lock, independent `N = 5` `728`-graph $K_{2,3}$ Boltzmann test at BOTH `(0.50, 0.35, 0.15)` AND `(0.01, 0.94, 0.05)` (`wolff_every = 10`), and Astra 36-vertex MILP bisection regression lock.
- **Post-data `48/48` verification (`reports/verification/check_046.py`)**: All `48/48` terminal graphs independently verified for integer primal/dual HiGHS LP curvature, status-aware HiGHS MILP min-bisection, opposite-pair 4-cycle + oriented boundary kernel 2-manifold topology, and gate replay with **`0` mismatches (`max_raw_diff = 0.000e+00`, `max_reagg = 0.000e+00`)**.
- **Bit-exact from-scratch replay**: Role 6 re-ran archived `N = 48` compact crystals `s5` (`torus-48-7-1`) and `s6` (`diagonal-8-6-0`) from `SeedSequence([46046, 97])` and matched terminal `(A, S)` bit-for-bit (`eq_A=True, eq_S=True`). Visuals (`visualizations/figures/exp046_8wave_local_zswitch.png`, `assets/exp046-8wave-local-zswitch.gif`, `visualizations/interactive/exp046_8wave_local_zswitch_live.html`) passed bit-exact verification.

---

## 2. Quantitative Results & Pre-Registered Gate Evaluation (`3/3` PASSED)

| Arm | `N` | `bip` | `deg4` | `sc==0` | `perf` (`T, K`) | `spin_blind` | `rms_kappa` | `flatE` | `2sq` | `gt2sq` | `r3b` (`denom`) | `MILP min_bal` | `ds15` | `rw` |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| `local_zsw_8w_eta20` | `36` | **`12/12`** | **`12/12`** | **`12/12`** | **`8/12 (4, 4)`** | **`8/12`** | **`0.025`** | **`0.977`** | **`0.977`** | **`0.003`** | **`1.105`** (`12`) | **`12`** (`100%` cert) | `1.60` | `5.67` |
| `local_zsw_8w_eta20` | `48` | **`12/12`** | **`12/12`** | **`12/12`** | **`7/12 (2, 5)`** | **`7/12`** | **`0.032`** | **`0.960`** | **`0.960`** | **`0.010`** | **`1.178`** (`12`) | **`12`** (`100%` cert) | **`1.735`** | **`6.00`** |
| `no_spin_8w_null` | `36` | `0/12` | `12/12` | `12/12` | `0/12 (0, 0)` | `0/12` | `0.086` | `0.565` | `0.447` | `0.001` | `nan` (`0`) | `8` (`100%` cert) | `1.55` | `4.25` |
| `no_spin_8w_null` | `48` | `0/12` | `12/12` | `12/12` | `0/12 (0, 0)` | `0/12` | `0.096` | `0.540` | `0.339` | `0.000` | `nan` (`0`) | `8` (`100%` cert) | `1.49` | `4.58` |

- **`H083a` (`OBSERVED`)**: Passed `100%` of conditions at BOTH sizes: `perf_36 = 8/12 >= 5/12` (`CP95 [0.349, 0.901]`), `perf_48 = 7/12 >= 3/12` (`CP95 [0.277, 0.848]`), `24/24` `bip/zmag/deg4/sc0`, `rms = 0.025 / 0.032` (`<= 0.060 / 0.080`), `flat = 0.977 / 0.960` (`>= 0.90 / 0.86`), `2sq = 0.977 / 0.960` (`>= 0.88 / 0.84`), `gt2 = 0.003 / 0.010` (`<= 0.06 / 0.08`), `null = 0/24`.
- **`H083b` (`OBSERVED`)**: Passed `100%` of conditions: `24/24` 4-connected (`12/12` per size), `100%` certified MILP min-bisection `min_bal = 12` at BOTH `N = 36` and `N = 48` (`>= 8`), `r3b = 1.105 >= 1.06` (`N=36`) and `1.178 >= 1.12` (`N=48`, confirmed `1.103 / 1.177` at `50` rewires), `mean_dist` strictly separated even on raw min/max (`min(48) - max(36) = +0.214`), `d_s_loc_15(48) = 1.735 >= 1.72` (non-blocking tight-margin caveat noted below), `reeb_1width(48) = 6.00 >= 5.50` (`12/12`).
- **`H083c` (`OBSERVED`)**: Non-circular spin-blind flat-surface paired advantage passed cleanly at EACH size independently:
  - `N = 36`: `8/12` vs `0/12`, `adv = +0.667`, exact one-sided sign-test **`p = 2^-8 = 0.00391`**.
  - `N = 48`: `7/12` vs `0/12`, `adv = +0.583`, exact one-sided sign-test **`p = 2^-7 = 0.00781`**.
  - Pooled: **`15/24 (62.5%)` vs `0/24`**, exact one-sided sign-test **`p = 2^-15 = 3.05e-5`**.

---

## 3. Complete `A01` Intrinsic Classification of All `15` Crystals (`0/15` Thin Surfaces)

Independently classified across `48/48` graphs by Role 6 via `research/astra/A01/surface.py` (`0` disagreements, **`0/15` thin surfaces**):
- **`N = 36` (`8/12 = 66.7%`, `6` distinct `compact` classes)**: `torus-12-5-3` (`s2`, `L=8, bal=16`), `torus-36-5-1` (`s3`, `L=6`), `torus-6-0-6` ($C_6 \square C_6$, `s5`, `L=6`), `torus-18-4-2` (`s11`, `L=6`), `axial-6-6-0` (`s6, s9`, Klein, `L=6`), `diagonal-6-6-0` (`s4, s10`, Klein, `L=6`).
- **`N = 48` (`7/12 = 58.3%`, `4` distinct classes: `3` `compact` `L=8` + `4` `intermediate` `L=6`, `0` thin)**:
  - **`s5`**: `torus-48-7-1` (torus, `|Aut|=192`, **`L_sys=8`**, `aspect=1.000`, **`compact`**, `bal=16`, `d_s_loc_15=1.929`, `rw=6`).
  - **`s6, s7`**: `diagonal-8-6-0` (Klein, `|Aut|=32`, **`L_sys=8`**, `aspect=1.333`, **`compact`**, `bal=16`, `d_s_loc_15=1.862`, `rw=6`).
  - **`s3`**: `torus-12-2-4` (torus, `|Aut|=96`, `L_sys=6`, `intermediate`, `bal=12`, `rw=6`).
  - **`s4, s10, s11`**: `diagonal-6-8-0` (Klein, `|Aut|=24`, `L_sys=6`, `intermediate`, `bal=12`, `rw=6`).

---

## 4. Scoped Promotion & Next Frontier (`EXP-048`)

Per Role 6's binding ruling (`reports/negative_results/adversarial_review_exp046.md`), Stage 2 `SPACE` advances **`2/4 -> 3/4` (`13/28 -> 14/28`)**. Honest caveats retained on record: (i) the tightest passing gate margin is `d_s_loc_15(48) = 1.735 >= 1.72` (compact `L=8` crystals average `1.885`, while intermediate `L=6` crystals average `1.531` due to finite-`t` wraparound); (ii) `SPACE: 4/4` explicitly reserves `N >= 64` scaling, thermodynamic equilibrium selection vs finite-time annealing, asymptotic thin-family mass, and isolation of the soft valence prior, hard connectivity, and matched `J=0` edge-reward `-3|E|` baseline — directly motivating **`EXP-048`**.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play A04](https://sfrnw.github.io/project-emergence/astra/a04.html) |
[A04 report](../../research/astra/A04/REPORT.md) |
[More animations](../../research/astra/README.md)
