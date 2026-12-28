# Next Session Plan — Project Emergence (Post-EXP-046, Stage 2 SPACE = 3/4, Ledger = 14/28)

**Active Branch**: `neon/exp048-n64-scaling-and-edge-reward-ablation` (off `origin/main` after `EXP-046` `SPACE: 3/4` push)  
**Current Audited Ledger**: **`14/28`** (`METRIC 3, SPACE 3, LOCALITY 2, TIME 2, OBJECTS 2, SCALE 2, REALITY 0`; `16` certified theorems)

## Immediate Execution: `EXP-048` (`N = 64` Scaling + Matched `J = 0` Edge-Reward `-3|E|` Causal Control + Intrinsic `A01` Shape Metrics)

Directly addressing every remaining Stage 2 reservation flagged by Astra Cross-Model Audit #2 Section 3.3 and Role 6's `EXP-046` audit (`reports/negative_results/adversarial_review_exp046.md`):
1. **Frozen `EXP-046` Single-Rule Constant Theorem 1 Hamiltonian at `N = 64` (Zero Re-Tuning!)**:
   - Primary arm (`local_zsw_8w_eta20`): `J = -3.00, gamma = 10.0, lam = 7.5, eta = 2.00` (exact same frozen rule & 8-wave high-local `(0.01, 0.94, 0.05)` 3-move kernel at `N = 64`!).
   - **Matched Edge-Reward Control (`edge_reward_j0_ctrl`)**: `J = 0.00` + explicit linear edge reward `-3|E|` (`-3.0 * m`, matching the exact `-|J||E|` ground-state energy slope of aligned AF spins WITHOUT any spin field or bipartition!) + same `gamma = 10.0, lam = 7.5, eta = 2.00` and identical 8-wave schedule — directly isolating whether AF spin bipartition (not merely `-3|E|` density pressure!) is causally necessary for flat 2D manifold crystallization!
   - **Pure Zero-Spin Null (`no_spin_8w_null`)**: `J = 0.00` (no edge reward, baseline reference).
2. **Intrinsic `A01` Geometry & Non-Pinched Metrics (Replacing Fixed-`t` `d_s_loc_15`)**:
   - Exact `A01` Deck classification (`surface.py`), exact homological systole ratio $L_{\mathrm{sys}} / \sqrt{N}$ (compact `>= 1.0`, intermediate `[0.75, 1.0)`, thin `< 0.75`), exact HiGHS MILP min-bisection (`>= 10` at `N = 64`), and size-rescaled return curve `d_s_loc(t = round(0.40 * N))` alongside `reeb_1width` and `r3b`.
3. **Full Golden Library Provenance**: Freeze `SPECIFICATION.md` before code, commit `tests/test_exp048.py` before primary data, verify `100%` of terminal graphs with `check_048.py`, render 4-panel PNG + 3D rotating GIF (`N = 64`!) + HTML5 viewer, run independent Role 6 audit, run `research/astra/link_daily.py`, and push to `origin/main`!
