# Session 17 Technical Report — `EXP-007h`, Post-Hoc Transport & Detector Verification, and Role 6 Audit

**Date**: 2026-12-23 / 2026-12-24  
**Pre-Registration Commit**: `079f3a6` (`experiments/EXP-007h/SPECIFICATION.md`)  
**Verification Report**: `reports/verification/README.md`  
**Role 6 Adversarial Audit**: `reports/negative_results/adversarial_review_session17.md`  
**Figure**: `visualizations/figures/exp007h_c4_soliton_scattering.png`  
**Tests**: `103/103` passing (`tests/test_session15.py`, `test_session16.py`, `test_session17.py` + full suite).

---

## 1. `EXP-008k` & `EXP-008l` Entropic-OT Solver Remediation

- **Defect diagnosed**: In the archived 120-step Sinkhorn routine (`experiments/EXP-008k/run_exp008k.py`), stopping without verifying both uniform marginals introduced vertex-order asymmetry exceeding `1e-10` across all 90 Ricci-arm final graphs (`327/18,000` edges differed by `> 0.01`; `27` crossed `|kappa| = 0.15`; example edge `(52,68)` vs `(47,31)` on archived `ricci_quad_flat_asym_100_4.npz` `ep120` gave `0.399694` vs `0.342789`).
- **Repair**: Switched to 8 log-domain scaling steps followed by damped-Newton updates on log column factors with explicit uniform marginal checks (`<= 1e-13`, raising `RuntimeError` if unconverged by iteration `256`).
- **Independent Role 6 Verification**:
  - `reports/verification/ricci/check_replay.py` passed (`0` exit): all `54/54` non-Ricci control runs are bit-identical across all 5 checkpoints (`ep80..120`); max reversal curvature error `<= 4.47e-13` (`008k`) and `<= 5.96e-13` (`008l`).
  - Independent 6-graph audit (vertex reversal + random permutation rebuilt via `extract_top_3n`): max discrepancy `<= 3.15e-13`, max row/col marginal error `<= 9.63e-14`, transpose plan asymmetry `<= 9.36e-14`.
  - Exact HiGHS LP vs entropic OT (`eps = 0.05`) across 900 edges of 3 `N = 100` graphs: strictly one-sided bias $\kappa_{\mathrm{LP}} - \kappa_\varepsilon$ with median `6.18e-9`–`1.30e-8`, mean `3.08e-5`–`6.87e-5`, max `1.35e-3`–`4.26e-3`, and `0` crossings of `|kappa| <= 0.15`.
- **Preserved Verdicts**:
  - `EXP-008k` strong arm passes: `3/6` ($N=36$), `2/6` ($N=64$), `1/6` ($N=100$; mean `CE = 0.01355 < 0.015`, `alpha_diam = 0.208`). `H039a/b` cleanly **`[REFUTED]`**.
  - `EXP-008l`: `0/18` passes across every quadratic and monotonic arm (`lcc_cap = 0.0183` and `0.1450` at $N=100$ for quadratic arms). `H040a/b` cleanly **`[REFUTED]`**.
  - Mandatory caveats retained: global top-$3N$ selection precludes strict locality; paired replay runtimes (`543.7 s`, `578.2 s`) exceeded `480 s`. `LOCALITY` remains `2/4`.

---

## 2. `EXP-007h` — Exhaustive $C_4$ Screen & Repaired Two-Body Scattering

### 2.1 Phase 1 & Phase 2 (`H041a [REFUTED]`)
- **Rule Space**: Complete enumeration of all `128` $C_4$-equivariant exact particle-conserving reversible 2×2 Margolus rules `(r1, r2d, r2e, r3) in Z_4 x Z_2 x Z_4 x Z_4`, verified bijective, mass-conserving, and $C_4$-equivariant in `tests/test_session17.py`, plus `Critters` and `Conway Life`.
- **Results**:
  - `0/128` $C_4$ rules produced raw or vacuum-verified 8-connected composite (`s in [2, 16]`) periodic tracks on the 4 shared droplets (`64×64`, `160` ticks).
  - Detector repair (verify vacuum propagation *before* claiming track nodes, resolving Critters' 2-cell disconnected intermediate phase): Critters Phase 1 tracks `0 -> 2`, Phase 2 held-out droplets (`n = 20`) `13 -> 40` (`15/20` nonzero vs `0/20` uniform); Conway Life `4` Phase 1, `11` Phase 2 (`9/20` nonzero vs `0/20` uniform).
  - Nulls: `0/60` white noise (`p = 0.05, 0.15`), `0/60` primary frame-shuffles, and `0/60` independent-source frame-shuffles (`95%` one-sided upper bound `4.87%` under iid common rate).

### 2.2 Phase 3 Calibration & Two-Body Scattering (`H041b` Provisional `PARTIAL [OBSERVED]`)
- **Gate B0 (Bystander Immunity)**: Exact superposition-deviation contact test achieved `0/23` false contacts and `23/23` intact target recoveries on Session 11's inert Conway Life bystanders (independently confirmed by Role 6 standalone pure-NumPy stepper), `0/4` contacts on `sham`/`off_path`/`single`, and `4/4` contacts (`0/4` survival) on `internal`/`block`.
- **Two-Body Soliton–Soliton Scattering (Repaired Replay + Independent Role 6 Classification)**:
  - Standalone pure-NumPy replay matched all `96/96` placements (`48` Critters, `48` Life) bit-for-bit against `reports/verification/objects/corrected/full_orbits.csv`.
  - **Ordered contacts**: Critters `16/16` any outgoing orbit (`9/16` exact pair, `7/16` single orbit + stationary oscillator), Conway Life `2/27` any outgoing orbit (`0/27` exact pair, `25/27` annihilation/trapping).
  - **Unordered $D_4$ + particle-exchange unique collision classes (Role 6 audit)**:
    - **Critters (`9` unique classes)**: `5/9` exact 2-to-2 elastic pairs (`3` perpendicular momentum-reversing backscatter classes, `1` shifted head-on elastic class, `1` exact-recovery head-on mirror-twin class deviating for 4 ticks `t = 22..25` and recovering bit-for-bit superposition `t = 26..96`), plus **`4/9` clean 1-glider + stationary 4-cell periodic oscillator captures** (periods `4, 4, 8, 12`; exact even-tick mass `8` through `t = 160`; zero chaotic debris).
    - **Conway Life (`19` unique classes)**: **`1/19`** destructive 2-to-1 recoil (both surviving placements `(180,-5,1)` and `(180,0,1)` are exact mirror twins: birth-mediated contact at `t = 19`, mass `10->12->9->9->7->5`, zero debris, surviving glider kicked transversely by `(-3,-3)` cells), **`0/19`** exact pairs.
- **Role 6 Blockers Preventing Stage Promotion (`OBJECTS` stays `1/4`)**:
  1. Post-hoc detector repair invalidates pre-registered confirmation status.
  2. Unordered $D_4$+exchange duplicates inflated ordered counts (`16 -> 9`, `27 -> 19`).
  3. Off-center placement shifted Life's collision axis to `b = -2.5`, truncating its `90°` sweep at `b = -5` and missing `4` real zero-survivor contacts at `b = -6, -7`.
  4. Deterministic sweeps across mismatched velocity/offset grids and single-rule arms lack exchangeability for Fisher's exact test.

---

## 3. Protocol Governance Upgrade & Next Action

- Codified Anthropic & David Jordan's (Dec 2026) 5-point **Golden Library Mathematical & Verification Discipline** in `AGENTS.md`.
- **Session 18 (`EXP-007i`)**: Prospectively frozen, centered, boundary-free, $D_4$+exchange-deduplicated complete deterministic two-body scattering census with decoupled full-orbit verification across reversible (`Critters`) vs multiple dissipative (`Conway Life`, `HighLife`) benchmarks and complete phase enumeration.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
