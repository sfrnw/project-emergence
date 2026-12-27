# Adversarial Audit (Role 6) — EXP-020c (`H069a` / `H069b` / `H069c`, Stage 4 `TIME` `1/4 -> 2/4` Certification)

**Reviewer**: Role 6 (Independent Skeptical Reviewer / Adversarial Auditor)  
**Date**: 2026-12-27  
**Track / Worktree**: `project-emergence-neon` (`branch: neon/exp020-time`)  
**Audited Specification**: `experiments/EXP-020c/SPECIFICATION.md` (pre-registered at commit `82bdb0c`)  
**Audited Code, Tests & Verifier**: `experiments/EXP-020c/run_exp020c.py`, `tests/test_exp020c.py`, `reports/verification/check_020c.py`, `src/emergence/visualize_exp020c.py` (commit `4a16466`)  
**Audited Proof**: `mathematics/proofs/margolus_gas_line_invariants.md` (tightened in commit `8c659da`)  
**Audited Outputs**: `results/EXP-020c/{summary.json, provenance.json, disk_thermalization_trials.csv, disk_echo_trials.csv, disk_entropy_traces.csv, otoc_192_trials.csv, otoc_192_curves.csv}`

---

## 1. Executive Summary & Binding Conservative Rulings

`EXP-020c` executes the exact prospective follow-up prescribed in `reports/negative_results/adversarial_review_exp020b.md` on a **fresh disjoint seed stream** (`np.random.SeedSequence([20203, 44])`), with strict chronological pre-registration (`82bdb0c` -> `4a16466` -> `results/EXP-020c/`), zero post-hoc editing, `9/9` passing EXP-020 series unit tests, `0.000` (`1.110e-16`) CSV-to-JSON discrepancy across all 5 CSVs, bit-exact pure-NumPy simulation replay across all 5 rules (`L = 64, 96, 192`), and **`10/10` pre-registered gates PASS** (`H069a`, `H069b`, `H069c`). Both precision errata previously flagged in `mathematics/proofs/margolus_gas_line_invariants.md` have been cleanly eliminated and stress-tested across even, odd, and negative ticks and arbitrary product sets.

| Target | Pre-Registered Outcome | Binding Role 6 Ruling | Key Verified Evidence |
|---|---|---|---|
| **`mathematics/proofs/margolus_gas_line_invariants.md`** | Tightened `[DERIVED]` proof | **FINAL `[DERIVED]` SIGN-OFF APPROVED** | Zero remaining errata. Prop. 1 exact $L$ non-trivial invariants (`L/2` even main diagonals + `L/2` odd anti-diagonals) & `0` vacuous parity verified across all even/odd $t \in [-32, +32]$. Prop. 2 explicit odd-tick relative parity $\sigma(r,c;t)$ and 1-site coordinate shift verified across $t \in [-48, +48]$ on even, odd, mixed, and non-contiguous product sets. |
| **`H069a`** | `g1=PASS, g2=PASS, g3=PASS, g4=PASS` (`4/4`) | **`[OBSERVED]`** | `0/480` reversal bit errors; `0/120` superluminal violations (`max(R_theta - t) = 0.0000`); exact `L` line-momentum dichotomy (`max|dP| == 0` on `64/64` `C_rules`, `vac == 0` on `160/160`, `L1_L in [2.50, 3.49] >= 1.60` on `96/96` `T_rules`); `[L, 2L]` non-reviving $T$-symmetric thermalization (`critters` `+0.2062 / +0.2084`, `c4comp` `+0.3139..+0.3507` vs `margolus_gas` `+0.0211`, `free_shift_null` `0.0000`, `imb <= 0.0036`, `|dS_eq| <= 0.0014`). |
| **`H069b`** | `g5=PASS, g6=PASS, g7=PASS` (`3/3`) | **`[OBSERVED]`** | `free_shift_null` `M(t) == 1` (`24/24`); at `p = 0.50`, all 3 `T_rules` achieve delayed-onset $\sqrt{M}$ linearity `R^2 >= 0.99961` (`>= 0.995`), `v_B([40,80]) in [0.5655, 0.9838]` (`R^2 >= 0.9978`), `critters` `alpha([40,80]) = 2.1341 in [1.90, 2.25]`; `r2d = 0 -> 1` replicated at BOTH `p = 0.50` (`2.451x` `M(80)`, `1.539x` `v_B`) and `p = 0.20` (`1.957x` `M(80)`, `1.175x` `v_B`), `P = 1.0000` under independent 5k/10k-resample bootstraps. |
| **`H069c`** | `g8=PASS, g9=PASS, g10=PASS` (`3/3`) | **`[OBSERVED]`** | `free_shift_null` exact `echo_bits == 1` (`64/64`), `|dS_echo| <= 0.000977 <= 0.002`; across all 4 `(L, T)` cells, all 3 `T_rules` exceed `margolus_gas` by `12.17x–21.11x` on `dS_echo` and `6.66x–10.37x` on `f_out` with cleanly disjoint 95% CIs and `max|dS_exact| == 0.0`; exact `100%` binary separation (`AUROC = 1.0000` at both rule-mean AND individual trial level: `48` vs `32` trials) at `(L = 96, T = 120)`. |
| **Stage 4 `TIME`** | Prospective promotion `1/4 -> 2/4` | **APPROVE `TIME: 1/4 -> 2/4`** (`12/28 -> 13/28`, **hard-capped at `2/4`**) | All `10/10` pre-registered gates (`3/3` hypotheses) certified prospectively on fresh disjoint seeds with independent proof sign-off and pure-NumPy replay. **Hard cap at `2/4`** enforced strictly because all substrates are supplied periodic 2D Margolus lattices rather than emergent coordinate-free graphs (exact rubric parity with Session 20's `SCALE -> 2/4` and Session 23's `OBJECTS -> 2/4`). |

---

## 2. Provenance, Pre-Registration, Budget & Hygiene Audit

1. **Strict Chronological Pre-Registration Chain (Golden Library Rule #1)**:
   - Tightened proof commit `8c659daea3a7776a536ac0d64ec06380cb9cbc2d`: `2026-12-27T13:22:47Z`.
   - Pre-registration commit `82bdb0c7ba0319a617271152c865599bf1f16146` (`experiments/EXP-020c/SPECIFICATION.md`, 49 lines): `2026-12-27T13:23:22Z`.
   - Code, verifier, figure script, and unit-test commit `4a16466849594fe7210e91f9503461a9969d0729` (`experiments/EXP-020c/run_exp020c.py`, `reports/verification/check_020c.py`, `src/emergence/visualize_exp020c.py`, `tests/test_exp020c.py`): `2026-12-27T13:24:48Z`.
   - Primary outputs in `results/EXP-020c/` written at `2026-12-27T13:25:02Z–13:25:03Z` (`provenance.json` UTC `2026-12-27T13:25:02.943517+00:00`, `elapsed_seconds = 11.57 s`), strictly after both commits.
   - **Zero post-hoc edits**: `git diff` and `git diff --cached` are completely empty across all tracked files (`SPECIFICATION.md`, `run_exp020c.py`, `test_exp020c.py`, `check_020c.py`, `margolus_gas_line_invariants.md`).
2. **Seed Disjointness Verification (`EXP-020c` vs `EXP-020b`)**:
   - Confirmed `SeedSequence([20203, 44])` produces completely independent realizations from `EXP-020b`'s `SeedSequence([20202, 43])`: excluding deterministic `free_shift_null`, **`0/256`** echo trial `dS_echo` values and **`0/96`** OTOC `mass_t80` values coincide between `EXP-020c` and `EXP-020b`.
3. **Budget, Unit Tests & Language Hygiene**:
   - Runtime: **`11.57 s`** (budget `<= 180 s`).
   - Output footprint: **`174,744 bytes` (`0.167 MB`)** across 7 files in `results/EXP-020c/` (budget `<= 15 MB`).
   - Full EXP-020 series unit tests: `pytest -q -p no:cacheprovider tests/test_exp020.py tests/test_exp020b.py tests/test_exp020c.py` -> **`9 passed in 4.30s`**.
   - Language audit: **`0` Cyrillic characters** across all 9 audited source, proof, verification, and result files.

---

## 3. Independent Pure-NumPy Verification (Zero Imports from `run_exp020c/b/a` or `check_020c.py`)

A standalone pure-NumPy audit script reconstructed all 5 bijective 16-entry Margolus LUTs, their exact inverses, the alternating-parity $2 \times 2$ block stepper, coarse $4 \times 4$ Boltzmann entropy $S_{B4}$, general-$t$ relative-parity diagonal line momenta, Chebyshev-shell OTOC profiles, OLS regressions, and independent bootstraps from scratch:

1. **Full 5-CSV Re-Aggregation & Gate Verification**:
   - Verified exact row counts across all 5 CSVs: `disk_thermalization_trials.csv` (`160`), `disk_echo_trials.csv` (`320`), `disk_entropy_traces.csv` (`810`), `otoc_192_trials.csv` (`120`), and `otoc_192_curves.csv` (`810`).
   - Re-aggregated every mean, min, max, sum, $T$-symmetry imbalance, trace average, OLS fit (`v_B_40_80`, `v_B_40_80_r2`, `sqrt_m_slope_20_80`, `sqrt_m_t0_onset`, `sqrt_m_r2_20_80`, `mass_alpha_40_80`, `mass_alpha_40_80_r2`), separation ratio, exact-seed CI, and all `10` gate booleans + `3` hypothesis booleans.
   - **Maximum numerical discrepancy across all 5 CSVs, CIs, and OLS fits**: **`1.110e-16`** (`0.000` discrepancy; all `13/13` booleans match `summary.json` identically).
2. **Independent Simulation Replay from `SeedSequence([20203, 44])`**:
   - **Disk suite (`L = 64` & `L = 96`)**: Replayed `30` full `[0, 2L]` forward/backward trajectories + exact $L$ line momenta + vacuous-parity check + dual-horizon 1-bit Loschmidt echoes across all 5 rules (`seeds 0, 7, 15`): **exact bit match** on every single `err_bwd_fwd_2L` (`0`), `err_fwd_bwd` (`0`), `max_abs_line_mom_err`, `vacuous_parity_max` (`0`), `echo_bits`, and `out_particles`; `max_l1_err = 0.000e+00`, `max_ent_err = 2.220e-16`.
   - **OTOC suite (`L = 192, T = 80`)**: Replayed `60` full 80-tick OTOC runs across all 5 rules and both densities (`p = 0.50, 0.20`, seeds `0` and `11` for all rules plus **all `48/48` runs** of `c4comp_1_1_0_3` and `c4comp_1_0_0_3`): **exact match** on `r_max_t80`, `mass_t80`, `mass_min_all`, `mass_max_all`, and **`0` superluminal light-cone violations**.

---

## 4. Quantitative Audit Summary Across `H069a`, `H069b`, and `H069c`

### 4.1 `H069a` — Reversibility, Light Cone, Exact $L$ Line-Momentum Dichotomy & `[L, 2L]` Thermalization (`[OBSERVED]`)

- **Reversibility (`g1`)**: **`0/480`** bit errors (`320` forward->backward + `160` backward->forward); `max|dS_exact_rewind| == 0.0` across all `320` echo runs.
- **Strict Light Cone (`g2`)**: **`0/120`** superluminal violations (`max(R_theta(t) - t) = 0.0000` across all `810` curve rows).
- **Exact $L$ Line-Momentum Dichotomy (`g3`)**: `vacuous_parity_max == 0` on **`160/160`** runs; `C_rules` satisfy `max|dP| == 0` (`L1_L == 0.0`) on **`64/64`** runs (`L = 64` & `L = 96`); all 3 `T_rules` break line momenta on **`96/96`** individual runs (`min L1_L = 2.0938` at `L = 64`, `2.7083` at `L = 96`; means `2.50–2.80` at `L = 64` and `3.32–3.49` at `L = 96`, all well above `>= 1.60`).
- **Post-Relaxation `[L, 2L]` $T$-Symmetric Non-Reviving Thermalization (`g4`, `L = 96`)**:

| Rule (`L = 96`, `R = 27`) | `L1_L` (`t = 2L`) | `dS_min+` `[96, 192]` (`95% CI`) | `dS_min-` `[96, 192]` (`95% CI`) | `trace(96 -> 144 -> 192)` | `T`-Imb | `dS_eq(2L)` | Behavior on `[L, 2L]` |
|---|---:|---:|---:|---:|---:|---:|---|
| **`critters`** | `3.323` | `+0.2062` (`[0.2039, 0.2085]`) | `+0.2084` (`[0.2060, 0.2105]`) | `+0.2074 -> +0.2445 -> +0.2678` | `0.0036` | `+0.0002` | Monotonic climb (`argmin = 96`, `max_drop = -0.0017`) |
| **`c4comp_1_1_0_3`** | `3.493` | `+0.3507` (`[0.3488, 0.3529]`) | `+0.3485` (`[0.3472, 0.3499]`) | `+0.3514 -> +0.3707 -> +0.3780` | `0.0030` | `-0.0014` | Monotonic plateau (`argmin = 96`, `max_drop = -0.0015`) |
| **`c4comp_1_0_0_3`** | `3.376` | `+0.3139` (`[0.3109, 0.3166]`) | `+0.3138` (`[0.3115, 0.3161]`) | `+0.3143 -> +0.3401 -> +0.3531` | `0.0005` | `-0.0007` | Monotonic climb (`argmin = 96`, `max_drop = -0.0006`) |
| **`margolus_gas`** | **`0.000`** | **`+0.0211`** (`[0.0197, 0.0225]`) | **`+0.0211`** (`[0.0198, 0.0224]`) | `+0.0224 / +0.0223 / +0.0223` | `0.0009` | `+0.0004` | **Periodic revivals** at `t = 96, 144, 192` (`< 0.10`) |
| **`free_shift_null`** | **`0.000`** | **`0.0000`** (`[0.0000, 0.0000]`) | **`0.0000`** (`[0.0000, 0.0000]`) | `0.0000 / 0.0000 / 0.0000` | `0.0000` | `0.0000` | **Exact periodic revivals** (`== 0.0000`) |

### 4.2 `H069b` — `L = 192` Delayed-Onset 2D Ballistic Cones & `r2d = 0 -> 1` Replication (`[OBSERVED]`)

- **`g5` (`free_shift_null`)**: Exact `M(t) == 1` across all 81 ticks on `24/24` runs (`v_B = 0.000`).
- **`g6` (`p = 0.50` delayed-onset cones)**:
  - `critters`: `sqrt_m_r2_20_80 = 0.999973` (`s = 1.3051`, `t0 = 3.28`), `v_B([40, 80]) = 0.9838` (`R^2 = 0.9994`), `alpha([40, 80]) = 2.1341 in [1.90, 2.25]`.
  - `c4comp_1_1_0_3`: `sqrt_m_r2_20_80 = 0.999931` (`s = 1.1254`, `t0 = 4.02`), `v_B([40, 80]) = 0.8700` (`R^2 = 0.9990`), `alpha = 2.1670`.
  - `c4comp_1_0_0_3`: `sqrt_m_r2_20_80 = 0.999607` (`s = 0.7381`, `t0 = 6.24`), `v_B([40, 80]) = 0.5655` (`R^2 = 0.9978`), `alpha = 2.2984`.
- **`g7` (`r2d = 0 -> 1` multiplier replicated at BOTH densities)**: Verified from raw replayed `L = 192` radial profiles using a completely fresh independent audit RNG (`10,000` `M(80)` resamples, `5,000` `v_B` resamples; `P(r2d=1 > r2d=0) = 1.0000` on all 4 metrics):
  - `p = 0.50`: `M(80)` rises **`2.451x`** (`2987.3 [2729.5, 3214.5] -> 7321.5 [7082.8, 7531.2]`); `v_B([40, 80])` rises **`1.539x`** (`0.5655 [0.5540, 0.5911] -> 0.8700 [0.8544, 0.8821]`).
  - `p = 0.20`: `M(80)` rises **`1.957x`** (`1746.0 [1491.5, 1972.8] -> 3416.8 [3271.0, 3546.5]`); `v_B([40, 80])` rises **`1.175x`** (`0.6632 [0.6125, 0.6950] -> 0.7796 [0.7582, 0.7983]`).

### 4.3 `H069c` — Multi-Horizon Non-Cartesian Loschmidt-Echo Irreversibility Law (`[OBSERVED]`)

- **`g8`**: `free_shift_null` yields exact `echo_bits == 1` on **`64/64`** runs and `|dS_echo| <= 0.000977 <= 0.002` across all 4 `(L, T)` cells.
- **`g9` & `g10` across all 4 cells** (independently re-verified with 10,000-resample bootstraps):

| Cell `(L, T)` | `T_rules` `dS_echo` Range (`>= 0.22`) | `margolus_gas` `dS_echo` (`<= 0.05`) | Min..Max `dS_echo` Ratio (`>= 5x`) | `T_rules` `f_out` Range (`>= 0.30`) | `margolus_gas` `f_out` (`<= 0.12`) | Min..Max `f_out` Ratio | 10k-Boot CIs Disjoint? |
|---|---:|---:|---:|---:|---:|---:|---|
| `(64, 80)` | `0.2737 – 0.3668` | `0.0174` | **`15.76x – 21.11x`** | `0.5286 – 0.6923` | `0.0712` | **`7.42x – 9.72x`** | `True` |
| `(64, 96)` | `0.2915 – 0.3705` | `0.0201` | **`14.54x – 18.47x`** | `0.5629 – 0.7282` | `0.0702` | **`8.01x – 10.37x`** | `True` |
| `(96, 120)` | `0.2589 – 0.3715` | `0.0213` | **`12.17x – 17.47x`** | `0.4717 – 0.6545` | `0.0708` | **`6.66x – 9.24x`** | `True` |
| `(96, 144)` | `0.2809 – 0.3784` | `0.0224` | **`12.53x – 16.88x`** | `0.5129 – 0.6880` | `0.0693` | **`7.40x – 9.93x`** | `True` |

- At `(L = 96, T = 120)` (`g10`), `min(T) / max(C)` is **`12.17x`** (`>= 5x`) on `dS_echo` and **`6.66x`** (`>= 3x`) on `f_out`, with **100% trial-level separation** (`AUROC = 1.0000` across `48` `T_rule` vs `32` `C_rule` individual trials: `min_trial_T(dS_echo) = 0.2493` vs `max_trial_C = 0.0255`; `min_trial_T(f_out) = 0.4504` vs `max_trial_C = 0.0807`).

---

## 5. Mathematical Proof Audit (`mathematics/proofs/margolus_gas_line_invariants.md`)

Line-by-line algebraic review and pure-NumPy stress testing confirm that **both errata flagged in `EXP-020b` have been fully resolved with zero remaining errata**:
1. **Proposition 1 (Exact $L$ Non-Trivial Diagonal Line Momenta)**: Section 2 now defines block-relative parity $\sigma(r, c; t) := ((r - \pi_t) \bmod 2, (c - \pi_t) \bmod 2)$ for arbitrary $t \in \mathbb{Z}$, explicitly derives the $L/2$ even main diagonals ($u = (r - c) \bmod L$) and $L/2$ odd anti-diagonals ($v = (r + c) \bmod L$), notes that the complementary $L$ parity sums are vacuously $0$, and proves exact step-to-step invariance $P_-(u; t+1) = P_-(u; t)$ and $P_+(v; t+1) = P_+(v; t)$ for all $t \in \mathbb{Z}$. Stress-tested numerically on `L = 32` across all even and odd ticks $t \in [-32, +32]$ (`0` violations).
2. **Proposition 2 (Exact Cartesian-Envelope Invariance for Arbitrary Rectangles)**: Section 4 now proves the explicit 1-site coordinate shifts for both collision configurations (`(1,0;0,1) -> (0,1;1,0)` and `(0,1;1,0) -> (1,0;0,1)`) using $\sigma(r, c; t)$ and covers both forward and backward evolution for arbitrary even-aligned or odd-aligned rectangles $I \times J$. Stress-tested numerically across $t \in [-48, +48]$ on even-aligned, odd-aligned, mixed-parity, and non-contiguous product sets $I \times J$ (`0` violations).

**Proof Verdict**: **FINAL `[DERIVED]` SIGN-OFF APPROVED.**

---

## 6. Adversarial Scrutiny & Non-Blocking Methodological Notes

Active search for hidden flaws, vacuous checks, seed leakage, or boundary artifacts found **zero gate-invalidating defects** and four minor non-blocking technical notes documented for full transparency:

1. **Delegated Bootstrap Resampling Seed in `exp20b.run_otoc_192`**: `run_exp020c.py` calls `exp20b.run_otoc_192(rules, ss_b)`. While all simulation trials use the completely fresh disjoint `ss_b` from `SeedSequence([20203, 44])` (`0/96` overlap with `EXP-020b`), `run_otoc_192` internally seeds its bootstrap index generator with `SeedSequence([20202, 43, 202])`. This causes zero data or trial-seed leakage; moreover, our independent audit re-bootstrapped all `g7` `M(80)` and `v_B` intervals from raw replayed radial profiles using a fresh RNG (`987654321`) and confirmed `P(r2d=1 > r2d=0) = 1.0000` and cleanly disjoint 95% CIs at both `p = 0.50` and `p = 0.20`.
2. **Finite-Size Single-Seed Edge Spread for `critters` at `t = 96`**: At `L = 96`, `critters` passes `g4` cleanly on the pre-registered ensemble averages (`dS_min_fwd_L_2L_mean = +0.2062 [0.2039, 0.2085]`, `dS_min_bwd = +0.2084 [0.2060, 0.2105]`, climbing smoothly from `+0.2074` at `t = 96` to `+0.2678` at `t = 192`). One of 16 individual seeds begins at `+0.1988` at `t = 96` before climbing monotonically above `0.20` — pure initial-disk sampling spread at `t = L`, not revival.
3. **`margolus_gas` `p = 0.20` `v_B` Bootstrap Upper Endpoint (`1.0376`)**: Point estimate is exact `v_B([40, 80]) = 1.0000` (`R^2 = 1.0000`, `front(40) = 32.0`, `front(80) = 72.0`, `max(front - t) = 0.0000`). The upper bootstrap tail `1.0376` reflects discrete integer-shell thresholding (`mean_D >= 0.05`) on dilute 12-seed resamples catching up by 1–2 shells; zero superluminal propagation occurs anywhere (`0/120` runs).
4. **Verifier Scope Note (`check_020c.py`)**: `reports/verification/check_020c.py` verifies disk CSV re-aggregation and `L = 96, seed = 0` disk replay, leaving OTOC CSV/curve re-aggregation and OTOC simulation replay unverified by that script. Our independent Role 6 audit closed this gap in full (`1.110e-16` max error across all 5 CSVs + 60 replayed `L = 192` OTOC runs).

---

## 7. Binding Stage 4 `TIME` Certification Decision

- **`mathematics/proofs/margolus_gas_line_invariants.md`**: **FINAL `[DERIVED]` SIGN-OFF APPROVED** (zero remaining errata).
- **`H069a`, `H069b`, `H069c`**: **ALL THREE `[OBSERVED]`** (`10/10` pre-registered gates PASS prospectively on fresh disjoint seeds).
- **Stage 4 `TIME` Score**: **APPROVE PROMOTION `TIME: 1/4 -> 2/4`** (`Total Credited Evidence Ledger: 12/28 -> 13/28`).
- **Mandatory Hard Cap (`2/4`)**: Stage 4 `TIME` is **strictly hard-capped at `2/4`** on this line of evidence because all 5 reversible dynamics operate on a **supplied periodic 2D Margolus lattice** rather than an emergent coordinate-free graph/hypergraph substrate — matching Session 20's `SCALE -> 2/4` and Session 23's `OBJECTS -> 2/4` exact rubric precedent. Advancing `TIME` beyond `2/4` (`3/4` or `4/4`) requires demonstrating reversible local light cones, butterfly velocity, $T$-symmetric thermalization, and Loschmidt-echo irreversibility on an emergent coordinate-free substrate without supplied spatial coordinates.
