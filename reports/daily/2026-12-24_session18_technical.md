# Session 18 Technical Report — `EXP-007i`: Exhaustive 128-Rule $C_4$ Complement-Conserving Screen & Centered $D_4$+Exchange-Complete Two-Body Scattering Census

**Date**: 2026-12-24  
**Pre-Registration Commit**: `42d557a` (`experiments/EXP-007i/SPECIFICATION.md`)  
**Role 6 Adversarial Audit**: `reports/negative_results/adversarial_review_session18.md`  
**Figure**: `visualizations/figures/exp007i_complete_scattering_census.png`  
**Runtime / Storage**: `197.48 s` (`<= 240 s` budget) / `0.125 MB` (`<= 20 MB` budget)  
**Tests**: `106/106` passing (`tests/test_session18.py`: `3/3` + full suite).

---

## 1. Phase 1 — Exhaustive 128-Rule $C_4$ Complement-Conserving Census (`H042a [REFUTED]`)

- **Algebraic Verification**: All `128` tuples `(r1, r2d, r2e, r3) in Z_4 x Z_2 x Z_4 x Z_4` verified bijective, $C_4$-equivariant, and exact 2-step particle-conserving (`v(t) = t & 1`), partitioning into `48` exact `(chirality × time-reversal)` conjugacy classes.
- **Discovery Hits (`8` fresh shared droplets, `64×64`, `20×20` at `p = 0.35`, `160` ticks)**:
  - Exactly **`6/128`** rules (`3` conjugacy classes) emitted vacuum-verified composite solitons (`s in [2, 16]`):
    1. Class `0_0_0_2` (`D_4`-symmetric): `critters` `(0,0,0,2)` (`23` tracks in `8/8` droplets) and time-reverse `c4comp_2_0_0_0` (`19` tracks in `7/8` droplets), 4-cell `P = 4` glider (`v = 0.5`).
    2. Class `1_0_0_3` (chiral self-inverse): `c4comp_1_0_0_3` (`3` tracks in `3/8` droplets) and mirror `c4comp_3_0_0_1` (`5` tracks in `3/8` droplets), cooperatively bound `1×3` speed-$c$ bar soliton (`P_min = 2`, aliased to `P = 4, 8`).
    3. Class `1_1_0_3` (chiral self-inverse): `c4comp_1_1_0_3` (`4` tracks in `2/8` droplets) and mirror `c4comp_3_1_0_1` (`2` tracks in `1/8` droplets), same cooperatively bound `1×3` speed-$c$ bar (`P_min = 2`, aliased to `P = 4, 6, 8`).
- **Fresh Independent-Source Null Suite**: **`0/120`** raw & verified FPs (`0/30` white noise `p = 0.05`, `0/30` white noise `p = 0.15`, `0/60` independent-source frame shuffles across 20 fresh `critters`, 20 fresh `conway_life`, 20 fresh `highlife` trajectories; zero source reuse).
- **Held-Out Confirmation (`20` droplets vs `20` uniform controls)**:
  - `critters`: `2.35` (`19/20`) vs `0.00` (`MWU p_holm = 6.29e-8`).
  - `conway_life`: `1.60` (`11/20`) vs `0.00` (`MWU p_holm = 3.13e-4`; note Role 6 caught 2× double-counting from omitted intermediate-frame claiming, so distinct glider rate is `0.80` vs `0.00`, rank-order `p_holm` unchanged).
  - `highlife`: `0.50` (`4/20`) vs `0.10` (`1/20`, `MWU p_holm = 0.157 > 0.005`) -> **Gate 2 failed** (`H042a [REFUTED]`).
  - `c4comp_3_0_0_1` (`0.65` vs `0.15`, `p_holm = 0.093`) and `c4comp_1_1_0_3` (`0.10` vs `0.10`, `p_holm = 0.510`) also produce rare 3-cell bars in uniform soups.

---

## 2. Phase 2 — Centered, Boundary-Free, $D_4$+Exchange-Complete Two-Body Scattering (`H042b [REFUTED]`)

- **Gate B0+ Multi-Rule Bystander Immunity**: **`58/58`** exact unperturbed recoveries, `0/58` false contacts (`23/23` Conway Life, `23/23` HighLife, `12/12` Critters odd-corner stationary breathing `2×2` blocks).
- **Zero Sweep Truncation**: Every `(rule, angle, dl)` sweep (`24/24`) cleared `>= 3` zero-contact offsets on both boundaries (`left_margin = 5..11`, `right_margin = 6..12`; `0/48` off-path false contacts).
- **Standalone Pure-NumPy Role 6 Replay (`552/552` placements verified bit-for-bit, `0` mismatches)**:

| Rule | Family / Symmetry | Conservation (`max_err`) | Sweep / Ordered Contacts | Unique Symmetry Classes | Any Full Orbit | Exact 2-to-2 Pair | Dominant Physical Channels |
|---|---|---:|---:|---:|---:|---:|---|
| **`critters`** | Reversible $C_4$-comp ($D_4$) | Exact (`0`) | `84` / `16` | **`9`** | **`9/9` (`100.0%`)** | **`5/9` (`55.6%`)** | `4` shifted pairs, `1` exact recovery, `4` glider + stationary oscillator |
| **`c4comp_1_1_0_3`** | Reversible $C_4$-comp (chiral) | Exact (`0`) | `84` / `10` | **`6`** | **`2/6` (`33.3%`)** | **`0/6` (`0.0%`)** | `2` fragmentation (`3+3->3+1+1+1`), `4` dissociation (`3+3->6×1` photons) |
| **`conway_life`** | Dissipative `B3/S23` ($D_4$) | None (`133`) | `168` / `64` | **`45`** | **`1/45` (`2.2%`)** | **`0/45` (`0.0%`)** | `44` annihilation/trapping, `1` 2-to-1 recoil (`+2` late methuselah gliders at `t0=60,64`) |
| **`highlife`** | Dissipative `B36/S23` ($D_4$) | None (`110`) | `168` / `64` | **`45`** | **`1/45` (`2.2%`)** | **`0/45` (`0.0%`)** | `44` annihilation/trapping, `1` 2-to-1 recoil |

- **Role 6 Non-Triviality & Mechanism Verification for `c4comp_1_1_0_3`**:
  - Strongly nonlinear (`144/256` $\mathbb{F}_2^4$-affine violations; 1-bit flip inside a `16×16` droplet spreads Hamming damage `1 -> 15 -> 71 -> 121 -> 171` by `t = 80`).
  - Its `1×3` bar soliton is cooperatively bound (neither `1×2` half survives alone), yet single isolated 1-cell particles propagate ballistically at speed $c = 1$. Consequently, colliding bars evaporate into free 1-cell photons (`0/6` pairs; Role 6 also verified `0/8` pairs on `c4comp_1_0_0_3`), whereas Critters' closed 1-cell channel forces elastic pair (`5/9`) or bound-oscillator (`4/9`) outcomes.
- **Role 6 Classifier Disagreement Forensics (`3` Conway Life placements = `2` unique classes)**:
  - `(90, 1, 0)` and mirror pair `(180, 1, 2)/(180, 3, -2)` form expanding methuselah clouds (`mass -> 81–101`) emitting genuine secondary gliders at `t0 = 60` and `t0 = 64` (captured by `L_min = 32` tracker on `[56, 96]`, absent at `t = 56` in the `[56, 96]` full-orbit verifier). On those exact 3 ICs, `HighLife` diverges via `B6` at `t = 20, 24, 25` and emits no glider in `[56, 64]`.
- **Stage Ledger Decision**: Both `H042a` and `H042b` are recorded **`[REFUTED]`**; **`OBJECTS` stays `1/4`** (`10/28` total) pending detector cleanup (`intermediate-frame claiming` + minimal-period enforcement).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
