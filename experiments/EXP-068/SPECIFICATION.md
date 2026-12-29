# EXP-068: Frustration-Interpolating Strictly Local H-REMD — Breaking the Magnetization-Defect Bottleneck Without Target-4, Tarjan/BFS, Global Moves, or Wolff Clusters

**Status**: `PRE-REGISTERED (FROZEN BEFORE CODE AND PRIMARY DATA)`  
**Date**: 2026-12-29  
**Companion Proof**: [Proposed Theorem (`universal_magnetization_gap_pt_theorem.md`)](../../mathematics/proofs/universal_magnetization_gap_pt_theorem.md)  
**Lean 4.37.1 Formal Verification**: [`mathematics/lean/EmergenceProofs/MagnetizationEnergyGap.lean`](../../mathematics/lean/EmergenceProofs/MagnetizationEnergyGap.lean) (`7` core theorems verified via `lake build` + `CheckAxioms.lean`, zero `sorry`, zero custom axioms; `31` total verified theorems across `7` modules)  
**Predecessors**: `EXP-054` (Theorem 19 zero target-4), `EXP-056` (Theorem 20 strictly local radius-3 dynamics), `EXP-064` (Theorem 24 unified wedge-local dynamics & bipartite magnetization-defect law)

---

## 1. Scientific Question

In `EXP-064`, unifying zero-target-4 wedge cost ($\alpha\binom{d_v}{2}$) with 100% strictly local radius-3 dynamics (`L2 + L3 + LS` + single-spin heat-bath, zero Wolff clusters, zero Tarjan/BFS) achieved `40/40` single-component conservation and `16/16` exact bipartition, but `8/16` single-replica runs (`4/10` at $N=36$, `4/6` at $N=48$) froze in magnetized sectors $|M| \in \{2, 4\}$ where Theorem 24 mathematically forced $\sum_v |d_v - 4| \ge 4|M|$ degree defects and blocked 4-regular crystallization (limiting $N=36$ flat crystal yield to `3/10`).

Our companion Lean-4-verified theorem (`MagnetizationEnergyGap.lean`) proves two new results:
1. **Universal Non-Bipartite Magnetization Energy Gap**: Over **all** finite simple graphs (bipartite or non-bipartite), $H_{\mathrm{wedge+spin}}(G, S) - N f(4) \ge 2\Delta|M| + (2|J| - \Delta)E_{\mathrm{frust}}(G, S) \ge 2\Delta|M|$ ($\Delta = \min(|J|-6\alpha, 8\alpha-|J|) > 0$), proving that every $|M| \ge 2$ state sits at an $O(1)$ size-independent energy gap ($+16.0$ at $\alpha = 4, |J| = 28$) above the $M = 0$ manifold and cannot evade the penalty via frustrated edges.
2. **Frustration-Interpolating Strictly Local H-REMD**: Interpolating $H_r(G, S) = \lambda_r |J|\sum_{uv\in E} S_u S_v - (1-\lambda_r)|J||E| + \alpha\sum_v\binom{d_v}{2} + E_{\mathrm{geom}}(G) = H_{\mathrm{base}}(G) + 2\lambda_r |J| E_{\mathrm{frust}}(G, S)$ across $R = 8$ replicas at fixed $T_{\mathrm{pt}} = 0.65$ cancels $H_{\mathrm{base}}(G)$ identically from the replica-exchange Metropolis exponent ($\Delta_{\mathrm{swap}} = 2\beta_{\mathrm{pt}}|J|(\lambda_r - \lambda_{r+1})(E_{\mathrm{frust}}(X_r) - E_{\mathrm{frust}}(X_{r+1}))$), keeping every replica sparse/degree-4 while letting spins unfreeze at $\lambda_7 = 0.012$ and transport $M = 0$ states directly to the unmodified target replica $r = 0$ ($\lambda_0 = 1.0, \mu_0 = 0.0$) with **zero Wolff clusters, zero Tarjan/BFS, zero target-4, and zero global graph moves**.

`EXP-068` directly tests whether this strictly local H-REMD breaks the magnetization-defect bottleneck head-to-head against `EXP-064`'s single-replica annealing and matched spinless controls.

---

## 2. Frozen Hamiltonian, Dynamics, and Paired Arms

### 2.1 Zero-Target-4 Target Hamiltonian (`r = 0`, $\lambda_0 = 1.0, \mu_0 = 0.0$)
$$H(G, S) = |J|\sum_{\{u, v\} \in E(G)} S_u S_v + \alpha\sum_{v \in V}\binom{d_v}{2} + \gamma\sum_{e \in E(G)} \kappa_{\mathrm{OR}}^{(1/2)}(e)^2 + \eta\sum_{u < v}\max\bigl(0, (A^2)_{uv} - 2\bigr)^2,$$
with $|J| = 28.0$ ($J = -28.0$), $\alpha = 4.0$ ($r = |J|/\alpha = 7.0$, $\Delta = 4.0$), $\gamma = 10.0$, $\eta = 2.0$.

### 2.2 100% Strictly Local Radius-3 Kernel $\mathcal{K}_{\mathrm{loc}}$
Identical to Theorem 20 & `EXP-064`: `L2` + `L3` + `LS` + radius-1 single-spin heat-bath (**`wolff = 0`**, **zero Tarjan/BFS**, **zero global pair picks**, **zero global 2-switches**, **zero global $|E|$ Hastings ratios**, **zero target-4 `lam4 == 0.0`** on all `42/42` runs).

### 2.3 Frozen Protocol, Seed Stream & Paired Arms (`42` Primary Runs)
- **Master RNG**: `numpy.random.SeedSequence([68068, 139])` (strictly disjoint from all prior experiments and exploratory calibration seeds `68100..68599`).
- **Paired Initial States**: Connected ER($N, 4.5 / (N - 1)$) + random $S_0 \in \{-1, +1\}^N$ shared identically across arms at each $(N, \text{seed})$.
- **Arm 1 — `hremd_wedge_local_2d`** (`16` runs: $N=36, s=0..9$; $N=48, s=0..5$):
  - **Stage A (Frustration-Interpolating H-REMD)**: $R = 8$ replicas at fixed $T_{\mathrm{pt}} = 0.65$, $\lambda = (1.00, 0.35, 0.14, 0.065, 0.036, 0.024, 0.017, 0.012)$, $J_r = -28.0\,\lambda_r$, $\mu_r = 28.0\,(1 - \lambda_r)$, $\alpha = 4.0, \gamma = 10.0, \eta = 2.0$; `65` rounds × `220` local steps/replica (`36` local spin picks/step, $p_2 = 0.05, p_3 = 0.15$) alternating even/odd exact Metropolis swaps using $\Delta_{\mathrm{swap}} = 2\beta_{\mathrm{pt}}|J|(\lambda_r - \lambda_{r+1})(E_{\mathrm{frust}}(X_r) - E_{\mathrm{frust}}(X_{r+1}))$.
  - **Stage B (Target Replica $r = 0$ ONLY, $J = -28.0, \mu = 0.0, \alpha = 4.0$)**:
    * Frustration cleanup: `(0.70, 6000, 0.08, 0.25)`, `(0.55, 6000, 0.04, 0.15)` (`6` spin picks/step).
    * Local annealing waves: $W = 7$ waves at $N = 36$ ($T_{\mathrm{hi}} \in \{0.64, 0.60, 0.56, 0.52, 0.48, 0.44, 0.40\}$); $W = 8$ waves at $N = 48$ ($T_{\mathrm{hi}} \in \{0.66, 0.62, 0.58, 0.54, 0.50, 0.46, 0.42, 0.38\}$). Each wave: `(T_hi, 10000, 0.01, 0.06)` + `(0.46, 16000, 0.002, 0.025)`, `(0.38, 16000, 0.002, 0.025)`, `(0.30, 16000, 0.002, 0.025)`, `(0.24, 16000, 0.002, 0.025)` (`4` spin picks/step).
    * Quench: `(0.12, 10000, 0.001, 0.010)`, `(0.04, 8000, 0.001, 0.010)`.
- **Arm 2 — `single_replica_wedge_local_ref`** (`16` paired runs: $N=36, s=0..9$; $N=48, s=0..5$):
  - Identical `EXP-064` single-replica Phase 0 (`76,000` steps from $T = 16.0 \to 0.70$) followed by the **exact same** Stage B wave + quench schedule as Arm 1 (`7` waves at $N=36$, `8` waves at $N=48$, $J = -28.0, \mu = 0.0, \alpha = 4.0$) so the ONLY difference between Arm 1 and Arm 2 is Stage A (strictly local H-REMD vs single-replica cooling)!
- **Arm 3 — `hremd_wedge_spinless_ctrl`** (`10` paired runs: $N=36, s=0..5$; $N=48, s=0..3$):
  - Matched spinless wedge-local control ($J = 0.0, \mu = 28.0, \alpha = 4.0, \gamma = 10.0, \eta = 2.0$, identical $-56N$ flat ground-state energy, zero spins) running the exact same Stage A (with $E_{\mathrm{frust}} \equiv 0$) + Stage B schedule.

---

## 3. Pre-Registered Hypotheses and Pass/Fail Gates

### `H097a`: Strictly Local H-REMD Eliminates the Magnetization Bottleneck & Grows Zero-Target-4 Flat 2D Crystals
1. **Structural & Theorem Integrity**: `42/42` (`100%`) runs conserve exact single-component connectivity (`n_components == 1`) with zero Tarjan/BFS, zero Wolff, zero target-4, and zero global moves; `42/42` (`100%`) satisfy the Lean-4-verified Universal Non-Bipartite Magnetization Energy Gap bound (`0` violations across all AF runs, and exact `H_wedge+spin >= N*f(4)` on spinless controls).
2. **Magnetization & Bipartition Recovery**: In `hremd_wedge_local_2d`, **`>= 14/16` (`>= 87.5%`)** pooled runs reach exact **`|M| == 0`**, **`16/16` (`100%`)** achieve exact bipartition (`frust == 0`), and all `7` adjacent H-REMD replica swap pairs exhibit mean acceptance rate `> 0.02`.
3. **2D Crystallization & Intrinsic Geometry**:
   - At $N = 36$ (`10` runs): **`>= 5/10` (`>= 50%`)** exact non-thin `A01` flat 2D crystals (all with `|M| == 0`) AND mean `frac_d4 >= 0.94`.
   - At $N = 48$ (`6` runs): mean `frac_d4 >= 0.93`, mean `rms_kappa <= 0.09`, mean `d_s_loc_15 >= 1.65`, mean `reeb_1width >= 5.50`, AND **`6/6` certified-optimal HiGHS MILP (`mip_rel_gap = 0.0`, `opt == True`) balanced cuts `>= 10`**.

### `H097b`: Direct Paired Superiority Over Single-Replica Strictly Local Annealing
On the `16` identically paired runs (`10` at $N = 36$, `6` at $N = 48$), `hremd_wedge_local_2d` strictly outperforms `single_replica_wedge_local_ref`:
1. Pooled `|M| == 0` recovery: exact one-sided paired sign test **`p < 0.05`** (strictly more `|M| == 0` wins than losses).
2. Pooled `frac_d4`: exact one-sided paired sign test **`p < 0.05`** AND strictly higher mean `frac_d4` at **both** $N = 36$ and $N = 48$.
3. Strictly higher exact non-thin `A01` flat 2D crystal count at $N = 36$ and pooled across $N = 36 + 48$.

### `H097c`: Causal Necessity of Antiferromagnetic Spins Under H-REMD Wedge-Local Dynamics
1. `hremd_wedge_spinless_ctrl` produces **`0/10`** exact flat 2D crystals and **`0/10`** bipartite graphs.
2. On the `10` paired seeds ($N=36, s=0..5$; $N=48, s=0..3$), `hremd_wedge_local_2d` beats `hremd_wedge_spinless_ctrl` `10/10` on exact bipartition (exact one-sided sign test **`p < 0.002`**) AND achieves strictly lower `rms_kappa` (paired one-sided sign test **`p < 0.05`**).

---

## 4. Verification, Artifacts, Resource Budgets & Evidence Ledger Policy
- **Pre-data unit tests** (`tests/test_exp068.py` + `tests/test_lean_proofs.py`): must pass `100%` before primary data, including:
  1. Exact brute-force verification of `general_graph_magnetization_energy_gap` across all `32,768` `(G, S)` pairs on $N = 5$ (`0` violations, `min_slack = 0.0`);
  2. Exact $N = 5$ `728`-connected-graph joint 2-replica frustration-H-REMD Boltzmann detailed-balance test (`z < 3.5` on both replicas simultaneously!);
  3. Exact frustration-H-REMD swap invariance & zero-target-4 / strictly-local source-code lock.
- **Standalone zero-import verifier** (`reports/verification/check_068.py`): independently recomputes all `42/42` archived graphs + `>= 2` bit-exact full replays (including H-REMD) with `0` mismatches.
- **Warm-paper visuals**: `assets/exp068-hremd-wedge-local.png` and `assets/exp068-hremd-crystallization.gif` (`#FAF7F0`, `min_corner_luma >= 210`).
- **Resource budgets**: `max_workers = 4`, target wall time `<= 1500 s` (`42` runs on shared host), archived `results/EXP-068/` `<= 15 MB`.
- **Evidence ledger policy**: Conservative hold at `14/28` (`SPACE = 3/4`) pending independent Role 6 audit; advances certified theorems (`24 -> 25`) and Lean 4 formalizations (`24 -> 31`) if Role 6 certifies the companion theorem.
