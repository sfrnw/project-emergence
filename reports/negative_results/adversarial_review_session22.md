# Role 6 Independent Adversarial Review — Session 22 (`EXP-007k`, `H046a` & `H046b`)

**Date**: 2026-12-24  
**Reviewer**: Role 6 (Independent Skeptical Reviewer / Adversarial Auditor)  
**Scope**: Git pre-registration audit, provenance & post-hoc-edit check, automated test verification, full CSV-to-JSON re-aggregation, standalone pure-NumPy `192 × 192` replay across all 5 rules (zero imports from `run_exp007k.py`, `run_exp007j.py`, `run_exp007i.py`, `run_exp007h.py`, or `emergence`), tick-by-tick forensic dissection of the single disagreement in `phase2_assignments.csv`, and binding conservative rulings on `H046a`, `H046b`, and Stage 5 `OBJECTS`.  
**Audit Mode**: Strictly read-only inspection and standalone pure-NumPy replay in scratch space (zero edits to experiment code, archived results, registry, dashboard, or git history).

---

## Executive Verdicts & Stage Ledger

| Target | Pre-Registered Outcome | Role 6 Binding Conservative Verdict | Stage Ledger Impact |
|---|---|---|---|
| **`H046a`** (Minimal-period single-count templates, fresh `0/120` independent-source nulls, exact-size `58/58` Gate B0+ bystanders) | `pass = true` (`g1, g2, g3` all PASS) | **CLEANLY `[OBSERVED]`**. Exact minimal periods recovered across all 5 rules (`4, 2, 2, 4, 4`) on fresh disjoint `SeedSequence([722, 22])`; exact `0/120` raw and verified FPs across `30` white noise `p = 0.05` + `30` white noise `p = 0.15` + `60` zero-reuse frame shuffles (`12` per rule); exact `58/58` Gate B0+ bystander immunity (`23/23` Conway Life on `96 × 96`, `23/23` HighLife on `96 × 96`, `12/12` Critters odd-corner breathing `2×2` blocks directly on `192 × 192`; `0/58` false contacts, `58/58` exact unperturbed recoveries — all independently verified in pure NumPy). | Detector, null, & exact-size bystander gate verified |
| **`H046b`** (`2c`-wrap-free, full-checkerboard-parity confirmation of the kinematic 1-cell radiation-channel & `r2d` transparency law) | `pass = false` (`g5, g6, g7` PASS; **`g4` FAIL**) | **STRICTLY `[REFUTED]`** on pre-registered gate `g4` (`H046b_g4_zero_trunc_and_zero_disagree = false`: `1` co-primary classifier disagreement on `conway_life (90, 3, 1)` out of `844` sweep rows; `4/5` rules at `0` disagreements; `0/161` disagreements in `phase2_unique_classes.csv`). Zero goalpost moving. **All physical laws (`g5, g6, g7`) are 100% independently confirmed on `192 × 192`**: `2c` antipodal wrap fully eliminated (`0` disagreements and full `6/6` photon recovery in both open-channel rules), exact `r2d = 0` head-on transparency (`0` head-on contacts in `c4comp_1_0_0_3` vs `2` dissociating head-on classes in `r2d = 1` `c4comp_1_1_0_3`), and full checkerboard diagonal parity recovers all `71` exact phase-invariant classes (`38` `90°` + `33` `180°`) in both `conway_life` and `highlife` (`0/71` pairs, `2/71` single-orbit). | **`OBJECTS` remains `1/4`** |
| **Stage 5 `OBJECTS` Promotion** (`1/4` vs. `2/4`) | Pre-registered policy requires BOTH `H046a` and `H046b` to pass with `0` total disagreements | **BINDING RULING: HOLD AT `1/4` (`Total Credited Evidence Ledger = 11/28`)**. Under `SPECIFICATION.md`'s explicit Stage Promotion Policy, Golden Library Rule #2 (Zero Definition Drift), and the Week 1 Astra referee rubric (matching the exact precedent applied to `EXP-006c` before `EXP-006d` earned `SCALE: 1/4 -> 2/4` with `7/7` clean gates), post-hoc waiving of failed gate `g4` is prohibited. Moreover, Role 6 forensics show the single disagreement exposes a real, fixable alignment-predicate asymmetry in Classifier 1 (`56 <= t0 < 56 + P` without a `t = 56` precursor-presence check) that also broke intra-class $D_4$ invariance on `tracker_any_aligned`. | **No stage promotion (`11/28`)** |

---

## 1. Pre-Registration, Provenance, Automated Tests & Re-Aggregation Audit

Audited against all five Golden Library Mathematical & Verification Discipline rules in [AGENTS.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/AGENTS.md):

1. **Rule 1 (Strict Pre-Registration Separation) — PASS**:
   - Verified via `git show --stat --format=fuller c71a0cc`: commit `c71a0cc937d109cf7990ddf03360df9d9d731aa6` froze ONLY [SPECIFICATION.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007k/SPECIFICATION.md) (`76` lines) at **`2026-12-24 03:03:23 UTC`**.
   - `git diff c71a0cc -- experiments/EXP-007k/SPECIFICATION.md` is empty (zero post-registration edits).
   - Strict chronological ordering confirmed via UTC file timestamps and [provenance.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007k/provenance.json):
     - `SPECIFICATION.md` committed: `03:03:23Z` (`c71a0cc`).
     - [run_exp007k.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007k/run_exp007k.py) written: `03:04:50Z`; [test_session22.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/tests/test_session22.py) written: `03:04:51Z`.
     - Phase 1 outputs (`phase1_templates.json`, `phase1_nulls.csv`, `phase1_bystanders.csv`) written: `03:06:24Z`.
     - Phase 2 outputs (`phase2_assignments.csv`, `phase2_unique_classes.csv`, `summary.json`, `provenance.json`) written: `03:07:35Z` (`timestamp_utc = "2026-12-24T03:07:35.385955+00:00"`, elapsed **`103.16 s <= 240 s`** budget).
     - [visualize_session22.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/src/emergence/visualize_session22.py) written `03:08:43Z`, figure `exp007k_complete_radiation_law.png` written `03:08:50Z`.
     - Zero post-hoc edits to `results/EXP-007k/` after the `03:07:35Z` run completion.
   - Storage footprint under `results/EXP-007k/`: **`151,292` bytes (`0.1443 MB <= 15 MB` budget)**.
   - Disjoint seed provenance verified across the entire `EXP-007` series: `[717, 17]` (`EXP-007h`), `[718, 18]` (`EXP-007i`), `[721, 22]` (`EXP-007j`), **`[722, 22]` (`EXP-007k`)**.
   - Automated unit tests executed cleanly: `.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests/test_session22.py` -> **`3 passed in 4.05s`** (exit code `0`).

2. **Exact CSV-to-JSON Re-Aggregation (`0.000` Discrepancy) — PASS**:
   Independent Python re-aggregation (zero imports from the experiment codebase) of [phase1_nulls.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007k/phase1_nulls.csv) (`120` rows), [phase1_bystanders.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007k/phase1_bystanders.csv) (`58` rows), [phase2_assignments.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007k/phase2_assignments.csv) (`900` rows = `844` `sweep` + `56` `off_path`), and [phase2_unique_classes.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007k/phase2_unique_classes.csv) (`161` rows) matches [summary.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007k/summary.json) with **`0` discrepancies (`0.000` numeric error)** across every count, rate, channel breakdown, zero-contact boundary margin (`>= 3` axial, `>= 4` diagonal), off-path check, mass error, disagreement tally, and all `9` gate booleans:

   | Rule | Sweep Rows | Off-Path (`exact_sup`) | Ordered Contacts | Unique Classes (`90°` / `180°`) | Any Soliton | Exact 2-to-2 Pair | Free 1-Cell Photons | Assign Disagreements | Unique Disagreements | `max_mass_error` |
   |---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
   | `critters` | `84` | `8` (`8/8`) | `16` (`7` head-on) | `9` (`5` / `4`) | `9/9` (`100.0%`) | `5/9` (`55.6%`) | `0/9` (`0.0%`) | `0` | `0/9` | `0` |
   | `c4comp_1_0_0_3` | `84` | `8` (`8/8`) | `8` (`0` head-on) | `4` (`4` / `0`) | `2/4` (`50.0%`) | `0/4` (`0.0%`) | `4/4` (`100.0%`) | `0` | `0/4` | `0` |
   | `c4comp_1_1_0_3` | `84` | `8` (`8/8`) | `10` (`2` head-on) | `6` (`4` / `2`) | `2/6` (`33.3%`) | `0/6` (`0.0%`) | `6/6` (`100.0%`) | `0` | `0/6` | `0` |
   | `conway_life` | `296` | `16` (`16/16`) | `126` (`52` head-on) | `71` (`38` / `33`) | `2/71` (`2.8%`) | `0/71` (`0.0%`) | `0/71` (`0.0%`) | **`1`** | `0/71` | `133` |
   | `highlife` | `296` | `16` (`16/16`) | `126` (`52` head-on) | `71` (`38` / `33`) | `2/71` (`2.8%`) | `0/71` (`0.0%`) | `0/71` (`0.0%`) | `0` | `0/71` | `110` |
   | **Total** | **`844`** | **`56` (`56/56`)** | **`286`** | **`161`** | — | — | — | **`1` / `844`** | **`0` / `161`** | — |

3. **Minor Implementation Audits (Golden Library Rules #2–#3)**:
   - **Real Defect Found (Classifier 1 Start-Window Asymmetry -> Caused `g4` Failure)**: Analyzed in full in Section 3 below.
   - **Minor Code Hygiene Note on `off_path` Rows**: In [run_exp007k.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007k/run_exp007k.py#L376), the `56` `off_path` rows directly compute `true_contact` (`0/56`) and `exact_late_superposition` (`56/56`), but hardcode `tracker_any_aligned = 1, tracker_pair_aligned = 1, full_orbit_any = 1, full_orbit_pair = 1` without invoking the two classifiers on those `56` trajectories. Because `exact_late_superposition == 1` on `56/56` off-path rows (and `558/558` non-contact sweep rows) and `192 × 192` is strictly `2c`-wrap-free across `[56, 96]`, this did not mask any failure, but future `EXP-007l` should evaluate both classifiers explicitly on `off_path` rows as well (Golden Library Rule #3: zero hardcoded output fields).
   - **Minor Intra-Class Horizon Drift on Dissipative `max_mass_error`**: Across `102/161` classes, $D_4$+exchange partners collide at slightly shifted absolute ticks (`dt = 1..2`), causing `max_mass_error` over fixed `t in [0, 120]` to differ slightly on `4` dissipative methuselah classes (`conway_life (90,1,9)=133` vs `(90,3,-8)=131`; `highlife (90,0,-9)=38` vs `(90,0,9)=48`, `(90,0,-8)=42` vs `(90,0,10)=48`, `(90,2,-5)=67` vs `(90,2,3)=69`). This does not affect any physical classification or gate, but confirms that fixed-`t` windows break exact $D_4$ partner equivalence at horizon edges.

---

## 2. Independent Standalone Pure-NumPy `192 × 192` Replay (Zero Repo Imports)

All five CA engines (bijective Margolus $C_4$-complement LUT `(r1, r2d, r2e, r3)` with clockwise `R90`, plus pure-NumPy `np.roll` Moore `B3/S23` and `B36/S23`), 1-cell kinematic channel certification, full-orbit verification, free 1-cell ballistic photon counting, unordered $D_4$/$C_4$ + particle-exchange canonicalization, and Phase 1 bystander replay were implemented from scratch in a standalone pure-NumPy script (zero imports from `run_exp007k.py`, `run_exp007j.py`, `run_exp007i.py`, `run_exp007h.py`, or `emergence`):

### 2.1 Kinematic 1-Cell Channel Certification (`32 × 32`, `16` ticks)
- `critters (0,0,0,2)`: **`0/4`** ballistic parities (`is_1cell_ballistic = False`).
- `c4comp_1_0_0_3 (1,0,0,3)`: **`4/4`** ballistic parities (`(0,0)->(0,+2)`, `(0,1)->(+2,0)`, `(1,0)->(-2,0)`, `(1,1)->(0,-2)`).
- `c4comp_1_1_0_3 (1,1,0,3)`: **`4/4`** ballistic parities (identical `4` speed-`c` channels).
- `conway_life (B3/S23)` & `highlife (B36/S23)`: **`0/4`** ballistic parities.

### 2.2 `2c`-Antipode Wrap Clearance on `192 × 192` (`c4comp_1_0_0_3` & `c4comp_1_1_0_3`)
- Standalone pure-NumPy `192 × 192` replay of all `180°` counter-propagating sweeps across `dl in {0, 1}` and `b in [-10, 10]` confirms **`0` antipodal component merges inside `[56, 96]`** for BOTH `c4comp_1_0_0_3` and `c4comp_1_1_0_3` (compared to `8` and `6` disagreements on `128 × 128` in Session 21 `EXP-007j`).
- Continuing evolution to `T = 120` confirms the antipodal re-encounter now occurs strictly **outside `[56, 96]` at `t in {118, 120}`** (`t = 22 + 96 = 118` for `dl = 1` and `t = 24 + 96 = 120` for `dl = 0`), giving `22+` ticks of clean wrap clearance.
- **Full `6/6` Photon Recovery Confirmed**: With `128 × 128` antipodal photon-photon grazing eliminated, standalone `192 × 192` photon counting recovers the exact unbounded-domain photon counts in EVERY open-channel class:
  - `c4comp_1_0_0_3` (`4` classes): `[3, 3, 6, 6]` free 1-cell ballistic photons (`4/4 = 100%`, `2/4` single-orbit + `3` photons, `2/4` full dissociation into `6/6` photons, `0/4` exact pairs, `max_mass_error = 0`).
  - `c4comp_1_1_0_3` (`6` classes): `[3, 3, 6, 6, 6, 6]` free 1-cell ballistic photons (`6/6 = 100%`, `2/6` single-orbit + `3` photons, `4/6` full dissociation into `6/6` photons, `0/6` exact pairs, `max_mass_error = 0`).

### 2.3 Exact `r2d = 0` Head-On Transparency vs `r2d = 1` Head-On Dissociation
- Standalone LUT verification confirms **`LUT[6] = 6, LUT[9] = 9`** (identity on diagonal 2-cell blocks) for `c4comp_1_0_0_3` (`r2d = 0`) vs **`LUT[6] = 9, LUT[9] = 6`** (`90°` diagonal swap) for `c4comp_1_1_0_3` (`r2d = 1`).
- Standalone `192 × 192` replay confirms **`0` head-on `180°` contacts** (`0` ordered, `0` unique classes) in `c4comp_1_0_0_3` (`4` `90°` classes only), versus **`2` head-on `180°` dissociating classes** (`(180,0,-2)` and `(180,1,1)`, each dissociating completely into `6/6` free 1-cell photons) in `c4comp_1_1_0_3` (`4` `90°` + `2` `180°` = `6` total classes).

### 2.4 Closed-Channel `Critters` (`192 × 192`) & Full-Parity Dissipative Benchmarks (`Conway Life` & `HighLife`)
- **`critters` (`192 × 192`)**: Standalone replay reproduces all **`9`** unique classes (`5` `90°` + `4` `180°`, `7` head-on ordered contacts, `max_mass_error = 0`, `0/9` free 1-cell photons, **`9/9 = 100%`** any-soliton survival, **`5/9 = 55.6%`** exact 2-to-2 elastic pairs including `1` exact unperturbed recovery at `(180,0,-1);(180,0,1)`, and `4/9` single glider + stationary oscillator).
- **`conway_life` & `highlife` (`192 × 192`, full checkerboard diagonal parity)**:
  - Standalone replay matches harvested glider phases (`SE` phase `3` for `conway_life`, `NE` phase `1` for `highlife`) and verifies bit-for-bit every single one of the **`126` ordered contacts** (`52` head-on) in EACH rule against `phase2_assignments.csv`.
  - Both rules collapse cleanly to the exact phase-invariant complete set of **`71` unique $D_4$+exchange classes (`38` `90°` + `33` `180°`)**, with **`0/71`** exact pairs, **`2/71` (`2.82%`)** any-soliton (`single_orbit_plus_recoil_or_debris`), **`0/71`** free 1-cell photons, and exact `max_mass_error = 133` (`conway_life`) and `110` (`highlife`).

### 2.5 Phase 1 Nulls (`0/120`) & Exact-Size Multi-Rule Bystanders (`58/58`)
- **`phase1_nulls.csv`**: Verified `120` distinct rows (`30` `white_noise_p005`, `30` `white_noise_p015`, `60` `independent_source_frame_shuffled` with `12` fresh trajectories per each of the `5` rules on disjoint `SeedSequence([722, 22])`), exact **`0/120` raw FPs and `0/120` verified FPs**.
- **`phase1_bystanders.csv` (`58/58` Gate B0+)**: Standalone pure-NumPy replay directly from all `58` archived `(r, c)` coordinates confirms:
  - `conway_life` (`96 × 96`, `48` ticks, canonical SE glider at `(32, 32)`): **`23/23`** exact unperturbed recoveries, **`0/23`** false contacts.
  - `highlife` (`96 × 96`, `48` ticks, canonical SE glider at `(32, 32)`): **`23/23`** exact unperturbed recoveries, **`0/23`** false contacts.
  - `critters` (**`192 × 192`**, `96` ticks, odd-corner stationary breathing `2×2` blocks): **`12/12`** exact unperturbed recoveries, **`0/12`** false contacts (resolving Session 21's minor `96 × 96` vs `128 × 128` board-size spec drift).

---

## 3. Forensic Dissection of the Single Disagreement: `conway_life (90, 3, 1)` vs `(90, 1, 0)`

The sole disagreement across all `844` sweep rows in [phase2_assignments.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007k/phase2_assignments.csv) occurs on **0-based row `412` (CSV line `414`)**: `conway_life (90, dl=3, b=1)`, whose unordered $D_4$+exchange symmetry partner is **0-based row `333` (CSV line `335`)**: `conway_life (90, dl=1, b=0)` (`symmetry_class_key = vp0:(((0, 0), (0, 1), (0, 2), (1, 2), (2, 1)), ((0, 5), (0, 6), (1, 4), (1, 5), (2, 6)))`).

### 3.1 Exact Tick-by-Tick Standalone Replay

| Property | Partner A: `(90, 1, 0)` (row `333`) | Partner B: `(90, 3, 1)` (row `412`) |
|---|---:|---:|
| `first_contact_tick` (`fc`) | **`16`** | **`15`** (`dt = 1` tick earlier) |
| Exact $D_4$-isomorphism check | `Partner A[t] == D4(Partner B[t - 1])` | Verified bit-for-bit at `t = 15, 16, 20, 56, 58, 60, 62, 96, 100` |
| Methuselah glider detachment latency (`t_birth - fc`) | **`43` ticks** | **`43` ticks** (identical physics) |
| Exact glider birth / detachment tick (`t_birth`) | **`t = 59`** (`vel = (-1, +1)`) | **`t = 58`** (`vel = (+1, +1)`) |
| All 5 free-glider cells present at `t = 56`? | **`False`** (`6` extra halo cells) | **`False`** (`4` extra halo cells) |
| All 5 free-glider cells present at `t = 57`? | **`False`** (`4` extra halo cells) | **`False`** (`5` extra halo cells) |
| All 5 free-glider cells present at `t = 58`? | **`False`** (`5` extra halo cells) | **`True`** (`0` extra halo cells -> **born at `t = 58`**!) |
| All 5 free-glider cells present at `t = 59`? | **`True`** (`0` extra halo cells -> **born at `t = 59`**!) | **`True`** (`0` extra halo cells) |
| Classifier 1 (`detect_composite_solitons_clean`, even ticks) first detected `t0` | **`t0 = 60`** (`>= 56 + 4`, routed to `late_emitted_after_56 = 1`) | **`t0 = 58`** (`56 <= 58 < 60`, `span = 36`, `t0 + span = 94 >= 94`) |
| Classifier 1 (`tracker_any_aligned`) | **`0`** | **`1`** |
| Classifier 2 (`full_orbit_any`, strict `[56..96]`) | **`0`** | **`0`** |
| Disagreement? | `No` | **`YES` (`1` / `844`)** |

### 3.2 Root-Cause Diagnosis: Finite-Horizon Boundary Crossing Exposed a Real Classifier 1 Alignment Asymmetry
This single disagreement is **BOTH** a genuine finite-horizon methuselah-glider boundary crossing (`t_birth = 58` vs `59`, shifted by `dt = 1` tick between $D_4$ partners) **AND** a real definition asymmetry between Classifier 1 and Classifier 2:
1. **Why Classifier 1 had a `[56, 56 + P)` start slack**: Standalone check of all `9` `Critters` classes proves that `Critters` gliders alternate every `2` ticks between a **disconnected** 4-cell phase (`cc8 = [1, 1, 2]`, occurring at `t = 56, 60, ..., 96` in `(90,0,-3)`, `(90,0,-1)`, `(180,0,-1)`) and an **8-connected** 4-cell phase (`cc8 = [4]`, occurring at `t = 58, 62, ..., 94`). Thus an 8-connected tracker legitimately needs `56 <= t0 < 56 + P` to catch a `P = 4` Critters glider that already exists at `t = 56` in its disconnected phase.
2. **Why `56 <= t0 < 56 + P` is insufficient without a `t = 56` precursor check**: In `conway_life (90, 3, 1)`, the methuselah glider **did not exist at `t = 56` or `t = 57` at all** — it was physically born at `t = 58`. Because [run_exp007k.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007k/run_exp007k.py#L298-L302) accepts any track with `56 <= t0 < 56 + P` without verifying that its exact `P`-periodic precursor state was actually present at `t = 56`, Classifier 1 mistakenly admits a `t = 58` newborn methuselah glider as an aligned `[56, 96]` orbit (`tracker_any_aligned = 1`), whereas Classifier 2 (`late = fg_tr[56:97]`) strictly requires all `41` frames `t = 56..96` and correctly returns `full_orbit_any = 0`.
3. **Why `phase2_unique_classes.csv` shows `0/161` disagreements**: In [run_exp007k.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007k/run_exp007k.py#L357-L366), `unique_classes_map` keeps the first-encountered member (`(90, 1, 0)` at `dl = 1` before `(90, 3, 1)` at `dl = 3`) and only asserts intra-class equality on `full_orbit_any`, `full_orbit_pair`, `has_free_1cell_photons`, and `channel` — NOT `tracker_any_aligned`. Thus `0/161` in `phase2_unique_classes.csv` is **exact**, but benefited from loop iteration order (`dl = 1` preceding `dl = 3`) masking the intra-class break in `tracker_any_aligned`.

---

## 4. Binding Conservative Stage 5 `OBJECTS` Ruling & Exact Path to `2/4`

**Binding Role 6 Ruling**:
- **`H046a`**: **`[OBSERVED]`**
- **`H046b`**: **`[REFUTED]`** (strictly on pre-registered gate `g4`; physical gates `g5`, `g6`, `g7` verified `true`)
- **Stage 5 `OBJECTS`**: **HOLD AT `1/4` (`Total Credited Evidence Ledger = 11/28`; NO STAGE PROMOTION)**

### Conservative Rubric Justification
1. **Strict Enforcement of Pre-Registered Promotion Policy**: [SPECIFICATION.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007k/SPECIFICATION.md) Section 3 explicitly required: *"Passing BOTH `H046a` and `H046b` with `0` total disagreements across all 5 rules AND surviving independent Session 22 Role 6 standalone pure-NumPy replay satisfies Check 2 (`held`) to promote Stage 5 `OBJECTS` from `1/4 -> 2/4`."* `H046b` failed pre-registered gate `g4` (`H046b_pass = false`).
2. **Consistency with Week 1 Astra Rubric & Session 20 Precedent**: Under Golden Library Rule #2 (Zero Definition Drift) and the Week 1 Astra referee report (`cross_model_audit_astra_week1.md` Section 5.4 & Section 6), even a tiny numerical miss on a hard pre-registered gate (`EXP-006c` slope `1.951389 > 1.95`, a `0.07%` miss) withheld `SCALE` at `1/4` until `EXP-006d` passed **all 7/7 pre-registered gates cleanly on the first run** in Session 20. Waiving a failed `0`-disagreement gate post-hoc would set a precedent of selective gate relaxation.
3. **Actionable Implementation Asymmetry Identified**: Unlike an unavoidable noise floor, the single `g4` miss stems from an exact, cleanly repairable asymmetry in Classifier 1 (`56 <= t0 < 56 + P` lacking a `t = 56` precursor-presence check) that also broke intra-class $D_4$ invariance on `tracker_any_aligned`.

### Clean, Airtight Prospective Blueprint (`EXP-007l`) to Earn `OBJECTS: 1/4 -> 2/4` (Hard-Capped at `2/4`)
Running `EXP-007l` (~`105 s` on fresh disjoint `SeedSequence([723, 22])`) with three tiny, pre-registered repairs will deliver an unambiguous, waiver-free `0/844` pass across all `5/5` rules:
1. **Exact `t = 56` Precursor-Presence Verification in Classifier 1**: Whenever a vacuum-verified track starts at `t0 in (56, 56 + P)` (e.g., `t0 = 58` for `P = 4`), require that its exact vacuum-evolved precursor frame at `t = 56` (`fg_vac[P - (t0 - 56)]` shifted back by `(-dr, -dc)`) is present as a subset of `fg_tr[56]`. This preserves `100%` of `Critters` gliders (which genuinely exist at `t = 56` in their `[1, 1, 2]` phase) while cleanly routing newborn `t = 58` methuselah gliders (`conway_life (90, 3, 1)`) to `late_emitted_after_56 = 1`, restoring exact `0/844` co-primary agreement AND exact intra-class $D_4$ invariance on `tracker_any_aligned` (which should also be asserted inside `unique_classes_map`!).
2. **Optional Collision-Relative Window `[t_c + 40, t_c + 80]`** (for `true_contact == 1`, still strictly `2c`-wrap-free since `max(t_c) + 80 = 34 + 80 = 114 < 118` on `192 × 192`): Guarantees exact `dt = 0` $D_4$ symmetry equivalence between partners across all late observables (eliminating even the `4` minor `max_mass_error` partner differences).
3. **Zero Hardcoded `off_path` Classifier Columns**: Invoke both Classifier 1 and Classifier 2 directly on the `56` `off_path` rows rather than hardcoding `1`s.
