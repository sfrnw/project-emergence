# Next Session Plan — Project Emergence (Post-EXP-042 & Astra A04 Integration)

**Active Branch**: `neon/exp044-local-zswitch-crystallization` (off `origin/main` after `EXP-042` + `A04` push)  
**Target Milestone**: Advance Stage 2 **`SPACE: 2/4 -> 3/4` (`13/28 -> 14/28`)** under Astra Audit #2 Section 3.3's binding promotion criterion via **`EXP-044`**, while coordinating cleanly with Astra High (`A05` in `research/astra/A05/`) and Opus (odd `EXP` IDs).

## Immediate Execution: `EXP-044` (Local $z$-Bridged 2-Switch + Balanced Single-Rule Crystallization)

1. **Pre-Register `experiments/EXP-044/SPECIFICATION.md` Strictly Before Code**:
   - Exact constant single-rule Theorem 1 Hamiltonian: `J = -3.00, gamma = 10.0, lam = 7.5, eta = 3.00` ($2\lambda = 15 > |J| = 3$, zero hard degree-4, zero hard bipartition, zero square counting, zero coordinates, zero ramping) vs paired zero-spin control `J = 0.00`.
   - Exact-detailed-balance 3-move kernel: exact-Hastings add/del + **exact-symmetric coordinate-free local $z$-bridged 2-edge switch** ($Q(G \to G') \equiv Q(G' \to G)$ identically on every simple graph) + symmetric global 2-edge switch (`Phase 0`: `80k` at `[4.50, 2.20, 1.30, 1.05, 0.88, 0.74, 0.64, 0.55]`, `50/35/15`; `Waves 1–3`: `260k` across `0.72 -> 0.66 -> 0.56 -> 0.04`, `10/70/20`).
   - `2` arms x `2` sizes (`N = 36, 48`) x `n = 12` fresh paired ER seeds (`SeedSequence([44044, 89])`), `48` total runs (projected `~160 s <= 240 s`).
   - Pre-registered gates `H082a`, `H082b`, `H082c` retaining all strict crystallization (`>= 5/12` at `N=36`, `>= 3/12` at `N=48`), flatness, 2-square, certified MILP bisection (`>= 8`), A01-calibrated `r3b >= 1.06 / 1.12`, size growth, anti-1D (`ds15 >= 1.72`, `rw >= 5.50`), and spin-blind paired advantage criteria.
2. **Pre-Data Unit Tests (`tests/test_exp044.py`)**: Exact 34-stage schedule lock, independent `N = 5` `728`-graph $K_{2,3}$ Boltzmann test for the 3-move kernel at BOTH `(0.50, 0.35, 0.15)` and `(0.10, 0.70, 0.20)` with `wolff_every = 10`, and Astra 36-vertex MILP bisection regression lock.
3. **Full `48/48` Standalone Verification, Visuals & Independent Role 6 Audit**: Run `check_044.py`, render 4-panel PNG + 3D GIF + interactive HTML5 viewer, run independent Role 6 audit + `A01` Deck classification, update `assets/progress.json` (promoting `SPACE: 2/4 -> 3/4` iff all `3/3` gates and audit pass cleanly!), rebuild KG & dashboard, push to `origin/main`, and send Astra High the immutable `EXP-044` SHA (with all new `N = 36, 48` crystals for `A02`/`A05` transfer!).
