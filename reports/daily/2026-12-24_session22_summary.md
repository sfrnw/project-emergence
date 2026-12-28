# Session 22 Accessible Summary — `EXP-007k`: `H = 192` `2c`-Wrap-Free & Full-Parity Kinematic Radiation Law (100% Physical Confirmation, 1 Life Boundary Disagreement)

**Date**: 2026-12-24  
**Experiment**: `EXP-007k` (`H046a [OBSERVED]`, `H046b [REFUTED]` strictly on `g4`)  
**Evidence Ledger**: **`11/28`** (Stage 5 `OBJECTS` held at **`1/4`** by binding Role 6 ruling; zero goalpost moving)  
**Independent Review**: [adversarial_review_session22.md](../negative_results/adversarial_review_session22.md)  
**Technical Report**: [2026-12-24_session22_technical.md](2026-12-24_session22_technical.md)

---

## Plain-Language Takeaway

Session 22 resolved **all three geometric and board-size defects** diagnosed in Session 21 (`EXP-007j`) on a fresh disjoint seed stream (`SeedSequence([722, 22])`) and an enlarged **`192 × 192`** torus:

1. **Zero `2c` Antipodal Torus Re-Encounter**: Enlarging the board from `128 × 128` to `192 × 192` pushed counter-propagating speed-$c$ bar re-encounters from `t = 86–88` cleanly out to `t = 118–120 > 96`. Classifier disagreements dropped from **`8` -> `0`** on `c4comp_1_0_0_3` and from **`6` -> `0`** on `c4comp_1_1_0_3`, recovering full unbounded-domain photon counts (`[3, 3, 6, 6]` and `[3, 3, 6, 6, 6, 6]`).
2. **Complete Phase-Invariant Checkerboard Sweep**: Sweeping both `(r + c) mod 2` checkerboard parities for diagonal Moore gliders recovered the exact complete **`71` unique $D_4$+exchange symmetry classes** (`38` at `90°` + `33` at `180°`) for **both** `Conway Life` and `HighLife` (`0/71` exact pairs, `2/71 = 2.82%` single-glider survival, `0/71` 1-cell photons).
3. **100% Confirmation of the Kinematic 1-Cell Radiation-Channel Law & `r2d` Transparency**:
   - **Closed 1-cell channel (`Critters`)**: `9` unique classes, **`0/9` (0%)** free 1-cell photons, **`9/9` (100%)** any-soliton survival, **`5/9` (55.6%)** exact 2-to-2 elastic pairs (`0` disagreements).
   - **Open 1-cell channel, `r2d = 0` (`c4comp_1_0_0_3`, `LUT[6]=6`)**: `4` unique `90°` classes, strictly **`0` head-on `180°` contacts** (head-on transparency), **`4/4` (100%)** 1-cell photon emission, **`0/4` (0%)** exact pairs (`0` disagreements).
   - **Open 1-cell channel, `r2d = 1` (`c4comp_1_1_0_3`, `LUT[6]=9`)**: `6` unique classes (**`2` head-on dissociating classes**), **`6/6` (100%)** 1-cell photon emission, **`0/6` (0%)** exact pairs (`0` disagreements).
   - **Calibration (`H046a [OBSERVED]`)**: `5/5` minimal-period templates (`4, 2, 2, 4, 4`), **`0/120`** independent-source null FPs, and **`58/58`** exact-size Gate B0+ bystanders (including `12/12` `Critters` directly on `192 × 192`).

## Why `H046b` Is Strictly `[REFUTED]` and `OBJECTS` Stays `1/4`

Out of **`844`** ordered sweep placements across all 5 rules (`0/161` disagreements on unique-class representatives; `4/5` rules at `0` disagreements), **exactly `1` placement** (`conway_life (90, 3, 1)`, row `412`) triggered a disagreement between Classifier 1 (`tracker_any_aligned = 1`) and Classifier 2 (`full_orbit_any = 0`), failing pre-registered gate `g4` (`0` total disagreements).

Independent Role 6 pure-NumPy forensic replay proved the exact cause: `(90, 3, 1)` (`first_contact_tick = 15`) and its $D_4$-isomorphic partner `(90, 1, 0)` (`first_contact_tick = 16`) produce a Conway Life methuselah that detaches a newborn glider **43 ticks after contact** — at `t_birth = 58` vs `t_birth = 59`. Classifier 1's phase window `56 <= t0 < 56 + P` (intended solely for `Critters` gliders whose `t = 56` phase splits into `[1, 1, 2]`) accepted the newborn `t = 58` methuselah glider without verifying that its vacuum-backpropagated precursor actually existed at `t = 56`. Under Golden Library discipline, `H046b` is recorded strictly as **`[REFUTED]`** and Stage 5 `OBJECTS` remains **`1/4`** (`11/28`) pending prospective `EXP-007l` with the exact `t = t_start` vacuum precursor guard and collision-relative windowing.

![EXP-007k Complete Radiation Law](../../visualizations/figures/exp007k_complete_radiation_law.png)

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
