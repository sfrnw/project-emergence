# EXP-042 Technical Report & Parallel A04 Integration — Multi-Size Two-Regime Crystallization (`N = 36, 48`), First-Ever $C_6 \square C_6$ Hit, Local $z$-Switch `N = 48` Breakthrough (`5/12`) & 16 Certified Theorems

**Date**: 2026-12-28  
**Branch / Worktree**: `neon/exp042-phase0-cyclic-warm-n48` (`project-emergence-neon`), merged with `astra/a04-forced-damage` (`32e61ba`)  
**Pre-Registration Provenance**: `SPECIFICATION.md` (`50845be`) -> runner/tests/verifier/visualizers (`636ffea`) -> primary data (`results/EXP-042/*`)  
**Seed Stream**: `np.random.SeedSequence([42042, 83])` | **Runtime**: `200.54 s` (`<= 240 s`) | **Outputs**: `1.074 MB` (`<= 15 MB`)  
**Independent Role 6 Audit**: `reports/negative_results/adversarial_review_exp042.md`  
**Verdict**: **`0/3` gates passed (`H081a`, `H081b`, `H081c` `[REFUTED]`; `N = 36` crystallization, flatness, 2-square, null & spin-blind advantage PASSED)** | **Certified Theorems**: **`15 -> 16`** (Astra `A04` signed-current & mass Hamming-distance lower bound `research/astra/A04/CURRENTS.md`) | **Evidence Ledger**: **`13/28`** (Stage 2 `SPACE` remains `2/4`)

---

## 1. Pre-Registered Two-Regime Protocol (`340,000` Steps/Job, `n = 12` Paired Seeds)

`EXP-042` tested the exact constant single-rule Theorem 1 Hamiltonian ($J = -3.00, \gamma = 16.0, \lambda = 7.5, \eta = 0.50$; zero hard degree-4, zero hard bipartition, zero square counting, zero coordinates, zero parameter ramping) against its paired zero-spin control ($J = 0.00$) across `2 x 2 x 12 = 48` fresh connected ER runs using a 34-stage two-regime schedule:
- **Phase 0 (`80k` steps at `p_add_del = 0.50`)**: `8` geometric stages `T = 6.50 -> 0.68` (`10k` steps/stage).
- **Waves 1–3 (`260k` steps at `p_add_del = 0.10`)**: Wave 1 `0.84 -> 0.10` (`90k`), Wave 2 `0.78 -> 0.08` (`90k`), Wave 3 `0.58 -> 0.04` (`80k`).
- **Pre-data verification (`tests/test_exp042.py`, `3/3` passed)**: Exact 34-stage schedule lock, independent `N = 5` `728`-graph $K_{2,3}$ Boltzmann test at BOTH `p_add_del = 0.50` and `p_add_del = 0.10` (`wolff_every = 10`), and Astra 36-vertex MILP bisection regression lock.
- **Post-data `48/48` verification (`reports/verification/check_042.py`)**: All `48/48` terminal graphs passed independent integer primal/dual HiGHS LP curvature, status-aware HiGHS MILP min-bisection, opposite-pair 4-cycle + oriented boundary kernel 2-manifold checks, and seeded bootstrap/gate replay with **`0` mismatches (`max_raw_diff = 1.110e-16`, `max_reagg = 0.0`)**. Visuals (`visualizations/figures/exp042_phase0_cyclic_warm_n48.png`, `assets/exp042-phase0-cyclic-warm-n48.gif`, `visualizations/interactive/exp042_phase0_cyclic_warm_live.html`) passed bit-exact Role 6 verification.

---

## 2. Quantitative Results & Pre-Registered Gates (`0/3`)

| Arm | `N` | `bip` | `perf` (`T, K`) | `spin_blind` | `rms_kappa` | `flatE` | `2sq` | `gt2sq` | `r3b` (`denom`) | `MILP min_bal` | `ds15` | `rw` |
|---|---:|---:|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| `phase0_cyclic_eta05` | `36` | **`12/12`** | **`5/12 (3, 2)`** | **`5/12`** | **`0.049`** | **`0.942`** | **`0.935`** | **`0.023`** | `1.077` (`12`) | **`12`** (`100%` cert) | `1.67` | `4.67` |
| `phase0_cyclic_eta05` | `48` | **`12/12`** | `0/12 (0, 0)` | `0/12` | `0.086` | `0.858` | `0.838` | `0.092` | **`1.159`** (`12`) | `6` (`100%` cert) | `1.72` | **`5.83`** |
| `no_spin_phase0_null` | `36` | `0/12` | `0/12 (0, 0)` | `0/12` | `0.079` | `0.640` | `0.511` | `0.001` | `nan` (`0`) | `10` (`100%` cert) | `1.60` | `4.50` |
| `no_spin_phase0_null` | `48` | `0/12` | `0/12 (0, 0)` | `0/12` | `0.085` | `0.588` | `0.461` | `0.005` | `nan` (`0`) | `8` (`100%` cert) | `1.62` | `4.92` |

- **`H081a` (`REFUTED`)**: Passed `100%` of `N = 36` thresholds (`perf = 5/12 >= 5/12`, CP95 `[0.1517, 0.7233]`; `bip = 12/12`; `zmag = 12/12`; `rms = 0.049 <= 0.060`; `flatE = 0.942 >= 0.90`; `2sq = 0.935 >= 0.88`; `gt2sq = 0.023 <= 0.06`; `null = 0/12`) and `bip = 12/12`, `zmag = 12/12`, `null = 0/12` at `N = 48`; failed at `N = 48` (`perf = 0/12`, `rms = 0.0862 > 0.080`, `flatE = 0.858 < 0.86`, `2sq = 0.838 < 0.84`, `gt2sq = 0.0924 > 0.08`).
- **`H081b` (`REFUTED`)**: Passed `12/12` 3-connectivity, `100%` certified MILP bisection at `N = 36` (`min_bal = 12`), `r3b_48 = 1.159 >= 1.12`, size growth (`mean_dist` CIs strictly separated), and `rw_48 = 5.83 >= 5.50`; failed on `N = 48 s3` pinched 6-waist cylinder (`min_bal = 6 < 8`), `r3b_36 = 1.0769 < 1.08`, and `ds15_48 = 1.7173 < 1.72`.
- **`H081c` (`REFUTED`)**: Passed at `N = 36` (`5/12` vs `0/12`, paired advantage `+0.4167`, `n10 = 5, n01 = 0`, exact one-sided sign-test **`p = 0.03125`**); tied at `N = 48` (`0/12` vs `0/12`, `p = 1.0`).

---

## 3. Exact `A01` Census of `5` New `N = 36` Crystals (First-Ever $C_6 \square C_6$ Hit)

Independently verified by Role 6 via `research/astra/A01/surface.py` (`48/48` exact agreement):
- `s0`: **`torus-6-0-6`** (canonical square torus $C_6 \square C_6$, `|Aut| = 288, L_sys = 6, aspect = 1.000, compact, bal_cut = 12`) — **first-ever hit across `EXP-036/038/040/042`!**
- `s2, s7`: `axial-6-6-0` (Klein bottle, `|Aut| = 48, L_sys = 6, compact, bal_cut = 12`).
- `s3`: `torus-36-5-1` (torus, `|Aut| = 72, L_sys = 6, compact, bal_cut = 12`).
- `s4`: `torus-6-2-6` (torus, `|Aut| = 72, L_sys = 6, compact, bal_cut = 12`).
- Cumulative diversity across `EXP-036/038/040/042`: **`19` exact single-rule `N = 36` crystals spanning `7/10` unique bipartite `A01` classes**.

---

## 4. Forensic `N = 48` Root-Cause Diagnosis & Exact Local $z$-Switch Breakthrough for `EXP-044`

Bit-exact (`12/12`) 34-stage trajectory replay by Role 6 uncovered three coupled bottlenecks at `N = 48`:
1. **Phase-0 crossover mismatch**: `np.geomspace(6.50, 0.68, 8)` spent `60k/80k` steps at $T \ge 1.30$ above the `|E| = 97` free-energy crossover ($T_c \approx 1.28$), leaving `5/12` runs trapped at `|E| = 97` exiting `p0_8` (`0/7` `|E| = 96` runs ever re-nucleated `|E| = 97` in Wave 1).
2. **`K_{2,3}` energetic trap at `eta = 0.50`**: `10/12` terminal `N = 48` runs (`6/8` of `|E| = 96`) fell into `K_{2,3}` congestion (`sc = 1..4`) — including `s2` (`gap = 5.0`, `92/96` flat edges, single vertex-23 doubled-star defect) — because `eta = 0.50` is half the cost of one `kappa = -1/4` edge (`1.0`).
3. **Global 2-switch `~96%` wormhole waste**: Uniform global 2-switches waste `~96%` of proposals at `N = 48` on distant pairs across the manifold.

**Exact-Detailed-Balance Cure & 9-Arm Fresh-ER Benchmark (`SeedSequence([99042, 1])`, `n = 12`, `340k` steps)**:
Role 6 derived an exact-symmetric coordinate-free, spin-free, zero-square-counting **local $z$-bridged 2-edge switch** ($Q(G \to G') \equiv Q(G' \to G)$ identically on every graph; verified on all `728` `N = 5` connected graphs: `emp_cong = 0.5788` vs exact `0.5760`). Pairing focused Phase 0 (`[4.50, 2.20, 1.30, 1.05, 0.88, 0.74, 0.64, 0.55]`) + 3-move kernel (`10/70/20` add/del : local-sw : global-sw) + constant Theorem 1 parameters `(J=-3.0, gamma=10.0, lam=7.5, eta=3.0)` produced:
- **`N = 48` (`L1`, `43.8 s`)**: **`5/12` (`41.7%`) exact flat 2D manifolds across `5/5` distinct `A01` classes** (`3` compact `L_sys = 8, bal_cut = 16` tori: `torus-16-5-3`, `torus-8-2-6`, `torus-48-11-1` + `2` intermediate `L_sys = 6` Klein bottles: `axial-6-8-0`, `diagonal-6-8-0`, zero thin surfaces!), `12/12` `deg4/bip/sc==0`, `rms = 0.0539`, `flat = 92.6%`, `min_bal = 8` (`11/12 >= 12`), `d_s_loc_15 = 1.788`, `rw = 5.83`.
- **`N = 36` (`L5`, `35.0 s`)**: **`7/12` (`58.3%`) across `4` distinct `A01` classes**, `12/12` `deg4/bip/sc==0`, `rms = 0.0346`, `flat = 96.4%`, `min_bal = 12`.
- Ready for immediate pre-registration as **`EXP-044`** targeting **`SPACE: 2/4 -> 3/4` (`13/28 -> 14/28`)**.

---

## 5. Parallel Astra High Track (`A04` + `EXP-040` Transfer) & Theorem #16 (`15 -> 16`)

Merged `origin/astra/a04-forced-damage` (`32e61ba`, `20` files confined to `research/astra/A02/` and `research/astra/A04/`, `86/86` tests across `A01–A04`, independent review `ACCEPT`):
- **Preparation-Dependent Forced-Split Reversal (`A04`, `8/8` preregistered comparisons passed, `167,424` paired trajectories)**: On an identical forced 3-port split at `N = 480` (`44` inverse ticks), intrinsic routing (`I`) beats balanced control (`B`) on an intrinsic background (`32.60` vs `67.77` bits), while `B` beats `I` on control (`69.19` vs `94.69`) and shuffled (`73.26` vs `112.53`) backgrounds.
- **Frozen `EXP-040` Transfer (`research/astra/A04/TRANSFER_040.md`)**: Independently verified all `48/48` `EXP-040` terminal graphs and all `10` exact surfaces across `5` `A01` classes, while finding `3` false positives for single-particle 3-step displacement `E = 1` as a surface screen (confirming the strict all-square predicate must be kept).
- **Theorem #16 Certified (`[DERIVED]`, `proved_theorems: 15 -> 16`, `research/astra/A04/CURRENTS.md`)**: On any reversible 4-valent port-gas growth map, assigning unit vectors $\pm e_c$ to the two directed singleton orbits of each unoriented circuit $c$ yields conserved signed current $J(x) = \sum_i x_i w_i$ and mass $M(x) = \sum_i x_i$, proving $d_H(x_t, y_t) \ge \max\{|M(x_0) - M(y_0)|,\; \|J(x_0) - J(y_0)\|_1\}$ at every tick $t$ (`0` violations across `167,424` trajectories; rules out `12,167` mass-1 trials independently of mass conservation).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play A04](https://sfrnw.github.io/project-emergence/astra/a04.html) |
[A04 report](../../research/astra/A04/REPORT.md) |
[More animations](../../research/astra/README.md)
