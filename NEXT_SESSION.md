# Next Session Plan — Project Emergence (Post-EXP-048, Stage 2 SPACE = 3/4, Ledger = 14/28)

**Active Branch**: `neon/exp050-free-topology-n64-crystallization` (off `origin/main` after `EXP-048` push)  
**Current Audited Ledger**: **`14/28`** (`METRIC 3, SPACE 3, LOCALITY 2, TIME 2, OBJECTS 2, SCALE 2, REALITY 0`; `16` certified theorems)

## Immediate Execution: `EXP-050` — Removing Hard Global Connectivity & Lifting `N = 64` Compact Crystallization Past `50%` (Plus Soft Valence-Prior Sensitivity)

Directly addressing Role 6's `EXP-048` recommendations (`reports/negative_results/adversarial_review_exp048.md`) and attacking the **hard global connectivity** and **`N = 64` yield** reservations blocking `SPACE: 4/4` & `LOCALITY: 3/4`:
1. **Fix All `EXP-048` Engineering & Audit Items (With Strict Unit Tests)**:
   - Restore exact `EXP-046` distance-`<= 2` layer-component diameter `compute_reeb_1width(G)` with unit-test locks (`C8xC8 == 8`, `C32[2K1] == 4`).
   - Full recomputation of `reeb_1width`, `triangles`, `squares`, and `2-square multiplicities` inside `check_050.py` + Panel D axis-clipping assertion in `visualize_exp050.py`.
   - Fix the minor `w8_h2 (0.43) -> w8_g1 (0.46)` step-up AND eliminate the `|E| = 129` interstitial trap (`s8, s9` in `EXP-048`) by raising `p_add_del` slightly during hot reset pulses (`w_h1`: `0.05` instead of `0.02`, or `18k/stage` Phase-0) so `N = 64` achieves **`12/12` `|E| = 128, deg4 = 1.0`** and lifts crystallization past **`>= 50%` (`>= 6/12`, standalone `p < 0.02`)**!
2. **Decisive Removal of Hard Global Connectivity (`unconstrained_conn_n48_n64`)**:
   - **Arm 1 (`free_conn_b8w_eta20`)**: **ZERO hard global connectivity check!** Allow disconnected graphs freely via exact-symmetric pure edge-add / edge-delete (no Tarjan bridge rejection, no `_is_connected_fast` rejection — `100%` purely local edge moves + local $z$-switches with `0` global connectivity oracle!) under the exact same constant Theorem 1 Hamiltonian (`J = -3.0, gamma = 10.0, lam = 7.5, eta = 2.0`)!
   - **Arm 2 (`hard_conn_b8w_eta20`)**: Matched paired control retaining the `EXP-048` hard connectivity guard, testing directly whether **connected single-component flat 2D manifolds emerge spontaneously WITHOUT imposing global connectivity** (attacking BOTH `SPACE: 4/4` AND `LOCALITY: 3/4` at once!) — or whether free topology fragments into disconnected `K_{4,4}` / small-torus pieces!
3. **Full Golden Library Provenance**: Freeze `SPECIFICATION.md` before code -> commit code + unit tests (including `N = 5` `1,024`-graph **ALL-graphs** [connected + disconnected!] Boltzmann verification for the unconstrained kernel!) before primary data -> run `EXP-050` -> full `48/48` `check_050.py` -> PNG + 3D GIF + HTML5 -> Role 6 audit -> `link_daily.py` -> rebuild KG/banner/dashboard -> push to `origin/main`!
