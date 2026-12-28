# EXP-020b Technical Report — Non-Cartesian Disk Thermalization, $L$ Diagonal Line-Momentum Conservation vs Loschmidt Irreversibility & `L = 192` Asymptotic Cones

**Date**: 2026-12-27  
**Pre-Registration Commit**: `cbe6a91` (`experiments/EXP-020b/SPECIFICATION.md`)  
**Code & Tests Commit**: `95e790b` (`experiments/EXP-020b/run_exp020b.py`, `tests/test_exp020b.py`, `src/emergence/visualize_exp020b.py`)  
**Runtime & Size**: `10.92 s <= 180 s`; `1.266 MB <= 15 MB`; `3/3` unit tests passed  
**Independent Verification**: `reports/verification/check_020b.py` (`check_020b.json`, `max_reagg_err = 0.0`, `max_replay_entropy_error = 5.00e-16`) + Role 6 audit (`reports/negative_results/adversarial_review_exp020b.md`, `max_reagg = 5.55e-17`, `244/244` animation frames bit-verified)  
**Verdicts**: **`H068a [REFUTED]`** (strictly on `g4`), **`H068b [OBSERVED]`** (`3/3`), **`H068c [OBSERVED]`** (`3/3`). Stage 4 `TIME` held at **`1/4`** (`12/28`).

---

## 1. Non-Cartesian Disk Thermalization, Line Momenta & Multi-Horizon Echo (`L = 96`, 16 Seeds)

| Rule | `max|dP|` | `L1_dP` (2L norm) | $\overline{\Delta S_{\min,+,[48,192]}}$ | $\overline{\Delta S_{\min,-,[48,192]}}$ | $T$-Sym. Imb. | Echo `T=120` $\overline{H_{\mathrm{echo}}}$ | Echo `T=120` $\overline{\Delta S_{\mathrm{echo}}}$ | Echo `T=120` $\overline{f_{\mathrm{out}}}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `critters` | `14` | `1.62` | `+0.1498`* | `+0.1509`* | `0.0065` | `0.2331` | `+0.2622` | `0.4801` |
| `c4comp_1_1_0_3` | `15` | `1.72` | `+0.2824` | `+0.2775` | `0.0031` | `0.2882` | `+0.3723` | `0.6553` |
| `c4comp_1_0_0_3` | `15` | `1.63` | `+0.2616` | `+0.2571` | `0.0099` | `0.2556` | `+0.3250` | `0.5575` |
| `margolus_gas` | **`0`** | **`0.00`** | `+0.0213` | `+0.0216` | `0.0005` | `0.0938` | `+0.0216` | `0.0696` |
| `free_shift_null` | **`0`** | **`0.00`** | `0.0000` | `0.0000` | `0.0000` | `0.0001` (`1 bit`) | `+0.0004` | `0.0005` |

*\*Monotonically rising edge at left boundary `t = 48` (`+0.1498 -> +0.2099` at `t = 96 -> +0.2692` at `t = 192`; over `[96, 192]`, `mean dS_min_fwd = +0.2086`, `bwd = +0.2113`, zero revivals).*

Across ALL 4 `(L, T)` cells (`L64 T=80`, `L64 T=96`, `L96 T=120`, `L96 T=144`), thermalizers beat `margolus_gas` by **`12.12×–17.78×`** on $\overline{\Delta S_{\mathrm{echo}}}$ and **`6.90×–7.91×`** on $\overline{f_{\mathrm{out}}}$ (`AUROC = 1.000`, `0/480` reversal errors, `max|dS_exact| = 0.0`).

---

## 2. Wrap-Free `L = 192, T = 80` Asymptotic Classical OTOC (12 Seeds)

| Rule | `p=0.50` $v_B[40,80]$ `[95% CI]` | `p=0.50` $R^2_{\sqrt{M}}$ (`t0`) | `p=0.50` $\alpha_{[40,80]}$ | `p=0.50` $\overline{M}(80)$ | `p=0.20` $v_B[40,80]$ `[95% CI]` | `p=0.20` $\overline{M}(80)$ | LC Viol. |
|---|---:|---:|---:|---:|---:|---:|---:|
| `critters` | `1.0000 [0.949, 1.000]` | `0.99992` (`3.17`) | `2.136` | `10022.7` | `0.6852 [0.653, 0.719]` | `2536.5` | `0` |
| `c4comp_1_1_0_3` | `0.8516 [0.842, 0.878]` | `0.99995` (`3.31`) | `2.136` | `7305.8` | `0.7559 [0.727, 0.786]` | `3372.8` | `0` |
| `c4comp_1_0_0_3` | `0.5718 [0.556, 0.598]` | `0.99925` (`8.29`) | `2.418` | `2821.3` | `0.6077 [0.580, 0.645]` | `1996.7` | `0` |
| `margolus_gas` | `0.9317 [0.927, 0.961]` | `0.99985` (`8.38`) | `2.383` | `7399.2` | `1.0064 [0.972, 1.087]` | `4026.8` | `0` |
| `free_shift_null` | `0.0000 [0.000, 0.000]` | `1.00000` (`0.00`) | `0.000` | `1.0` | `0.0000 [0.000, 0.000]` | `1.0` | `0` |

---

## 3. Proof Tightening & Prospective `EXP-020c`

Role 6 accepted `mathematics/proofs/margolus_gas_line_invariants.md` as `[DERIVED]` and noted two precision improvements (now incorporated into the proof): (i) exactly **$L$ non-trivial** diagonal line momenta (`L/2` even main + `L/2` odd anti-diagonal) rather than `2L` (the complementary `L` sums are vacuously `0`), and (ii) explicit odd-tick relative-parity shifts showing Proposition 2 holds for arbitrary rectangles. Prospective **`EXP-020c`** (`H069a–c`, fresh `SeedSequence([20203, 44])`) uses the exact $L$ non-trivial line-momentum normalization and the post-relaxation `[L, 2L]` window (still spanning two full revival cycles of `margolus_gas` & `free_shift_null`) for a spotless `10/10` pass to promote Stage 4 `TIME: 1/4 -> 2/4`.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
