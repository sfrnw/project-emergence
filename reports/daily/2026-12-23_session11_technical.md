# Session 11 | Prospective contact calibration on a supplied Conway Life glider

23 December 2026 · [Protocol](../../experiments/EXP-007g/SPECIFICATION.md) · [Assignments](../../results/EXP-007g/assignments.csv) · [Summary](../../results/EXP-007g/summary.json) · [Tests](../../tests/test_session11.py)

**H035 [OBSERVED] strictly as a deterministic assay calibration. No stage promotion (Objects stays 1/4; credited ledger stays 10/28).** The protocol was frozen before execution (commit `68503ab`) on a supplied canonical southeast glider on a 96 × 96 periodic Conway Life board, enumerating 4 starting phases × 4 rotations × 5 arms = 80 deterministic assignments with disjoint contact (ticks 1–31) and recovery (ticks 32–48) windows.

| Arm | Assigned | Distinct physical cases | Contacts (ticks 1–31) | First contact (phases 0–3) | Exact recovery (ticks 32–48) | Tick-48 outcome |
|---|---:|---:|---:|---|---:|---|
| `sham` | 16 | 4 time shifts of 1 trajectory | 0 | — | 16 | Intact glider |
| `off_path` | 16 | 4 time shifts of 1 trajectory | 0 | — | 16 | Intact glider + distant block |
| `single` | 16 | 4 (identical to `sham` from tick 1) | 0 | — | 16 | Intact glider |
| `internal` | 16 | 4 single-cell deletions | 16 | 1, 1, 1, 1 | 0 | Still life (3 beehives, 1 block) |
| `block` | 16 | 1 impact geometry (4 shifts × 4 rot.) | 16 | 16, 15, 14, 13 | 0 | Empty board (mutual annihilation) |

All pre-declared calibration gates passed and matched both `EXP-007e`'s `evolve_with_spec` and an independent pure-NumPy `roll`-sum Life simulator across all 80 trajectories and all 49 frames with zero discrepancies.

The [independent Role 6 review](../negative_results/adversarial_review_session11.md) identified three concrete assay constraints that govern any follow-up:
1. **Symmetry and time-shift degeneracy:** The 4 rotations are exact `rot90` symmetries (zero independent statistical replicates), and because the static block at `(39, 39)` starts at Chebyshev distance 5 across all 4 phases, all 16 `block` trials are time shifts and rotations of a single physical impact geometry.
2. **Bystander false non-recovery:** In stress tests across `[35..48]²`, 23 non-interacting bystander block placements (`contact = 0`) still score `recovered = 0` purely because the inert bystander overlaps the expanded `±2` reference box during ticks 32–48, while 8 additional placements trigger `early_box_difference = 1` without contact.
3. **Exact phase/position lock:** `recovered = 1` demands exact pixel identity inside the unperturbed reference box, so any deflected or phase-shifted surviving glider scores `0`, and positive `recovered_after_contact` is 0/16 in genuine collisions.

Run with `.\.venv\Scripts\python.exe experiments\EXP-007g\run_exp007g.py`, `.\.venv\Scripts\python.exe -m pytest -q tests`, and `node tests\check_dashboard.cjs`. All 81 Python tests and 20 dashboard selector checks passed.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
