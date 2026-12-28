# Session 22 Technical Report — `EXP-007k`: `H = 192` `2c`-Wrap-Free & Full-Checkerboard-Parity Verification of the Kinematic 1-Cell Radiation-Channel Law

**Date**: 2026-12-24  
**Pre-Registration Commit**: `c71a0cc` (`experiments/EXP-007k/SPECIFICATION.md`, frozen strictly prior to code/results)  
**Runner**: `experiments/EXP-007k/run_exp007k.py` (`103.16 s <= 240 s`; results `0.1443 MB <= 15 MB`)  
**Unit Tests**: `tests/test_session22.py` (`3 passed`; full repository suite `118 passed`)  
**Independent Role 6 Audit**: [reports/negative_results/adversarial_review_session22.md](../negative_results/adversarial_review_session22.md)  
**Verdicts**: **`H046a [OBSERVED]`**, **`H046b [REFUTED]`** (strictly on pre-registered gate `g4`; all physical gates `g5/g6/g7` passed and independently reproduced). Stage 5 `OBJECTS` held at **`1/4`** (`11/28` total).

---

## 1. Experimental Protocol & Pre-Registered Remedies

`EXP-007k` tested all three Session 21 Role 6 remedies prospectively on fresh disjoint seeds (`SeedSequence([722, 22])`):

1. **True `2c`-Wrap-Free Torus (`H = 192`)**: Counter-propagating speed-$c$ Margolus bars colliding at `t* = 24` reach the antipode at `t = 24 + 192/2 = 120 > 96`, strictly eliminating antipodal component merges during `[56, 96]`.
2. **Exact-Size Bystanders (`Gate B0+`)**: `12` `Critters` odd-corner breathing `2×2` blocks evaluated natively on `192 × 192` (`23` `Conway Life` and `23` `HighLife` on `96 × 96`; `58` total).
3. **Full Checkerboard Diagonal Parity (`Conway Life` & `HighLife`)**: Diagonal impact offsets swept across both `(r + c) mod 2` parities via `transverse_shift(b) = ((b // 2 + (b & 1)) * perp_r, (b // 2) * perp_c)`, eliminating half-lattice parity skipping.
4. **Pre-Registered `r2d = 0` vs `r2d = 1` Head-On Kinematics**: Explicitly registered `c4comp_1_0_0_3` (`LUT[6] = 6, LUT[9] = 9`) as `0` head-on `180°` contacts (`>= 4` unique classes) and `c4comp_1_1_0_3` (`LUT[6] = 9, LUT[9] = 6`) as `>= 2` head-on dissociating classes (`>= 6` unique classes).

---

## 2. Quantitative Results (`results/EXP-007k/summary.json`)

### 2.1 Phase 1 Calibration (`H046a [OBSERVED]`)

| Check | Pre-Registered Criterion | Measured (`EXP-007k`) | Gate |
|---|---|---|---|
| Minimal-period templates (`g1`) | Exact `P_min = (4, 2, 2, 4, 4)` on fresh `SeedSequence([722, 22])` | `critters: 4 (33)`, `1_0_0_3: 2 (6)`, `1_1_0_3: 2 (4)`, `life: 4 (9)`, `highlife: 4 (3)` | **PASS** |
| Independent-source nulls (`g2`) | `0/120` raw & verified FPs (`30` WN `0.05` + `30` WN `0.15` + `60` fresh shuffles) | `raw = 0/120`, `vac = 0/120` | **PASS** |
| Exact-size bystanders (`g3`) | `58/58` (`12/12` Critters on `192×192`, `23/23` Life & `23/23` HighLife on `96×96`), `0` false contacts | `58/58` exact unperturbed, `0/58` false contacts | **PASS** |

### 2.2 Phase 2 Complete `192 × 192` Two-Body Scattering Census (`H046b [REFUTED]` on `g4`)

| Rule (`P_min`, 1-Cell Channel) | Unique Classes (`90°` / `180°`) | Head-On Ordered Contacts | Any-Soliton (`n/N`) | Exact 2-to-2 Pair (`n/N`) | Free 1-Cell Photons (`n/N`) | Max Mass Error | Zero-Trunc OK | Co-Primary Disagreements |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `critters` (`4`, Closed `0/4`) | **`9`** (`5` / `4`) | `7` | **`9/9` (100.0%)** | **`5/9` (55.6%)** | **`0/9` (0.0%)** | `0` | `True` | **`0`** |
| `c4comp_1_0_0_3` (`2`, Open `4/4`, `r2d=0`) | **`4`** (`4` / `0`) | **`0`** | `2/4` (50.0%) | **`0/4` (0.0%)** | **`4/4` (100.0%)** | `0` | `True` | **`0`** |
| `c4comp_1_1_0_3` (`2`, Open `4/4`, `r2d=1`) | **`6`** (`4` / `2`) | **`2`** | `2/6` (33.3%) | **`0/6` (0.0%)** | **`6/6` (100.0%)** | `0` | `True` | **`0`** |
| `conway_life` (`4`, Dissipative `0/4`) | **`71`** (`38` / `33`) | `52` | `2/71` (2.8%) | **`0/71` (0.0%)** | `0/71` (0.0%) | `133` | `True` | **`1`** *(row 412)* |
| `highlife` (`4`, Dissipative `0/4`) | **`71`** (`38` / `33`) | `52` | `2/71` (2.8%) | **`0/71` (0.0%)** | `0/71` (0.0%) | `110` | `True` | **`0`** |

- **All `3` physical gates passed**: `g5` (closed-channel `Critters`), `g6` (open-channel `100%` photon dissociation + exact `r2d = 0` head-on transparency vs `r2d = 1` dissociation), and `g7` (full checkerboard `71`-class parity on both `Conway Life` and `HighLife`).
- **Pre-registered gate `g4` failed (`1/844` sweep rows; `0/161` unique-class representatives; `4/5` rules at `0`)**.

---

## 3. Forensic Dissection of the Single Disagreement (`conway_life (90, 3, 1)`, Row `412`)

Standalone pure-NumPy replay by Role 6 (`adversarial_review_session22.md`) proved that `conway_life (90, 3, 1)` (row `412`, `fc = 15`) and its symmetry partner `(90, 1, 0)` (row `333`, `fc = 16`) evolve as **exact $D_4$-isomorphic trajectories shifted by `dt = 1` tick** (`Partner A[t] == D4(Partner B[t - 1])` verified bit-for-bit):

- The collision produces a methuselah (`max_mass_error = 91`) that detaches a newborn free glider **exactly `43` ticks after first contact**:
  - `(90, 1, 0)` (`fc = 16`): exact birth at `t_birth = 59` -> Classifier 1 even-tick start `t0 = 60 >= 56 + 4` -> `late_emitted_after_56 = 1`, `tracker_any_aligned = 0` (agrees with `full_orbit_any = 0`).
  - `(90, 3, 1)` (`fc = 15`): exact birth at `t_birth = 58` (verified absent at `t = 56, 57`) -> Classifier 1 picks it up at `t0 = 58`, which passes `56 <= t0 < 56 + 4` and `t0 + span = 94 >= 94`, returning `tracker_any_aligned = 1` while Classifier 2 strictly checks `[56..96]` and returns `full_orbit_any = 0`.
- **Root Cause & Exact Fix for `EXP-007l`**: Classifier 1 allowed `56 < t0 < 56 + P` solely for `Critters` gliders whose `t = 56` phase splits into `[1, 1, 2]`, without checking that the vacuum-backpropagated precursor actually existed and was isolated at `t = t_start`. Adding the exact `t = t_start` vacuum precursor check (plus evaluating colliding placements on a collision-relative `[t_c + 40, t_c + 80]` window and asserting intra-class $D_4$-invariance across all symmetry members) cleanly resolves both the boundary mismatch and intra-class `dt = 1` shift asymmetry.

---

## 4. Epistemic Accounting & Binding Role 6 Verdict

- **`H046a`**: **`[OBSERVED]`** (`3/3` gates passed and independently reproduced).
- **`H046b`**: **`[REFUTED]`** strictly on `g4` (`1/844` ordered placements); zero goalpost moving.
- **Stage 5 `OBJECTS`**: Held conservatively at **`1/4`** (`11/28` total), matching the exact `EXP-006c -> EXP-006d` precedent prior to prospective `EXP-007l`.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
