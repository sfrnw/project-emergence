# EXP-007j Specification — Pre-Registered Test of the Kinematic 1-Cell Radiation-Channel Mechanism & Minimal-Period Soliton Scattering (`H045a` / `H045b`)

**Status**: PRE-REGISTERED (Frozen in Git prior to experiment code and execution)  
**Date**: 2026-12-24  
**Session**: Session 21 (Stage 5 `OBJECTS`, currently `1/4`; Credited Evidence Ledger `11/28`)  
**Governing Rules**: `AGENTS.md` (including Golden Library Mathematical & Verification Discipline) and Session 18 Role 6 Audit (`reports/negative_results/adversarial_review_session18.md`).

---

## 1. Scientific Motivation & Exact Session 18 Defects Repaired

Session 18 (`EXP-007i`) exhaustively screened all `128` $C_4$-equivariant complement-conserving reversible 2×2 Margolus rules, discovering `6` soliton-emitting rules across `3` conjugacy classes (`0_0_0_2` Critters plus chiral self-inverse classes `1_0_0_3` and `1_1_0_3`), and refuted the naive hypothesis that microscopic reversibility + 2-step mass conservation alone suffice for elastic two-body pair survival (`c4comp_1_1_0_3`: `0/6` exact pairs vs. `Critters`: `5/9` exact pairs). Independent Role 6 analysis (`adversarial_review_session18.md`) uncovered both the underlying physical mechanism — **kinematic closure vs. opening of the 1-cell ballistic photon radiation channel** — and three specific detector/assay bugs to fix before a clean prospective confirmation:

1. **Intermediate-frame claiming restored**: Restores intermediate-frame node claiming in `detect_composite_solitons` so `P = 4` `Conway Life` and `HighLife` gliders are counted exactly `1×` (never `2×` across even phases).
2. **Strict minimal period (`P_min`) enforcement**: `verify_vacuum_soliton` rejects any candidate period `P` when a strictly smaller even divisor `P' < P` (`P % P' == 0`) already satisfies exact vacuum self-propagation, eliminating `P_min = 2` bar aliasing onto `P = 4, 6, 8` and bringing **all three** reversible $C_4$-comp conjugacy classes (`critters`, `c4comp_1_0_0_3`, `c4comp_1_1_0_3`) into the scattering census uniformly at their true minimal periods (`P_min = 4, 2, 2`).
3. **Aligned late-window co-primary classifiers & `128 × 128` wrap-free torus**: Both the minimal-period tracker and the decoupled tracker-free full-orbit verifier evaluate the exact same unbroken `[56, 96]` late window (`41` ticks starting at `t = 56`, while late-emitted `t0 > 56` methuselah gliders are logged separately as a diagnostic). Expanding the scattering board from `96 × 96` to **`128 × 128`** guarantees zero periodic torus self-wrap even for speed-$c$ (`1` cell/tick) solitons and 1-cell ballistic photons over `96` ticks!

---

## 2. Five-Rule Panel & Programmatic 1-Cell Channel Certification

All `5` rules are evaluated prospectively with fresh disjoint seeds `np.random.SeedSequence([721, 22])` (strictly disjoint from Sessions 17–18 and from the preliminary `[721, 21]` minimal-period feasibility check that confirmed speed-$c$ `P_min = 2` bars on `64×64` droplets require `n_intervals = 8` consecutive periods = `16` ticks rather than `16` periods = `32` ticks due to background 1-cell photon encounters):

1. **`critters`** (`(0,0,0,2)`, $D_4$-symmetric reversible $C_4$-comp, exact 2-step mass conservation, `P_min = 4` 4-cell glider).
2. **`c4comp_1_0_0_3`** (`(1,0,0,3)`, chiral reversible $C_4$-comp, exact 2-step mass conservation, `P_min = 2` cooperatively bound `1×3` bar, speed $c = 1$).
3. **`c4comp_1_1_0_3`** (`(1,1,0,3)`, chiral reversible $C_4$-comp, exact 2-step mass conservation, `P_min = 2` cooperatively bound `1×3` bar, speed $c = 1$).
4. **`conway_life`** (`B3/S23`, dissipative Moore benchmark, `P_min = 4` 5-cell glider).
5. **`highlife`** (`B36/S23`, dissipative Moore benchmark, `P_min = 4` 5-cell glider).

### Programmatic 1-Cell Kinematic Channel Test (`certify_1cell_ballistic_channel`)
Place a single isolated foreground cell (`size = 1`) on a `32 × 32` torus at each of the `4` block parities `(r % 2, c % 2) in {0, 1}^2` at `t = 0` and evolve `16` ticks. A rule has `is_1cell_ballistic == True` iff at least one parity produces a strictly translating isolated 1-cell particle (`(dr, dc) != (0, 0)` with `fg[2m] == roll(fg[0], (m*dr, m*dc))` for `m = 1..8`).

### Free 1-Cell Ballistic Photon Detector (`detect_free_1cell_photons`)
On a scattering trajectory `fg_trial[56:97]` (`128 × 128`), extract isolated 1-cell (`size = 1`) foreground components at `t = 56` and certify every isolated 1-cell that translates cleanly with constant nonzero velocity `(dr, dc) != (0, 0)` (`max(|dr|, |dc|) <= 2`) across every even tick `t = 56, 58, ..., 96` (`20` consecutive intervals = `40` ticks) while remaining isolated from all other foreground cells! Record `n_free_1cell_photons` and `has_free_1cell_photons = int(n_free_1cell_photons >= 1)`.

---

## 3. Experimental Protocol

### Phase 1 — Clean Minimal-Period Detector Validation, Fresh `0/120` Nulls & `58/58` Bystanders
1. **Single-Count & Minimal-Period Template Discovery**: Run `12` fresh localized droplets (`64 × 64`, `20 × 20` at `p = 0.35`, `160` ticks) per rule using the repaired minimal-period single-count detector with period-matched minimum span `min_span(P) = 16` ticks (`8` consecutive periods = `16` cells travel) for `P = 2` and `32` ticks (`8` consecutive periods) for `P >= 4` (applied identically across all `120` nulls!) to harvest each rule's most frequent vacuum-verified composite soliton `M*` at its exact minimal period `P_min` (`t0 % 2 == 0`).
2. **Fresh Independent-Source Null Suite (`120` nulls, zero source reuse)**:
   - `30` iid Bernoulli white noise at `p = 0.05` (`64 × 64`, `180` ticks).
   - `30` iid Bernoulli white noise at `p = 0.15` (`64 × 64`, `180` ticks).
   - `60` independent-source frame-shuffled nulls (`12` fresh droplets per each of the `5` rules, each source used **once** with even frames randomly permuted in time).
3. **Multi-Rule Bystander Immunity (`Gate B0+`)**:
   - `Conway Life`: all `23` Session-11 inert `2×2` block placements (`96 × 96`, `48` ticks).
   - `HighLife`: all `23` Session-11 inert `2×2` block placements (`96 × 96`, `48` ticks).
   - `Critters`: `12` inert odd-corner stationary breathing-`2×2`-block placements near the late path (`128 × 128`, `96` ticks).

### Phase 2 — Centered, Wrap-Free (`128 × 128`), Zero-Truncation Symmetry-Complete Scattering Census
Evaluated on **all `5` rules** (`critters`, `c4comp_1_0_0_3`, `c4comp_1_1_0_3`, `conway_life`, `highlife`) using each rule's prospectively discovered Phase-1 template `M*`:
- **Board & Windows**: `128 × 128` periodic torus, target collision tick `t* = 24`, early contact window `t in [1, 48]`, late survival window `t in [56, 96]` (evolved to `T = 120` for stationary oscillator confirmation).
- **Centered Placement & Complete Phase / Longitudinal-Parity Enumeration**:
  - Center Soliton A so its center-of-mass hits `(64, 64)` at `t* = 24`; rotate by `angle in {90°, 180°}` and enumerate all distinct relative phases/longitudinal collision parities:
    - For `P_min = 4` `critters` (`step = 2`): `dl in {0, 1}` (advancing B by `2*dl` ticks, covering both even phases of `P = 4`).
    - For `P_min = 2` speed-$c$ Margolus rules (`c4comp_1_0_0_3`, `c4comp_1_1_0_3`, `step = 2`): `dl in {0, 1}` applied as a relative longitudinal offset of `2*dl` cells along B's velocity vector after centering at `t* = 24`, covering both distinct head-on closing parities (`0 mod 4` and `2 mod 4`).
    - For `P_min = 4` Moore rules (`conway_life`, `highlife`, `step = 1`): `dl in {0, 1, 2, 3}` (advancing B by `dl` ticks, covering all 4 glider phases).
  - Sweep transverse offset `b` symmetrically (`B_max` starting at `10`, expanding up to `16` until `>= 3` consecutive zero-contact margins on both ends), plus `2` `off_path` controls (`b = +-28`) per `(rule, angle, dl)`.
- **Aligned Co-Primary Classifiers (`[56, 96]`, exact unbroken late-window criterion)**:
  - **Classifier 1 (Aligned Minimal-Period Tracker)**: Detect vacuum-verified composite solitons (`s in [2, 16]`) starting within the first period (`56 <= t0 < 56 + P_min`) and persisting through the end of the late window (`t0 + span_ticks >= 96 - (P_min - 2)`), accommodating Critters' alternating connected/disconnected `P = 4` phase while excluding late-emitted `t0 >= 56 + P_min` methuselah gliders (logged separately in `late_emitted_after_56`).
  - **Classifier 2 (Decoupled Full-Orbit Verifier)**: Exact support match on all 41 ticks `t = 56..96`, plus exact pair partition check, stationary periodic residual check through `t = 120`, and free 1-cell ballistic photon detection (`detect_free_1cell_photons`).
- **Exact Unordered $D_4$/$C_4$ + Particle-Exchange Deduplication**: Canonical key on last pre-contact frame `t_pre = first_contact_tick - 1` modulo full rule symmetry (`D_4` for `critters`/`conway_life`/`highlife`, `C_4` for chiral `c4comp_*`), valid translations, vacuum polarity, and particle exchange `A <-> B`, with hard assertion that symmetry duplicates share identical physical outcomes!

---

## 4. Pre-Registered Acceptance & Falsification Criteria

### `H045a` (Clean Minimal-Period Single-Count Detector, Fresh `0/120` Nulls & `58/58` Bystanders)
**PASSES iff ALL hold**:
1. **Exact Single-Count & Minimal-Period Certification**: All `5` rules yield their expected `P_min` template in Phase 1 (`critters: P=4`, `c4comp_1_0_0_3: P=2`, `c4comp_1_1_0_3: P=2`, `conway_life: P=4`, `highlife: P=4`), and isolated canonical gliders count strictly `1` (verified in unit tests and Phase 2 off-path controls).
2. **Exact `0/120` Null False Positives**: `0/60` white noise + `0/60` fresh independent-source frame shuffles (raw and verified).
3. **Multi-Rule Bystander Immunity (`Gate B0+`)**: `0/23` false contacts & `23/23` intact recoveries on `conway_life`, `0/23` & `23/23` on `highlife`, and `0/12` & `12/12` on `critters` (`58/58`).

### `H045b` (Quantitative Kinematic 1-Cell Radiation-Channel Mechanism Across All 5 Rules)
**PASSES iff `H045a` passes AND ALL hold**:
1. **Zero Truncation & Exact Co-Primary Agreement**: Every `(rule, angle, dl)` clears `>= 3` zero-contact margins on both ends (`0` off-path false contacts) AND **`0` classifier disagreements** between Classifier 1 and Classifier 2 across all `5` rules.
2. **Closed 1-Cell Channel (`critters`)**: `is_1cell_ballistic == False`, `max_mass_error == 0`, `>= 8` unique $D_4$+exchange classes, **`0%`** free-1-cell photon emission, **`>= 90%`** any-soliton survival, AND **`>= 50%`** exact 2-to-2 elastic pair survival.
3. **Open 1-Cell Channel (`c4comp_1_0_0_3` AND `c4comp_1_1_0_3`)**: `is_1cell_ballistic == True`, `max_mass_error == 0`, `>= 6` unique $C_4$+exchange classes each, **`>= 80%`** of unique colliding classes emit free 1-cell ballistic photons, AND **`<= 10%`** exact 2-to-2 elastic pair survival in BOTH rules.
4. **Dissipative Benchmarks (`conway_life` AND `highlife`)**: `max_mass_error > 0`, `>= 40` unique $D_4$+exchange classes each, **`<= 5%`** `[56..96]` full-orbit survival, AND **`0%`** exact 2-to-2 elastic pair survival in BOTH rules.

**Stage Promotion Policy**: Passing `H045a` and `H045b` prospectively AND surviving independent Session 21 Role 6 standalone pure-NumPy replay constitutes the exact evidence gate to review Stage 5 `OBJECTS` for promotion from **`1/4 -> 2/4`** (`found` + `held`, hard-capped at `2/4` on supplied periodic lattices!).

---

## 5. Budgets & Deliverables
- Compute budget: `<= 180 s` wall-clock on single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`).
- Storage budget: `<= 15 MB` under `results/EXP-007j/`.
- Artifacts: `experiments/EXP-007j/run_exp007j.py`, `results/EXP-007j/{phase1_templates.json,phase1_nulls.csv,phase1_bystanders.csv,phase2_assignments.csv,phase2_unique_classes.csv,summary.json,provenance.json}`, `src/emergence/visualize_session21.py` -> `visualizations/figures/exp007j_radiation_channel_law.png`, and `tests/test_session21.py`.
