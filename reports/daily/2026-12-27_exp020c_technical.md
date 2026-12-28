# EXP-020c Technical Report — Post-Relaxation `[L, 2L]` Prospective Certification of Non-Cartesian Thermalization, Exact $L$ Line Momenta & `L = 192` Butterfly Cones

**Date**: 2026-12-27  
**Pre-Registration Commit**: `82bdb0c` (`experiments/EXP-020c/SPECIFICATION.md`)  
**Code, Verifier & Tests Commit**: `4a16466` (`experiments/EXP-020c/run_exp020c.py`, `reports/verification/check_020c.py`, `tests/test_exp020c.py`, `src/emergence/visualize_exp020c.py`)  
**Runtime & Size**: `11.57 s <= 180 s`; `0.167 MB <= 15 MB`; `9/9` EXP-020 series unit tests passed  
**Independent Verification**: `reports/verification/check_020c.py` (`max_reagg_err = 0.0`, `max_replay_entropy_error = 7.77e-16`) + full standalone pure-NumPy Role 6 audit (`reports/negative_results/adversarial_review_exp020c.md`, `max_reagg = 1.11e-16`, `90` full trial replays bit-matched)  
**Verdicts**: **`H069a [OBSERVED]`**, **`H069b [OBSERVED]`**, **`H069c [OBSERVED]`** (`10/10` gates passed); `mathematics/proofs/margolus_gas_line_invariants.md` final **`[DERIVED]`** sign-off; **Stage 4 `TIME` promoted `1/4 -> 2/4`** (`13/28`, hard-capped at `2/4` on supplied periodic 2D lattices).

---

## 1. Non-Cartesian Disk `[L, 2L]` Thermalization, Exact $L$ Line Momenta & Echo (`L = 96`, 16 Fresh Seeds)

| Rule | `max|dP|` | `L1_L` (`L` lines) | Vac. Max | $\overline{\Delta S_{\min,+,[96,192]}}$ | $\overline{\Delta S_{\min,-,[96,192]}}$ | $T$-Sym. Imb. | Echo `T=120` $\overline{H_{\mathrm{echo}}}$ | Echo `T=120` $\overline{\Delta S_{\mathrm{echo}}}$ | Echo `T=120` $\overline{f_{\mathrm{out}}}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `critters` | `14` | `3.32` | `0` | `+0.2062` | `+0.2084` | `0.0036` | `0.2298` | `+0.2589` | `0.4717` |
| `c4comp_1_1_0_3` | `17` | `3.49` | `0` | `+0.3507` | `+0.3485` | `0.0030` | `0.2879` | `+0.3715` | `0.6545` |
| `c4comp_1_0_0_3` | `14` | `3.38` | `0` | `+0.3139` | `+0.3138` | `0.0005` | `0.2538` | `+0.3214` | `0.5471` |
| `margolus_gas` | **`0`** | **`0.00`** | `0` | `+0.0211` | `+0.0211` | `0.0009` | `0.0955` | `+0.0213` | `0.0708` |
| `free_shift_null` | **`0`** | **`0.00`** | `0` | `0.0000` | `0.0000` | `0.0000` | `0.0001` (`1 bit`) | `+0.0004` | `0.0005` |

Across all 4 `(L, T)` cells `(64,80), (64,96), (96,120), (96,144)`, all 3 thermalizers exceed `margolus_gas` by **`12.17×–21.11×`** on $\overline{\Delta S_{\mathrm{echo}}}$ and **`6.66×–10.37×`** on $\overline{f_{\mathrm{out}}}$ (trial-level `AUROC = 1.0000` at `(96, 120)`), with `0/480` reversal errors and `max|dS_exact| = 0.0`.

---

## 2. Wrap-Free `L = 192, T = 80` Asymptotic Classical OTOC (12 Fresh Seeds)

- **`p = 0.50`**:
  - `critters`: $v_B[40,80] = 0.9838$, $R^2_{\sqrt{M}} = 0.99996$, $\alpha_{[40,80]} = 2.1341$, $\overline{M}(80) = 10023.8$.
  - `c4comp_1_1_0_3`: $v_B[40,80] = 0.8702$, $R^2_{\sqrt{M}} = 0.99992$, $\overline{M}(80) = 7358.8$.
  - `c4comp_1_0_0_3`: $v_B[40,80] = 0.5655$, $R^2_{\sqrt{M}} = 0.99961$, $\overline{M}(80) = 3002.6$ (`r2d=1 / r2d=0`: `2.451×` mass, `1.539×` $v_B$, `P = 1.0000`).
  - `margolus_gas`: $v_B[40,80] = 0.9613$, $R^2_{\sqrt{M}} = 0.99964$, $\overline{M}(80) = 6707.0$.
  - `free_shift_null`: $M(t) \equiv 1$ (`24/24` runs, $v_B = 0.0000$).
- **`p = 0.20`**: `c4comp_1_1_0_3` beats `c4comp_1_0_0_3` by `1.957×` on $\overline{M}(80)$ and `1.175×` on $v_B[40,80]$ (`P = 1.0000` under independent fresh-seed 10,000-resample bootstrap). Zero superluminal violations (`0/120`).

---

## 3. Scope, Hard Cap & Epistemic Sign-Off

Per binding Role 6 ruling (`reports/negative_results/adversarial_review_exp020c.md`), Stage 4 **`TIME`** advances **`1/4 -> 2/4`** (`13/28` overall) and is **hard-capped at `2/4`** because all five rules operate on supplied periodic 2D Margolus lattices rather than emergent coordinate-free graphs (matching Session 20's `SCALE -> 2/4` and Session 23's `OBJECTS -> 2/4` rubric boundaries). Breaking the `2/4` cap requires demonstrating emergent causal cones and thermodynamic irreversibility on a coordinate-free emergent graph substrate (`EXP-022`).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
