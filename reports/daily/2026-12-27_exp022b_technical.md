# EXP-022 & EXP-022b Technical Report — Unified Coordinate-Free Metric Recovery, Double Critical Crossover & Bijective Geodesic Light Cones on Archived `EXP-017` Surfaces

**Date**: 2026-12-27  
**Pre-Registration & Code Commits**: `EXP-022` (`155327b` -> `ea99a32` -> archived `b168d90`, `H070a/b/c [REFUTED]`); `EXP-022b` (`295d8df` -> `f1d0666`, `9.48 s`, `0.099 MB`, `4/4` unit tests passed)  
**Independent Verification**: `reports/verification/check_022b.py` (`max_reagg_err = 0.0`, `15/15` 3D wave frames bit-verified) + full standalone Role 6 audit (`reports/negative_results/adversarial_review_exp022b.md`, exact $2^8$ $K_{4,4}$ detailed balance check, independent PCG64 Wolff replays, exact FP distance autopsy)  
**Verdicts**: **`H071b [OBSERVED]`**, **`H071a [REFUTED]`** (strictly on `g1`), **`H071c [REFUTED]`** (strictly on `g6`). Stage 7 `REALITY` stays **`0/4`**, `SCALE` and `TIME` remain hard-capped at **`2/4`** (`13/28` overall).

---

## 1. Quantitative Results (`results/EXP-022b/summary.json`)

### 1.1 Part A — Repaired Blind Metric Recovery (`H071a [REFUTED]` on `g1`, `g2 = PASS`)

| Group & Size | `n` | Mean `F1` | Mean `rho_S` | Blind $\overline{d}(\hat{G})$ `[95% CI]` |
|---|---:|---:|---:|---:|
| `surface_36` / `rrg4_36` | `24 / 24` | `0.9968` / `0.9937` | `0.9866` / `0.9803` | `2.964 [2.933, 3.001]` vs `2.714 [2.696, 2.732]` |
| `surface_48` / `rrg4_48` / `chain_48` | `23 / 23 / 15` | `0.9922` / `0.9953` / `0.9952` | **`0.9591*`** / `0.9844` / `0.9674` | `3.364 [3.329, 3.400]` vs `2.984` vs `3.802` |
| `surface_64` / `rrg4_64` | `9 / 9` | `0.9957` / `0.9970` | `0.9794` / `0.9852` | `3.988 [3.898, 4.105]` vs `3.257 [3.234, 3.278]` |
| `surface_80` / `rrg4_80` | `3 / 3` | `0.9969` / `0.9938` | `0.9689` / `0.9727` | `4.731 [4.190, 5.316]` vs `3.427 [3.361, 3.468]` |

*\*Role 6 forensic autopsy confirmed `0` false negatives across `133/133` graphs (`100%` recall) and disproved 4-cycle bias (`12/59` FPs at `d=2, cn>=2`; `38/59` at `d>=3`), proving the true cause is lag-1 Bartlett autocorrelation under-correction on `thin = 2` Wolff chains (`r1 = 0.57–0.78`, `r2 = 0.451` -> null `SD(z) = 1.18–1.26`, `~60%` FWER across all topologies, immediately resolved by `thin >= 8` or multi-lag HAC).*

### 1.2 Part B — Double Critical Crossover Without a Supplied Lattice (`H071b [OBSERVED]`, `2/2` Gates)

All `236/236` Wolff chains cleared first-zero Sokal $T_{\mathrm{eff}}(|m|) \ge 100$ (`min = 4743.8`), with exact $2^8$ $K_{4,4}$ detailed balance and independent PCG64 replays verified by Role 6:

| Size `N` | $\beta_c^{\text{RRG-4}}$ Surf `U4` / RRG `U4` | $\beta_c^{2D}$ Surf `U4` / RRG `U4` | $\beta_c^{2D}$ Surf $\chi_{\mathrm{conn}}$ / RRG $\chi_{\mathrm{conn}}$ (Ratio) |
|---:|---:|---:|---:|
| `36` | `0.4136` vs `0.4367` | `0.6138` vs `0.6218` | `0.730` vs `0.615` (`1.19×`) |
| `48` | `0.3680` vs `0.4144` | `0.6099` vs `0.6282` | `0.998` vs `0.676` (`1.48×`) |
| `64` | `0.3122` vs `0.3960` | `0.6060` vs `0.6365` | `1.369` vs `0.677` (`2.02×`) |
| `80` | `0.2689` vs `0.3884` | `0.5920` vs `0.6427` | `2.004` vs `0.635` (**`3.16×`**) |

### 1.3 Part C — Coordinate-Free Bijective Bipartite Automaton (`H071c [REFUTED]` on `g6`, `g5` & `g7` Passed)

- **`0/2,128` reversal bit errors** (`F^{-40}F^{+40}`, `F^{+40}F^{-40}`, exact echo rewind), **`0/2,128` geodesic light-cone violations**, `0.0` exact-rewind exterior density vs `0.499–0.518` 1-bit perturbed echo exterior density (`H_echo = 0.482–0.497`).
- **`4/4` `t_25` arrival clauses passed with zero overlap**: `N = 48` `RRG 5.174 [4.984, 5.383] < Surface 5.734 [5.590, 5.886] < Chain 6.458 [6.171, 6.754]`; `N = 64` `5.778 < 6.938`; `N = 80` `max(RRG) 6.250 < min(Surface) 7.375` (`mean 5.938 vs 7.896`). Failed `g6` strictly on early `f_dmg(t = 3)` overlap at `N = 64, 80`.
- All `15/15` frames and `160/160` edges of both `N = 80` graphs in `results/EXP-022/causal_wave_3d_data.json` verified bit-for-bit.

---

## 2. Binding Conservative Rulings & Next Frontier (`EXP-024`)

Per Role 6 (`reports/negative_results/adversarial_review_exp022b.md`), Stage 7 `REALITY` remains **`0/4`** and Stages `SCALE`/`TIME` remain hard-capped at **`2/4`** (`13/28` overall) because `EXP-022/b` tests separate dynamical probes on frozen `EXP-017` graphs whose local two-square/degree-4/bipartition constraints were imposed inputs. The next highest-information-gain frontier (**`EXP-024`**) directly attacks **single-rule co-evolving spin-graph dynamics** without imposed degree-4, bipartition, or two-square constraints.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
