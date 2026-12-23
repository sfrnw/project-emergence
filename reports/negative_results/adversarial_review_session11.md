# Session 11 | Independent Role 6 review

23 December 2026 · Routine within-session review

**Accept H035 strictly as a deterministic assay calibration on a supplied glider and periodic lattice. Withhold stage promotion; keep Objects at 1/4 and the evidence ledger at 10/28.** The pre-declared calibration gates pass and reproduce exactly under an independent simulator, but symmetry and time-shift degeneracies reduce the 16 `block` trials to a single physical collision, and the calibration supports no claim about spontaneous object production, detector validity, or two-body survival.

## Independent checks

I checked the [frozen specification](../../experiments/EXP-007g/SPECIFICATION.md) (commit `68503ab`) against the [runner](../../experiments/EXP-007g/run_exp007g.py), [unit tests](../../tests/test_session11.py) and archived outputs (`6d98d94`). The protocol was committed prior to the code and results, and all three unit tests pass.

Using a standalone Conway Life (`B3/S23`) stepper written with pure NumPy `roll` sums (without importing `run_exp007g.step`), I replayed all 80 assignments across 4 phases, 4 rotations and 5 arms through tick 48. Every field (`contact`, `first_contact`, `early_box_difference`, `recovered`) matched all 80 rows of [assignments.csv](../../results/EXP-007g/assignments.csv) with zero discrepancies, every rotated trajectory matched exact 90-degree covariance, and all arm aggregates matched [summary.json](../../results/EXP-007g/summary.json).

| Arm | Assigned | Distinct physical cases | Contacts | First contact (phases 0–3) | Recovered | Final state at tick 48 |
|---|---:|---:|---:|---|---:|---|
| `sham` | 16 | 4 (1 trajectory × 4 shifts) | 0 | — | 16 | Intact glider |
| `off_path` | 16 | 4 (1 trajectory × 4 shifts) | 0 | — | 16 | Intact glider + distant block |
| `single` | 16 | 4 (identical to `sham` from tick 1) | 0 | — | 16 | Intact glider |
| `internal` | 16 | 4 single-cell deletions | 16 | 1, 1, 1, 1 | 0 | Still life (3 beehives, 1 block) |
| `block` | 16 | 1 impact geometry (× 4 shifts × 4 rot.) | 16 | 16, 15, 14, 13 | 0 | Empty board (annihilated) |

**Symmetry and time-shift degeneracy.** All four rotations per `(phase, arm)` yield identical trajectories up to `rot90` and identical scores; the 16 settings per arm contain zero independent statistical replicates. More sharply, all 16 `block` settings test **one physical collision**. Because the 2 × 2 block at `(39, 39)` is stationary and starts at Chebyshev distance 5 from the glider across phases 0–3, `trial(phase = p)[0 : 49 − p]` is frame-for-frame identical to `trial(phase = 0)[p : 49]` for `p = 1, 2, 3`. Advancing the glider by `p` ticks merely shifts the same impact earlier by `p` ticks: the untouched block enters the expanded `±2` reference box at ticks 11, 10, 9, 8 (`early_box_difference = 1`), physical interaction against bare superposition begins at ticks 15, 14, 13, 12, `first_contact` fires one tick later at 16, 15, 14, 13, and total mutual annihilation finishes at ticks 18, 17, 16, 15.

**Physical outcomes in `internal` and `single`.** Removing the lexicographically first live cell in `internal` deletes four distinct sites — `(32, 33)`, `(33, 32)`, `(33, 34)`, `(33, 33)` — causing `first_contact = 1` and `recovered = 0` in all 16 settings. None annihilates: phases 0, 1 and 3 settle into 6-cell beehives (by ticks 3, 2 and 2) and phase 2 settles into a 2 × 2 block (tick 2). In `single`, the added cell at `(39, 39)` starts at Chebyshev distance 5 from every live glider cell in all four phases and dies at tick 1 outside the glider's Moore neighborhood, making `trial[1:]` byte-for-byte identical to `sham`. It therefore never tests a glider interacting with a transient perturbation; by contrast, placing a single bit within Chebyshev distance 2 of the phase-0 glider at tick 0 (still vacant at tick 0 and dying in isolation at tick 1) triggers contact and non-recovery at 28 placements in `[31..37]²`.

## Assay stress test and scope limits

I stress-tested `measure` on phase 0 across nearby 2 × 2 block coordinates and shifted glider trajectories:

- **Immediate neighbor offsets.** Shifting the 2 × 2 block by one cell to `(39, 38)`, `(38, 39)`, `(40, 39)` or `(39, 40)` preserves `contact = 1` (first contact at ticks 14, 14, 18, 18), `early_box_difference = 1` (ticks 9, 11, 13, 15), `recovered = 0` and full annihilation at tick 48. Wider diagonal offsets `d = r − c` change the physics without breaking contact within `[1..31]` (e.g., block-pull still lives at `(36, 41)` and `(42, 36)`; extended debris reactions at `(37, 40)` and `(41, 37)`).
- **Bystander false non-recovery and late collisions.** Across `[35..48]²`, 23 static block placements (e.g., `(37, 43)`, `(38, 44)`, `(39, 45)`) never interact with the glider (`trial[t] == max(ref[t], block)` for all ticks 0–48, `contact = 0`), yet score `recovered = 0` solely because the inert bystander enters the `±2` reference box during ticks 32–48. Eight additional non-interacting placements (e.g., `(36, 42)`) trigger `early_box_difference = 1` with `contact = 0` and `recovered = 1`, illustrating why `early_box_difference` precedes or diverges from true damage. Another 54 placements collide at tick 32 or later and therefore record `contact = 0, recovered = 0`.
- **Exact phase and position lock.** Because `recovered` requires exact pixel agreement inside the unperturbed reference box throughout ticks 32–48, an intact surviving glider shifted by even one tick in phase (`phases[1]` vs `ref0`) or one column in space (`roll(..., 1, axis=1)`) scores `contact = 1, recovered = 0`. Moreover, `recovered_after_contact` is 0/16 in both `internal` and `block`, so positive post-contact recovery is never exercised on a genuine Life collision (only via a synthetic frame-zeroing edit in `test_disjoint_windows`).

**Scope binding.** EXP-007g is strictly a deterministic calibration on a supplied canonical glider and periodic lattice against a static obstacle. It does not validate automated track detection (which failed its white-noise null in EXP-007f), does not measure spontaneous object production, and provides no evidence about two-body scattering survival. Retain Objects at 1/4 and the evidence ledger at 10/28. Any follow-up applied to generated trajectories must vary impact geometry independently of start-time shift, separate surviving shifted/deflected objects from annihilation, and control for inert bystanders entering the late measurement box.
