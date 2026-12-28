# Next Session Plan — Project Emergence (Post-EXP-047 & EXP-048, Ledger = 14/28, 17 Certified Theorems)

**Current Audited Ledger**: **`14/28`** (`METRIC 3, SPACE 3, LOCALITY 2, TIME 2, OBJECTS 2, SCALE 2, REALITY 0`; **`17`** certified theorems)

## Parallel Non-Overlapping Frontier Tracks

### Even Track (`EXP-050`, Gemini Neon — `neon/exp050-free-topology-n64-crystallization`): Removing Hard Global Connectivity & Lifting `N = 64` Compact Crystallization Past `50%`
Directly addresses Role 6's `EXP-048` recommendations (`reports/negative_results/adversarial_review_exp048.md`) and attacks the **hard global connectivity** & **`N = 64` yield** reservations blocking `SPACE: 4/4` & `LOCALITY: 3/4`:
1. Restore exact `EXP-046` distance-`<= 2` layer-component diameter `compute_reeb_1width(G)` with unit-test locks (`C8xC8 == 8`, `C32[2K1] == 4`), full metric recomputation inside `check_050.py`, and Panel D clipping guard in `visualize_exp050.py`.
2. Eliminate the `|E| = 129` interstitial trap (`s8, s9` in `EXP-048`) and the `w8_h2 -> w8_g1` temperature step-up to lift `N = 64` compact crystallization past `50%` (`>= 6/12`).
3. **Remove Hard Global Connectivity (`free_conn_b8w_eta20` vs `hard_conn_b8w_eta20`)**: Allow disconnected graphs freely via exact-symmetric pure edge-add/delete and local $z$-switches (ZERO Tarjan bridge DFS, ZERO `_is_connected_fast` oracle) under the exact same constant Theorem 1 Hamiltonian (`J = -3.0, gamma = 10.0, lam = 7.5, eta = 2.0`), with `N = 5` **all-1,024-graph** (connected + disconnected) Boltzmann unit-test verification!

### Odd Track (`EXP-049`, Opus): Strictly Local Single-Rule Crystallization (Removing Nonlocal Wolff & Global 2-Edge Switches)
Directly attacks the nonlocality reservation flagged by Astra Cross-Model Audit #2 Section 2.4 and `EXP-046` Role 6 Audit Section 8:
1. Under the exact same frozen constant Theorem 1 Hamiltonian (`J = -3.0, gamma = 10.0, lam = 7.5, eta = 2.0`), ablate `p_global_sw = 0.0` AND `wolff_every = 0` (`strict_local_only` vs `local_graph_with_wolff` vs `exp046_baseline`) at `N = 36, 48` on fresh disjoint seeds.
2. Pre-register falsifiable crystallization, bipartition, $|M| = 0$ lock-escape, and certified MILP `bal_cut` gates strictly before code, commit unit tests + standalone verifier before primary data, animate real-data 3D evolution, run independent Role 6 audit, and push to `origin/main`.
