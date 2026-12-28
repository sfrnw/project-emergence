# Session 21 Technical Report — `EXP-007j`: Kinematic 1-Cell Radiation-Channel Mechanism & Minimal-Period Soliton Scattering

**Date**: 2026-12-24  
**Pre-Registration Commits**: `053fffc`, `659416b`, `99c60b1` (`experiments/EXP-007j/SPECIFICATION.md`)  
**Role 6 Adversarial Audit**: `reports/negative_results/adversarial_review_session21.md`  
**Figure**: `visualizations/figures/exp007j_radiation_channel_law.png`  
**Runtime / Storage**: `82.89 s` (`<= 180 s` budget) / `0.101 MB` (`<= 15 MB` budget)  
**Tests**: `115/115` passing (`tests/test_session21.py`: `3/3` + full suite).

---

## 1. Phase 1 Results (`H045a [OBSERVED]`)

- **Minimal-Period Single-Count Detection (`8`-period span: `16` ticks for `P = 2`, `32` ticks for `P >= 4`, fresh `SeedSequence([721, 22])`)**:
  - `critters`: `P_min = 4`, `size = 4`, `(2, 0)`, `25` tracks in 12 droplets; `is_1cell_ballistic = False (0/4)`.
  - `c4comp_1_0_0_3`: `P_min = 2`, `size = 3`, `(2, 0)`, `2` tracks; `is_1cell_ballistic = True (4/4)`.
  - `c4comp_1_1_0_3`: `P_min = 2`, `size = 3`, `(0, 2)`, `3` tracks; `is_1cell_ballistic = True (4/4)`.
  - `conway_life`: `P_min = 4`, `size = 5`, `(1, -1)`, `3` tracks (`1×` exact count); `is_1cell_ballistic = False (0/4)`.
  - `highlife`: `P_min = 4`, `size = 5`, `(-1, 1)`, `3` tracks (`1×` exact count); `is_1cell_ballistic = False (0/4)`.
- **Independent-Source Nulls**: **`0/120`** raw & verified FPs (`0/30` white noise `p = 0.05`, `0/30` white noise `p = 0.15`, `0/60` independent-source shuffles across all 5 rules, zero source reuse).
- **Multi-Rule Bystander Immunity (`Gate B0+`)**: **`58/58`** exact unperturbed recoveries, `0/58` false contacts (`23/23` Life, `23/23` HighLife, `12/12` Critters; note Critters ran on `96×96` via `sim7i` rather than `128×128`).

---

## 2. Phase 2 Scattering Census (`128 × 128`) & Role 6 Forensic Findings (`H045b [REFUTED]`)

| Rule | 1-Cell Channel | $P_{\min}$ | `max_err` | Unique Classes | Any Full Orbit | Exact 2-to-2 Pair | Free 1-Cell Photons | Disagreements |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **`critters`** | Closed (`0/4`) | `4` | `0` | `9` | **`9/9` (`100.0%`)** | **`5/9` (`55.6%`)** | **`0/9` (`0.0%`)** | `0` |
| **`c4comp_1_0_0_3`** | Open (`4/4`) | `2` | `0` | `4` | `2/4` (`50.0%`) | **`0/4` (`0.0%`)** | **`4/4` (`100.0%`)** | `8` (`2c` wrap) |
| **`c4comp_1_1_0_3`** | Open (`4/4`) | `2` | `0` | `6` | `2/6` (`33.3%`) | **`0/6` (`0.0%`)** | **`6/6` (`100.0%`)** | `6` (`2c` wrap) |
| **`conway_life`** | Closed (`0/4`) | `4` | `133` | `37` | `1/37` (`2.7%`) | **`0/37` (`0.0%`)** | `0/37` (`0.0%`) | `0` |
| **`highlife`** | Closed (`0/4`) | `4` | `110` | `45` | `1/45` (`2.2%`) | **`0/45` (`0.0%`)** | `0/45` (`0.0%`) | `0` |

### Exact Root Causes Diagnosed by Independent Role 6 Standalone Replay
1. **`g4` (`disagree = 8` & `6` on `c4comp_*`) — `2c` Antipodal Torus Re-Encounter**: Counter-propagating speed-$c$ bars (`angle = 180`, `true_contact = 0`, `exact_late_superposition = 1`) have relative closing speed `2c = 2` cells/tick and re-encounter at the antipode of `128 × 128` at `t = 86, 88` inside `[56, 96]`, momentarily merging components for 1 even frame. Standalone verification confirms `H >= 160` (`H = 192` for Session 22 `EXP-007k`) eliminates all `14` antipodal merges (`0` disagreements) and recovers all `6/6` true dissociation photons cleanly!
2. **`g7` (`conway_life = 37` vs `highlife = 45`) — Half-Lattice Diagonal Checkerboard Parity**: Stepping `b * (±1, ±1)` shifts `r + c` strictly by even increments (`±2`), missing half of diagonal Moore glider–glider geometries and making the count depend on the harvested glider phase (`37` vs `45`). Sweeping both `(r + c) mod 2` parities recovers the exact phase-invariant complete count: **`71` classes (`38` `90°` + `33` `180°`)**!
3. **`g6` (`c4comp_1_0_0_3 = 4` vs `c4comp_1_1_0_3 = 6`) — Genuine `r2d = 0` Head-On Transparency**: Exhaustive standalone `180°` sweep proves `c4comp_1_0_0_3` has strictly `0` head-on contacts because every shared crossing block has `raw_code = 6` (`k = 2` diagonal), where `r2d = 0` acts as identity (`LUT[6] = 6`), whereas `r2d = 1` in `c4comp_1_1_0_3` swaps diagonals (`LUT[6] = 9`), generating the `2` head-on dissociating classes (`4 + 2 = 6`).

---

## 3. Verdicts & Next Action
- **`H045a`**: **`[OBSERVED]`**; **`H045b`**: **`[REFUTED]`**; Stage 5 **`OBJECTS` held at `1/4`** (`11/28` total).
- **Session 22 (`EXP-007k`)**: Execute Role 6's exact blueprint (`H = 192` `2c`-wrap-free torus, full checkerboard parity sweep for diagonal Moore gliders recovering all `71` phase-invariant classes, and pre-registered `r2d = 0` transparency vs `r2d = 1` dissociation) to settle Stage 5 `OBJECTS` (`1/4 -> 2/4`, hard-capped at `2/4` on supplied lattices).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
