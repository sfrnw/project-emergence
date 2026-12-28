# EXP-040 Technical Report & Parallel A01–A03 Integration — 62.5% N=36 Single-Rule Crystallization, Exact HiGHS MILP Bisection, N=48 Phase-0 Cure & 15 Certified Theorems

**Date**: 2026-12-28  
**Branch / Worktree**: `neon/exp040-cyclic-warm-crystallization` (`project-emergence-neon`), merged with `astra/a03-balanced-circuits` (`934140c`)  
**Pre-Registration Provenance**: `SPECIFICATION.md` (`03c482c`) -> `AMENDMENT_1.md` (`3aaf4b0`) -> runner/tests/verifier (`db89bee`) -> primary data (`results/EXP-040/*`)  
**Seed Stream**: `np.random.SeedSequence([40040, 79])` | **Runtime**: `208.28 s` (`<= 240 s`) | **Outputs**: `1.31 MB` (`<= 15 MB`)  
**Independent Role 6 Audit**: `reports/negative_results/adversarial_review_exp040.md`  
**Verdict**: **`0/3` gates passed (`H080a`, `H080b`, `H080_astra_spin_blind_advantage` `[REFUTED]` at `N = 48`; `100%` of `N = 36` sub-gates PASSED)** | **Certified Theorems**: **`11 -> 15`** (`Proofs #11 & #13` restored by Astra `proof_reaudit_ff09fd3.md`, `A01` Sec 5 Theorem #14 & `A03` `SURVIVAL.md` Theorem #15 certified by Role 6) | **Evidence Ledger**: **`13/28`** (unchanged)

---

## 1. Pre-Data Amendment 1 Protocol & Experimental Arms

Following GPT-6.3-Astra High Cross-Model Audit #2 (`cross_model_audit_astra_exp020_038.md`), `AMENDMENT_1.md` (`3aaf4b0`) froze six pre-data upgrades before running `EXP-040` (`48` paired connected ER runs, `3` arms x `2` sizes `N in {36, 48}` x `8` fresh seeds, `280,000` steps/job, constant Theorem 1 Hamiltonian with zero hard degree-4, zero hard bipartition, zero square counting, zero coordinates, and zero parameter ramping):
1. Explicit uniform-site heat-bath spin kernel (`4` picks/step) + exact AF Wolff (`wolff_every = 10` for $J < 0$) + constant `80/20` 2-edge switch vs exact-Hastings add/delete mix + explicit ER failure on `1,000` rejection misses.
2. Exact 31-stage damped 3-wave schedule (`Phase 0`: `6 x 5k` geometric `6.50 -> 0.85`; `Wave 1`: `0.80 -> 0.14`; `Wave 2`: `0.66 -> 0.10`; `Wave 3`: `0.54 -> 0.04`), placing `180,000 / 280,000` (`64.29%`) in `[0.28, 0.80]` and `200,000 / 280,000` (`71.43%`) in `[0.24, 0.80]`.
3. **Exact SciPy HiGHS MILP min-bisection certificate** (`bal_cut`, `bal_cut_dual_lb`, `bal_cut_certified`), eliminating the Fiedler-KL upper-bound false-pass mechanism (locked by unit test on Astra's 36-vertex counterexample returning certified `6 < 8`).
4. **Non-circular `spin_blind_flat_surface` outcome** (zero spin, energy, or bipartition filter) evaluated across ALL `48` runs + pre-registered paired advantage gate `H080_astra_spin_blind_advantage`.
5. **Independent `N = 5` `728`-graph $K_{2,3}$ `eta`-sensitive Boltzmann unit test** at `wolff_every = 10` verifying exact $\exp(-0.5 / T)$ shift between $\eta = 0.50$ and $\eta = 1.00$.
6. **Full `48/48` zero-import standalone verifier** (`reports/verification/check_040.py`) certifying exact integer primal/dual LP optimality, exact MILP bisection, opposite-pair 4-cycle + oriented boundary kernel 2-manifold checks on all positives and negatives, and independent gate & bootstrap replay.

---

## 2. Quantitative Results & Pre-Registered Gate Evaluation

| Arm | `N` | `bip` | `perf` (`T, K`) | `spin_blind` | `rms_kappa` | `flatE` | `2sq` | `gt2sq` | `r3b` (`denom`) | `MILP min_bal` | `ds15` | `rw` |
|---|---:|---:|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| `cyclic_warm_eta05` | `36` | **`8/8`** | **`5/8 (3, 2)`** | **`5/8`** | **`0.028`** | **`0.970`** | **`0.939`** | **`0.047`** | **`1.112`** (`8`) | **`12`** (`100%` cert) | `1.57` | `5.25` |
| `cyclic_warm_eta05` | `48` | `5/8` | `0/8 (0, 0)` | `0/8` | `0.084` | `0.825` | `0.819` | `0.093` | `1.128` (`5`) | `8` (`100%` cert) | `1.72` | `5.75` |
| `cyclic_warm_eta10` | `36` | **`8/8`** | **`5/8 (3, 2)`** | **`5/8`** | **`0.032`** | **`0.955`** | **`0.955`** | **`0.016`** | `1.087` (`8`) | **`12`** (`100%` cert) | `1.65` | `5.25` |
| `cyclic_warm_eta10` | `48` | **`8/8`** | `0/8 (0, 0)` | `0/8` | `0.086` | `0.854` | **`0.869`** | `0.051` | `1.134` (`8`) | **`9`** (`100%` cert) | **`1.80`** | `5.75` |
| `no_spin_cyclic_null` | `36` | `0/8` | `0/8 (0, 0)` | `0/8` | `0.073` | `0.667` | `0.545` | `0.003` | `nan` (`0`) | `8` (`100%` cert) | `1.58` | `4.62` |
| `no_spin_cyclic_null` | `48` | `0/8` | `0/8 (0, 0)` | `0/8` | `0.085` | `0.607` | `0.449` | `0.003` | `nan` (`0`) | `10` (`100%` cert) | `1.74` | `5.38` |

- **`H080a` (`REFUTED`)**: Passed **100% of `N = 36` sub-gates** (`perf = 5/8 >= 4/8`, `bip = 8/8`, `zmag = 8/8`, `rms = 0.028 <= 0.055`, `flatE = 0.970 >= 0.92`, `2sq = 0.939 >= 0.90`, `gt2sq = 0.047 <= 0.05`, `null = 0/8`) and `null = 0/8` at `N = 48`; failed strictly at `N = 48` (`perf = 0/8`, `bip = 5/8`, `rms = 0.084`).
- **`H080b` (`REFUTED`)**: Passed exact MILP bisection `>= 8` at both sizes (`min_bal_dual_lb = 12` at `N = 36`, `8` at `N = 48`, `100%` certified), `c_ext_36` (`1.112 >= 1.10`), `c_grow` (`mean_dist` CI strictly separated), `c_anti` (`ds15 = 1.724 >= 1.72`, `rw = 5.75 >= 5.50`), and `eta10` `5/8` hits; failed `r3b_48` (`1.128 < 1.14`) and `eta10_gt2sq_48` (`0.0506 > 0.05`).
- **`H080_astra_spin_blind_advantage` (`REFUTED`)**: Passed at `N = 36` (`5/8` vs `0/8`, paired mean advantage `+0.625`, `n10 = 5, n01 = 0`, exact one-sided sign-test `p = 0.03125`; Clopper–Pearson 95% CI `[0.245, 0.915]` vs `[0.000, 0.369]`), failed at `N = 48` (`0/8` vs `0/8`).

---

## 3. Exact `A01` Intrinsic Classification of All `10` New `N = 36` Single-Rule Crystals

Independently classified by Role 6 via Astra's `research/astra/A01/surface.py` across ALL `48/48` graphs (`10/48` accepted, `0/16` null, `0/16` `N = 48`, `0` missed odd-systole-3 or spin-blind surfaces):
- **`cyclic_warm_eta05` (`5/8`)**: `torus-36-5-1` (`s0, s1`, `|Aut|=72, L=6`), `diagonal-6-6-0` Klein bottle (`s2, s6`, `|Aut|=24, L=6`), `torus-6-2-6` (`s4`, `|Aut|=72, L=6`).
- **`cyclic_warm_eta10` (`5/8`)**: **`torus-12-5-3` (`s0, s5`, `|Aut|=72, L_sys=8, bal_cut=16` — the unique maximally compact `L_sys=8` flat torus at `N=36`, representing `40%` of `eta=1.0` hits vs `8.51%` uniform `A01` labelled mass!)**, `torus-36-5-1` (`s1`, `|Aut|=72, L=6`), `axial-6-6-0` Klein bottle (`s2, s4`, `|Aut|=48, L=6`).

---

## 4. Forensic Diagnosis of `N = 48` & Role 6's From-Scratch Cure for `EXP-042`

1. **Failure Mode 1 (`7/16` trapped at `|E| = 97`)**: All `7/7` (`eta05 s1, s2, s4, s7`; `eta10 s5, s6, s7`) are `deg = {4:46, 5:2}` with two non-adjacent degree-5 vertices (`dist in {2, 3, 5}`, `e_deg = 15.0`, `best_1del_dH in [+1.33, +4.87]`), caused by cutting Phase 0 add/del draws `8.3x–9.2x` (`6,000` vs `50,000–55,000` in `EXP-038`).
2. **Failure Mode 2 (`9/16` exact `|E| = 96` local minima)**: All `9/9` are strict 1-switch local minima with `0` 2-switch paths to `H = -288.0`; Wave 1 burned budget escaping `|E| = 97` (`s0`), while `w3_6 -> w3_9` froze below `T = 0.26`.
3. **Proven From-Scratch Cure (`6/32` fresh `N = 48` crystals + `torus-12-4-4` continuation)**: Role 6 demonstrated that restoring Phase 0 to `60k–100k` steps at `p_add_del = 0.50` down to `T = 0.68` followed by `3` warm waves (`240k–260k` at `p_add_del = 0.10`, peaks `0.84 -> 0.78 -> 0.58`) immediately breaks the `N = 48` barrier from scratch (`6/32 = 18.8%` across `4` distinct classes: `torus-48-5-1`, `axial-6-8-0`, `diagonal-16-3-0`, `diagonal-6-8-0`), ready for **`EXP-042`** (`n = 12` seeds/cell, `~200 s <= 240 s`, targeting **`SPACE: 2/4 -> 3/4`**).

---

## 5. Parallel Astra High Track (`A01`–`A03`) Integration & Certified Theorems (`11 -> 15`)

Merged `origin/astra/a03-balanced-circuits` (`934140c`, `55` files exclusively in `research/astra/A01..A03`):
- **Proofs #11 & #13 Restored (`11 -> 13`)**: Formally accepted by Astra in `research/astra/A01/proof_reaudit_ff09fd3.md`.
- **Theorem #14 (`A01` Sec 5, Role 6 certified `[DERIVED]`)**: Across `1,048` enumerated flat square surfaces (`526` bipartite), thin shapes hold `63.79%` of labelled bipartite mass at `N = 480` (`A01-H1/H2 [REFUTED]`), and along $N = 6r$ (prime $r \ge 5$) three $L = 6$ Klein classes retain exact share $\frac{r+6}{3r+4} \to \frac{1}{3}$ (verified numerically for all $r \in \{5,7,11,13,17,19,23\}$).
- **Theorem #15 (`A03` `SURVIVAL.md`, Role 6 certified `[DERIVED]`)**: Reversible coordinate-free transport (`A02`: `3/3` primary gates, `12,624` trials, `57/57` tests; `A03`: `15/15` balanced-circuit gates, `71/71` tests) shows intrinsic flat-surface routing suppresses localized-particle echo damage by `70%` (`15.88` vs `52.74` bits at `N = 480`) while amplifying shuffled-particle damage by `+62%` (`79.07` vs `48.80` bits), with exact unique-shortest-path non-branching survival probability $P_{\mathrm{survival}}(k) = [1 - p(1-p)]^k$ and sharp counterexample verified exhaustively (`2^20` $K_5$ states & `145` $C_6 \square C_6$ polynomial coefficients).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play A04](https://sfrnw.github.io/project-emergence/astra/a04.html) |
[A04 report](../../research/astra/A04/REPORT.md) |
[More animations](../../research/astra/README.md)
