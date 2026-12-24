# Role 6 Independent Adversarial Review — Session 18 (`EXP-007i`, `H042a` & `H042b`)

**Date**: 2026-12-24  
**Reviewer**: Role 6 (Independent Skeptical Reviewer)  
**Scope**: Pre-registration audit, automated tests, standalone pure-NumPy kernel replay (zero imports from `run_exp007i.py` or `run_exp007h.py`), microscopic collision forensics, and Stage 5 `OBJECTS` promotion ruling for `EXP-007i` (`H042a` and `H042b`).  
**Audit Mode**: Strictly read-only inspection and in-memory standalone verification (no modifications to experiment code, archived results, or git history).

---

## Executive Verdicts & Stage Ledger

| Target | Pre-Registered Outcome | Role 6 Independent Verdict | Stage Ledger Impact |
|---|---|---|---|
| **`H042a`** (128-rule $C_4$ complement-conserving screen + held-out enrichment + 120 fresh nulls) | `pass = false` (Gate 1 PASS, Gate 2 FAIL, Gate 3 PASS) | **CLEANLY `[REFUTED]`** on pre-registered Gate 2 (`highlife` emitted a verified glider in `1/20` uniform controls, giving `uniform_mean_vac = 0.10 > 0` and Holm `p = 0.157 >= 0.005`; novel chiral rules also failed droplet-vs-uniform enrichment). **Verified surviving discoveries**: `0/120` fresh independent-source null FPs (`0/60` white noise + `0/60` zero-reuse shuffles); complete 128-rule census (`48` conjugacy classes) uncovering `6/128` hitting rules across `3` conjugacy classes, including `2` novel chiral self-inverse classes (`1_0_0_3`, `1_1_0_3`) hosting a cooperatively bound `1×3` light-speed bar soliton (`P_min = 2`, `c = 1` cell/tick). | **`OBJECTS` remains `1/4`** |
| **`H042b`** (Centered, zero-truncation, $D_4$+exchange-complete scattering census + Gate B0+) | `pass = false` (Gates 1, 2, 5 PASS; Gates 3, 4 FAIL) | **CLEANLY `[REFUTED]`** on pre-registered Gate 3 (`3` Conway Life classifier disagreements across `2` unique late-emitting methuselah classes) AND Gate 4 (`c4comp_1_1_0_3` achieves only `2/6` single-orbit survival and `0/6` exact pairs across `6` unique $C_4$+exchange classes). **Major verified scientific counterexample**: `c4comp_1_1_0_3` is a genuine, strongly nonlinear, bijective, $C_4$-equivariant, exactly 2-step mass-conserving counterexample proving that **microscopic reversibility + 2-step mass conservation do NOT suffice for elastic two-body composite soliton pair survival** when unbound 1-cell ballistic radiation channels exist. Complete zero-truncation `9/9` Critters (`5/9` exact pairs) vs. `1/45` Life/HighLife (`0/45` pairs) census and `58/58` multi-rule bystander immunity are 100% independently verified. | **`OBJECTS` remains `1/4`** |
| **Stage 5 `OBJECTS` Promotion** (`1/4` vs. `2/4`) | Pre-registered policy requires `H042b` to pass prospectively | **HOLD AT `1/4` (`Total Credited Evidence Ledger = 10/28`)**. Under the Week 1 Astra rubric (`check 2 = "held": a predeclared empirical test holds out of sample or a scoped mathematical claim has a proof`) and Golden Library Rule #2 (Zero Definition Drift), promoting `OBJECTS` after both `H042a` and `H042b` failed predeclared gates—and alongside two uncovered detector-implementation defects—would violate pre-registration discipline. | **No stage promotion (`10/28`)** |

---

## 1. Protocol, Pre-Registration, & Golden Library Audit

Audited against all five Golden Library Mathematical & Verification Discipline rules in [AGENTS.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/AGENTS.md):

1. **Rule 1 (Strict Separation of Specs from Implementations) — PASS**:
   - Verified via `git log -n 4 --stat`: commit `42d557ae96cacab7f92722055b66457f599dde6` (`2026-12-24 01:38:18 UTC`) froze [SPECIFICATION.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007i/SPECIFICATION.md) (`119` lines) prior to creation of [run_exp007i.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007i/run_exp007i.py), [test_session18.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/tests/test_session18.py), and all primary outputs in `results/EXP-007i/` (provenance timestamp `2026-12-24T01:49:34Z` in [provenance.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007i/provenance.json)).
   - Automated unit tests executed cleanly: `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider tests/test_session18.py` -> **`3 passed in 2.57s`** (exit code `0`).
   - Compute & storage budgets satisfied: runtime **`197.48 s <= 240 s`** ([summary.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007i/summary.json)); total size under `results/EXP-007i/` is **`131,308` bytes (`0.1252 MB <= 20 MB`)**.

2. **Rule 2 (Definition-Fidelity & Anti-Vacuity Guard) — TWO IMPLEMENTATION DEFECTS + ONE WINDOW ASYMMETRY UNCOVERED**:
   - **Defect 1 — Silent Detector Drift (Omitted Intermediate-Frame Claiming -> Exact 2× Double-Counting of Moore Gliders)**: Although [run_exp007i.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007i/run_exp007i.py#L314-L315) claims to run the exact frozen `EXP-007h` detector, it omitted the 8-line intermediate-frame claiming loop from [run_exp007h.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007h/run_exp007h.py#L504-L511). Because a `P = 4` Conway Life or HighLife glider is 8-connected on *both* even-tick phases (`t mod 4 == 0` and `t mod 4 == 2`), claiming only `nodes` at `step_idx = 2` leaves the alternate even phase unclaimed and counts **every single Life and HighLife glider twice**. Confirmed directly in [phase1_heldout.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007i/phase1_heldout.csv): every nonzero `vac_tracks` count for `conway_life` (`[2, 2, 4, 4, 2, 2, 4, 2, 2, 4, 4]`) and `highlife` (`[2, 2, 2, 4, 2]`) is strictly even (whereas `critters` is not doubled because its glider splits into two disconnected 2-cell pairs on `t mod 4 == 2`). While this exact 2× scaling does not alter Mann-Whitney $U$ ranks, `0/120` null FPs, or `tracker_any_mobile`, it leaves a **latent false-pair bug** in [run_exp007i.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007i/run_exp007i.py#L995-L996) (`tr_pair`): if a single surviving glider (`5` cells) ever coexisted with `5`-cell debris (`10` cells total at `t = 56`), `len(tr_same_fam) == 2` from double-counting the same glider would satisfy `5 + 5 == 10` and falsely trigger `tr_pair = 1`.
   - **Defect 2 — Sub-Harmonic Period Aliasing (`P_min = 2` Detected as `P = 4, 6, 8`)**: `verify_vacuum_soliton` checks `fg[P] == roll(fg[0], (dr, dc))` without enforcing that `P` is the **minimal** period. Consequently, the novel `1×3` bar soliton (`P_min = 2`, speed `c = 1` cell/tick) fails `P = 2` tracking whenever it transiently touches a stray 1-cell droplet particle on an even frame, and instead registers as a fake `P = 4`, `P = 6`, or `P = 8` soliton by sub-sampling over intermediate touches. This directly caused `c4comp_3_0_0_1` to report `periods = [8]` (`no_p4_template`) while its exact chiral mirror `c4comp_1_0_0_3` reported `periods = [4, 8]`, and made `c4comp_1_1_0_3`'s `dl = 0` and `dl = 1` Phase-2 sweeps redundant duplicates on all `90°` collisions.
   - **Window Asymmetry (Not a Bug, Genuine Physical Phenomenon)**: The `3` Conway Life classifier disagreements arise because the tracker (`t in [56, 96]`, `L_min = 32`) accepts secondary gliders emitted as late as `t0 = 64`, whereas the full-orbit verifier requires an intact glider across the entire 41-tick window `[56, 96]` starting at `t = 56`.

3. **Rule 3 (Zero Placeholders & Hard Convergence) — PASS**: No silent fallbacks or placeholder metrics; `c4comp_3_0_0_1` explicitly logged `"status": "no_p4_template"`.
4. **Rule 4 (Independent Kernel Replay & Comparator Verification) — PASS**: Every table in `results/EXP-007i/` was replayed in pure NumPy with zero imports from `run_exp007i.py` or `run_exp007h.py` (`0/552` mismatches).
5. **Rule 5 (Immutable Provenance & Locked Scope) — PASS**: Fresh disjoint `SeedSequence([718, 18])` streams (strictly separate from Session 17 `[717, ...]`), zero data pooling, and unmodified archived outputs.

---

## 2. Independent Standalone Check A — `c4comp_1_1_0_3` Non-Triviality, Complete 6-Class Replay, & Novel Chiral Rules

### 2.1 Exhaustive 128-Rule Algebra & Conjugacy Verification
Implemented the frozen spec LUT formula (`k=0->15`, `k=4->0`, `k=1->R90^{r1}(~c)`, `k=3->R90^{r3}(~c)`, `k=2 diag {9,6}->R90^{r2d}(c)`, `k=2 edge {12,5,3,10}->R90^{r2e}(c)`) independently in pure NumPy across all `128` tuples `(r1, r2d, r2e, r3)`:
- **128/128** verified strictly bijective, $C_4$-equivariant, exact 1-step invertible (inverse LUT matches `(-r3, r2d, -r2e, -r1)` bit-for-bit), and exact reflection-conjugate to `(-r1, r2d, -r2e, -r3)`.
- Exact partition under `chirality × time-reversal` yields **`48` conjugacy classes**.
- The `6` Phase-1 hitting rules in [phase1_c4_comp_census.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007i/phase1_c4_comp_census.csv) form exactly **`3` conjugacy classes**:
  1. `0_0_0_2` (`D_4`-equivariant, NOT self-inverse): `critters (0,0,0,2)` and its time-reverse `c4comp_2_0_0_0 (2,0,0,0)`.
  2. `1_0_0_3` (chiral `C_4`-only, **self-inverse** `LUT[LUT] == id`): `c4comp_1_0_0_3` and its spatial mirror `c4comp_3_0_0_1`.
  3. `1_1_0_3` (chiral `C_4`-only, **self-inverse** `LUT[LUT] == id`): `c4comp_1_1_0_3` and its spatial mirror `c4comp_3_1_0_1`.

### 2.2 Non-Trivial Nonlinearity & Damage-Spreading Proof for `c4comp_1_1_0_3`
To rule out any trivial affine shift or linear swap map, we checked $\mathbb{F}_2^4$-affinity (`lut(x ^ y) ^ lut(x) ^ lut(y) ^ lut(0) != 0`) and flipped **1 single bit** at the center `(32, 32)` of a `16×16` localized droplet (`p = 0.35`, `64×64` torus):

| Rule | $\mathbb{F}_2^4$-Affine Violations (`/256`) | Exact 2-Step Mass Err | Exact 20-Tick Reversal | 1-Bit Flip Hamming Damage at `t = 0, 2, 4, 10, 20, 40, 60, 80` |
|---|---:|---:|---|---|
| `critters (0,0,0,2)` | `168/256` | `0` | `True` | `1 -> 3 -> 13 -> 75 -> 121 -> 143 -> 133 -> 147` |
| **`c4comp_1_1_0_3 (1,1,0,3)`** | **`144/256`** | **`0`** | **`True`** | **`1 -> 3 -> 15 -> 43 -> 71 -> 121 -> 145 -> 171`** |
| `c4comp_1_0_0_3 (1,0,0,3)` | `144/256` | `0` | `True` | `1 -> 3 -> 11 -> 37 -> 59 -> 65 -> 65 -> 99` |

`c4comp_1_1_0_3` is unequivocally a **strongly nonlinear, chaotic-droplet-supporting reversible mass-conserving CA** (damage grows `1 -> 171` cells by `t = 80`), not a trivial affine shift map.

### 2.3 Exact Physics of the `1×3` Light-Speed Soliton & Why `c4comp_3_0_0_1` Reported `no_p4_template`
Standalone evolution reveals two key kinematic facts distinguishing the novel chiral classes (`1_0_0_3`, `1_1_0_3`) from `Critters`:
1. **Unbound 1-Cell Ballistic Radiation (`|v| = 1`, `P_min = 2`)**:
   - In `Critters`, an isolated 1-cell particle is **trapped** (`(r, c)` returns to `(r, c)` every 4 ticks, net velocity `v = (0, 0)`).
   - In `c4comp_1_1_0_3` and `c4comp_1_0_0_3`, every isolated 1-cell particle is a **free light-speed ballistic photon** (`P_min = 2`, `|v| = 1` cell/tick): parity `(0,0) -> (0, +2)` East, `(0,1) -> (+2, 0)` South, `(1,0) -> (-2, 0)` North, `(1,1) -> (0, -2)` West.
2. **Genuine Cooperative Binding of the `1×3` Bar (`(-2, 0)/2 = (-4, 0)/4`, speed `c = 1`)**:
   - At `t = 0`, placing `1×3` horizontally at parity `(1, 0)` (`(17, 16), (17, 17), (17, 18)`) binds its center pixel `(17, 17)` (which alone would travel **West** `(0, -2)`) so the entire triplet propagates **North** `(-2, 0)` per 2 ticks (`P_min = 2`).
   - Standalone ablation proves genuine cooperative binding: **neither `1×2` half survives alone** (`(17,16)+(17,17)` splits into `(13,16)` + `(16,20)` by `t=4`; `(17,17)+(17,18)` splits into `(13,18)` + `(17,13)` by `t=4`). In fact, all odd bars `1 × (2k+1)` propagate at `c = 1` via alternating even/odd `k = 2` edge-block handoffs!
3. **Why `c4comp_3_0_0_1` Reported `no_p4_template` While `c4comp_1_0_0_3` Reported `periods = [4, 8]`**:
   - Standalone replay of the exact 8 Phase-1 droplets (`SeedSequence([718, 18])`) confirms that **every single verified track across all four chiral rules** (`c4comp_1_0_0_3`, `c4comp_3_0_0_1`, `c4comp_1_1_0_3`, `c4comp_3_1_0_1`) is this exact same `P_min = 2` `1×3` / `3×1` bar soliton!
   - Because `c4comp_3_0_0_1` and `c4comp_1_0_0_3` are exact spatial mirrors, both possess the identical `P_min = 2` soliton. Neither detected it at `P = 2` because a `c = 1` bar crossing 32 rows of a `64×64` torus almost always kisses a stray 1-cell particle on at least one even frame; `c4comp_1_0_0_3` happened by seed realization to evade touches on a `t mod 4` grid (`periods = [4, 8]`), whereas `c4comp_3_0_0_1` only evaded touches on a `t mod 8` grid (`periods = [8]`, triggering `no_p4_template`).

### 2.4 Complete Standalone 92-Placement (6-Class) Replay of `c4comp_1_1_0_3`
Replayed all `84` sweep + `8` off-path placements of `c4comp_1_1_0_3` in pure NumPy against [phase2_scattering_assignments.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007i/phase2_scattering_assignments.csv) and [phase2_unique_classes.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007i/phase2_unique_classes.csv): **`0/92` mismatches**, exact `max_mass_error = 0` on every even tick through `t = 240`, exact **`10` ordered contacts** collapsing to **`6` unique $C_4$+exchange classes** (`2/6` single-orbit, `0/6` exact pairs, `4/6` composite dissociation):

| Class | Member Coords `(angle, dl, b)` | First Contact | Outgoing `1×3` Soliton | Physical Fate of All 6 Conserved Particles (`t = 56..96`) |
|---:|---|---:|---|---|
| 1 | `(90, 0, -2); (90, 1, -2)` | `22` | `1` (`v = (0, -2)/2` West) | **2-to-1 fragmentation (`3 + 3 -> 3 + 1 + 1 + 1`)**: one intact `1×3` bar + **3 unbound 1-cell light-speed photons** flying N, W, S (`comp_sizes = [1, 1, 1, 3]`). |
| 2 | `(90, 0, -1); (90, 1, -1)` | `22` | `0` | **Complete dissociation (`3 + 3 -> 6 × 1`)**: both bars shatter into **6 unbound 1-cell light-speed photons** (`3 S, 2 E, 1 W`; `comp_sizes = [1,1,1,1,1,1]`). |
| 3 | `(90, 0, 0); (90, 1, 0)` | `23` | `0` | **Complete dissociation (`3 + 3 -> 6 × 1`)**: both bars shatter into **6 unbound 1-cell light-speed photons** (`3 E, 2 S, 1 N`; `comp_sizes = [1,1,1,1,1,1]`). |
| 4 | `(90, 0, 1); (90, 1, 1)` | `25` | `1` (`v = (-2, 0)/2` North) | **2-to-1 fragmentation (`3 + 3 -> 3 + 1 + 1 + 1`)**: one intact `1×3` bar + **3 unbound 1-cell light-speed photons** flying E, N, W (`comp_sizes = [1, 1, 1, 3]`). |
| 5 | `(180, 0, -2)` | `24` | `0` | **Complete dissociation (`3 + 3 -> 6 × 1`)**: all 6 particles radiate away as free 1-cell photons (`2 N, 2 S, 1 E, 1 W`). |
| 6 | `(180, 1, 1)` | `25` | `0` | **Complete dissociation (`3 + 3 -> 6 × 1`)**: all 6 particles radiate away as free 1-cell photons (`2 N, 2 S, 1 E, 1 W`). |

*(Bonus standalone check on the other novel chiral class `c4comp_1_0_0_3` with its `1×3` soliton yields the exact same physics: `8` ordered contacts, `4/8` single-orbit fragmentation, and **`0/8` exact elastic pairs**.)*

**Physical Synthesis**: Unlike `Critters`, where an isolated 1-cell particle is confined (`v = 0`) so two colliding gliders are kinematically forced into elastic 2-to-2 pairs (`5/9`) or 1-glider + bound 4-cell oscillator (`4/9`), both novel chiral classes possess an open **1-cell ballistic ionization channel** (`3 + 3 -> 3 + 1 + 1 + 1` or `6 × 1`). Thus `c4comp_1_1_0_3` cleanly proves that **microscopic reversibility + exact 2-step mass conservation do NOT suffice for elastic composite-soliton pair survival**.

---

## 3. Independent Standalone Check B — `Critters`, `Conway Life`, `HighLife`, Bystanders, Disagreement Forensics, & Nulls

### 3.1 Zero Sweep Truncation (All 24 Sweeps) & Multi-Rule Bystander Immunity (58/58)
- **All `24` `(rule, angle, dl)` sweeps** verified directly against [phase2_scattering_assignments.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007i/phase2_scattering_assignments.csv): minimum left zero-contact margin is **`5`** (`conway_life` & `highlife` `(90, 0)`), minimum right zero-contact margin is **`6`** (all `>= 5`, exceeding the pre-registered `>= 3` threshold). All `48` off-path controls (`b = +-24`) have **`0/48`** false contacts.
- **All `58` Gate B0+ bystanders** in [phase2_bystander_calibration.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007i/phase2_bystander_calibration.csv) independently replayed in pure NumPy:
  - `conway_life`: **`0/23`** false contacts, **`23/23`** exact unperturbed recoveries (Session-11 glider anchor `(32, 32)`).
  - `highlife`: **`0/23`** false contacts, **`23/23`** exact unperturbed recoveries.
  - `critters`: **`0/12`** false contacts, **`12/12`** exact unperturbed recoveries; all `12` odd-corner `(2k+1, 2m+1)` blocks verified strictly period-4 stationary breathing blocks passing within exact Chebyshev distance **`3`** (`<= 4` per spec) of the moving Critters glider during `t in [56, 96]`.

### 3.2 Complete 460-Placement Standalone Replay (`Critters`, `Conway Life`, `HighLife`)
Pure-NumPy standalone replay reproduced **100% of placements (`0/460` mismatches)** and **100% of unordered $D_4$+exchange symmetry keys**:

| Rule | Replayed Placements | Mismatches | Ordered Contacts | Unique $D_4$/$C_4$+Exch Classes | Unique Any-Orbit | Unique Exact Pair | Max Mass Err | Classifier Disagreements |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `critters` | `92` | **`0`** | `16` | **`9`** | **`9/9` (`1.000`)** | **`5/9` (`0.556`)** | `0` | `0` |
| `c4comp_1_1_0_3` | `92` | **`0`** | `10` | **`6`** | `2/6` (`0.333`) | `0/6` (`0.000`) | `0` | `0` |
| `conway_life` | `184` | **`0`** | `64` | **`45`** | `1/45` (`0.022`) | `0/45` (`0.000`) | `133` | `3` (`2` unique classes) |
| `highlife` | `184` | **`0`** | `64` | **`45`** | `1/45` (`0.022`) | `0/45` (`0.000`) | `110` | `0` |

- `critters` unique-class channel breakdown independently verified: `4` shifted/backscattered `exact_full_pair`, `1` `exact_unperturbed_recovery` (`(180,0,-1);(180,0,1)`), and `4` `single_orbit_plus_oscillator` (stationary periods `4, 12, 8, 4`).
- `conway_life` lone full-orbit survivor: `(90, 1, -4)` (`empty_recoil`, 2-to-1 recoil).
- `highlife` lone full-orbit survivor: `(180, 1, -2); (180, 3, 2)` (`empty_recoil`, 2-to-1 recoil).

### 3.3 Forensics of the 3 Conway Life Classifier Disagreements vs. HighLife (`B6`)
Standalone pure-NumPy inspection of all `3` Conway Life placements where `tracker_any_mobile = 1` and `full_orbit_any = 0` (`(90, 1, 0)` and exact $D_4$+exchange mirror pair `(180, 1, 2); (180, 3, -2)`) proves they are **genuine late-emitted gliders from expanding methuselah clouds**, NOT detector artifacts:

| Placement `(angle, dl, b)` | Symmetry Class | Life Mass (`t = 48 -> 56 -> 96 -> 120`) | Earliest Intact 33-Tick Glider Start `t0` | HighLife First `B6` Divergence Tick | HighLife Mass (`t = 48 -> 56 -> 96 -> 120`) |
|---|---|---|---:|---:|---|
| `(90, 1, 0)` | Singleton | `24 -> 18 -> 66 -> 101` | **`t0 = 60`** (`0` at `56, 58`; `1` for all `t0 >= 60`) | **`t = 20`** | `11 -> 21 -> 56 -> 110` (no glider in `[56, 64]`) |
| `(180, 1, 2)` | Twin A | `16 -> 22 -> 55 -> 81` | **`t0 = 64`** (`0` at `56..62`; `1` for all `t0 >= 64`) | **`t = 25`** | `22 -> 14 -> 68 -> 106` (no glider in `[56, 64]`) |
| `(180, 3, -2)` | Twin B | `21 -> 20 -> 60 -> 82` | **`t0 = 64`** (`0` at `56..62`; `1` for all `t0 >= 64`) | **`t = 24`** | `16 -> 13 -> 61 -> 105` (no glider in `[56, 64]`) |

Because `B6` (6-neighbor birth) fires during the early collision phase (`t = 20, 25, 24`), `HighLife` evolves into a different methuselah cloud that emits no glider in `t0 in [56, 64]`, yielding `0` disagreements. Note that even if Conway Life's `2` late-emitting methuselah classes are counted as survivors (`3/45 = 6.7%`), Conway Life remains well below the `15%` dissipative cap (`0/45` exact pairs).

### 3.4 Fresh Independent-Source Null Suite Audit (`0/120`, Zero Source Reuse)
Verified [phase1_nulls.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007i/phase1_nulls.csv) and lines 581–613 of [run_exp007i.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007i/run_exp007i.py#L581-L613):
- `30` iid Bernoulli white-noise trajectories (`p = 0.05`, `64×64`, `180` ticks): **`0/30`** raw FPs.
- `30` iid Bernoulli white-noise trajectories (`p = 0.15`, `64×64`, `180` ticks): **`0/30`** raw FPs.
- `60` independent-source frame-shuffled trajectories (`20` fresh `critters`, `20` fresh `conway_life`, `20` fresh `highlife`), each spawned from its own dedicated child of `SeedSequence([718, 18])`, evolved once, and shuffled once (**zero source history reuse**): **`0/60`** raw and verified FPs.

---

## 4. Stage 5 `OBJECTS` Conservative Ruling & Next-Step Requirements

**Ruling**: **HOLD Stage 5 `OBJECTS` at `1/4` (`Total Credited Evidence Ledger = 10/28`).**

Under the Week 1 Astra rubric in [progress.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/assets/progress.json) (`check 2 = "held": a predeclared empirical test holds out of sample or a scoped mathematical claim has a proof`) and the frozen Stage Promotion Policy in [SPECIFICATION.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007i/SPECIFICATION.md):
1. Both predeclared hypotheses **`H042a`** and **`H042b`** returned **`pass = false`**. Retroactively carving `c4comp_1_1_0_3` out of Gate 4 or relaxing Gate 3 after seeing the outcomes would be textbook post-hoc threshold drift (violating Golden Library Rule #2).
2. Uncovered implementation defects in [run_exp007i.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007i/run_exp007i.py) (omitted intermediate-frame claiming causing 2× Life/HighLife double-counting and a latent `tr_pair` risk, plus sub-harmonic `P_min = 2 -> P = 4, 6, 8` aliasing) must be corrected cleanly before any prospective `OBJECTS` promotion gate is evaluated.

**Concrete Path to a Clean `OBJECTS = 2/4` Promotion**:
- **Fix both detector defects** (restore intermediate-frame claiming and enforce strict minimal period `P_min` in `verify_vacuum_soliton`).
- **Unify the co-primary classifier window** (require both tracker and full-orbit verifier to test exact `t0 = 56` through `t = 96`, or test the exact same `t0 in [56, 64]` launch window).
- **Test the sharpened mechanistic hypothesis prospectively** (or supply a scoped formal proof): distinguish **(i) reversible + mass-conserving + confined 1-cell sector** (`Critters`, `c4comp_2_0_0_0`, and other 1-cell-confined reversible block CAs) from **(ii) reversible + mass-conserving + open 1-cell radiation** (`c4comp_1_1_0_3`, `c4comp_1_0_0_3`) and **(iii) dissipative** (`Conway Life`, `HighLife`), scoped explicitly to supplied periodic lattices rather than coordinate-free emergence.
