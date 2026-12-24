# EXP-007k Specification — `H = 192` `2c`-Wrap-Free & Full-Checkerboard-Parity Confirmation of the Kinematic 1-Cell Radiation-Channel Law (`H046a` / `H046b`)

**Status**: PRE-REGISTERED (Frozen in Git prior to experiment code and execution)  
**Date**: 2026-12-24  
**Session**: Session 22 (Stage 5 `OBJECTS`, currently `1/4`; Credited Evidence Ledger `11/28`)  
**Governing Rules**: `AGENTS.md` (including Golden Library Mathematical & Verification Discipline) and Session 21 Role 6 Blueprint (`reports/negative_results/adversarial_review_session21.md`).

---

## 1. Scientific Motivation & Exact Session 21 Defects Resolved

Session 21 (`EXP-007j`) passed `H045a` cleanly (`0/120` independent-source null FPs, `58/58` multi-rule bystanders, exact minimal-period `1×` templates across all 5 rules) and confirmed 100% physical separation by the 1-cell radiation channel, but failed three `H045b` sub-gates for three exact reasons diagnosed by Role 6 (`adversarial_review_session21.md`):
1. **`2c` antipodal torus re-encounter on `128 × 128`**: Counter-propagating speed-$c$ bars have closing speed `2c = 2` cells/tick and re-met at the antipode at `t = 86–88` inside `[56, 96]` (`14` classifier disagreements and photon under-counting). **`EXP-007k` uses `H = W = 192`**, pushing antipodal re-encounter to `t = 24 + 96 = 120 > 96`, mathematically guaranteeing a **`2c`-wrap-free `[56, 96]` window** (`0` disagreements) AND exact `192 × 192` Critters bystander board parity!
2. **Half-lattice diagonal checkerboard parity bug**: Stepping `b * (±1, ±1)` moved `r + c` strictly by even increments (`±2`), missing half of diagonal Moore glider–glider geometries (`37` vs `45` instead of the exact phase-invariant `71`). **`EXP-007k` sweeps BOTH `(r + c) mod 2` checkerboard parities** via `shift(b) = ((b // 2 + (b & 1)) * perp_r, (b // 2) * perp_c)`, recovering the complete phase-invariant collision set (`71` classes)!
3. **Genuine `r2d = 0` head-on transparency physics**: Exhaustive standalone proof showed `c4comp_1_0_0_3` (`r2d = 0`, `LUT[6] = 6` identity) has strictly `0` head-on `180°` contacts (`4` total classes) whereas `c4comp_1_1_0_3` (`r2d = 1`, `LUT[6] = 9`) has `2` head-on dissociating classes (`6` total classes). **`EXP-007k` pre-registers this exact `r2d = 0` vs `r2d = 1` head-on contrast** directly as an explicit testable prediction!

---

## 2. Five-Rule Panel, Seeds & Exact Protocol

All randomness uses completely fresh disjoint seeds `np.random.SeedSequence([722, 22])` (zero reuse of Sessions 17, 18, or 21 seeds).

### Five Tested Rules
1. **`critters`** (`(0,0,0,2)`, reversible $C_4$-comp, $D_4$-symmetric, **closed 1-cell channel `0/4`**, `P_min = 4`).
2. **`c4comp_1_0_0_3`** (`(1,0,0,3)`, reversible $C_4$-comp, chiral, **open 1-cell channel `4/4`**, **`r2d = 0` head-on transparent**, `P_min = 2`).
3. **`c4comp_1_1_0_3`** (`(1,1,0,3)`, reversible $C_4$-comp, chiral, **open 1-cell channel `4/4`**, **`r2d = 1` head-on dissociating**, `P_min = 2`).
4. **`conway_life`** (`B3/S23`, dissipative Moore, closed 1-cell channel, `P_min = 4`).
5. **`highlife`** (`B36/S23`, dissipative Moore, closed 1-cell channel, `P_min = 4`).

### Phase 1 — Fresh Minimal-Period Discovery, `0/120` Nulls & Exact-Size `58/58` Bystanders
1. **Minimal-Period Single-Count Template Discovery**: `12` fresh localized droplets (`64 × 64`, `20 × 20` at `p = 0.35`, `160` ticks) per rule using the frozen `EXP-007j` minimal-period single-count detector (`8`-period minimum span: `16` ticks for `P = 2`, `32` ticks for `P >= 4`).
2. **Fresh Independent-Source Null Suite (`120` nulls, zero source reuse)**: `30` white noise `p = 0.05` + `30` white noise `p = 0.15` + `60` independent-source frame shuffles (`12` fresh trajectories per rule, each used once).
3. **Exact-Size Multi-Rule Bystander Immunity (`Gate B0+`)**:
   - `Conway Life`: all `23` Session-11 inert `2×2` block bystanders on `96 × 96` (`48` ticks).
   - `HighLife`: all `23` Session-11 inert `2×2` block bystanders on `96 × 96` (`48` ticks).
   - `Critters`: `12` inert odd-corner stationary breathing-`2×2`-block bystanders directly on **`192 × 192`** (`96` ticks, matching Phase 2 board size!).

### Phase 2 — `192 × 192` `2c`-Wrap-Free & Full-Checkerboard-Parity Scattering Census
- **Board & Windows**: **`192 × 192`** periodic torus, target crossing tick `t* = 24`, early contact window `t in [1, 48]`, unbroken late survival window `t in [56, 96]` (evolved to `T = 120` for stationary periodic residual verification).
- **Centered Placement & Transverse Sweep**:
  - Center Soliton A so its center-of-mass hits `(96, 96)` at `t* = 24`; rotate by `angle in {90°, 180°}` and enumerate all relative phases / longitudinal parities (`dl in {0, 1}` for Margolus rules; `dl in {0, 1, 2, 3}` for Moore rules).
  - For axial rules (`dr_a == 0` or `dc_a == 0`): shift `b * step * (perp_r, perp_c)` with `B_max` starting at `10` (expanding up to `16` until `>= 3` zero-contact margins on both ends; `off_path` at `b = +-32`).
  - For diagonal Moore rules (`|dr_a| = |dc_a| = 1`): **full checkerboard parity shift** `((b // 2 + (b & 1)) * perp_r, (b // 2) * perp_c)` with `B_max` starting at `18` (expanding up to `26` until `>= 4` zero-contact margins on both ends; `off_path` at `b = +-48`).
- **Co-Primary Aligned Classifiers (`[56, 96]`) & Exact Unordered Symmetry Deduplication**:
  - Classifier 1 (aligned minimal-period single-count tracker) AND Classifier 2 (decoupled tracker-free full-orbit verifier + free 1-cell ballistic photon counter + stationary residual check) MUST achieve **`0` disagreements across ALL `5/5` rules**.
  - Unordered $D_4$/$C_4$ + particle-exchange canonicalization on `t_pre = first_contact_tick - 1` with hard invariance assertions.

---

## 3. Pre-Registered Acceptance & Falsification Criteria

### `H046a` (Clean Minimal-Period Single-Count Detector, Fresh `0/120` Nulls & Exact-Size `58/58` Bystanders)
**PASSES iff ALL hold**:
1. Exact minimal periods on all 5 rules (`critters: 4`, `c4comp_1_0_0_3: 2`, `c4comp_1_1_0_3: 2`, `conway_life: 4`, `highlife: 4`).
2. Exact **`0/120`** raw and verified FPs across all 120 fresh independent-source nulls.
3. Exact **`58/58`** Gate B0+ bystander immunity (`23/23` Life, `23/23` HighLife, `12/12` Critters on `192 × 192`; `0` false contacts).

### `H046b` (`2c`-Wrap-Free, Full-Parity Confirmation of the Kinematic 1-Cell Radiation-Channel & `r2d` Transparency Law)
**PASSES iff `H046a` passes AND ALL hold**:
1. **Zero Truncation & Exact `0/5`-Rule Co-Primary Agreement**: Every `(rule, angle, dl)` clears its zero-contact boundary margin (`>= 3` axial, `>= 4` diagonal), `0` off-path false contacts, AND **`0` classifier disagreements across ALL `5/5` rules** (`0` total disagreements!).
2. **Closed 1-Cell Channel (`critters`)**: `is_1cell_ballistic == False`, `max_mass_error == 0`, `>= 8` (`9`) unique classes, **`0%`** free 1-cell photon emission, **`>= 90%`** any-soliton survival, AND **`>= 50%`** exact 2-to-2 elastic pair survival.
3. **Open 1-Cell Channel (`c4comp_1_0_0_3` [`r2d = 0`] AND `c4comp_1_1_0_3` [`r2d = 1`])**:
   - Both certified `is_1cell_ballistic == True` (`4/4` parities) and `max_mass_error == 0`.
   - `c4comp_1_0_0_3` (`r2d = 0`): `>= 4` unique classes, **`0` head-on `180°` contacts** (confirming exact `LUT[6]=6` transparency!), **`100%`** free 1-cell photon emission, and **`0%`** exact 2-to-2 pairs.
   - `c4comp_1_1_0_3` (`r2d = 1`): `>= 6` unique classes, **`>= 2` head-on `180°` dissociating classes** (`LUT[6]=9`), **`100%`** free 1-cell photon emission, and **`0%`** exact 2-to-2 pairs.
4. **Dissipative Full-Parity Benchmarks (`conway_life` AND `highlife`)**:
   - `max_mass_error > 0`, **`>= 65` unique phase-invariant classes each** (full checkerboard parity!), **`<= 5%`** `[56..96]` full-orbit survival, **`0%`** exact 2-to-2 pairs, and **`0%`** 1-cell photons in BOTH rules.

**Stage Promotion Policy**: Passing BOTH `H046a` and `H046b` with `0` total disagreements across all 5 rules AND surviving independent Session 22 Role 6 standalone pure-NumPy replay satisfies Check 2 (`held`) to promote Stage 5 **`OBJECTS` from `1/4 -> 2/4`** (`11/28 -> 12/28`, **hard-capped at `2/4`** on supplied periodic lattices!).

---

## 4. Budgets & Deliverables
- Compute budget: `<= 240 s` single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`).
- Storage budget: `<= 15 MB` under `results/EXP-007k/`.
- Artifacts: `experiments/EXP-007k/run_exp007k.py`, `results/EXP-007k/{phase1_templates.json,phase1_nulls.csv,phase1_bystanders.csv,phase2_assignments.csv,phase2_unique_classes.csv,summary.json,provenance.json}`, `src/emergence/visualize_session22.py` -> `visualizations/figures/exp007k_complete_radiation_law.png`, and `tests/test_session22.py`.
