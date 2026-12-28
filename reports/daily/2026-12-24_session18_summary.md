# Session 18 Summary — Exhaustive $C_4$ Complement-Conserving Census, Reversible Counterexample (`c4comp_1_1_0_3`), and Centered Two-Body Scattering

**Date**: 2026-12-24  
**Credited Evidence Ledger**: `10/28` (unchanged; `Metric 3/4, Space 2/4, Locality 2/4, Time 1/4, Objects 1/4, Scale 1/4, Reality 0/4`)  
**Automated Verification**: `106/106` pytest tests passed; `18` independent Role 6 reviews completed.

## Key Scientific Discoveries

1. **Exhaustive 128-Rule $C_4$ Complement-Conserving Census (`EXP-007i`, `H042a [REFUTED]`)**:
   - Enumerated all **`128`** $C_4$-equivariant complement-conserving ($k \mapsto 4-k$) reversible 2×2 Margolus bijections (`48` chirality $\times$ time-reversal conjugacy classes) on `8` fresh shared localized droplets (`64 × 64`, `160` ticks).
   - Exactly **`6/128`** rules across **`3` conjugacy classes** spontaneously emitted vacuum-verified composite solitons: the `Critters` class (`(0,0,0,2)` and its time-reverse `(2,0,0,0)`) plus **two newly discovered chiral self-inverse reversible classes**, **`1_0_0_3`** and **`1_1_0_3`** (supporting a cooperatively bound `1×3` speed-$c$ composite bar soliton with minimal period `P_min = 2`).
   - Fresh independent-source null calibration achieved **`0/120`** false positives (`0/60` iid white noise + `0/60` independent-source frame shuffles, zero source reuse).
   - Why `H042a` failed Gate 2: `HighLife` occasionally emits gliders in uniform equilibrium controls (`0.10`, Holm `p = 0.157`), and Role 6 also caught an omitted intermediate-frame claiming loop that 2×-counted `Life`/`HighLife` Phase-1 gliders.

2. **Reversible Mass-Conserving Counterexample Refutes Naive Reversibility Law (`H042b [REFUTED]`)**:
   - **Multi-Rule Bystander Immunity (`Gate B0+`)**: **`58/58`** (`23/23` Conway Life + `23/23` HighLife + `12/12` Critters odd-corner breathing blocks; `0` false contacts).
   - **Zero Sweep Truncation**: All `24` centered `(rule, angle, dl)` sweeps achieved `5–12` consecutive zero-contact margins on both boundaries (`0/48` off-path false contacts), independently replayed bit-for-bit across all `552` placements by Role 6's standalone pure-NumPy steppers.
   - **Complete Unique Symmetry-Class Scattering Census**:
     - **`Critters` (`(0,0,0,2)`, $D_4$-symmetric, closed 1-cell ballistic channel)**: `9/9` (`100.0%`) any outgoing orbit, **`5/9` (`55.6%`) exact 2-to-2 elastic pairs** (`4` shifted + `1` exact unperturbed recovery), `4/9` clean 1-glider + stationary 4-cell periodic oscillator captures, `0` mass error.
     - **`c4comp_1_1_0_3` (`(1,1,0,3)`, strongly nonlinear chiral reversible, `0` mass error, OPEN 1-cell light-speed radiation channel)**: only **`2/6` (`33.3%`)** single-orbit survival (`3+3 -> 3+1+1+1` fragmentation) and **`0/6` (`0.0%`) exact 2-to-2 pairs** (`4/6` complete dissociation `3+3 -> 6×1` into free 1-cell photons; Role 6 also checked `c4comp_1_0_0_3` -> `0/8` exact pairs).
     - **`Conway Life` & `HighLife` (dissipative, all 4 phases `dl = 0..3`)**: `45` unique $D_4$+exchange classes each, **`1/45` (`2.2%`)** full-orbit survival, **`0/45` (`0.0%`)** exact pairs (`max_mass_error = 133 / 110`).
   - **Physical Mechanism Uncovered**: Microscopic reversibility + exact 2-step mass conservation are **necessary** for `max_mass_error == 0`, but **NOT sufficient** for elastic 2-to-2 composite soliton survival. When the 1-cell ballistic radiation channel is open (`c4comp_1_1_0_3`, `c4comp_1_0_0_3`), colliding composites evaporate into free 1-cell photons; when it is kinematically closed (`Critters`), two-body collisions are forced into elastic pairs (`5/9`) or clean bound oscillators (`4/9`).
   - **Decoupled Comparator Catch**: The `3` Conway Life disagreements (`2` unique classes) revealed expanding methuselah clouds (`mass -> 81–101`) genuinely emitting late secondary gliders at `t0 = 60, 64` (absent at `t = 56`), validating Golden Library Rule #4.
   - **`OBJECTS` remains `1/4` (`10/28` total)** per Role 6's conservative audit.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
