# Session 21 Summary — Kinematic 1-Cell Radiation-Channel Mechanism & Wrap-Free Scattering Forensics (`EXP-007j`)

**Date**: 2026-12-24  
**Credited Evidence Ledger**: `11/28` (unchanged; `Metric 3/4, Space 2/4, Locality 2/4, Time 1/4, Objects 1/4, Scale 2/4, Reality 0/4`)  
**Automated Verification**: `115/115` pytest tests passed; `21` independent Role 6 reviews completed.

## Key Outcomes

1. **Minimal-Period Single-Count Detector & Null/Bystander Suite Passed 100% (`H045a [OBSERVED]`)**:
   - Restored intermediate-frame claiming (`1×` exact Moore glider counting) and strict minimal-period (`P_min`) enforcement across all 5 rules (`critters: P=4`, `c4comp_1_0_0_3: P=2`, `c4comp_1_1_0_3: P=2`, `conway_life: P=4`, `highlife: P=4`) on fresh disjoint `SeedSequence([721, 22])`.
   - Passed **`0/120`** fresh independent-source null FPs (`0/60` white noise + `0/60` zero-reuse shuffles across all 5 rules) and **`58/58`** multi-rule bystander immunity (`23/23` Life, `23/23` HighLife, `12/12` Critters; note Critters bystanders ran on `96×96` via `sim7i`).

2. **100% Physical Radiation-Channel Separation Verified, Yet Three Sharp Geometry Forensics Caught (`H045b [REFUTED]`)**:
   - Standalone pure-NumPy Role 6 replay verified the **kinematic 1-cell radiation-channel separation with zero exceptions**:
     - **Closed 1-cell channel (`critters`, `0/4` ballistic parities)**: `0/9` (`0%`) free 1-cell photons, `9/9` (`100%`) any outgoing soliton, **`5/9` (`55.6%`) exact 2-to-2 elastic pairs**, `0` disagreements, `max_mass_error = 0`.
     - **Open 1-cell channel (`c4comp_1_0_0_3` & `c4comp_1_1_0_3`, `4/4` ballistic parities)**: **`4/4` (`100%`)** and **`6/6` (`100%`)** of colliding classes emit free 1-cell ballistic photons, **`0/4` & `0/6` (`0%`) exact pairs**, `max_mass_error = 0`.
     - **Dissipative (`conway_life` & `highlife`)**: `1/37` (`2.7%`) and `1/45` (`2.2%`) full-orbit survival, **`0%` exact pairs**, `0` disagreements, `max_mass_error = 133 / 110`.
   - **Three forensic discoveries by Role 6 explaining why `H045b` missed `g4`, `g6`, and `g7`**:
     1. **`2c` Antipodal Torus Re-Encounter (`g4`, `disagree = 8` & `6`)**: Counter-propagating speed-$c$ bars have closing speed `2c = 2` cells/tick and re-meet on the antipode of the `128×128` torus at `t = 86–88` inside `[56, 96]` (eliminated cleanly at `H = 192`).
     2. **Half-Lattice Diagonal Sweep Parity (`g7`, Life `37` vs HighLife `45`)**: Stepping `b * (±1, ±1)` shifts `r + c` only by even increments, skipping half of diagonal collisions; sweeping both `(r + c)` parities gives the exact phase-invariant count **`71` classes (`38` `90°` + `33` `180°`)**!
     3. **Genuine `r2d = 0` Head-On Transparency (`g6`, `c4comp_1_0_0_3 = 4` vs `c4comp_1_1_0_3 = 6`)**: In `c4comp_1_0_0_3`, `LUT[6] = 6` (`r2d = 0`) makes every `180°` head-on crossing exact zero-interaction pass-through (`0` head-on contacts vs `2` in `r2d = 1` `c4comp_1_1_0_3`).
   - **Stage 5 `OBJECTS` held at `1/4` (`11/28` total)** pending the clean `H = 192` + full-checkerboard-parity confirmation in Session 22 (`EXP-007k`).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
