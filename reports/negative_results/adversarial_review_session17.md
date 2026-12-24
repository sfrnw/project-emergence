# Role 6 Independent Adversarial Review — Session 17 (`EXP-007h` + Post-Hoc Verification of `EXP-008k/l` & `EXP-007h`)

**Date**: 2026-12-24  
**Reviewer**: Role 6 (Independent Skeptical Reviewer)  
**Scope**: Post-hoc transport repairs of `EXP-008k` (`H039a/b`) and `EXP-008l` (`H040a/b`); `EXP-007h` (`H041a`, `H041b`) archived run vs. repaired replay (`reports/verification/objects/corrected/`); targeted verification tests (`test_session15.py`, `test_session16.py`, `test_session17.py`).  
**Audit Mode**: Strictly read-only inspection and in-memory standalone verification (no modifications to experiment code, archived data, or git history).

---

## Executive Verdicts & Stage Ledger

| Target | Pre-Registered / Repaired Status | Role 6 Independent Verdict | Stage Ledger Impact |
|---|---|---|---|
| **`EXP-008k` (`H039a`, `H039b`)** | Post-hoc OT repair (`reports/verification/ricci/EXP-008k/`) | **CLEANLY `[REFUTED]`** — Transport feasibility & vertex-order equivariance repaired (`<= 4.5e-13`), all 36 control snapshots bit-identical; strong-arm passes shift to `3/6, 2/6, 1/6` (all `< 5/6`). Global top-$3N$ selection and entropic-vs-exact LP caveats remain mandatory. | **`LOCALITY` remains `2/4`** |
| **`EXP-008l` (`H040a`, `H040b`)** | Post-hoc OT repair (`reports/verification/ricci/EXP-008l/`) | **CLEANLY `[REFUTED]`** — All 18 control snapshots bit-identical; `0/18` passes across every quadratic and monotonic arm; quadratic persistence collapses (`lcc_cap = 0.0183` and `0.1450` at $N=100$). | **`LOCALITY` remains `2/4`** |
| **`EXP-007h` (`H041a`)** | Archived & Repaired (`0/128` $C_4$ hits, `0/120` + `0/60` null FPs) | **CLEANLY `[REFUTED]` (with locked scope)** — Zero 8-connected `s in [2, 16]` composite solitons across all `128` $C_4$ rules on the 4 shared droplets (`160` ticks), zero false positives across `120` primary nulls and `60` independent-source shuffles. Does **not** exclude disconnected patterns, 1-cell free particles, or other initial states. | **`OBJECTS` remains `1/4`** |
| **`EXP-007h` (`H041b`)** | Archived: reversible arm missing; Repaired: numerical gates pass (`16/16` vs `2/27`) | **PROVISIONAL `PARTIAL [OBSERVED]` — REJECT STAGE PROMOTION** — Independent pure-NumPy replay confirms `96/96` placements bit-for-bit, `0/23` false contacts on Session 11 bystanders, and genuine Critters elastic/oscillator scattering with exact mass conservation. However, **four substantive design defects** (post-hoc detector repair, unordered $D_4$+exchange symmetry duplication collapsing `16 -> 9` Critters and `27 -> 19` Life distinct collision classes, off-center sweep truncation missing 4 Life contacts at `b = -6, -7`, and non-exchangeable deterministic Fisher testing across mismatched velocity/offset grids) preclude crediting `H041b` until a prospectively frozen matched-geometry confirmation (`EXP-007i`) passes in Session 18. | **`OBJECTS` remains `1/4`** |

**Total Credited Evidence Ledger**: **Remains `10/28`** (`Metric 3/4, Space 2/4, Locality 2/4, Time 1/4, Objects 1/4, Scale 1/4, Reality 0/4`). No stage promotion is authorized.

---

## Audit Part A — `EXP-008k` & `EXP-008l` Entropic-OT Transport Repair

### 1. Replay Integrity & Automated Checks
- Executed [check_replay.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/reports/verification/ricci/check_replay.py) (exit code `0`):
  - Verified unique 72-row keys (`mode, N, seed`) in both `EXP-008k` and `EXP-008l` archived vs. replayed tables.
  - Verified exact bit-for-bit array equality across all 5 archived weight checkpoints (`ep80, ep90, ep100, ep110, ep120`) for all **36** non-Ricci control runs in `EXP-008k` and all **18** non-Ricci control runs in `EXP-008l` (`54/54` control runs bit-identical).
  - Verified decision predicates and per-size pass summaries match [EXP-008k/summary.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/reports/verification/ricci/EXP-008k/summary.json) and [EXP-008l/summary.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/reports/verification/ricci/EXP-008l/summary.json):
    - `EXP-008k` max reversal curvature discrepancy across all 36 Ricci graphs: `4.472e-13` (archived weights), `3.922e-13` (replayed weights).
    - `EXP-008l` max reversal curvature discrepancy across all 54 Ricci graphs: `5.962e-13` (archived weights), `4.556e-13` (replayed weights).

### 2. Independent Six-Graph Equivariance, Marginal, and Exact-LP Audit
The shared damped-Newton Sinkhorn solver in [run_exp008k.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-008k/run_exp008k.py) (`eps = 0.05`, `OT_TOL = 1e-13`, `OT_MAX_ITER = 256`, raising `RuntimeError` on non-convergence) was independently audited across **6 graphs** (`ep120` top-$3N$ backbones) under both **true numeric-order vertex reversal** (`w[::-1, ::-1]` rebuilt via `extract_top_3n`) and **random vertex permutation** (`w[np.ix_(perm, perm)]` rebuilt via `extract_top_3n`), checking row/column uniform marginals and transpose symmetry on every single edge:

| Graph (`ep120`) | $N$ | $|E|$ | Mean $\kappa_\varepsilon$ | Reversal max $|\Delta\kappa|$ | Random-perm max $|\Delta\kappa|$ | Max row marginal err | Max col marginal err | Max $\|P(C)-P(C^T)^T\|_\infty$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Archived `8l` `ricci_quad_flat_asym_100_4` | 100 | 300 | `-0.128097` | `2.841e-13` | `1.458e-13` | `1.110e-16` | `9.243e-14` | `7.680e-14` |
| Replayed `8l` `ricci_quad_flat_asym_100_4` | 100 | 300 | `-0.029499` | `2.285e-13` | `2.162e-13` | `8.327e-17` | `7.988e-14` | `7.216e-14` |
| Replayed `8l` `ricci_quad_flat_sym_64_2` | 64 | 192 | `+0.610293` | `3.151e-13` | `3.151e-13` | `1.110e-16` | `7.760e-14` | `6.722e-14` |
| Replayed `8l` `ricci_mono_mid_100_0` | 100 | 300 | `-0.352955` | `2.461e-13` | `2.461e-13` | `8.327e-17` | `9.626e-14` | `9.356e-14` |
| Replayed `8k` `ricci_flow_mi_strong_100_0` | 100 | 300 | `-0.496682` | `2.396e-13` | `1.306e-13` | `8.327e-17` | `8.160e-14` | `8.082e-14` |
| Replayed `8k` `ricci_flow_mi_mild_64_1` | 64 | 192 | `+0.024080` | `2.668e-13` | `2.668e-13` | `8.327e-17` | `9.329e-14` | `7.462e-14` |

All six graphs satisfy vertex-reversal and random-permutation equivariance to `<= 3.15e-13` (`<< 1e-12`) and uniform marginal feasibility to `<= 9.63e-14` (`< 1e-13`).

### 3. Entropic OT (`eps = 0.05`) vs. Exact Unregularized HiGHS LP Quantification
Every edge of three $N=100$ graphs (`300` edges each) was solved independently with exact unregularized linear programming (`scipy.optimize.linprog(..., method="highs")`) and compared against the converged entropic OT curvature ($\Delta = \kappa_{\text{LP}} - \kappa_\varepsilon \ge 0$, since entropic transport cost satisfies $W_\varepsilon \ge W_1$):

| Graph (`ep120`, 300 edges) | Min $\Delta$ | Median $\Delta$ | Mean $\Delta$ | 95th pct $\Delta$ | Max $\Delta$ | Flat frac (Ent / LP) | Edges crossing $|\kappa|\le 0.15$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Archived `8l` `ricci_quad_flat_asym_100_4` | `-2.67e-15` | `6.18e-09` | `3.08e-05` | `1.22e-04` | `1.35e-03` | `0.1967 / 0.1967` | `0` |
| Replayed `8l` `ricci_quad_flat_asym_100_4` | `-1.78e-15` | `9.00e-09` | `5.17e-05` | `1.52e-04` | `4.26e-03` | `0.1867 / 0.1867` | `0` |
| Replayed `8k` `ricci_flow_mi_strong_100_0` | `-5.33e-15` | `1.30e-08` | `6.87e-05` | `2.84e-04` | `3.19e-03` | `0.1167 / 0.1167` | `0` |

- On the diagnostic archived edge `(52, 68)` of `ricci_quad_flat_asym_100_4` (`ep120`), exact HiGHS LP gives $\kappa_{\text{LP}} = 1/3 = 0.333333333333$, and the repaired entropic solver gives $\kappa_\varepsilon = 0.333333330619$ (bias `2.71e-9`), completely eliminating the archived 120-step solver's orientation-dependent error (`0.399694` vs. `0.342789`).
- **Remaining caveats (must stay attached to `EXP-008k/l`)**:
  1. **Strictly one-sided entropic bias**: Although small (`mean ~ 3–7e-5`, `max ~ 1.4–4.3e-3`, `0` boundary crossings at `ep120`), entropic OT is systematically slightly more negative than exact unregularized Ollivier-Ricci curvature; any future extension should distinguish entropic transport from exact $W_1$ LP (or solve exact small-$d$ LP directly).
  2. **Global top-$3N$ backbone selection**: Both `EXP-008k` and `EXP-008l` select edges globally via `extract_top_3n(W)` before computing local curvature, precluding any claim of a strictly local update rule.
  3. **Post-hoc status & timing overrun**: The paired replays ran in `543.7 s` (`EXP-008k`) and `578.2 s` (`EXP-008l`), exceeding the pre-registered `480 s` compute budget; this does not alter the negative verdicts (`H039a/b`, `H040a/b` cleanly `[REFUTED]`, `LOCALITY = 2/4`).

---

## Audit Part B — `EXP-007h` (`H041a` & `H041b`) Independent Replay & Deep Critique

### 1. Archived Run vs. Repaired Replay & Standalone Pure-NumPy Verification
- **Archived vs. Repaired**: In [results/EXP-007h/summary.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007h/summary.json), `Critters` yielded `0` Phase-1 verified tracks because the greedy `claimed_nodes` step claimed a 2-cell disconnected-phase component *before* checking vacuum self-propagation, blocking the genuine 4-cell track. Consequently, the archived run had **no reversible scattering arm** (`status: "no_phase1_template_discovered"`), and its `H041b: pass=false` conflated a detector bug with an experimental falsification. The repaired detector in [run_exp007h.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007h/run_exp007h.py) checks `verify_vacuum_soliton` before claiming nodes and cleanly separates the raw rule-blind pass from the verified pass, yielding `2` Phase-1 and `40` Phase-2 Critters verified tracks (`15/20` droplets) vs. `4` Phase-1 and `11` Phase-2 Life verified tracks (`9/20` droplets).
- **Standalone Pure-NumPy Replay (Zero Imports from `run_exp007h` or `check_outgoing`)**:
  - Independently implemented Toffoli–Margolus (1987) Critters (`2×2` block parity-alternating update with vacuum `v(t) = t & 1`) and Conway's Game of Life (`B3/S23`) in pure NumPy.
  - Reconstructed the exact Phase-1 templates placed on `96 × 96` (`Critters`: `2×4` southbound mask `[[1,0,0,1],[0,1,1,0]]` at `(35, 47)`, `P = 4`, `(dr, dc) = (2, 0)`; `Conway Life`: `3×3` northeast glider `[[0,1,0],[0,1,1],[1,0,1]]` at `(53, 42)`, `P = 4`, `(dr, dc) = (-1, 1)`).
  - Replayed **all `96/96` placements** (`48` Critters + `48` Conway Life) and achieved **100% bit-for-bit agreement** with both [phase3_scattering.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/reports/verification/objects/corrected/phase3_scattering.csv) and [full_orbits.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/reports/verification/objects/corrected/full_orbits.csv) on `true_contact`, `first_contact_tick`, `overlap_ticks`, `deviation_ticks`, and `exact_late_superposition`.
  - Independently replayed **all `23` Session 11 inert Conway Life bystanders** (`[35..48]^2` on `96 × 96`, `48` ticks): verified `0/23` deviations from bare superposition `ref | blk` across `t = 0..48` (`0/23` false contacts, `23/23` intact target recovery) while `23/23` triggered Session 11's legacy `±2` bounding-box false alarm.

### 2. Microscopic Physics of the `EXP-007h` Scattering Outcomes

#### A. All 7 Single-Orbit Critters Contacts (`any_full_orbit = 1, exact_full_pair = 0`)
Independent evolution through `t = 160` confirms **exact microscopic mass conservation** (`mass = 8` on every single even tick `t = 0, 2, ..., 160`, zero error) across all 7 cases. After subtracting the single matched outgoing 4-cell Critters glider from the late window `t = 56..96`, the remaining **4 foreground cells** (`rem_mass = 4` on all even ticks) are **100% localized, stationary (`dr = 0, dc = 0`), strictly periodic oscillators** whose isolated evolution matches the full late trajectory bit-for-bit (`iso_eq_rem = True`). There are **zero** chaotic clouds and **zero** missed slower/larger moving gliders. Moreover, these 7 placements reduce under exact $D_4$ + particle-exchange symmetry to **4 distinct physical bound-oscillator channels**:

| Placements `(angle, b, dl)` | Symmetry Class | First Contact | Outgoing Glider $v$ | Remaining 4-Cell Object (`t = 56..96`) | Period `(P, dr, dc)` | Connected Comps at `t = 56` |
|---|---|---:|---|---|---|---:|
| `(90, -1, 0)` & `(90, +3, 0)` | Mirror/exchange pair | `23`, `15` | `(2, 0)` / `(0, 2)` | Two disjoint stationary diagonal-dimer rotators (each flips between `10/01` and `01/10` every 2 ticks) | `(4, 0, 0)` | `2` (`[2, 2]`) |
| `(90, 0, 1)` & `(90, +1, 1)` | Mirror/exchange pair | `19`, `17` | `(-2, 0)` / `(0, -2)` (backscattered) | Bound stationary 4-cell localized oscillator (fits within `4×6` / `5×3` box) | `(12, 0, 0)` | `3` (`[2, 1, 1]`) / `2` (`[2, 2]`) |
| `(180, 0, 1)` & `(180, +2, 1)` | Mirror/exchange pair | `21`, `21` | `(-2, 0)` / `(-2, 0)` | Bound stationary 4-cell localized oscillator (fits within `3×4` box) | `(8, 0, 0)` | `2` (`[3, 1]`) |
| `(180, +1, 1)` | Self-symmetric singleton | `22` | `(2, 0)` | Symmetric "breathing `2×2` block" (4 isolated corners at `t=56` $\leftrightarrow$ compact `2×2` block at `t=58`) | `(4, 0, 0)` | `4` (`[1, 1, 1, 1]`) |

Thus, in Critters, every "non-pair" collision (`7/16`, or `4/9` distinct symmetry classes) is physically a **1-glider + stationary 4-cell oscillator capture** (`2 -> 1 + trapped oscillator`), NOT chaotic disintegration.

#### B. All 9 Exact-Pair Critters Contacts (`exact_full_pair = 1`), Including the 2 Exact-Recovery Head-On Cases
The 9 exact-pair Critters contacts collapse under $D_4$ + particle-exchange symmetry into **5 distinct physical 2-to-2 elastic channels**:
- **5 perpendicular (`90°`) elastic backscatter collisions** (`3` symmetry classes: `(90,-3,1)/(90,+4,1)`, `(90,-1,1)/(90,+2,1)`, and singleton `(90,+1,0)`): all 5 undergo genuine non-trivial momentum reversal from incoming `[(0, +2), (+2, 0)]` to outgoing `[(-2, 0), (0, -2)]`.
- **2 collinear (`180°`) shifted elastic collisions** (`1` symmetry pair: `(180,-1,1)/(180,+3,1)`): outgoing velocities remain `[(-2, 0), (+2, 0)]` with nonzero phase/spatial shift (`exact_late_superposition = 0`).
- **2 exact-recovery head-on (`180°`) pass-through collisions** (`(180, 0, 0)` and `(180, +2, 0)`): **confirmed bit-for-bit** by standalone replay, and identified as **exact mirror twins** across Critters' off-center `b = +1` symmetry axis! Both show direct cell overlap only at `t = 23, 24` (`2` overlapping cells; bare superposition drops to mass `6` while true mass remains `8`), deviate from bare superposition `fgA | fgB` on **exactly 4 ticks** (`t = 22, 23, 24, 25`, symmetric difference `4, 2, 2, 4` pixels), and recover **exact bit-for-bit unperturbed superposition** `trial[t] == fgA[t] | fgB[t]` for every tick `t = 26..96`.

#### C. The 2 Surviving Conway Life Head-On Collisions (`(180, -5, 1)` & `(180, 0, 1)`)
Standalone replay reveals that **both surviving Conway Life collisions are exact $D_4$ + particle-exchange mirror twins of one another** across Life's off-center `b = -2.5` symmetry axis (`-5 + 0 = -5 = 2 × (-2.5)`):
- Both make first contact at `t = 19` with **`overlap_ticks = 0`** (Moore-neighborhood birth-mediated contact at distance 1).
- Both follow the identical mass trajectory `10 -> 12 -> 9 -> 9 -> 7 -> 5` (`t = 18..23`), settling permanently to **5 cells at `t = 23`** with **zero residual debris** (`rem_cells = 0` over `t = 56..96`).
- Physically, this single unique collision class (`1/19` distinct Life classes) is a **destructive 2-to-1 recoil**: one glider is completely annihilated while the surviving glider continues in its original heading (`(1, -1)` for `b = -5`, `(-1, 1)` for `b = 0`) kicked transversely by **`(-3, -3)` cells** relative to its unperturbed trajectory (`eq_A = False, eq_B = False`).

---

### 3. Four Methodological & Statistical Flaws Blocking `H041b` Promotion

1. **Unordered Symmetry & Particle-Exchange Duplication (`16 -> 9` Critters, `27 -> 19` Life)**:
   - Both [run_exp007h.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007h/run_exp007h.py) (`_canonical_pair_key`) and [check_outgoing.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007h/check_outgoing.py) deduplicated only *ordered* translations `(A, B)`. Because the two colliding solitons are identical copies of the same glider rotated by `90°` or `180°`, swapping roles `A <-> B` combined with a $D_4$ rotation/reflection (preserving the `2×2` Margolus block partition for Critters) produces **physically identical collisions** at different `(b, fc)` entries!
   - Auditing exact $D_4$ + exchange equivalence on the last pre-contact frame `t = fc - 1` reveals:
     - **Critters**: `16` ordered contacts collapse to **`9` physically distinct collision classes** (`7` exact duplicate pairs + `2` singletons), with class-level rates `9/9` any mobile and `5/9` exact pair.
     - **Conway Life**: `27` ordered contacts collapse to **`19` physically distinct collision classes** (`8` exact duplicate pairs + `11` singletons), with class-level rates **`1/19`** any mobile and `0/19` exact pair — both surviving Life trials (`(180,-5,1)` and `(180,0,1)`) are duplicates of the same collision!
2. **Off-Center Placement & Sweep Boundary Truncation in Conway Life**:
   - `_place_soliton_on_96` placed `boardA` using integer truncation (`r_start, c_start`) and parity adjustment, then rotated `boardA` around the lattice midpoint `(47.5, 47.5)` rather than the trajectory midpoint at `t = 24`.
   - As a result, Critters' collision center shifted to `b = +1` (safely interior: `90°` contacts `b in [-3..+4]`, `180°` contacts `b in [-1..+3]`), whereas Conway Life's collision center shifted to **`b = -2.5`**, **truncating Life's `90°` contact sweep at the lower boundary `b = -5`**!
   - Extending the standalone pure-NumPy sweep to `b = -6..-10` confirms **4 missed genuine `90°` Conway Life contacts** at `b = -6` (`dl = 0, 1`, `fc = 30, 28`) and `b = -7` (`dl = 0, 1`, `fc = 36, 32`) — all `0/4` survivors. Conversely, in the exploratory `independent_sources` run (`dr=1, dc=1` exemplar), the same off-center bug shifted Life's `90°` contacts to `b in [-3..+5]` (truncating at the *upper* boundary `b = +5`) and picked up a different `90°` survivor (`3/30` vs. `2/27`), demonstrating direct placement-phase sensitivity.
3. **Mismatched Kinematics, Offset Units, and Post-Selection Conditioning**:
   - Critters' axial glider moves `(2, 0)` per `P = 4` (`0.5` cells/tick) with transverse step `shift_step = 2` cells per `b` (span `20` cells), whereas Life's diagonal glider moves `(-1, 1)` per `P = 4` (`0.354` cells/tick) with diagonal step `shift_step = 1` along `(-1, -1)` (`1.414` cells per `b`, span `14.1` cells). Consequently, the fraction of the `44` non-control placements that even make contact differs sharply by rule (`16/44 = 36.4%` Critters vs. `27/44 = 61.4%` Life).
4. **Invalid Exchangeability Assumptions in Fisher's Exact Test (`p = 5.77e-10`)**:
   - Fisher's exact test requires exchangeable independent binary draws from fixed populations. Here, (i) placements are a deterministic lattice sweep rather than a random sample, (ii) conditioning on `true_contact == 1` conditions on a rule-dependent post-treatment outcome (`16/44` vs. `27/44`), (iii) nearly half the observations are exact deterministic symmetry duplicates (`7` pairs in Critters, `8` pairs in Life), and (iv) only **one** reversible rule (`Critters`) vs. **one** dissipative rule (`Conway Life`) is compared (zero replication across distinct rule families, so reversibility cannot be causally separated from Critters' specific LUT).
   - For transparency, descriptive two-sided Fisher $p$-values under alternative denominators are:
     - Ordered contact-conditioned (`16/16` vs. `2/27`): `p = 5.77e-10` (elastic pair `9/16` vs. `0/27`: `p = 2.03e-5`).
     - Assignment-level (`16/44` vs. `2/44`): `p = 3.52e-4` (elastic pair `9/44` vs. `0/44`: `p = 2.48e-3`).
     - $D_4$+exchange-deduplicated contact classes (`9/9` vs. `1/19`): `p = 1.45e-6` (elastic pair `5/9` vs. `0/19`: `p = 1.28e-3`).
   - While the descriptive contrast between Critters and Conway Life is stark and physically real, **none** of these $p$-values constitute a valid exchangeable significance test or a causal proof of reversibility, and the entire positive `H041b` result rests on a post-hoc detector repair.

### 4. `H041a` Audit & Exact Scope Bounds
- Verified [phase1_c4_census.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/reports/verification/objects/corrected/phase1_c4_census.csv): across all `128` $C_4$ mass-conservative Margolus rules, **`0/128`** produced even a single raw or vacuum-verified 8-connected composite (`s in [2, 16]`) track over `4` shared droplets (`64 × 64`, `160` ticks).
- Verified [phase2_nulls.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/reports/verification/objects/corrected/phase2_nulls.csv) (`0/60` white-noise raw FPs, `0/60` frame-shuffled raw/verified FPs from 20 source histories) and [independent_sources/census.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/reports/verification/objects/corrected/independent_sources/census.csv) (`0/60` independent-source shuffled FPs; one-sided 95% upper bound `4.87%` under iid common rate).
- **Exact scope bounds**: `H041a [REFUTED]` strictly applies to the pre-registered `4`-droplet (`20×20`, `p=0.35`, `160` ticks) screen and the 8-connected `s in [2, 16]`, `P in {2, 4, 6, 8}` detector. It does **not** exclude: (i) 1-cell free particles (which exist in all `32/128` rules with `r1 = 2`, including Margolus BBM and Margolus Gas), (ii) disconnected moving multi-cell composite patterns (whose components are not 8-connected in any even frame), (iii) patterns with `P > 8` or `s > 16`, or (iv) different initial densities/geometries.

---

## Audit Part C — Targeted Regression Test Suite

Executed:
```powershell
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider --capture=sys tests/test_session15.py tests/test_session16.py tests/test_session17.py
```
- **Result**: **`13 passed in 43.33s`** (exit code `0`). All Session 15 (`EXP-008k` OT/LP/reversal), Session 16 (`EXP-008l` quadratic flatness), and Session 17 (`EXP-007h` $C_4$ bijections, 23 bystanders, Critters phase-2 regression, and `full_orbits.csv` cross-check) tests pass cleanly.

---

## Mandatory Design Requirements for Prospective Session 18 Confirmation (`EXP-007i`)

To earn a clean Stage 5 `OBJECTS` upgrade (`1/4 -> 2/4`) without repeating Session 17's post-hoc and geometric defects, `EXP-007i` must freeze **all** of the following in Git *before* execution:

1. **Frozen Detector + Decoupled Full-Orbit Verifier**: Lock the repaired verify-before-claim detector *and* adopt the tracker-free full-orbit classifier (`t in [56, 96]`, exact support match across all ticks, partitioning into exact pairs vs. single-orbit + stationary-oscillator vs. annihilation) as a co-primary endpoint.
2. **Centered, Complete, Boundary-Free Impact Sweeps**:
   - Compute exact trajectory midpoints at target collision tick `t*` so `b = 0` aligns with the true center-of-mass collision axis for *every* rule and orientation.
   - Sweep transverse offset `b` wide enough that **both** extreme boundaries (`b_min`, `b_max`) have `0` contacts for every rule and angle (eliminating Life's `b = -5` / `b = +5` truncation).
   - Prospectively enumerate **all** relative temporal phase shifts `dl in {0, 1, ..., P/step - 1}` and all distinct symmetry orientations, rather than depending on whichever single exemplar Phase 1 encounters first.
3. **Exact $D_4$ + Particle-Exchange Deduplication**: Deduplicate collisions on the last pre-contact frame modulo full rule-preserving symmetry (unordered `{A, B}`, $D_4$ rotations/reflections preserving Margolus `2×2` block parity where applicable, and translations) so every counted colliding geometry is physically unique.
4. **Honest Primary Endpoints & Multi-Rule Scope**:
   - Report **both** per-assignment (over the complete symmetric sweep) and contact-conditioned (over unique $D_4$+exchange contact classes) survival rates, distinguishing **2-to-2 elastic pair survival** from **1-soliton + oscillator / recoil survival**.
   - Do **not** pool Session 17 exploratory or corrected data into Session 18.
   - Do **not** rely on an uncalibrated Fisher $p$-value on a single deterministic sweep to claim a general causal law of reversibility; either expand the comparator panel to multiple independent reversible vs. dissipative soliton-supporting rules (e.g., adding reversible `BBM` disconnected-pair or `Tron`/second-order reversible rules alongside dissipative `HighLife`/`Seeds`/`B36/S23` comparators) or explicitly frame `EXP-007i` as a **complete deterministic census of distinct two-body collision channels** with pre-registered deterministic survival thresholds (`>= 50%` elastic pair survival and `>= 80%` any-soliton survival across all unique contact classes, vs. `<= 15%` in dissipative comparators).
