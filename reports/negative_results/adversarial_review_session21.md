# Role 6 Independent Adversarial Review — Session 21 (`EXP-007j`, `H045a` & `H045b`)

**Date**: 2026-12-24  
**Reviewer**: Role 6 (Independent Skeptical Reviewer)  
**Scope**: Pre-registration audit, automated tests, CSV-to-JSON re-aggregation, standalone pure-NumPy kernel replay (zero imports from `run_exp007j.py`, `run_exp007i.py`, or `run_exp007h.py`), exact microscopic forensics of all three failed `H045b` sub-gates (`g4`, `g6`, `g7`), and conservative Stage 5 `OBJECTS` promotion ruling for `EXP-007j`.  
**Audit Mode**: Strictly read-only inspection and in-memory standalone verification (no modifications to experiment code, archived results, or git history).

---

## Executive Verdicts & Stage Ledger

| Target | Pre-Registered Outcome | Role 6 Independent Verdict | Stage Ledger Impact |
|---|---|---|---|
| **`H045a`** (Clean minimal-period single-count detector, fresh `0/120` independent-source nulls, `58/58` multi-rule bystanders) | `pass = true` (`g1, g2, g3` all PASS) | **CLEANLY `[OBSERVED]`**. Restored intermediate-frame claiming fixes Session 18's `2×` Moore-glider double-counting (`1×` verified); strict minimal-period certification recovers all 5 expected minimal periods (`4, 2, 2, 4, 4`) on fresh disjoint `SeedSequence([721, 22])`; exact `0/120` independent-source null FPs (`0/60` white noise + `0/60` zero-reuse shuffles across all 5 rules); exact `58/58` Gate B0+ bystander immunity (`0/58` false contacts, `58/58` intact recoveries). *(Minor spec-fidelity note: Critters bystanders ran on `96×96` via `sim7i` rather than `128×128` as written in Spec Section 3.3, though `96×96` remains wrap-free for speed-`c/2` Critters over 96 ticks.)* | Detector & null gate verified |
| **`H045b`** (Quantitative kinematic 1-cell radiation-channel mechanism across all 5 rules) | `pass = false` (`g5` PASS; `g4, g6, g7` FAIL) | **STRICTLY `[REFUTED]`** under pre-registered gates `g4` (`disagree = 8` on `c4comp_1_0_0_3`, `6` on `c4comp_1_1_0_3`), `g6` (`c4comp_1_0_0_3` has `4 < 6` unique classes), and `g7` (`conway_life` has `37 < 40` unique classes vs `highlife` `45`). **Verified physical radiation-channel separation stands 100% independently confirmed**: closed 1-cell channel `Critters` (`0/4` ballistic parities, `0/9` photons, `9/9` any-orbit, `5/9` exact pairs, `m_err = 0`) cleanly separates from open 1-cell channel `c4comp_1_0_0_3` & `c4comp_1_1_0_3` (`4/4` ballistic parities, `4/4` & `6/6` = `100%` photon emission, `0/4` & `0/6` exact pairs, `m_err = 0`) and dissipative `Conway Life` & `HighLife` (`0/4` ballistic parities, `m_err = 133 / 110`, `0/37` & `0/45` pairs, `1/37` & `1/45` single-orbit). | **`OBJECTS` remains `1/4`** |
| **Stage 5 `OBJECTS` Promotion** (`1/4` vs. `2/4`) | Pre-registered policy requires BOTH `H045a` and `H045b` to pass prospectively | **HOLD AT `1/4` (`Total Credited Evidence Ledger = 11/28`)**. Under the Week 1 Astra rubric (`check 2 = "held"`), Golden Library Rule #2 (Zero Definition Drift), and `SPECIFICATION.md`'s explicit Stage Promotion Policy, `OBJECTS` cannot be promoted when `H045b` failed `3/4` scattering gates and Role 6 forensics uncovered two real geometry/wrap defects (`128×128` fails wrap-freeness for `2c` counter-propagating solitons at `t = 86/88`, and `perp = (±1, ±1)` skips half of the 2D `(r + c) mod 2` diagonal offset lattice for Moore gliders). | **No stage promotion (`11/28`)** |

---

## 1. Protocol, Pre-Registration, Tests, Budgets & Re-Aggregation Audit

Audited against all five Golden Library Mathematical & Verification Discipline rules in [AGENTS.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/AGENTS.md):

1. **Rule 1 (Strict Separation of Specs from Implementations) — PASS**:
   - Verified via `git log -n 6 --stat`: commits `053fffc` (`02:45:52Z`), `659416b` (`02:46:29Z`), and `99c60b1` (`02:49:13Z`) froze [SPECIFICATION.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007j/SPECIFICATION.md) strictly before creation and execution of [run_exp007j.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007j/run_exp007j.py) and `results/EXP-007j/` (provenance timestamp `2026-12-24T02:50:53Z` in [provenance.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007j/provenance.json); all run artifacts remain untracked in working tree awaiting review).
   - Automated unit tests executed cleanly: `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider tests/test_session21.py` -> **`3 passed in 2.31s`** (exit code `0`).
   - Compute & storage budgets satisfied: wall-clock runtime **`82.89 s <= 180 s`** ([summary.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007j/summary.json)); total disk footprint under `results/EXP-007j/` is **`105,782` bytes (`0.101 MB <= 15 MB`)**.
   - Independent CSV-to-JSON re-aggregation of [phase1_nulls.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007j/phase1_nulls.csv), [phase1_bystanders.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007j/phase1_bystanders.csv), [phase2_assignments.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007j/phase2_assignments.csv), and [phase2_unique_classes.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007j/phase2_unique_classes.csv) against [summary.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007j/summary.json) confirmed **`0` discrepancies** across every count, rate, channel breakdown, truncation check, disagreement tally, and all `9` gate booleans.

2. **Rule 2 (Definition-Fidelity & Anti-Vacuity Guard) — THREE DESIGN/FIDELITY DEFECTS UNCOVERED**:
   - **Defect 1 (False Wrap-Free Claim on `128 × 128` for Two-Body Counter-Propagating Speed-`c` Scattering -> Caused `g4` Failure)**: Spec Section 1 claimed `128 × 128` guarantees zero torus wrap over `96` ticks. That holds only for *single-particle* self-wrap (`96 < 128`), **not** for two counter-propagating (`180°`) speed-`c` solitons whose relative closing speed is **`2c = 2` cells/tick** (producing an antipodal re-encounter at `t = 24 + 64 = 88` and `t = 22 + 64 = 86`, squarely inside `[56, 96]`).
   - **Defect 2 (Incomplete Half-Lattice Diagonal Sweep for Moore Gliders -> Caused `g7` Failure)**: Sweeping `b` along `perp = (±1, ±1)` shifts `r + c` strictly by `±2` (even), silently skipping one full checkerboard parity of `(r + c) mod 2` on every `(angle, dl)` slice. Neither `37` (`conway_life`) nor `45` (`highlife`) is symmetry-complete (`71` distinct classes exist on the full 2D offset lattice!).
   - **Defect 3 (Minor Board-Size Drift in Gate B0+ Critters Bystanders)**: Spec Section 3.3 specified `128 × 128` for Critters bystanders, whereas [run_exp007j.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007j/run_exp007j.py#L445) delegated to `sim7i.run_multirule_bystander_gate_b0_plus`, which placed the 12 Critters odd-corner blocks on **`96 × 96`** (verified by `r in [69, 85], c in [43, 53]` in [phase1_bystanders.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007j/phase1_bystanders.csv)). While `96 × 96` does not invalidate bystander immunity for speed-`c/2` Critters (`48 < 96`), it is an exact spec-vs-code drift to clean up.

3. **Rule 3 (Zero Placeholders & Hard Convergence) — PASS**: Zero placeholders or silent fallbacks; all failed gates reported transparently (`H045b_pass: false`).
4. **Rule 4 (Independent Kernel Replay & Comparator Verification) — PASS**: All 5 rules' 1-cell channels, all `4` + `6` + `9` reversible colliding classes, all `14` disagreeing placements, both Moore glider lattices, and all `58` bystanders were replayed in standalone pure NumPy with zero imports from the experiment codebase.
5. **Rule 5 (Immutable Provenance & Locked Scope) — PASS**: Fresh disjoint `SeedSequence([721, 22])` stream (strictly separate from Sessions 17–18 and the `[721, 21]` feasibility check), zero source reuse in nulls, and untouched archived results.

---

## 2. Independent Standalone Check A — 1-Cell Ballistic Channel & Reversible Scattering Replay

Using a completely decoupled pure-NumPy Margolus LUT (`(r1, r2d, r2e, r3)` with clockwise `R90`) and Moore B/S stepper:

### 2.1 Programmatic 1-Cell Kinematic Channel Certification (`32 × 32`, `16` ticks)
- `critters (0,0,0,2)`: **`0/4`** ballistic parities (`is_1cell_ballistic = False`; isolated 1-cell oscillates locally with period 4, net `v = (0, 0)`).
- `c4comp_1_0_0_3 (1,0,0,3)`: **`4/4`** ballistic parities (`is_1cell_ballistic = True`; `(0,0)->(0,+2)`, `(0,1)->(+2,0)`, `(1,0)->(-2,0)`, `(1,1)->(0,-2)`).
- `c4comp_1_1_0_3 (1,1,0,3)`: **`4/4`** ballistic parities (`is_1cell_ballistic = True`; identical 4 light-speed `|v| = 1` channels).
- `conway_life (B3/S23)` & `highlife (B36/S23)`: **`0/4`** ballistic parities (isolated 1-cell dies at `t = 1`).

### 2.2 Complete Standalone `128 × 128` (and `256 × 256` Infinite-Domain) Replay of `c4comp_1_0_0_3` (`4` Classes) & `c4comp_1_1_0_3` (`6` Classes)

| Rule | Unique Class Coords | Standalone `m_err` | CSV `ph_128` | Standalone `ph_128` | Standalone `ph_256` (Wrap-Free) | `128 × 128` Late Grazing Tick | Surviving `1×3` Bars | Exact Pair |
|---|---|---:|---:|---:|---:|---|---:|---:|
| `c4comp_1_0_0_3` | `(90,0,-1);(90,1,-2)` | `0` | `3` | **`3`** | **`3`** | none | `1` (`3 + 3 × 1`) | `0` |
| `c4comp_1_0_0_3` | `(90,0,0);(90,1,-1)` | `0` | `4` | **`4`** | **`6`** | `t = 88` (`[1,1,1,1,2]`) | `0` (`6 × 1`) | `0` |
| `c4comp_1_0_0_3` | `(90,0,1);(90,1,0)` | `0` | `4` | **`4`** | **`6`** | `t = 86` (`[1,1,1,1,2]`) | `0` (`6 × 1`) | `0` |
| `c4comp_1_0_0_3` | `(90,0,2);(90,1,1)` | `0` | `3` | **`3`** | **`3`** | none | `1` (`3 + 3 × 1`) | `0` |
| `c4comp_1_1_0_3` | `(90,0,-1);(90,1,0)` | `0` | `3` | **`3`** | **`3`** | none | `1` (`3 + 3 × 1`) | `0` |
| `c4comp_1_1_0_3` | `(90,0,0);(90,1,1)` | `0` | `4` | **`4`** | **`6`** | `t = 88` (`[1,1,1,1,2]`) | `0` (`6 × 1`) | `0` |
| `c4comp_1_1_0_3` | `(90,0,1);(90,1,2)` | `0` | `4` | **`4`** | **`6`** | `t = 90` (`[1,1,1,1,2]`) | `0` (`6 × 1`) | `0` |
| `c4comp_1_1_0_3` | `(90,0,2);(90,1,3)` | `0` | `3` | **`3`** | **`3`** | none | `1` (`3 + 3 × 1`) | `0` |
| `c4comp_1_1_0_3` | `(180,0,-2)` | `0` | `2` | **`2`** | **`6`** | `t = 88, 90` (`[1,1,1,1,2]`) | `0` (`6 × 1`) | `0` |
| `c4comp_1_1_0_3` | `(180,1,1)` | `0` | `2` | **`2`** | **`6`** | `t = 86, 88` (`[1,1,1,1,2]`) | `0` (`6 × 1`) | `0` |

**Result**: **`4/4` (`100%`)** of `c4comp_1_0_0_3` classes and **`6/6` (`100%`)** of `c4comp_1_1_0_3` classes emit free 1-cell ballistic photons with **`0/4`** and **`0/6`** exact pairs and exact **`0`** even-tick mass error. Moreover, evolving the `t = 50` post-collision states on an unbounded `256 × 256` lattice reveals that **every single dissociation class actually dissociates completely into all `6/6` unbound 1-cell ballistic photons** — the lower `ph_128 = 4` and `2` counts on `128 × 128` were caused solely by antipodal photon-photon grazing at `t = 86, 88, 90`!

---

## 3. Independent Standalone Check B — Exact Forensics of All Three Failed `H045b` Sub-Gates

### 3.1 Forensics of Gate `g4`: Exact Cause of the `8` (`c4comp_1_0_0_3`) and `6` (`c4comp_1_1_0_3`) Classifier Disagreements
Inspection of [phase2_assignments.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007j/phase2_assignments.csv) reveals that **ALL `14/14` classifier disagreements occur on `angle = 180`, `true_contact = 0`, `exact_late_superposition = 1` (`no_contact_exact`) placements**:
- `c4comp_1_0_0_3` (`8` rows): `(180, dl=0, b in {-1, 0, 1, 2})` and `(180, dl=1, b in {-1, 0, 1, 2})`.
- `c4comp_1_1_0_3` (`6` rows): `(180, dl=0, b in {-1, 0, 1})` and `(180, dl=1, b in {-2, -1, 0})`.

**Exact Mechanism (Proven to the Tick)**:
- Two counter-propagating (`180°`) speed-`c` (`|v| = 1` cell/tick) `1×3` bars have relative closing speed **`2c = 2` cells/tick**. After passing near each other at `t* = 24` (`dl = 0`) or `t* = 22` (`dl = 1`), they re-encounter each other on the **opposite side of the `128 × 128` torus** after `128 / 2 = 64` ticks — at **`t = 88`** (`dl = 0`) and **`t = 86`** (`dl = 1`), right inside the `[56, 96]` late evaluation window!
- Because the bars are transparent to each other on these placements (`exact_late_superposition = 1`), Classifier 2 (`full_orbit`) correctly reports `full_orbit_any = 1, full_orbit_pair = 1`.
- However, on that single antipodal crossing tick (`t = 88` or `t = 86`), the two `1×3` bars transiently become 8-adjacent and merge into a single 6-cell component (`cc8_sizes = [6]` instead of `[3, 3]`), cutting Classifier 1's isolated-component track short at `t = 84` or `86` (`span_ticks = 28/30 < 40`), so Classifier 1 reports `tracker_any_aligned = 0, tracker_pair_aligned = 0`!
- **Standalone Fix Verification**: Re-running the exact same `180°` sweeps on **`H = 160`** (where `24 + 160/2 = 104 > 96`) reduces late-window non-contact component merges in `[56, 96]` from **`8` and `6`** to **`0` and `0`**!

### 3.2 Forensics of Gate `g7`: Why `conway_life` Had `37` Unique Classes While `highlife` Had `45` (and Why BOTH Missed Half the Lattice!)
In [phase1_templates.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007j/phase1_templates.json), `conway_life` harvested a SW glider (`dr = +1, dc = -1`) in `start_phase in {0, 2}`, whereas `highlife` harvested a NE glider (`dr = -1, dc = +1`) in `start_phase in {1, 3}`.

**Exact Geometric Bug Proven**:
1. For a diagonal Moore glider (`dr = ±1, dc = ±1`), the transverse sweep vector in [run_exp007j.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007j/run_exp007j.py#L494-L495) is `perp = (±1, ±1)`. Stepping `b * perp` changes the transverse coordinate `r + c` by **`±2b` (strictly even)**, **never sampling the opposite `(r + c) mod 2` checkerboard parity** on any `(angle, dl)` slice!
2. Standalone evaluation across all 4 starting phases of a SW Conway Life glider reproduces the exact split:
   - `start_phase in {0, 2}`: `center_r + center_c (mod 2)` across `dl = 0, 1, 2, 3` at `90°` is **`[0, 1, 1, 1]`**. Because `dl = 1` and `dl = 3` (which are mirror-image glider phases under bisector reflection + particle exchange) land on the **same** parity `1`, all `9` contacts of `(90, 3, b)` collapse as exact $D_4$+exchange duplicates of `(90, 1, -b)`, yielding `19` (`90°`) + `18` (`180°`) = **`37`** unique classes (failing `g7`'s `>= 40` gate!).
   - `start_phase in {1, 3}`: `center_r + center_c (mod 2)` across `dl = 0, 1, 2, 3` at `90°` is **`[1, 1, 0, 0]`**. Because `dl = 1` (parity `1`) and `dl = 3` (parity `0`) land on **opposite** parities, they do not collapse, yielding `28` (`90°`) + `17` (`180°`) = **`45`** unique classes!
3. **Critical Completeness Finding**: Sweeping **both** checkerboard parities (`(-b, b)` and `(-b, b + 1)`) in standalone Conway Life reveals **`38`** (`90°`) + **`33`** (`180°`) = **`71`** distinct $D_4$+exchange colliding classes on `[1, 48]`. Thus the `EXP-007i` (`45`) and `EXP-007j` (`37` / `45`) Moore glider sweeps were **phase-dependent partial slices**, not symmetry-complete censuses!

### 3.3 Forensics of Gate `g6`: Why `c4comp_1_0_0_3` Had `4` Unique Classes While `c4comp_1_1_0_3` Had `6` — Genuine `r2d = 0` Physics!
Exhaustive standalone pure-NumPy enumeration of head-on (`180°`) South-vs-North `1×3` bar crossings across **all** longitudinal parities `dl in {0, 1}` and **all** transverse offsets `b in [-6, 6]` proves this is **100% genuine physics of `r2d = 0` vs `r2d = 1`**, NOT a missed-collision bug:
- At the exact head-on crossing tick (`t = 16`, even partition), the sole `2×2` Margolus block shared by the two counter-propagating `1×3` bars has `ca = 1, cb = 1`, **`raw_code = 6`** (a **`k = 2` diagonal block**).
- In **`c4comp_1_0_0_3` (`r2d = 0`)**: `LUT[6] = 6` (**identity**!) -> `dev_at_t+1 = False`. Every single `180°` head-on encounter across all `(dl, b)` meets exclusively in diagonal `k = 2` blocks (or disjoint blocks), so the two `1×3` bars are **100% mutually transparent (exact zero-interaction pass-through) at `180°`**. Only the **`4`** `90°` colliding classes exist!
- In **`c4comp_1_1_0_3` (`r2d = 1`)**: `LUT[6] = 9` (**90° diagonal swap**!) -> `dev_at_t+1 = True`, opening exactly **`2`** head-on grazing dissociation classes (`(180, 0, -2)` and `(180, 1, 1)`), yielding `4 + 2 = 6` total classes!

---

## 4. Independent Standalone Check C — Nulls, Single-Count Fix, Bystanders, & `Critters` Replay

- **Fresh Independent-Source Null Suite (`0/120`, Zero Source Reuse)**: Verified directly in [phase1_nulls.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007j/phase1_nulls.csv) and [run_exp007j.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007j/run_exp007j.py#L418-L442): `30` white noise `p = 0.05` (`0/30`), `30` white noise `p = 0.15` (`0/30`), and `60` independent-source even-frame shuffles (`12` per each of the `5` rules, each spawned from its own dedicated `SeedSequence([721, 22])` child and used once: `0/60` raw and verified FPs).
- **Single-Count Life Glider (`1×`)**: Verified via restored intermediate-frame claiming ([run_exp007j.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007j/run_exp007j.py#L254-L265)) and passing unit test `test_single_count_life_glider_no_double_counting` (`len(raw) == 1`, `len(vac) == 1`, `period == 4`).
- **Gate B0+ Multi-Rule Bystander Immunity (`58/58`)**: Standalone pure-NumPy replay confirmed **`0/23`** false contacts & **`23/23`** exact recoveries on `conway_life`, **`0/23`** & **`23/23`** on `highlife`, and **`0/12`** & **`12/12`** on `critters` (on `96 × 96`, as noted in Section 1).
- **`Critters` Complete `128 × 128` Full-Orbit Replay**: Standalone pure-NumPy replay of all `9` unique $D_4$+exchange classes confirmed **`9/9`** exact matches (`m_err = 0`, `0/9` free 1-cell photons, `9/9` any-orbit survival, `5/9` exact 2-to-2 pairs including `1` unperturbed recovery at `(180,0,-1);(180,0,1)`, `0` classifier disagreements).
- **Dissipative Benchmarks (`Conway Life` & `HighLife`)**: `0` classifier disagreements across all sweep placements (`4` late-emitted `t0 >= 60` Conway Life methuselah placements cleanly separated into diagnostic `late_emitted_after_56`), `1/37` (`2.7%`) and `1/45` (`2.2%`) full-orbit survival, `0/37` and `0/45` exact pairs, `0/37` and `0/45` free 1-cell photons.

---

## 5. Conservative Stage 5 `OBJECTS` Ruling & Exact Path to `2/4`

**Binding Role 6 Ruling**: **HOLD Stage 5 `OBJECTS` at `1/4` (`Total Credited Evidence Ledger = 11/28`).**

1. **Strict Pre-Registration Enforcement**: [SPECIFICATION.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007j/SPECIFICATION.md) explicitly required BOTH `H045a` and `H045b` to pass prospectively before reviewing `OBJECTS` for `1/4 -> 2/4`. `H045b` returned `pass = false` (`3/4` scattering gates failed). Under the Week 1 Astra rubric (`check 2 = "held": a predeclared empirical test holds out of sample`) and Golden Library Rule #2 (Zero Definition Drift), post-hoc gate waiving is prohibited.
2. **Genuine Experimental-Geometry Defects Remain Unrepaired in Primary Data**: Even beyond the pre-registered threshold misses, Role 6 forensics proved that `128 × 128` violated its own wrap-free specification for `2c` counter-propagating solitons (causing all `14` disagreements and under-counting `6/6` dissociation photons as `4` or `2`), and that the diagonal Moore sweep `b * (±1, ±1)` omitted half of the 2D `(r + c) mod 2` offset lattice (making `37` vs `45` a phase-dependent partial slice of `71` true classes).

**Clean, Airtight Prospective Blueprint (`EXP-007k`) for `OBJECTS: 1/4 -> 2/4` (Hard-Capped at `2/4` on Supplied Periodic Lattices)**:
1. **Expand torus to `H = 160` (or `192`)** so `t* + H/2 = 24 + 80 = 104 > 96` (strictly `2c`-wrap-free for counter-propagating speed-`c` solitons AND 1-cell photons; eliminates all `14` disagreements and recovers `6/6` true photons), and run Critters bystanders on the exact board size declared in the spec.
2. **Sweep both `(r + c)` checkerboard parities** for diagonal Moore gliders (`(b * perp_r, b * perp_c)` and `(b * perp_r, b * perp_c + 1)`), recovering the true phase-invariant complete census (`71` $D_4$+exchange classes for both `conway_life` and `highlife`).
3. **Pre-register the exact verified `r2d = 0` vs `r2d = 1` head-on physics**: test BOTH the 1-cell radiation-channel separation (`Critters` `0%` photons / `>= 50%` pairs vs `c4comp_1_0_0_3` & `c4comp_1_1_0_3` `100%` photons / `0%` pairs, with `>= 4` classes on `c4comp_1_0_0_3` and `>= 6` on `c4comp_1_1_0_3`) AND the sharp `r2d` prediction (`0` head-on `180°` contacts in `r2d = 0` `c4comp_1_0_0_3` vs `2` dissociating head-on classes in `r2d = 1` `c4comp_1_1_0_3`).
