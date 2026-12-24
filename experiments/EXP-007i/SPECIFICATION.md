# EXP-007i Specification — Exhaustive $C_4$ Complement-Conserving Soliton Screen & Centered, $D_4$+Exchange-Complete Two-Body Scattering Census (`H042a` / `H042b`)

**Status**: PRE-REGISTERED (Frozen in Git prior to experiment code and execution)  
**Date**: 2026-12-24  
**Session**: Session 18 (Stage 5 `OBJECTS`, currently `1/4`; Credited Evidence Ledger `10/28`)  
**Governing Rules**: `AGENTS.md` (including Golden Library Mathematical & Verification Discipline) and Session 17 Role 6 Design Requirements (`reports/negative_results/adversarial_review_session17.md`).

---

## 1. Scientific Motivation & Exact Gap Closed

Session 17 (`EXP-007h`) established three verified facts and left one critical open gap:
1. Across all `128` $C_4$-equivariant strictly mass-conserving ($k \mapsto k$) 2×2 Margolus rules, `0/128` emitted 8-connected composite solitons on the 4-droplet screen (`H041a [REFUTED]`).
2. After repairing a phase-dependent claiming bug in the soliton detector, `Critters` (which lies in the *complement-conserving* $k \mapsto 4-k$ $C_4$-equivariant family) provisionally showed stark two-body soliton survival compared to `Conway Life`.
3. Independent Role 6 review (`adversarial_review_session17.md`) held `OBJECTS` at `1/4` (`H041b` provisional) because: (i) the repair was post hoc, (ii) ordered deduplication missed unordered $D_4$ + particle-exchange duplicates (`16 -> 9` Critters, `27 -> 19` Life), (iii) off-center placement truncated Life's `90°` sweep at `b = -5` (missing 4 contacts at `b = -6, -7`), and (iv) a deterministic single-rule sweep lacks exchangeability for Fisher's exact test.

`EXP-007i` resolves **every** Session 17 Role 6 blocker prospectively with zero data pooling from Session 17:
- **Phase 1 (`H042a`)**: Exhaustively screens all **`128` $C_4$-equivariant complement-conserving ($k \mapsto 4-k$) reversible 2×2 Margolus rules** — the exact symmetry universe containing `Critters` — alongside two dissipative benchmarks (`Conway Life B3/S23`, `HighLife B36/S23`) and `120` fresh independent-source null trajectories (`60` iid white noise + `60` independent-source frame shuffles, zero source reuse). Discovered rules are grouped modulo exact **chiral reflection + time-reversal conjugacy** so mirror or inverse copies of `Critters` are never miscounted as novel rules.
- **Phase 2 (`H042b`)**: Executes a **prospectively frozen, centered, boundary-free, $D_4$+exchange-complete deterministic two-body scattering census** with **two decoupled co-primary classifiers** (the frozen repaired verify-before-claim tracker AND an independent tracker-free full-orbit verifier) plus multi-rule bystander immunity across `Critters`, any non-conjugate newly discovered $C_4$ complement-conserving composite-soliton rule (up to 2), `Conway Life`, and `HighLife`.

---

## 2. Exact Mathematical Rule Space (128 $C_4$ Complement-Conserving Bijections)

For a 2×2 Margolus block $(a, b, d, e) \in \{0,1\}^4$ encoded as `(a<<3)|(b<<2)|(d<<1)|e` with $90^\circ$ clockwise rotation $R_{90}(a,b,d,e) = (d,a,e,b)$ and bitwise complement $\bar{c} = 15 \oplus c$ (which commutes with $R_{90}$):
- $k = 0 \mapsto k = 4$: `0 -> 15` (`1` map).
- $k = 4 \mapsto k = 0$: `15 -> 0` (`1` map).
- $k = 1 \mapsto k = 3$: $c \mapsto R_{90}^{r_1}(\bar{c})$ for $r_1 \in \{0,1,2,3\}$ (`4` maps).
- $k = 2 \mapsto k = 2$: diagonal orbit `{9, 6}` mapped by $R_{90}^{r_{2d}}$ ($r_{2d} \in \{0,1\}$); edge orbit `{12, 5, 3, 10}` mapped by $R_{90}^{r_{2e}}$ ($r_{2e} \in \{0,1,2,3\}$) (`8` maps).
- $k = 3 \mapsto k = 1$: $c \mapsto R_{90}^{r_3}(\bar{c})$ for $r_3 \in \{0,1,2,3\}$ (`4` maps).

The tuple `(r1, r2d, r2e, r3)` exhaustively enumerates all **$4 \times 2 \times 4 \times 4 = 128$** $C_4$-equivariant complement-conserving bijective 2×2 Margolus rules. Every rule is verified by assertion to be a bijection, $C_4$-equivariant, exact 1-step invertible, and exact 2-step particle-number conserving (`v(t) = t & 1` alternating vacuum).
- `Critters` is `(r1=0, r2d=0, r2e=0, r3=2)`.
- **Symmetry conjugacy group** on the 128-rule space:
  - Spatial reflection (chirality): `(r1, r2d, r2e, r3) <-> (-r1 mod 4, r2d, -r2e mod 4, -r3 mod 4)`.
  - Time reversal (exact inverse LUT): `(r1, r2d, r2e, r3) <-> (-r3 mod 4, r2d, -r2e mod 4, -r1 mod 4)`.
  - Two rules in the same orbit under chirality $\times$ time-reversal belong to the same **conjugacy class** (e.g., `(0,0,0,2)` and `(2,0,0,0)` form the 2-element `Critters` class).

Dissipative benchmarks:
- **`conway_life`** (`B3/S23`, Moore neighborhood, static vacuum `0`).
- **`highlife`** (`B36/S23`, Moore neighborhood, static vacuum `0`).

---

## 3. Experimental Protocol & Seed Discipline

All randomness uses fresh disjoint `np.random.SeedSequence([718, ...])` streams (strictly disjoint from Session 17 `[717, ...]`; ZERO data pooling from Session 17).

### Phase 1 — Exhaustive 128-Rule $C_4$ Complement-Conserving Discovery & Fresh Null Suite
1. **130-Rule Droplet Screen (`128` $C_4$ complement-conserving + `conway_life` + `highlife`)**:
   - `8` fresh shared localized droplets per rule (`64 × 64` torus, central `20 × 20` patch at `p = 0.35`, `160` ticks, window `t in [40, 160]`) using the **frozen repaired verify-before-claim composite soliton detector** (`s in [2, 16]`, `P in {2, 4, 6, 8}`, `L_min = 32` ticks, `stride = 2`).
   - Group all rules with `>= 1` vacuum-verified composite soliton into exact `(chirality × time-reversal)` conjugacy classes.
2. **Held-Out Spontaneous Confirmation (`20` fresh droplets vs `20` matched-mass uniform controls)**:
   - Evaluated on `critters`, up to the top `2` non-Critters-conjugate $C_4$ complement-conserving classes (if any exist with `>= 2` Phase-1 hits), `conway_life`, and `highlife` (`64 × 64`, `180` ticks, `t in [40, 180]`).
3. **Fresh Independent-Source Null Suite (`120` null trajectories, ZERO source reuse)**:
   - `30` iid Bernoulli white noise at `p = 0.05` (`64 × 64`, `180` ticks).
   - `30` iid Bernoulli white noise at `p = 0.15` (`64 × 64`, `180` ticks).
   - `60` independent-source frame-shuffled nulls (`20` fresh `critters` + `20` fresh `conway_life` + `20` fresh `highlife` trajectories, each source used **exactly once** with even frames randomly permuted in time).

### Phase 2 — Centered, Boundary-Free, $D_4$+Exchange-Complete Two-Body Scattering Census
Evaluated on **`critters`**, up to `2` top non-Critters-conjugate $C_4$ complement-conserving soliton rules discovered in Phase 1 (if any have a `P = 4` verified composite soliton), **`conway_life`**, and **`highlife`**.

1. **Prospective Template Selection**: For each rule, select the most frequent Phase-1 vacuum-verified `P = 4` composite soliton morphology `M*` (deterministic tie-break by lexicographic `family_id`, always normalized to even starting phase `t_start % 2 == 0`).
2. **Exact Centered Placement & Complete Phase Enumeration**:
   - Place Soliton A on a `96 × 96` torus so its center-of-mass at target tick `t* = 24` aligns with `(48, 48)` to within half a parity unit (`<= 1` cell for Margolus, `<= 0.5` cell for Moore).
   - Construct Soliton B rotated by `angle in {90°, 180°}` with exact parity alignment, centered so its unperturbed center-of-mass ALSO crosses `(48, 48)` at `t* = 24` when `b = 0, dl = 0`.
   - Enumerate **all** distinct relative temporal phase shifts modulo period `P = 4`:
     - Margolus rules (`step = 2` for even partition parity): `dl in {0, 1}` (advancing B by `2*dl` ticks, covering both even phases of `P = 4`).
     - Moore rules (`Life`, `HighLife`, `step = 1`): `dl in {0, 1, 2, 3}` (advancing B by `dl` ticks, covering **all 4** glider phases!).
3. **Boundary-Free Adaptive Transverse Sweep (Zero Truncation Guarantee)**:
   - For every `(rule, angle, dl)`, sweep integer transverse offset `b` outward symmetrically (`b in [-B_max..+B_max]`, starting with `B_max = 10` and expanding if needed up to `B_max = 16`) and **assert** that at least **`3` consecutive zero-contact offsets** exist at BOTH ends (`min_contact_b - (-B_max) >= 3` and `B_max - max_contact_b >= 3`).
   - Also run `2` far `off_path` controls (`b = +-24`) per `(rule, angle, dl)`.
4. **Co-Primary Decoupled Classifiers (`t_contact in [1, 48]`, `t_late in [56, 96]`)**:
   - **True Contact**: `true_contact = 1` iff $\exists t \in [1, 48]$ with `(fgA[t] & fgB[t]).any()` or `fg_trial[t] != (fgA[t] | fgB[t])`.
   - **Classifier 1 (Frozen Repaired Tracker)**: Run the frozen `EXP-007h` verify-before-claim composite detector on `fg_trial[56:97]` (`L_min = 32`).
   - **Classifier 2 (Decoupled Tracker-Free Full-Orbit Verifier)**: Align all rule-preserving rotations/reflections, phases, and parity-allowed translations of `M*`'s isolated `41`-tick orbit (`t = 56..96`) to `fg_trial[56:97]`, requiring **100% support agreement on every single tick `56..96`**. Classify every colliding outcome into mutually exclusive physical channels:
     - `exact_unperturbed_recovery`: `true_contact == 1` and `fg_trial[56:97] == (fgA[56:97] | fgB[56:97])` bit-for-bit.
     - `exact_full_pair`: `true_contact == 1`, NOT unperturbed, and two disjoint full orbits exactly partition all occupied sites of `fg_trial[56:97]`.
     - `single_orbit_plus_oscillator`: `true_contact == 1`, `>= 1` full orbit, NOT exact pair, and subtracting the matched orbit(s) leaves a strictly periodic localized stationary residual (`dr=0, dc=0`, period `<= 24` on `t = 56..96` confirmed through `t = 120`).
     - `single_orbit_plus_debris_or_recoil`: `true_contact == 1`, `>= 1` full orbit, residual is empty (2-to-1 recoil) or non-periodic.
     - `annihilation_or_trapping`: `true_contact == 1` and `0` outgoing full orbits.
5. **Exact Unordered $D_4$ + Particle-Exchange Deduplication**:
   - On the last pre-contact frame `t_pre = first_contact_tick - 1`, compute the canonical unordered signature of the set `{fgA[t_pre], fgB[t_pre]}` modulo all rule-preserving symmetry transformations (`D_4` for `Critters`/`Life`/`HighLife`, `C_4` for chiral rules; preserving Margolus `2×2` block parity `(t_pre % 2)` where applicable) $\times$ valid torus translations $\times$ particle exchange `A <-> B`.
   - Report **both** per-assignment rates (over the complete symmetric sweep `[-B_max..+B_max]`) AND unique-class contact-conditioned rates (over unique $D_4$+exchange classes).
6. **Multi-Rule Bystander Immunity Gate (`Gate B0+`)**:
   - `Conway Life` & `HighLife`: all `23` Session-11 inert `2×2` block bystander placements (`0/23` false contacts, `23/23` exact recovery on both rules!).
   - `Critters`: `12` inert stationary breathing-`2×2`-block bystander placements positioned near the late trajectory `t in [56, 96]` (verified zero interaction across `t = 0..96`, yet entering within Chebyshev distance `<= 4` of the target glider box): require `0/12` false contacts and `12/12` exact recovery!

---

## 4. Pre-Registered Acceptance & Falsification Criteria

### `H042a` (Exhaustive $C_4$ Complement-Conserving Discovery & Fresh Zero-FP Validation)
**PASSES iff ALL hold**:
1. **Exact `0/120` Null False Positives**: `0/60` white noise + `0/60` fresh independent-source frame shuffles (raw and verified).
2. **Held-Out Spontaneous Enrichment**: Both `critters` and `conway_life` (and `highlife`) emit strictly more vacuum-verified composite solitons in `20` held-out droplets than in `20` matched-mass uniform controls (`uniform == 0`, one-sided MWU Holm-corrected `p < 0.005`).
3. **Complete 128-Rule Census**: All `128` $C_4$ complement-conserving rules are verified bijective, $C_4$-equivariant, and 2-step mass-conserving; we explicitly test whether `>= 1` **non-Critters-conjugate** rule class spontaneously emits vacuum-verified composite solitons (if `0` non-Critters classes do, `H042a` records `Critters`-class uniqueness as an honest negative discovery for novel classes and sets `H042a` to `PARTIAL` or `REFUTED` on novel-class discovery strictly per gate!).

### `H042b` (Prospectively Frozen, Centered, $D_4$+Exchange-Complete Two-Body Scattering Contrast)
**PASSES iff ALL hold** (purely deterministic, pre-registered thresholds — zero uncalibrated Fisher test!):
1. **Multi-Rule Bystander Immunity (`Gate B0+`)**: `0/23` false contacts & `23/23` exact recoveries on `Conway Life`; `0/23` & `23/23` on `HighLife`; `0/12` & `12/12` on `Critters`.
2. **Zero Sweep Truncation**: Every `(rule, angle, dl)` has `>= 3` consecutive zero-contact offsets at BOTH ends of its centered transverse sweep, AND `0` false contacts on all `off_path` controls.
3. **Co-Primary Classifier Exact Agreement**: `100%` agreement between the frozen repaired tracker and the decoupled full-orbit verifier on `any_mobile` and `exact_pair` across every evaluated placement (`0` discrepancies).
4. **Deterministic Scattering Contrast on Unique $D_4$+Exchange Classes**:
   - `Critters` (and any non-conjugate reversible rule tested) achieves:
     - exact even-tick microscopic mass conservation (`max_mass_error == 0` on all trials),
     - unique-class any-soliton survival **`>= 0.80`** AND unique-class **exact 2-to-2 elastic pair survival `>= 0.45`** (with `>= 8` unique $D_4$+exchange contact classes).
   - **Both** dissipative benchmarks (`Conway Life` and `HighLife`) exhibit:
     - `max_mass_error > 0` on colliding trials,
     - unique-class any-soliton survival **`<= 0.15`** AND unique-class exact 2-to-2 elastic pair survival **`<= 0.05`** (with `>= 15` unique $D_4$+exchange contact classes each).

**Stage Promotion Policy**: Passing `H042b` prospectively AND surviving independent Session 18 Role 6 standalone replay constitutes the exact evidence gate required to review Stage 5 `OBJECTS` for promotion from `1/4 -> 2/4` (`found` + `held` on a predeclared, centered, symmetry-complete, non-circular, bystander-immune protocol, explicitly scoped to supplied periodic lattices — NOT coordinate-free emergence!).

---

## 5. Budgets & Deliverables
- Compute budget: `<= 240 s` single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`).
- Storage budget: `<= 20 MB` under `results/EXP-007i/`.
- Artifacts: `experiments/EXP-007i/run_exp007i.py`, `results/EXP-007i/{phase1_c4_comp_census.csv,phase1_heldout.csv,phase1_nulls.csv,phase2_bystander_calibration.csv,phase2_scattering_assignments.csv,phase2_unique_classes.csv,summary.json,provenance.json}`, `src/emergence/visualize_session18.py` -> `visualizations/figures/exp007i_complete_scattering_census.png`, and `tests/test_session18.py`.
