# EXP-020 Technical Report — Multi-Class Reversible Light Cones, Classical OTOC Butterfly Velocity & Loschmidt-Echo Irreversibility

**Date**: 2026-12-27  
**Pre-Registration Commit**: `c4e0816` (`experiments/EXP-020/SPECIFICATION.md`)  
**Code & Tests Commit**: `b63f55b` (`experiments/EXP-020/run_exp020.py`, `tests/test_exp020.py`, `src/emergence/visualize_exp020.py`)  
**Runtime & Size**: `8.44 s <= 180 s`; `1.198 MB <= 15 MB`; `4/4` unit tests passed  
**Independent Verification**: `reports/verification/check_020.py` (`check_020.json`: `max_reagg_err = 0.0`, `max_entropy_err = 2.55e-15`, `4/4` animation rules bit-verified) and Role 6 full 320-trial pure-NumPy audit (`reports/negative_results/adversarial_review_exp020.md`)  
**Verdicts**: **`H067a [OBSERVED]`**, **`H067b [REFUTED]`** (on `g5`; `g4` & `g6` passed), **`H067c [REFUTED]`** (on `g9`; `g7` & `g8` passed). Stage 4 `TIME` held at **`1/4`** (`12/28`).

---

## 1. Quantitative Summary (`results/EXP-020/summary.json`)

### 1.1 Part A — Exact Reversibility, $T$-Symmetric Droplet Entropy & 1-Bit Loschmidt Echo (`L = 96, T = 120`, 16 Seeds)

| Rule | Rev. Errors (`fwd`/`bwd`) | $\overline{\Delta S_+}$ (bits/site) | $\overline{\Delta S_-}$ (bits/site) | $T$-Sym. Imbalance | $\overline{\Delta S_{\mathrm{eq}}}$ | $\overline{H_{\mathrm{echo}}}$ `[95% CI]` | $\overline{\Delta S_{\mathrm{echo}}}$ `[95% CI]` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `critters` | `0 / 0` | `+0.2686` | `+0.2690` | `0.0012` | `-0.0001` | `0.2381` `[0.235, 0.241]` | `+0.2987` `[+0.296, +0.302]` |
| `c4comp_1_1_0_3` | `0 / 0` | `+0.4015` | `+0.4014` | `0.0004` | `-0.0025` | `0.2955` `[0.293, 0.298]` | `+0.4067` `[+0.405, +0.409]` |
| `c4comp_1_0_0_3` | `0 / 0` | `+0.3613` | `+0.3597` | `0.0043` | `-0.0005` | `0.2607` `[0.257, 0.265]` | `+0.3559` `[+0.352, +0.360]` |
| `margolus_gas` | `0 / 0` | `+0.4459` | `+0.4457` | `0.0003` | `-0.0012` | `0.0705` `[0.068, 0.073]` | `+0.0008` `[+0.000, +0.002]` |
| `free_shift_null` | `0 / 0` | `+0.4450` | `+0.4450` | `0.0000` | `+0.0003` | `0.0001` (`1 bit`) | `+0.0002` `[+0.000, +0.000]` |

*(Exact unperturbed rewind yielded $\max |\Delta S_{\mathrm{exact}}| = 0.0$ across all 160 runs at `L = 64` and `L = 96`. At `L = 64, T = 80`, `critters` gave `H_echo = 0.2330`, `dS_echo = +0.2966` vs `margolus_gas` `0.0644`, `+0.0005` and `free_shift_null` `0.000244` (`1 bit`), `+0.0002`.)*

### 1.2 Part B — Classical OTOC / Decorrelator Butterfly Velocity (`L = 128, T = 48`, Wrap-Free, 16 Seeds)

| Rule | `p = 0.50` $v_B$ `[95% CI]` ($R^2$) | `p = 0.50` $\alpha$ | `p = 0.50` $\overline{M}(48)$ `[95% CI]` | `p = 0.20` $v_B$ `[95% CI]` ($R^2$) | `p = 0.20` $\alpha$ | `p = 0.20` $\overline{M}(48)$ `[95% CI]` | LC Viol. |
|---|---:|---:|---:|---:|---:|---:|---:|
| `critters` | `0.9339 [0.928, 0.967]` (`0.9990`) | `2.278` | `3309.5 [3182, 3440]` | `0.6828 [0.646, 0.730]` (`0.9935`) | `2.244` | `831.4 [721, 935]` | `0` |
| `c4comp_1_1_0_3` | `0.8210 [0.808, 0.840]` (`0.9984`) | `2.259` | `2387.0 [2261, 2500]` | `0.7347 [0.708, 0.747]` (`0.9977`) | `2.395` | `1063.8 [978, 1137]` | `0` |
| `c4comp_1_0_0_3` | `0.5455 [0.522, 0.581]` (`0.9947`) | `2.534` | `788.5 [671, 909]` | `0.5699 [0.532, 0.593]` (`0.9950`) | `2.559` | `504.8 [428, 585]` | `0` |
| `margolus_gas` | `0.9521 [0.922, 1.007]` (`0.9939`) | `2.882` | `2109.6 [1937, 2280]` | `1.0130* [0.935, 1.090]` (`0.9967`) | `3.041` | `1065.4 [847, 1273]` | `0` |
| `free_shift_null` | `0.0000 [0.000, 0.000]` (`1.0000`) | `0.000` | `1.0 [1.0, 1.0]` | `0.0000 [0.000, 0.000]` (`1.0000`) | `0.000` | `1.0 [1.0, 1.0]` | `0` |

*\*Role 6 verified `R_theta(t) <= R_max(t) <= t` at every tick (`0` violations); `margolus_gas` `v_B = 1.0130` over `[12, 48]` is a delayed-onset OLS slope artifact (`R_theta(12) = 3.0`, `R_theta(48) = 40.0 < 48`), settling to exact `1.0000` (`R^2 = 1.0000`) on `[30, 48]`.*

---

## 2. Gate Accounting & Root Causes of Refutations

- **`H067a [OBSERVED]`**: `g1` (`0/320` reversal errors), `g2` (`0/160` light-cone violations), and `g3` (`T`-symmetry imbalance `<= 0.0043`) all passed cleanly. Caveat recorded from Role 6: `margolus_gas` and `free_shift_null` undergo periodic revivals at $t = L/2, L$ on rectangular droplets.
- **`H067b [REFUTED]`**: `g4` (`free_shift_null` $M(t) \equiv 1$) and `g6` (`r2d = 1` vs `r2d = 0` boosts dilute damage mass `2.107×` and $v_B$ `1.289×`, `3.027×` at `p = 0.50`, `P = 1.0000` across 10,000 resamples) passed, but **`g5` failed** on two clauses: (i) `critters` `alpha = 2.278 > 2.25` due to delayed-onset quadratic scaling $\sqrt{M(t)} = 1.2753(t - 3.141)$ ($R^2 = 0.999710$, decaying to `2.105` at `L = 192, t in [50, 80]`), and (ii) `margolus_gas` actually reaches `M(48) = 2109.6` at `p = 0.50`, making `critters / margolus_gas = 1.569× < 5.0×`.
- **`H067c [REFUTED]`**: `g7` (dispersion vs chaos on `free_shift_null`) and `g8` (`critters` `>= 3×` above `margolus_gas` on BOTH `H_echo` and `dS_echo` at `L = 64` and `L = 96`) passed, but **`g9` failed** (`Spearman rho_S = 0.3000 < 0.80`) because `margolus_gas` combines fast microscopic butterfly spreading (`M_p20(48) = 1065.4`) with near-zero macroscopic echo irreversibility (`dS_echo = +0.0008`).

## 3. Derived Mechanism & Prospective `EXP-020b` Blueprint

Our exact proof ([mathematics/proofs/margolus_gas_line_invariants.md](../../mathematics/proofs/margolus_gas_line_invariants.md)) establishes that `margolus_gas` conserves **$2L$ exact diagonal line momenta** AND an **exact Cartesian-envelope invariant** for even-aligned rectangular droplets (forcing `100%` of echo-damaged bits back into $B_0$ with `0` exterior particles across `32/32` runs). Prospective **`EXP-020b`** (`H068a–c`) directly resolves every confound via: (1) a non-Cartesian circular disk droplet breaking Proposition 2, (2) multi-time sampling over `[0, 2L]` separating periodic revivals from true thermalization, (3) delayed-onset $\sqrt{M(t)} = s(t - t_0)$ + `L = 192, T = 80` asymptotic OTOC fitting, and (4) testing whether **breaking the $2L$ diagonal line-momentum invariants** cleanly separates true macroscopic Loschmidt irreversibility from integrable/semi-integrable butterfly spreading.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
