# EXP-064: Unified Zero-Target-4 + 100% Strictly Local Radius-3 Single-Universe Crystallization & Direct Barrier-Elimination Test

**Status**: `PRE-REGISTERED (FROZEN BEFORE CODE AND PRIMARY DATA)`  
**Date**: 2026-12-28  
**Companion Proof**: [Proposed Theorem (`barrier_free_wedge_local_dynamics_theorem.md`)](../../mathematics/proofs/barrier_free_wedge_local_dynamics_theorem.md) (Lean 4 core machine-verified in `mathematics/lean/EmergenceProofs/BipartiteMagnetizationBound.lean` & `WedgeRicciQuantization.lean`)  
**Predecessors**: `EXP-054` (Theorem 19 zero target-4), `EXP-056` (Theorem 20 100% strictly local radius-3 dynamics)

---

## 1. Scientific Question

`EXP-054` eliminated the hardcoded target degree `4` using pure 1-hop wedge cost $\alpha\sum_v \binom{d_v}{2}$ (while keeping non-local global pair picks, global 2-switches, and Wolff clusters). `EXP-056` eliminated Tarjan/BFS, global moves, global $|E|$ Hastings ratios, and Wolff clusters (while keeping the explicit target-4 penalty $\lambda(d_v - 4)^2$, which created a $+12.0$ local triangle-deletion barrier at $J = -3.0$).

`EXP-064` **unifies both** into a single minimal coordinate-free, target-4-free, connectivity-guard-free, Wolff-free, global-move-free local law, and directly tests our Lean-4-verified prediction that replacing $\lambda(d_v - 4)^2$ with $\alpha\binom{d_v}{2}$ **completely eliminates the local frustrated-edge barrier** ($\Delta(H_{\mathrm{spin}} + H_{\mathrm{wedge}}) = -|J| - \alpha(d_u + d_v - 2) < 0$), while verifying the exact bipartite magnetization-defect lower bound $\sum_v |d_v - 4| \ge 4|M|$.

---

## 2. Frozen Hamiltonian, Dynamics, and Paired Arms

### 2.1 Unified Minimal Local Hamiltonian (Zero Target-4, Zero Coordinates, Zero Face Lists)
$$H_{\mathrm{uni}}(S, G) = -J \sum_{\{u, v\} \in E(G)} S_u S_v - \mu |E(G)| + \alpha \sum_{v \in V} \binom{d_v}{2} + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}^{(1/2)}(e)^2 + \eta \sum_{u < v} \max(0, (A^2)_{uv} - 2)^2.$$
- Primary unified arm: $\alpha = 4.0$, $r = 7.0$ ($J = -28.0$, $\mu = 0.0$), $\gamma = 10.0$, $\eta = 2.0$.
- Spinless matched edge-reward control: $\alpha = 4.0$, $J = 0.0$, $\mu = 28.0$, $\gamma = 10.0$, $\eta = 2.0$ (exact same $-56N$ flat-surface ground-state energy, zero spins).
- Paired target-4 local-barrier reference arm: $\lambda_4 = 7.5$ ($\alpha = 0.0$), $J = -3.0$, $\mu = 0.0$, $\gamma = 10.0$, $\eta = 2.0$.

### 2.2 100% Strictly Local Kernel $\mathcal{K}_{\mathrm{loc}}(p_2, p_3, p_s)$
Identical to Theorem 20 (`L2` + `L3` + `LS` + radius-1 single-spin heat-bath `spin_picks = 4`, **`wolff_every = 0` on ALL 40 runs**, ZERO Tarjan/BFS, ZERO global pair picks, ZERO global 2-switches, ZERO global $|E|$ Hastings factor).

### 2.3 Frozen Schedule & Paired Seeds
- **Master RNG**: `numpy.random.SeedSequence([64064, 137])` (disjoint from all prior experiments and calibrations `999640..999649`).
- **Paired Initial States**: Connected ER($N, 4.5 / (N - 1)$) + random $S_0 \in \{-1, +1\}^N$ shared identically across all arms at each $(N, \text{seed})$.
- **Annealing Schedule**:
  - Phase 0 (smooth local spin-equilibration & bipartition, `76,000` steps):
    * On wedge arms ($|J|$ or $\mu = 28.0$): `(16.0, 6000, 0.25, 0.35)`, `(10.0, 8000, 0.25, 0.35)`, `(6.0, 10000, 0.25, 0.35)`, `(3.5, 12000, 0.20, 0.40)`, `(2.0, 14000, 0.15, 0.40)`, `(1.1, 14000, 0.10, 0.35)`, `(0.70, 12000, 0.05, 0.25)`.
    * On `target4_barrier_local_ref` ($|J| = 3.0$): `(3.6, 6000, 0.25, 0.35)`, `(2.4, 8000, 0.25, 0.35)`, `(1.6, 10000, 0.25, 0.35)`, `(1.2, 12000, 0.20, 0.40)`, `(0.95, 14000, 0.15, 0.40)`, `(0.80, 14000, 0.10, 0.35)`, `(0.65, 12000, 0.05, 0.25)` (identical total `76,000` Phase 0 steps).
  - Phase 1 (local annealing waves): $W = 5$ waves at $N = 36$ ($T_{\mathrm{hi}} \in \{0.64, 0.595, 0.55, 0.505, 0.46\}$, `420,000` steps); $W = 6$ waves at $N = 48$ ($T_{\mathrm{hi}} \in \{0.66, 0.62, 0.58, 0.54, 0.50, 0.46\}$, `504,000` steps). Each wave: `(T_hi, 12000, 0.01, 0.04)` + `(0.46, 18000, 0.002, 0.010)`, `(0.38, 18000, 0.002, 0.010)`, `(0.30, 18000, 0.002, 0.010)`, `(0.24, 18000, 0.002, 0.010)`.
  - Phase 2 (quench, `22,000` steps): `(0.12, 12000, 0.001, 0.005)`, `(0.04, 10000, 0.001, 0.005)`.

### 2.4 Three Paired Arms (`40` Primary Runs Total, `wolff = 0` Everywhere)
| Arm | Sizes & Seeds | Rule | $J$ | $\mu$ | Role |
|---|---|---|---:|---:|---|
| `unified_wedge_local_2d` | $N=36$ (`s=0..9`), $N=48$ (`s=0..5`) | Wedge $\alpha=4$ | `-28.0` | `0.0` | Unified zero-target-4 + strictly local primary |
| `unified_wedge_local_ctrl` | $N=36$ (`s=0..9`), $N=48$ (`s=0..5`) | Wedge $\alpha=4$ | `0.0` | `28.0` | Matched spinless linear edge-reward control |
| `target4_barrier_local_ref` | $N=36$ (`s=0..7`) | Target-4 $\lambda=7.5$ | `-3.0` | `0.0` | Paired head-to-head local-barrier reference |

---

## 3. Pre-Registered Hypotheses and Pass/Fail Gates

### `H094a`: Unified Zero-Target-4 + Strictly Local Single-Universe 2D Emergence
1. `40/40` (`100%`) runs conserve single-component connectivity (`n_components == 1`) with zero Tarjan/BFS, zero global moves, zero Wolff, and zero target-4 on wedge arms.
2. At $N = 36$ (`unified_wedge_local_2d`): `10/10` (`100%`) exact bipartition (`frust == 0`), `>= 5/10` (`>= 50%`) exact non-thin `A01` flat 2D crystals (all with `|M| == 0`), and `100%` of bipartite runs obey $\sum_v |d_v - 4| \ge 4|M|$.
3. At $N = 48$ (`unified_wedge_local_2d`): `6/6` (`100%`) exact bipartition (`frust == 0`), mean `frac_d4 >= 0.85`, mean `rms_kappa <= 0.12`, mean `d_s_loc_15 >= 1.65`, mean `reeb_1width >= 5.00`, and `6/6` exact MILP balanced-cut certificates `dual_lb >= 10`.

### `H094b`: Causal Necessity of AF Spins Under Unified Wedge-Local Dynamics
1. `unified_wedge_local_ctrl` produces `0/16` exact flat 2D crystals and `0/16` bipartite graphs.
2. Paired exact one-sided sign test comparing `unified_wedge_local_2d` vs `unified_wedge_local_ctrl` achieves `p < 0.001` on pooled exact bipartition (`16` vs `0`) AND `p < 0.05` on $N = 36$ exact flat 2D crystallization.

### `H094c`: Direct Head-to-Head Verification of Wedge Barrier Elimination
1. On the `8` paired $N = 36$ seeds (`s=0..7`), `unified_wedge_local_2d` strictly beats `target4_barrier_local_ref` on exact bipartition (`p < 0.01`, paired one-sided exact sign test) AND achieves strictly lower mean frustrated edges (`0.0` vs `>= 1.5`).

---

## 4. Verification, Artifacts & Evidence Ledger Policy
- Pre-data unit tests (`tests/test_exp064.py` + `tests/test_lean_proofs.py`) must pass `100%` before primary data.
- Standalone verifier (`reports/verification/check_064.py`) verifies all `40/40` runs + `2/2` bit-exact replays with `0` mismatches.
- Warm-paper (`#FAF7F0`) PNG (`assets/exp064-unified-wedge-local.png`) and unit-sphere normalized 3D GIF (`assets/exp064-wedge-local-crystallization.gif`).
- Evidence ledger held conservatively at `14/28` (`SPACE 3/4`) pending independent Role 6 audit; advances certified theorems if the companion theorem passes Role 6.
- Resource budget: `max_workers = 6`, target wall time `<= 240 s`, archived results `<= 15 MB`.
