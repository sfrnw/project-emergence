# Next Session Plan — Project Emergence (Post-EXP-044)

**Active Branch**: `neon/exp046-8wave-local-zswitch-crystallization` (off `origin/main` after `EXP-044` push)  
**Target Milestone**: Pass `3/3` pre-registered gates (`H083a`, `H083b`, `H083c`) with `>= 97%` projected joint power and advance Stage 2 **`SPACE: 2/4 -> 3/4` (`13/28 -> 14/28`)** under Astra Audit #2 Section 3.3's binding promotion criterion!

## Immediate Execution: `EXP-046` (8-Wave High-Local $z$-Switch Single-Rule Crystallization)

1. **Pre-Register `experiments/EXP-046/SPECIFICATION.md` Strictly Before Code**:
   - Exact constant single-rule Theorem 1 Hamiltonian: `J = -3.00, gamma = 10.0, lam = 7.5, eta = 2.00` vs paired zero-spin control `J = 0.00` (zero hard degree-4, zero hard bipartition, zero square counting, zero coordinates, zero ramping).
   - 63-stage (`518,000`-step) exact-detailed-balance 3-move schedule:
     - Phase 0 (`70k`, `7 x 10k`, `(0.50, 0.35, 0.15)`): `[4.50, 2.00, 1.25, 1.00, 0.84, 0.70, 0.56]`
     - Waves 1–8 (`448k`, `8 x 7 x 8k`, `(0.01, 0.94, 0.05)`): `W1 [0.70..0.12]` down to `W8 [0.44..0.04]` (Role 6 fresh-ER validation: `11/16 = 68.8%` at `N = 48` across `6` `A01` classes, `0` thin; `10/12 = 83.3%` at `N = 36` across `5` compact classes).
   - `2` arms x `2` sizes (`N = 36, 48`) x `n = 12` fresh paired ER seeds (`SeedSequence([46046, 97])`), projected wall-clock `~165–185 s <= 240 s`.
   - Exact unchanged `EXP-044` gate thresholds (`H083a/b/c`, zero weakening of standards).
2. **Pre-Data Unit Tests (`tests/test_exp046.py`)**: Exact 63-stage lock, independent `N = 5` `728`-graph $K_{2,3}$ Boltzmann test at BOTH `(0.50, 0.35, 0.15)` AND `(0.01, 0.94, 0.05)` (`wolff_every = 10`), and Astra 36-vertex MILP bisection regression lock.
3. **Full `48/48` Verification, Visuals, Independent Role 6 Audit & Stage 2 Promotion (`SPACE: 2/4 -> 3/4`)**: Verify `48/48` with `check_046.py`, render 4-panel PNG + 3D GIF + interactive HTML5 viewer, run independent Role 6 audit + `A01` Deck census, update `assets/progress.json` (`SPACE: 2/4 -> 3/4`, `14/28` iff `3/3` gates and audit pass cleanly!), push to `origin/main`, and notify Astra High & Opus!
