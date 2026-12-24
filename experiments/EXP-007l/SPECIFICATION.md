# EXP-007l Specification — Precursor-Guarded, Collision-Relative Certification of the Kinematic 1-Cell Radiation-Channel Law (Stage 5 `OBJECTS` `1/4 -> 2/4` Prospective Test)

**Status**: PRE-REGISTERED (Frozen strictly before code or results; Golden Library Rule #1)  
**Date**: 2026-12-24  
**Session**: 23  
**Primary RQs**: `RQ05` (Emergent persistent objects & identity under interaction), `RQ11` (Discrete spacetime substrate physics)  
**Hypotheses**: `H047a` (Calibration, minimal-period templates, `0/120` independent-source nulls, `58/58` exact-size bystanders), `H047b` (Complete `192 × 192` precursor-guarded, collision-relative kinematic 1-cell radiation-channel law with `0` co-primary disagreements across ALL `900` placements and `0` intra-class $D_4$-invariance breaks)  
**Fresh Disjoint Seed Stream**: `np.random.SeedSequence([723, 22])` (strictly disjoint from all prior `EXP-007` suites)

---

## 1. Scientific Motivation & Direct Remedies from Session 22 Role 6 Audit

In Session 22 (`EXP-007k`), all three physical gates (`g5/g6/g7`) passed 100% on the `192 × 192` `2c`-wrap-free torus with full checkerboard diagonal parity (`Critters`: `9/9` any, `5/9` exact pairs, `0/9` photons, `0` disagreements; `c4comp_1_0_0_3`: `4/4` photons, `0` head-on via `r2d = 0`, `0` disagreements; `c4comp_1_1_0_3`: `6/6` photons, `2` head-on via `r2d = 1`, `0` disagreements; `Conway Life` & `HighLife`: exact `71` unique classes each, `0/71` exact pairs, `2/71` any). However, pre-registered gate `g4` failed strictly on **1/844 ordered sweep placements** (`conway_life (90, 3, 1)`, row `412`), and Role 6 (`reports/negative_results/adversarial_review_session22.md`) held `OBJECTS` at `1/4` while identifying three exact, prospective remedies:

1. **Exact Vacuum Precursor & Trailing-Orbit Guard in Classifier 1**:
   - Classifier 1 discovers candidate composite solitons blindly from the `step = 2` connected-component tracker (zero orbit library).
   - Whenever a verified vacuum track `(mask, r0, c0, P, dr, dc)` starts at `t_start < t0 < t_start + P` (necessary for `Critters` gliders whose `t_start` phase splits into disconnected `[1, 1, 2]` components), Classifier 1 MUST verify that its exact forward-evolved vacuum precursor `S(t) = S(t + P) - (dr, dc) (mod H)` is present and 1-cell Moore-halo isolated on `fg_tr[t]` for **every** tick `t in [t_start .. t0 - 1]` (and symmetrically for trailing ticks `t in [t_last + 1 .. t_end]` via forward vacuum evolution from `t0`).
   - This works identically for reversible and irreversible rules, preserves 100% of split-phase `Critters` gliders, and rejects 100% of newborn methuselah gliders (`t_birth > t_start`).
2. **Collision-Relative Evaluation Window `[t_start, t_end]` & Strict Intra-Class $D_4$-Invariance**:
   - Every colliding placement (`true_contact == 1`, first contact tick `fc in [1, 48]`) is evaluated on a collision-relative `40`-tick window:
     - Non-Margolus Moore rules (`conway_life`, `highlife`): `t_start = fc + 40`, `t_end = fc + 80` (preserving exact `dt = 1` shift symmetry between $D_4$-equivalent placements such as `fc = 15` vs `fc = 16`, with tracker stepping `range(t_start, t_end + 1, 2)` without snapping odd `t_start`).
     - Margolus rules (`critters`, `c4comp_1_0_0_3`, `c4comp_1_1_0_3`): `t_start = fc + 40 + (fc & 1)`, `t_end = t_start + 40` (strictly even so Margolus vacuum parity matches; `D_4`-equivalent Margolus collisions already share `fc mod 2` via `canonical_unordered_collision_key`, and `t_end <= 108 < t_antipode = fc + 96` on `192 × 192`).
   - Non-contact sweep rows (`true_contact == 0`) and `off_path` control rows use `[t_start, t_end] = [56, 96]`.
   - Total simulation length `T_SIM = 144` ticks on `192 × 192`.
   - **Hard Intra-Class Invariance Assertion**: All members of every unique unordered $D_4$+exchange symmetry class MUST agree on `tracker_any_aligned`, `tracker_pair_aligned`, `full_orbit_any`, `full_orbit_pair`, `has_free_1cell_photons`, and `channel` (`0` intra-class discrepancies allowed).
3. **Actual Dual-Classifier Execution on All `off_path` Control Rows**:
   - Execute BOTH Classifier 1 (with precursor guard) and Classifier 2 directly on all `56` `off_path` control placements (zero hardcoded `1` flags), requiring `exact_late_superposition == 1`, `tracker_any_aligned == 1`, `tracker_pair_aligned == 1`, `full_orbit_any == 1`, `full_orbit_pair == 1`, and `0` disagreements across ALL `900` placements (`844` sweep + `56` off-path).

---

## 2. Pre-Registered Hypotheses & Pass/Fail Gates

### `H047a` — Fresh-Seed Calibration, Minimal-Period Templates, Null Immunity & Exact-Size Bystanders
Passes if and only if ALL three gates hold simultaneously on fresh `SeedSequence([723, 22])`:
- **`H047a_g1_minimal_period_templates`**: All 5 rules discover templates at their exact minimal period (`critters: 4`, `c4comp_1_0_0_3: 2`, `c4comp_1_1_0_3: 2`, `conway_life: 4`, `highlife: 4`) from 12 shared fresh `64 × 64` droplets (`20 × 20`, `p = 0.35`).
- **`H047a_g2_zero_null_fp`**: Strictly **`0/120`** raw and verified false positives across 30 IID white-noise (`p = 0.05`), 30 IID white-noise (`p = 0.15`), and 60 zero-reuse independent-source frame-shuffled droplet histories (12 per rule).
- **`H047a_g3_exact_size_bystanders`**: **`58/58`** Gate B0+ bystander immunity (`23/23` `Conway Life` on `96 × 96`, `23/23` `HighLife` on `96 × 96`, and `12/12` `Critters` odd-corner breathing `2×2` blocks natively on `192 × 192`), with `0/58` false contacts.

### `H047b` — Complete `192 × 192` Precursor-Guarded, Collision-Relative Kinematic 1-Cell Radiation-Channel Law
Passes if and only if ALL four gates hold simultaneously:
- **`H047b_g4_zero_trunc_disagree_and_invariance`**:
  - Zero sweep-boundary truncation across all `(rule, angle, dl)` sweeps (`all_zero_truncation_ok == True` for all 5 rules);
  - `off_path_false_contacts == 0` and all `56/56` `off_path` controls verified `exact_late_superposition == 1`, `tracker_pair_aligned == 1`, `full_orbit_pair == 1` by actual classifier execution;
  - **`classifier_disagreements == 0`** across ALL `5/5` rules (covering BOTH all sweep rows AND all `off_path` rows!);
  - **`intra_class_disagreements == 0`** across ALL `5/5` rules (exact $D_4$+exchange invariance of both classifiers!).
- **`H047b_g5_closed_1cell_critters`**:
  - `critters` certified `is_1cell_ballistic == False` (`0/4` parities);
  - `n_unique_classes == 9`, `unique_photon_rate == 0.0` (`0/9`), `unique_any_rate >= 0.90`, `unique_pair_rate >= 0.50`, `max_mass_error == 0`.
- **`H047b_g6_open_1cell_and_r2d_transparency`**:
  - Both `c4comp_1_0_0_3` (`r2d = 0`, `LUT[6] = 6`) and `c4comp_1_1_0_3` (`r2d = 1`, `LUT[6] = 9`) certified `is_1cell_ballistic == True` (`4/4` parities);
  - `c4comp_1_0_0_3`: `n_unique_classes >= 4`, `head_on_ordered_contacts == 0` (exact `r2d = 0` transparency), `unique_photon_rate == 1.0`, `unique_pair_rate == 0.0`, `max_mass_error == 0`;
  - `c4comp_1_1_0_3`: `n_unique_classes >= 6`, `n_unique_180 >= 2` (exact `r2d = 1` head-on dissociation), `unique_photon_rate == 1.0`, `unique_pair_rate == 0.0`, `max_mass_error == 0`.
- **`H047b_g7_dissipative_full_parity`**:
  - Both `conway_life` and `highlife` certified `is_1cell_ballistic == False` (`0/4` parities);
  - Full checkerboard diagonal sweep recovers `n_unique_classes == 71` (`38` `90°` + `33` `180°`) for BOTH rules;
  - `unique_pair_rate == 0.0` (`0/71`), `unique_any_rate <= 0.08`, and `unique_photon_rate == 0.0` (`0/71`) for BOTH rules.

---

## 3. Scope, Budget & Stage-5 Promotion Criterion

- **Compute Budget**: `<= 240 s` total CPU runtime (`OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`), `<= 15 MB` generated outputs.
- **Stage 5 `OBJECTS` Promotion Criterion**: Passing **BOTH `H047a` and `H047b`** cleanly (`0` total disagreements across all `900` placements, `0` intra-class discrepancies) and surviving independent Role 6 standalone pure-NumPy audit promotes Stage 5 **`OBJECTS` from `1/4 -> 2/4`** (`11/28 -> 12/28`, **hard-capped at `2/4`** because all substrates are supplied periodic 2D lattices rather than emergent coordinate-free graphs).
