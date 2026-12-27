# EXP-020b Specification — Non-Cartesian Disk Thermalization, 2L Diagonal Line-Momentum Conservation vs Macroscopic Loschmidt Irreversibility, and L=192 Asymptotic Butterfly Cones (Stage 4 `TIME` `1/4 -> 2/4` Prospective Test)

**Status**: PRE-REGISTERED (Frozen strictly before code or results; Golden Library Rule #1)  
**Date**: 2026-12-27  
**Track**: Parallel Neon track (`branch: neon/exp020-time`, isolated worktree `project-emergence-neon`)  
**Primary RQs**: `RQ04` (Emergent arrow of time from reversible micro-dynamics), `RQ06` (Causal structure & light-cone speed limits), `RQ11` (Discrete spacetime substrate physics)  
**Hypotheses**: `H068a` (Exact reversibility, strict light cone, $2L$ diagonal line-momentum law & non-reviving $T$-symmetric disk thermalization), `H068b` (`L = 192` asymptotic delayed-onset 2D ballistic butterfly cones & prospective `r2d = 0 -> 1` chaos-multiplier replication), `H068c` (Non-Cartesian multi-horizon Loschmidt-echo irreversibility law separating line-momentum-breaking thermalizers from both line-conserving elastic gas and free-streaming dispersion)  
**Fresh Disjoint Seed Stream**: `np.random.SeedSequence([20202, 43])`  
**Direct Predecessor & Role 6 Blueprint**: `reports/negative_results/adversarial_review_exp020.md` and derived proof `mathematics/proofs/margolus_gas_line_invariants.md`.

---

## 1. Scientific Motivation & Direct Remedies from `EXP-020` Role 6 Audit

`EXP-020` and its independent Role 6 audit (`adversarial_review_exp020.md`) discovered an exact three-way dynamical taxonomy inside bijective 2D Margolus rules and proved two exact algebraic theorems for `margolus_gas` (`mathematics/proofs/margolus_gas_line_invariants.md`):
1. **Proposition 1 (`2L` Exact Diagonal Line Momenta)**: `margolus_gas` and `free_shift_null` conserve all $2L$ directed diagonal line sums $P_-(u)$ and $P_+(u)$ identically at every even tick, whereas `critters`, `c4comp_1_1_0_3`, and `c4comp_1_0_0_3` break them.
2. **Proposition 2 (Exact Cartesian-Envelope Invariance)**: On an even-aligned rectangular droplet $B_0 = I \times J$, `margolus_gas` traps 100% of echo-damaged bits inside $B_0$ (`0` exterior bits in `32/32` runs) and exhibits exact revivals at $t = L/2, L$.

`EXP-020b` removes every single `EXP-020` confound prospectively on fresh seeds (`SeedSequence([20202, 43])`):
- **Non-Cartesian Circular Disk Droplet**: Centered disk `(r - (L/2 - 0.5))^2 + (c - (L/2 - 0.5))^2 <= R^2` with `R = 18` at `L = 64` and `R = 27` at `L = 96` (`~24.8%` area, `p_patch = 0.80` -> `~0.199` global density), breaking Proposition 2 cleanly while testing whether Proposition 1 (`2L` line momenta) still suppresses macroscopic irreversibility.
- **Full `[0, 2L]` Multi-Time Trajectory Sampling**: Evaluates $S_{B4}(t)$ at every even tick across $t \in [0, 2L]$ in BOTH forward ($+t$) and backward ($-t$) directions, measuring $\Delta S_{\min,\mathrm{late}} = \min_{t \in [L/2, 2L]\text{ even}}(S_{B4}(t) - S_{B4}(0))$ to rigorously separate **non-reviving thermalization** from **periodic revivals** (`free_shift_null`, `margolus_gas`).
- **Multi-Horizon Non-Cartesian Loschmidt Echo**: Evaluates BOTH `T = 5L/4` (`80` / `120`) AND `T = 3L/2` (`96` / `144`) across `16` fresh seeds per `(rule, L, T)`, measuring `H_echo`, `dS_echo`, and exterior escape fraction `f_out = (live bits outside initial disk mask) / (total live bits at t=0)`.
- **Large-Lattice Wrap-Free Asymptotic OTOC (`L = 192, T = 80`)**: Eliminates delayed-onset `[12, 48]` transients by fitting (i) delayed-onset 2D ballistic linearity $\sqrt{\overline{M}(t)} = s (t - t_0)$ over $t \in [20, 80]$, (ii) asymptotic log-log slope $\alpha_{[40, 80]}$, and (iii) asymptotic butterfly velocity $v_B$ on $t \in [40, 80]$ (`12` fresh seeds per rule at `p = 0.50` and `p = 0.20`).
- **Real-Data Disk Echo Animation (`Show It Moving`)**: Records exact bit-verified `L = 64, T = 60` circular-disk echo frames (`results/EXP-020b/disk_echo_animation_data.json`) for animated GIF and live interactive HTML playback.

---

## 2. Pre-Registered Hypotheses & Pass/Fail Gates

All 95% confidence intervals use `2,000` deterministic seed-level bootstrap resamples.
The 5 rules are partitioned a priori by Theorem 1 (`margolus_gas_line_invariants.md`):
- **Thermalizing Line-Momentum-Breaking Scramblers**: `T_rules = {critters, c4comp_1_1_0_3, c4comp_1_0_0_3}`.
- **Line-Momentum-Conserving Controls**: `C_rules = {margolus_gas, free_shift_null}`.

### `H068a` — Exact Reversibility, Strict Light Cone, $2L$ Line-Momentum Law & Non-Reviving $T$-Symmetric Thermalization
Passes if and only if ALL four gates hold:
- **`H068a_g1_exact_reversibility`**: `0` bit errors across all forward->backward and backward->forward roundtrips (`5 rules × 2 sizes × 2 horizons × 16 seeds = 320` forward->backward + `160` backward->forward = `480` exact roundtrips).
- **`H068a_g2_strict_light_cone`**: `0` superluminal violations (`R_max(t) <= t` and `R_theta(t) <= R_max(t) <= t` at every tick $t \in [0, 80]$) across all `120` `L = 192` OTOC runs (`5 rules × 2 densities × 12 seeds`).
- **`H068a_g3_line_momentum_dichotomy`**: Across all `L = 64` and `L = 96` disk runs at `t = 2L`, BOTH `margolus_gas` and `free_shift_null` have exact `max |Delta P_line| == 0` (`L1_line_mom_err == 0.0` identically across `64/64` runs), whereas ALL 3 thermalizing scramblers (`T_rules`) strictly break diagonal line-momentum conservation (`mean L1_line_mom_err >= 0.80` at both `L = 64` and `L = 96`, `100%` of individual runs `> 0`).
- **`H068a_g4_non_reviving_t_symmetric_thermalization`**: Over $t \in [L/2, 2L]$ at `L = 96`, ALL 3 rules in `T_rules` exhibit non-reviving coarse-entropy growth in BOTH $+t$ and $-t$ ($\overline{\Delta S_{\min,+, \mathrm{late}}} \ge 0.20$ AND $\overline{\Delta S_{\min,-, \mathrm{late}}} \ge 0.20$ bits/site, equilibrium $|\overline{\Delta S_{\mathrm{eq}}}| \le 0.015$, and late-averaged $T$-symmetry imbalance $|\langle \Delta S_+ \rangle - \langle \Delta S_- \rangle| / \max \le 0.05$), whereas `free_shift_null` revives exactly ($\overline{\Delta S_{\min,+, \mathrm{late}}} == 0.0000$) and `margolus_gas` dips strictly below `0.15` bits/site (`\overline{\Delta S_{\min,+, \mathrm{late}}} < 0.15`).

### `H068b` — Asymptotic `L = 192` Delayed-Onset 2D Ballistic Cones & Prospective `r2d = 0 -> 1` Replication
Passes if and only if ALL three gates hold on `L = 192, T = 80` (`12` fresh seeds per `(rule, density)`):
- **`H068b_g5_free_shift_zero_chaos`**: `free_shift_null` has $M(t) \equiv 1$ at every tick $t \in [0, 80]$ across `24/24` runs ($v_B = 0.000$).
- **`H068b_g6_asymptotic_2d_ballistic_cones`**: At `p = 0.50`, ALL 3 thermalizing scramblers (`T_rules`) satisfy delayed-onset 2D ballistic linearity $\sqrt{\overline{M}(t)} = s (t - t_0)$ on $t \in [20, 80]$ with $R^2 \ge 0.995$, asymptotic butterfly velocity $0.40 \le v_B([40, 80]) \le 1.02$ (`R^2 >= 0.98`), and `critters` satisfies asymptotic log-log mass exponent $\alpha([40, 80]) \in [1.90, 2.25]$.
- **`H068b_g7_r2d_multiplier_replicated`**: At BOTH `p = 0.20` AND `p = 0.50`, `c4comp_1_1_0_3` (`r2d = 1`) has strictly larger $\overline{M}(80)$ AND strictly larger $v_B([40, 80])$ than `c4comp_1_0_0_3` (`r2d = 0`) with non-overlapping 95% bootstrap CIs.

### `H068c` — Non-Cartesian Multi-Horizon Loschmidt-Echo Irreversibility Law
Passes if and only if ALL three gates hold across ALL FOUR `(L, T)` cells: `(64, 80)`, `(64, 96)`, `(96, 120)`, `(96, 144)`:
- **`H068c_g8_free_shift_exact_zero_echo`**: `free_shift_null` has exact `echo_bits == 1` on `64/64` runs and $|\overline{\Delta S_{\mathrm{echo}}}| \le 0.002$ bits/site in every cell.
- **`H068c_g9_thermalizers_dominate_line_conserving_gas`**: In EVERY `(L, T)` cell, EVERY thermalizing scrambler in `T_rules` achieves $\overline{\Delta S_{\mathrm{echo}}} \ge 0.22$ bits/site, $\overline{H_{\mathrm{echo}}} \ge 0.18$, and exterior disk escape $\overline{f_{\mathrm{out}}} \ge 0.30$, while `margolus_gas` stays $\overline{\Delta S_{\mathrm{echo}}} \le 0.05$ bits/site and $\overline{f_{\mathrm{out}}} \le 0.12$ — with EVERY thermalizer exceeding `margolus_gas` by at least **`5×`** on $\overline{\Delta S_{\mathrm{echo}}}$ and having non-overlapping 95% bootstrap CIs (while unperturbed exact rewind satisfies $\max |\Delta S_{\mathrm{exact}}| == 0.0$ across all runs).
- **`H068c_g10_line_breaking_predicts_echo_separation`**: Across all 5 rules at `(L = 96, T = 120)`, EVERY rule with `L1_line_mom_err > 0` (`T_rules`) strictly exceeds EVERY rule with `L1_line_mom_err == 0` (`C_rules`) on BOTH $\overline{\Delta S_{\mathrm{echo}}}$ (`>= 5×` gap) AND $\overline{f_{\mathrm{out}}}$ (`>= 3×` gap), achieving exact `100%` binary separation (AUROC `= 1.000`).

---

## 3. Scope, Budget & Stage-4 `TIME` Promotion Criterion

- **Compute Budget**: `<= 180 s` total CPU runtime (`emergence.compute.full_speed()`, single-threaded BLAS, Numba JIT), `<= 15 MB` generated outputs.
- **Independent Verification & Role 6 Audit**: Standalone pure-NumPy verifier (`reports/verification/check_020b.py`, zero imports from `run_exp020b.py`) + independent Role 6 adversarial audit (`reports/negative_results/adversarial_review_exp020b.md`).
- **Stage 4 `TIME` Promotion Criterion**: Passing **ALL THREE hypotheses (`H068a`, `H068b`, `H068c` — all 10/10 pre-registered gates)** cleanly and surviving independent Role 6 audit promotes Stage 4 **`TIME` from `1/4 -> 2/4`** (`12/28 -> 13/28`, **hard-capped at `2/4`** because all substrates are supplied periodic 2D lattices rather than emergent coordinate-free graphs!).
