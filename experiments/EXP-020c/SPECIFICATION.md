# EXP-020c Specification — Post-Relaxation `[L, 2L]` Prospective Certification of Non-Cartesian Thermalization, Exact $L$ Line-Momentum Invariants & `L = 192` Butterfly Cones (Stage 4 `TIME` `1/4 -> 2/4` Prospective Test)

**Status**: PRE-REGISTERED (Frozen strictly before code or results; Golden Library Rule #1)  
**Date**: 2026-12-27  
**Track**: Parallel Neon track (`branch: neon/exp020-time`, isolated worktree `project-emergence-neon`)  
**Primary RQs**: `RQ04`, `RQ06`, `RQ11`  
**Hypotheses**: `H069a` (Exact reversibility, strict light cone, exact $L$ non-trivial line-momentum dichotomy & post-relaxation `[L, 2L]` $T$-symmetric non-reviving thermalization), `H069b` (`L = 192` asymptotic delayed-onset 2D ballistic butterfly cones & `r2d = 0 -> 1` chaos multiplier), `H069c` (Multi-horizon non-Cartesian disk Loschmidt-echo irreversibility law)  
**Fresh Disjoint Seed Stream**: `np.random.SeedSequence([20203, 44])`  
**Direct Predecessor & Role 6 Blueprint**: `reports/negative_results/adversarial_review_exp020b.md` and tightened proof `mathematics/proofs/margolus_gas_line_invariants.md`.

---

## 1. Exact Prospective Remedies from `EXP-020b` Role 6 Audit

In `EXP-020b`, `9/10` pre-registered gates passed (`H068b [OBSERVED]`, `H068c [OBSERVED]`) and Role 6 accepted the derived proof `mathematics/proofs/margolus_gas_line_invariants.md` while identifying two exact refinements for a clean prospective `10/10` confirmation on fresh disjoint seeds (`SeedSequence([20203, 44])`):

1. **Post-Relaxation Late Window `t in [L, 2L]` (`[96, 192]` at `L = 96`)**: In `EXP-020b`, slow-expanding `critters` never revived anywhere on `[48, 192]` — its minimum (`+0.1498`) sat on the rising left edge `t = L/2 = 48` before reaching `+0.2099` at `t = L = 96` and climbing monotonically to `+0.2692` at `t = 192`. Evaluating non-reviving thermalization on **`t in [L, 2L]`** gives all thermalizers one light-crossing time `L` to relax while STILL spanning **two full revival troughs** (`t = L`, `3L/2`, `2L`) of both `margolus_gas` (`~+0.022`) and `free_shift_null` (`0.0000`)!
2. **Exact $L$ Non-Trivial Diagonal Line Momenta**: Normalize `L1_line_mom_err` over the exact **$L$ non-trivial diagonal lines** (`L/2` even main diagonals `u = (r - c) mod L` + `L/2` odd anti-diagonals `v = (r + c) mod L`), removing the `L` vacuously-zero parity lines identified by Role 6 (`mean L1 >= 1.60` for `T_rules` vs exact `0.0` for `C_rules`, matching twice the `2L`-normalized value).

---

## 2. Pre-Registered Hypotheses & Pass/Fail Gates (10/10 Required for Promotion)

All 95% confidence intervals use `2,000` deterministic seed-level bootstrap resamples.
`T_rules = {critters, c4comp_1_1_0_3, c4comp_1_0_0_3}`; `C_rules = {margolus_gas, free_shift_null}`.

### `H069a` — Exact Reversibility, Strict Light Cone, Exact $L$ Line-Momentum Dichotomy & `[L, 2L]` Non-Reviving Thermalization
- **`H069a_g1_exact_reversibility`**: `0` bit errors across all `480` roundtrips (`320` fwd->bwd + `160` bwd->fwd).
- **`H069a_g2_strict_light_cone`**: `0` superluminal violations (`R_theta(t) <= R_max(t) <= t` at every tick `0..80`) across all `120` `L = 192` OTOC runs.
- **`H069a_g3_exact_L_line_momentum_dichotomy`**: At `t = 2L` for BOTH `L = 64` and `L = 96`, `max|dP| == 0` (`L1_L_err == 0.0`) on `64/64` runs for `C_rules`, while ALL 3 `T_rules` have `mean L1_L_err >= 1.60` (`100%` of individual runs `> 0`), and all complementary `L` vacuous-parity sums equal `0` identically.
- **`H069a_g4_post_relaxation_t_symmetric_thermalization`**: Over **`t in [L, 2L]` (`[96, 192]` at `L = 96`)**, ALL 3 `T_rules` satisfy $\overline{\Delta S_{\min,+, [L,2L]}} \ge 0.20$ AND $\overline{\Delta S_{\min,-, [L,2L]}} \ge 0.20$ bits/site, equilibrium $|\overline{\Delta S_{\mathrm{eq}}}| \le 0.015$, and late-averaged $T$-symmetry imbalance $\le 0.05$; whereas `free_shift_null` has exact revival $\overline{\Delta S_{\min,+, [L,2L]}} == 0.0000$ and `margolus_gas` dips strictly below `0.10` bits/site (`< 0.10`).

### `H069b` — Asymptotic `L = 192` Delayed-Onset 2D Ballistic Cones & `r2d = 0 -> 1` Replication
- **`H069b_g5_free_shift_zero_chaos`**: `free_shift_null` has $M(t) \equiv 1$ at every tick `0..80` across `24/24` runs.
- **`H069b_g6_asymptotic_2d_ballistic_cones`**: At `p = 0.50`, ALL 3 `T_rules` satisfy $\sqrt{\overline{M}(t)} = s(t - t_0)$ on `[20, 80]` with $R^2 \ge 0.995$, $0.40 \le v_B([40, 80]) \le 1.02$ (`R^2 >= 0.98`), and `critters` satisfies $\alpha([40, 80]) \in [1.90, 2.25]$.
- **`H069b_g7_r2d_multiplier_replicated`**: At BOTH `p = 0.20` AND `p = 0.50`, `c4comp_1_1_0_3` (`r2d = 1`) exceeds `c4comp_1_0_0_3` (`r2d = 0`) on BOTH $\overline{M}(80)$ AND $v_B([40, 80])$ with non-overlapping 95% bootstrap CIs.

### `H069c` — Non-Cartesian Multi-Horizon Loschmidt-Echo Irreversibility Law
Across ALL FOUR `(L, T)` cells `(64, 80)`, `(64, 96)`, `(96, 120)`, `(96, 144)`:
- **`H069c_g8_free_shift_exact_zero_echo`**: `free_shift_null` has exact `echo_bits == 1` on `64/64` runs and $|\overline{\Delta S_{\mathrm{echo}}}| \le 0.002$ bits/site.
- **`H069c_g9_thermalizers_dominate_line_conserving_gas`**: In EVERY cell, EVERY `T_rule` achieves $\overline{\Delta S_{\mathrm{echo}}} \ge 0.22$, $\overline{H_{\mathrm{echo}}} \ge 0.18$, $\overline{f_{\mathrm{out}}} \ge 0.30$, while `margolus_gas` stays $\overline{\Delta S_{\mathrm{echo}}} \le 0.05$ and $\overline{f_{\mathrm{out}}} \le 0.12$ — with EVERY thermalizer exceeding `margolus_gas` by at least **`5×`** on $\overline{\Delta S_{\mathrm{echo}}}$ with non-overlapping 95% CIs, and `max|dS_exact| == 0.0`.
- **`H069c_g10_line_breaking_predicts_echo_separation`**: At `(L = 96, T = 120)`, `min(T_rules) / max(C_rules)` is `>= 5×` on $\overline{\Delta S_{\mathrm{echo}}}$ and `>= 3×` on $\overline{f_{\mathrm{out}}}$ (`AUROC = 1.000`).

---

## 3. Scope, Budget & Stage-4 `TIME` Promotion Criterion

- **Compute Budget**: `<= 180 s`, `<= 15 MB`.
- **Stage 4 `TIME` Promotion Criterion**: Passing **ALL THREE hypotheses (`H069a`, `H069b`, `H069c` — `10/10` gates)** on fresh disjoint seeds `[20203, 44]` and surviving standalone pure-NumPy verification + independent Role 6 audit promotes Stage 4 **`TIME` from `1/4 -> 2/4`** (`12/28 -> 13/28`, **hard-capped at `2/4`** on supplied periodic 2D lattices!).
