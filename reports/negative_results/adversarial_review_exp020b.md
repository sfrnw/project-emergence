# Adversarial Audit (Role 6) — EXP-020b (`H068a` / `H068b` / `H068c`, Stage 4 `TIME`)

**Reviewer**: Role 6 (Independent Skeptical Reviewer / Adversarial Auditor)  
**Date**: 2026-12-27  
**Track / Worktree**: `project-emergence-neon` (`branch: neon/exp020-time`)  
**Audited Specification**: `experiments/EXP-020b/SPECIFICATION.md` (pre-registered at commit `cbe6a91`)  
**Audited Code & Tests**: `experiments/EXP-020b/run_exp020b.py`, `tests/test_exp020b.py` (commit `95e790b`), `reports/verification/check_020b.py`  
**Audited Proof**: `mathematics/proofs/margolus_gas_line_invariants.md`  
**Audited Outputs**: `results/EXP-020b/{summary.json, provenance.json, disk_thermalization_trials.csv, disk_echo_trials.csv, disk_entropy_traces.csv, otoc_192_trials.csv, otoc_192_curves.csv, disk_echo_animation_data.json}`

---

## 1. Executive Summary & Binding Rulings

`EXP-020b` is an exceptionally clean, bit-reproducible, pre-registered computational study with zero integrity violations, zero reversal errors (`0/480` roundtrips), zero superluminal light-cone violations (`0/120` `L = 192` OTOC runs), and two decisive prospective passes (`H068b` and `H068c`, including a `12.12x` non-Cartesian Loschmidt-echo entropy gap and `6.90x` exterior escape gap at `(L = 96, T = 120)`). However, `H068a_g4` failed (`critters` `dS_min_fwd_late = 0.1498 < 0.20` at `t = L/2 = 48` because the pre-registered window started mid-climb before diffusive saturation). Under strict Anthropic Golden Library Rule #2 (**zero goalpost moving**), this failed pre-registered gate cannot be waived retroactively, and **Stage 4 `TIME` promotion (`1/4 -> 2/4`) is VETOED** pending a clean `10/10` prospective `[L, 2L]` follow-up (`EXP-020c`).

| Target | Pre-Registered Outcome | Binding Role 6 Ruling | Key Evidence & Reason |
|---|---|---|---|
| **`mathematics/proofs/margolus_gas_line_invariants.md`** | Claimed `[DERIVED]` | **ACCEPT `[DERIVED]` (with 2 minor precision errata)** | Both theorem statements are algebraically and numerically exact. Errata: (1) Prop. 1 has **$L$ non-trivial** diagonal line momenta ($L$ of the $2L$ indexed sums are identically `0` on all grids); (2) Prop. 2 proof should explicitly define odd-step relative parity $((r-\pi_t)\bmod 2,(c-\pi_t)\bmod 2)$ and write the explicit 1-site coordinate shift (which also removes the even-endpoint restriction). |
| **`H068a`** | `g1=PASS, g2=PASS, g3=PASS, g4=FAIL` | **`[REFUTED]`** (strictly on `g4`) | `critters` at `L = 96` scores `dS_min_fwd_late = 0.1498` (`bwd = 0.1509`) `< 0.20` threshold at `t = L/2 = 48`. Diagnostic confirms monotonic non-reviving climb (`+0.1498 -> +0.2099 -> +0.2692`), NOT revival, but pre-registered `[L/2, 2L]` gate failed. |
| **`H068b`** | `g5=PASS, g6=PASS, g7=PASS` | **`[OBSERVED]`** | `free_shift_null` `M(t) == 1` (`24/24`); all 3 `T_rules` achieve delayed-onset `sqrt(M)` linearity `R^2 >= 0.99925` (`>= 0.995`), `v_B([40,80]) in [0.572, 1.000]` (`R^2 >= 0.997`), `critters` `alpha([40,80]) = 2.136 in [1.90, 2.25]`; `r2d = 0 -> 1` replicated at BOTH `p = 0.20` and `p = 0.50` (`P = 1.0000`). |
| **`H068c`** | `g8=PASS, g9=PASS, g10=PASS` | **`[OBSERVED]`** | `free_shift_null` exact `echo_bits == 1` (`64/64`); across all 4 `(L, T)` cells, all 3 `T_rules` exceed `margolus_gas` by `12.12x–17.78x` on `dS_echo` and `6.90x–7.91x` on `f_out` with non-overlapping 95% CIs and `max|dS_exact| == 0.0`; exact `100%` binary separation (`AUROC = 1.000`) at `(96, 120)`. |
| **Stage 4 `TIME`** | Requested review `1/4 -> 2/4` | **VETO — REMAIN AT `1/4`** (`12/28` overall) | `SPECIFICATION.md` Section 3 explicitly required **ALL THREE hypotheses (`H068a`, `H068b`, `H068c` — all 10/10 gates)** to pass. With `9/10` (`H068a` refuted), promotion MUST wait for a spotless `10/10` prospective `[L, 2L]` follow-up (`EXP-020c`). |

---

## 2. Provenance, Pre-Registration, Budget & Hygiene Audit

1. **Strict Chronological Chain (Golden Library Rule #1)**:
   - Pre-registration commit `cbe6a91aa49259583c256b8943d6e7fb93c60f4b` (`experiments/EXP-020b/SPECIFICATION.md`, 60 lines): `2026-12-27T13:11:48Z`.
   - Code and unit-test commit `95e790becb8546dfb3ffc400e27b40856f18c800` (`experiments/EXP-020b/run_exp020b.py`, `src/emergence/visualize_exp020b.py`, `tests/test_exp020b.py`): `2026-12-27T13:13:35Z`.
   - Primary outputs in `results/EXP-020b/` generated at `2026-12-27T13:13:49Z` (`elapsed_seconds = 10.92 s`), strictly after both commits.
   - Zero post-hoc modifications to `SPECIFICATION.md`, `run_exp020b.py`, `test_exp020b.py`, or any file in `results/EXP-020b/` (`git diff` empty for spec, runner, and tests; the only tracked working-tree diff is a 2-line label-offset adjustment in `src/emergence/visualize_exp020b.py`).
2. **Budget, Tests & Language Hygiene**:
   - Runtime: `10.92 s` (budget `<= 180 s`).
   - Output footprint: `1,327,429 bytes` (`1.266 MB`) across 8 files in `results/EXP-020b/` (budget `<= 15 MB`).
   - Unit tests: `pytest -q -p no:cacheprovider tests/test_exp020b.py` -> **`3 passed in 3.65s`**.
   - Language audit: **`0` Cyrillic characters** across `SPECIFICATION.md`, `run_exp020b.py`, `test_exp020b.py`, `check_020b.py`, `check_020b.json`, `visualize_exp020b.py`, `margolus_gas_line_invariants.md`, `summary.json`, and `provenance.json`.

---

## 3. Independent Pure-NumPy Verification (Zero Imports from `run_exp020b.py`, `run_exp020.py`, or `check_020b.py`)

A standalone pure-NumPy audit script reconstructed all 5 bijective 16-entry Margolus LUTs, their exact inverses, the block stepper, coarse $4 \times 4$ Boltzmann entropy $S_{B4}$, directed diagonal line momenta, OLS regressions, and bootstrap confidence intervals from scratch:

1. **Full 5-CSV Re-Aggregation Against `summary.json`**:
   - Verified row counts and completeness: `disk_thermalization_trials.csv` (`160` rows = `5 x 2 x 16`), `disk_echo_trials.csv` (`320` rows = `5 x 2 x 2 x 16`), `disk_entropy_traces.csv` (`810` rows = `5 x (65 + 97)`), `otoc_192_trials.csv` (`120` rows = `5 x 2 x 12`), and `otoc_192_curves.csv` (`810` rows = `5 x 2 x 81`).
   - Re-aggregated every mean, min, max, sum, late $T$-symmetry imbalance, trace consistency, OLS fit (`v_B_40_80`, `v_B_40_80_r2`, `sqrt_m_slope_20_80`, `sqrt_m_t0_onset`, `sqrt_m_r2_20_80`, `mass_alpha_40_80`, `mass_alpha_40_80_r2`), `line_breaking_separation_L96_T120`, and all `10` gate booleans + `3` hypothesis booleans.
   - **Maximum numerical discrepancy across all 5 CSVs and all OLS fits**: **`5.551e-17`** (`0.000` discrepancy; all 13 booleans match `summary.json` identically).
2. **Exact Reversibility & Strict Light Cones**:
   - **Reversibility**: `0` bit errors across all `480` exact roundtrips (`320` forward->backward across `disk_echo_trials.csv` + `160` backward->forward across `disk_thermalization_trials.csv`), and `max|dS_exact_rewind| == 0.0` across all `320` echo runs.
   - **Light Cone**: `0` superluminal violations across all `120` `L = 192` OTOC runs (`R_theta(t) <= max_seed(R_max(t)) <= t` at every tick `t in [0, 80]`). *Minor methodological note*: on 1–7 very early ticks (`t = 2..5`), the ensemble-averaged front `front_r_theta` exceeds the seed-averaged `mean_r_max` by `0.08–0.92` sites solely because individual seeds have different `r_max(t)` while `mean_D` averages over all 12 seeds; `front_r_theta <= max_seed(r_max(t)) <= t` holds strictly at every tick.
3. **Independent Pure-NumPy Simulation Replay (`L = 64`, `L = 96`, `L = 192`)**:
   - Replayed `L = 64` (seeds `0, 7, 15`) and `L = 96` (seeds `0, 15`, plus all `16/16` seeds of `critters`) across all 5 rules, `[0, 2L]` forward & backward trajectories, line momenta, and both echo horizons: **exact bit match** on `max_abs_line_mom_err`, `echo_bits`, and `out_particles`; `max_l1_err = 0.000e+00`, `max_ent_err = 2.220e-16`.
   - Replayed `20` full 80-tick `L = 192` OTOC trajectories across all 5 rules and both densities (`p = 0.50, 0.20`, seeds `0` and `11`), plus all `48` runs (`12` seeds x `2` densities x `2` rules) of `c4comp_1_1_0_3` and `c4comp_1_0_0_3`: **exact match** on `mass_t80` and `r_max_t80`, `0` superluminal violations.
4. **Bit-for-Bit Animation Verification (`results/EXP-020b/disk_echo_animation_data.json`)**:
   - Replayed from `SeedSequence([20202, 43, 303])` (`L = 64, R = 18.0, T_fwd = 60, flip_site = [32, 32]`) for all 4 recorded rules (`critters`, `c4comp_1_1_0_3`, `margolus_gas`, `free_shift_null`).
   - Verified **all `244/244` frames** (`61` even-tick frames per rule, including all final echo frames) **bit-for-bit** on `live`, `diff`, `damage_bits`, `S_B4`, `final_echo_hamming`, and `final_f_out`:
     - `critters`: `final_echo_hamming = 0.23364`, `final_f_out = 0.48284`, `final_damage_bits = 957` (`61/61` exact).
     - `c4comp_1_1_0_3`: `final_echo_hamming = 0.27563`, `final_f_out = 0.61275`, `final_damage_bits = 1129` (`61/61` exact).
     - `margolus_gas`: `final_echo_hamming = 0.06226`, `final_f_out = 0.03309`, `final_damage_bits = 255` (`61/61` exact).
     - `free_shift_null`: `final_echo_hamming = 0.00024`, `final_f_out = 0.0`, `final_damage_bits = 1` (`61/61` exact).

---

## 4. Mathematical Proof Audit (`mathematics/proofs/margolus_gas_line_invariants.md`)

Both propositions in `mathematics/proofs/margolus_gas_line_invariants.md` were checked line-by-line algebraically and stress-tested numerically across `t = 0..64`:

1. **Proposition 1 (Diagonal Line-Momentum Conservation) — Valid, With Important Counting Clarification (`L` Non-Trivial Invariants, Not `2L`)**:
   - Algebraic verification confirms that $P_-(u; 2m) = P_-(u; 0)$ and $P_+(u; 2m) = P_+(u; 0)$ hold identically at every even tick $2m$ (and extend to every odd tick $2m+1$ using the shifted relative parity $(r - \pi_t, c - \pi_t) \bmod 2$, under which the even-parity sum simply flips sign: $P_\pm(u; 2m+1) = -P_\pm(u; 0)$, confirmed numerically on `L = 32` across `t = 1..64`).
   - **Precision Erratum #1 (Overcounting by 2x)**: Because sites in channels $(0, 0)$ and $(1, 1)$ ALWAYS satisfy $r - c \equiv 0 \pmod 2$, the sum $P_-(u; t)$ is an **empty sum (`0` identically)** for all $L/2$ odd indices $u \in \{1, 3, \dots, L-1\}$ on **every** configuration and **every** rule (including `critters`). Symmetrically, channels $(0, 1)$ and $(1, 0)$ always satisfy $r + c \equiv 1 \pmod 2$, so $P_+(u; t) \equiv 0$ identically for all $L/2$ even indices $u \in \{0, 2, \dots, L-2\}$. Confirmed numerically: `0` non-zero entries on odd $P_-$ and even $P_+$ across all runs.
   - Therefore, `margolus_gas` and `free_shift_null` possess **$L$ non-trivial** directed diagonal line-momentum invariants ($L/2$ main diagonals + $L/2$ anti-diagonals), not $2L$, plus total particle count $N$. (In `run_exp020b.py`, dividing the L1 error by `2L` averages in `L` identically-zero entries and halves the per-active-line violation magnitude; this does **not** affect any gate outcome, since `max|dP| == 0` on `64/64` `C_rules` runs and `96/96` `T_rules` runs are strictly `> 0` with min `L1 = 0.9531` over `2L`, i.e., `1.9062` per active diagonal line.)

2. **Proposition 2 (Exact Cartesian-Envelope Invariance) — Statement Exact (Even Beyond Even-Aligned Rectangles), With Minor Proof-Exposition Gaps**:
   - For an even-aligned rectangle $B_0 = I \times J$ ($I = [r_{\min}, r_{\max}), J = [c_{\min}, c_{\max})$ with even endpoints), the shifted endpoints $r_{\min} \pm t, r_{\max} \pm t, c_{\min} \pm t, c_{\max} \pm t$ always have the **exact same parity $\pi_t = t \bmod 2$** as the step-$t$ Margolus block anchors. Consequently, every active $2 \times 2$ block $\beta$ at step $t$ lies wholly inside or wholly outside each $B_\sigma(t)$ (verified numerically: `0` boundary-offset collisions on `[8, 24) x [10, 22)` across `t = 0..63`).
   - **Precision Erratum #2 (Two Minor Exposition Gaps to Tighten)**:
     - *(a) Odd-tick channel definition*: Section 2 defines the four channels only at even $t = 2m$, whereas the induction $t \to t+1$ requires defining channel $\sigma$ at arbitrary $t \in \mathbb{Z}$ via relative block parity $((r - \pi_t) \bmod 2, (c - \pi_t) \bmod 2)$.
     - *(b) Explicit 1-site post-collision shift*: Writing out the individual site coordinates of a colliding block $\beta = \{r_0, r_0+1\} \times \{c_0, c_0+1\}$ gives the direct equivalence: $(r_0, c_0) \in B_{++}(t)$ and $(r_0+1, c_0+1) \in B_{--}(t)$ implies $r_0 + 1 \in I - t \Leftrightarrow r_0 \in I - t - 1$ and $c_0 \in J + t \Leftrightarrow c_0 + 1 \in J + t + 1$, placing outgoing $(-+)$ at $(r_0, c_0+1) \in B_{-+}(t+1)$ and outgoing $(+-)$ at $(r_0+1, c_0) \in B_{+-}(t+1)$ (and symmetrically for `6 -> 9`). Remarkably, this tightened coordinate proof **removes the even-endpoint restriction entirely**: Proposition 2 holds identically for arbitrary (including odd-aligned!) rectangles $I \times J \subseteq \Lambda$ — verified numerically on odd-aligned `[7, 21) x [9, 25)` across `t = 0..63` (`0` violations of $g_t \in S(t)$, despite `4` boundary-offset collisions where neither colliding site lay in $B_{++}(t) \cap B_{--}(t)$).

**Proof Verdict**: **Accept `[DERIVED]`** — both theorems are exact and verified, with the two minor precision errata documented above for tightening in `EXP-020c`.

---

## 5. Independent Diagnostics of `H068a_g4`, `H068b`, and `H068c`

### 5.1 Why `H068a_g4` Failed (`critters` `0.1498 < 0.20` at `t = 48`): Window-Start Calibration, NOT Revival

Independent replay of all `16/16` seeds of `critters` at `L = 96` (matching `disk_thermalization_trials.csv` to `8.327e-17`) and full inspection of `disk_entropy_traces.csv` across `[0, 192]` prove unambiguously that `critters` undergoes **monotonic, non-reviving thermalization** while `margolus_gas` and `free_shift_null` undergo repeated periodic revivals:

| Rule (`L = 96`, `R = 27`) | `t = 24` | `t = 48` (`L/2`) | `t = 72` | `t = 96` (`L`) | `t = 120` | `t = 144` (`3L/2`) | `t = 168` | `t = 192` (`2L`) | `argmin_fwd` in `[48, 192]` | `mean dS_min_fwd` `[48, 192]` | `mean dS_min_fwd` `[96, 192]` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`critters`** | `+0.1023` | **`+0.1498`** | `+0.1839` | `+0.2099` | `+0.2290` | `+0.2454` | `+0.2589` | `+0.2692` | **`48`** (`14/16` seeds; `50` on `2/16`) | **`+0.1498`** *(FAIL `< 0.20`)* | `+0.2086` (`min seed 0.1973`) |
| **`c4comp_1_1_0_3`** | `+0.1917` | `+0.2826` | `+0.3302` | `+0.3525` | `+0.3649` | `+0.3716` | `+0.3755` | `+0.3795` | `48` | `+0.2824` | `+0.3525` |
| **`c4comp_1_0_0_3`** | `+0.1847` | `+0.2616` | `+0.2965` | `+0.3161` | `+0.3296` | `+0.3429` | `+0.3482` | `+0.3550` | `48` | `+0.2616` | `+0.3161` |
| **`margolus_gas`** | `+0.3942` | **`+0.0231`** | `+0.4025` | **`+0.0220`** | `+0.4065` | **`+0.0220`** | `+0.4063` | **`+0.0228`** | `96` (`bwd: 144`) | **`+0.0213`** *(revives!)* | `+0.0220` |
| **`free_shift_null`** | `+0.3904` | **`+0.0000`** | `+0.3904` | **`+0.0000`** | `+0.3904` | **`+0.0000`** | `+0.3904` | **`+0.0000`** | `48` | **`+0.0000`** *(exact!)* | `+0.0000` |

- Across `[48, 192]`, `critters` `mean_dS_fwd(t)` rises cleanly from `+0.1498` to `+0.2692` with maximum step-to-step fluctuation `-0.00071` (`bwd` identically rises from `+0.1509` to `+0.270+`, `t_symmetry_imbalance_late = 0.00647 <= 0.05`, `|dS_eq_2L| = 0.00282 <= 0.015`). Every single seed hits its `[48, 192]` minimum right at the left boundary (`t = 48` on `14/16` fwd / `15/16` bwd seeds, `t = 50` on the rest). At `L = 64` the same monotonic climb holds (`t=32: +0.1736 -> t=64: +0.2301 -> t=128: +0.2854`, vs `margolus_gas` revivals down to `+0.0159–0.0168` at `t = 32, 64, 96, 128`).
- **Why `H068a` is strictly `[REFUTED]`**: The pre-registered gate `H068a_g4` explicitly specified the window `t in [L/2, 2L]` and threshold `>= 0.20`, and `critters` scored `0.1498` (fwd) / `0.1509` (bwd). Moving the window post-hoc from `[L/2, 2L]` to `[L, 2L]` would violate Golden Library Rule #2. Therefore **`H068a` is strictly `[REFUTED]`**, and the corrected `[L, 2L]` window must be tested prospectively on fresh seeds in `EXP-020c`.

### 5.2 Independent Audit of `H068b` (`L = 192, T = 80`) — `[OBSERVED]`

All three pre-registered gates (`g5, g6, g7`) pass cleanly with wide margins:
- **`g5` (`free_shift_null`)**: `M(t) == 1` identically at all 81 ticks across all `24/24` runs (`v_B = 0.000`).
- **`g6` (`p = 0.50` asymptotic 2D ballistic cones)**:
  - Delayed-onset linearity $\sqrt{\overline{M}(t)} = s(t - t_0)$ on `t in [20, 80]`:
    - `critters`: `R^2 = 0.999924` (`s = 1.2960`, `t0 = 3.17`), `v_B([40,80]) = 1.0000` (`R^2 = 1.0000`), `alpha([40,80]) = 2.1363 in [1.90, 2.25]`.
    - `c4comp_1_1_0_3`: `R^2 = 0.999951` (`s = 1.1110`, `t0 = 3.31`), `v_B([40,80]) = 0.8516` (`R^2 = 0.9989`), `alpha([40,80]) = 2.1365`.
    - `c4comp_1_0_0_3`: `R^2 = 0.999253` (`s = 0.7328`, `t0 = 8.29`), `v_B([40,80]) = 0.5718` (`R^2 = 0.9972`), `alpha([40,80]) = 2.4183` (reflecting its larger onset delay `t0 = 8.29`; note `2t/(t - 8.29) = 2.34` at `t = 57`).
  - *Causal check on `margolus_gas` at `p = 0.20`*: `v_B([40, 80]) = 1.00645` (`t0 = 13.52`) is a tiny residual catch-up artifact (`front(40) = 32.0`, `front(80) = 72.0`, `max(front - t) = 0.0000`); on `[50, 80]` and `[60, 80]` the OLS slope settles identically to **`1.00000`** (`lag = 8.0` constant).
- **`g7` (`r2d = 0 -> 1` prospective replication at BOTH `p = 0.20` and `p = 0.50`)**: Independently verified via 10,000-resample `M(80)` and 5,000-resample `v_B([40,80])` pure-NumPy bootstraps (`P(r2d=1 > r2d=0) = 1.0000` on all four comparisons):
  - `p = 0.50`: `M(80)` rises **`2.589x`** (`2821.3 [2648.8, 2995.2] -> 7305.8 [7064.2, 7499.5]`); `v_B([40,80])` rises **`1.489x`** (`0.5718 [0.5563, 0.5984] -> 0.8516 [0.8418, 0.8779]`).
  - `p = 0.20`: `M(80)` rises **`1.689x`** (`1996.7 [1879.5, 2106.0] -> 3372.8 [3244.3, 3508.2]`); `v_B([40,80])` rises **`1.244x`** (`0.6077 [0.5807, 0.6444] -> 0.7559 [0.7277, 0.7857]`).

### 5.3 Independent Audit of `H068c` (Non-Cartesian Multi-Horizon Loschmidt Echo) — `[OBSERVED]`

All three pre-registered gates (`g8, g9, g10`) pass across **all 4 `(L, T)` cells** by factors of `2.4x` to `3.6x` above their required separation thresholds:
- **`g8`**: `free_shift_null` yields exact `echo_bits == 1` on `64/64` runs and `|dS_echo| <= 0.000977 <= 0.002` in every cell.
- **`g9` & `g10` across all 4 cells**:
  - `(L=64, T=80)`: `T_rules` `dS_echo in [0.2776, 0.3667]`, `f_out in [0.5312, 0.6963]` vs `margolus_gas` `dS_echo = 0.0156`, `f_out = 0.0707` -> min gaps **`17.78x`** (`dS_echo`) and **`7.51x`** (`f_out`).
  - `(L=64, T=96)`: `T_rules` `dS_echo in [0.2917, 0.3722]`, `f_out in [0.5585, 0.7281]` vs `margolus_gas` `dS_echo = 0.0177`, `f_out = 0.0706` -> min gaps **`16.52x`** (`dS_echo`) and **`7.91x`** (`f_out`).
  - `(L=96, T=120)`: `T_rules` `dS_echo in [0.2622, 0.3723]`, `f_out in [0.4801, 0.6553]` vs `margolus_gas` `dS_echo = 0.0216`, `f_out = 0.0696` -> min gaps **`12.12x`** (`dS_echo`) and **`6.90x`** (`f_out`), exact `100%` binary separation (**`AUROC = 1.000`**).
  - `(L=96, T=144)`: `T_rules` `dS_echo in [0.2821, 0.3812]`, `f_out in [0.5212, 0.6958]` vs `margolus_gas` `dS_echo = 0.0226`, `f_out = 0.0702` -> min gaps **`12.50x`** (`dS_echo`) and **`7.42x`** (`f_out`).
  - All `320/320` unperturbed exact rewinds have `max|dS_exact_rewind| == 0.0`, and every `T_rule` 95% CI sits far above `margolus_gas`'s 95% CI in every cell.

---

## 6. Binding Stage 4 `TIME` Decision & Exact Blueprint for `EXP-020c`

**Binding Decision**: **VETO promoting Stage 4 `TIME` from `1/4` to `2/4`.** Stage 4 `TIME` **MUST REMAIN at `1/4`** (`12/28` overall).

**Rationale**:
1. `SPECIFICATION.md` Section 3 pre-registered an unambiguous promotion criterion: *"Passing ALL THREE hypotheses (`H068a`, `H068b`, `H068c` — all 10/10 pre-registered gates) cleanly and surviving independent Role 6 audit promotes Stage 4 `TIME` from `1/4 -> 2/4` (`12/28 -> 13/28`, hard-capped at `2/4`...)"*.
2. Because `H068a_g4` failed (`9/10` gates, `H068a = [REFUTED]`), promoting `TIME` anyway would constitute post-hoc goalpost moving in direct violation of Golden Library Rule #2.

**Minimal, Spotless Path to Earn `TIME: 1/4 -> 2/4` (`EXP-020c`)**:
1. Freeze a fresh pre-registration (`experiments/EXP-020c/SPECIFICATION.md`) on a **fresh disjoint seed stream** (e.g., `SeedSequence([20203, 44])`) before running code.
2. Set the late non-reviving thermalization window in `g4` prospectively to **`t in [L, 2L]`** (even ticks `[96, 192]` at `L = 96`), where `critters` has completed initial diffusive expansion (`>= 0.20` mean floor in both $+t$ and $-t$, while `margolus_gas` still revives twice at `t = 96, 144, 192` down to `~0.022` and `free_shift_null` revives identically to `0.0000`).
3. Tighten `mathematics/proofs/margolus_gas_line_invariants.md` to fix both precision errata (state **$L$ non-trivial** diagonal line-momentum invariants vs $2L$ indexed sums, add the odd-tick relative-parity channel definition, and write the explicit 1-site coordinate shift in Proposition 2; optionally normalize `l1_line_mom_err` over the $L$ active diagonal lines).
4. Pass all `10/10` pre-registered gates cleanly and clear independent Role 6 audit to promote Stage 4 `TIME: 1/4 -> 2/4` (hard-capped at `2/4` on supplied periodic lattices).
