# EXP-066d Specification — Breaking the Defect-Healing Memory-Erasure Wall via Coordinate-Free Initial-Coupling Synaptic Inertia (`LOCALITY 3/4 -> 4/4` Adjudication)

**Date**: 2027-01-02  
**Author**: Aleksandr Safronov, in collaboration with AI  
**Experiment ID**: `EXP-066d`  
**Status**: `PRE-REGISTERED` (frozen and committed strictly before `run_exp066d.py`, `check_066d.py`, `visualize_exp066d.py`, and `tests/test_exp066d.py` are implemented)  
**Companion Lean 4.37.1 Module**: `mathematics/lean/EmergenceProofs/SynapticInertiaFlatBarrier.lean` (`7` kernel-audited statements bringing the library to `134` statements across `23` modules; prose bridge in `mathematics/proofs/synaptic_inertia_flat_barrier_theorem.md`)

**Scientific Motivation (`EXP-066c` Mandate)**:
- `EXP-066c` scaled continuous $P_3$ self-wiring to 80 dots (`50.1%` link retention, `rho_S = +0.436`) and closed the first strictly-local zero-target-4 exact `rms_kappa == 0` flat 2D manifolds (`4/8` at `N = 48`, `5/8` at `N = 64`), while proving (`H100f`) that holding a **memoryless** Phase-2 Hamiltonian until defects heal erases both microscopic link retention (`13.1%` vs `12.5%` chance at `N = 64`) and mesoscopic distance correlation (`rho_S = +0.015 / +0.027`) on `16/16` paired runs because all $N! / |\mathrm{Aut}|$ flat-sheet relabelings have identical energy.
- `EXP-066c`'s independent review explicitly specified the path forward: test whether a **coordinate-free local memory/inertia coupling carrying initial all-to-all couplings $W^{(0)}$** (zero coordinates, zero global moves, zero Tarjan/BFS, zero Wolff, zero target-4, zero knowledge of Phase 1's binary graph $A_1$) can **simultaneously** close exact `rms_kappa == 0` flat 2D manifolds AND preserve genuine initial-coupling (`W0`) and geometric (`A1`, `rho_S`) memory — while testing the exact Lean-4-proved sharp `LS` over-pinning ceiling $\mu^* = \gamma / (8\delta) = 12.5$ and separating thermodynamic $W^{(0)}$-orbit anchoring from path-dependent Phase-1 hysteresis via paired shuffled-start controls.

---

## 1. Strictly Disjoint Seed Streams & Sample Sizes

- **Development calibration streams (already run, NEVER reused)**: `[660664, 101]`, `[660664, 102]`, `[660664, 103]`.
- **Unit test stream (pre-data tests only, NEVER intersects evaluation)**: `[660669, 77]`.
- **Primary unseen evaluation stream (unseen before freeze)**: `np.random.SeedSequence([660665, 443])`.
- **Paired design (`120` unseen trajectories)**:
  - `N = 48`: `12` independent paired seeds (`seed_idx = 0..11`) $\times 5$ arms $= 60$ runs (`T_heal = 0.35`, `max_steps = 12,000,000`, early-stop upon exact zero-curvature closure `sum_cong == 0 and sum_k2 < 1e-8`).
  - `N = 64`: `12` independent paired seeds (`seed_idx = 0..11`) $\times 5$ arms $= 60$ runs (`T_heal = 0.42`, `max_steps = 18,000,000`, early-stop upon exact zero-curvature closure).
  - Total: **$M = 24$ paired seeds $\times 5$ arms $= 120$ trajectories** (zero winner picking; every run retained).

---

## 2. Coordinate-Free Strictly-Local Hamiltonian & Five Paired Arms

All five arms share identical random symmetric initial all-to-all couplings $W^{(0)}_{uv} \sim U(0.4, 0.6)$ ($\tilde{w}_{uv} = W^{(0)}_{uv} - 0.5 \in [-0.1, +0.1]$, $\delta = 0.1$) and initial spins $S^{(0)}$ per `(N, seed_idx)`, and execute **100% strictly local radius-$\le 3$ Phase-2 MCMC (`L2 + L3 + LS + radius-1 single-spin heat-bath`, `spin_picks = 1`, `p_2hop = 0.002`, `p_3hop = 0.020`)** with **ZERO global moves, ZERO Tarjan/BFS, ZERO Wolff clusters, ZERO target-degree integer, and ZERO access to `A1` in Phase 2**:

$$H_{\mathrm{mem}}(A, s) = -J_2 \sum_{\{u,v\} \in E(A)} s_u s_v + \alpha \sum_{v \in V} \binom{d_v}{2} + \gamma \sum_{e \in E(A)} \kappa(e)^2 + \eta \sum_{u < v} (\mathrm{cn}(u,v) - 2)_+^2 - \mu \sum_{\{u,v\} \in E(A)} (W^{(0)}_{uv} - 0.5)$$

with frozen `EXP-066c` symmetric midpoint couplings $(J_2, \alpha, \gamma, \eta) = (-28.0, 4.0, 10.0, 2.0)$ ($r = 7$) and exact Lean-4 sharp `LS` stability ceiling $\mu^* = \gamma / (8\delta) = 12.5$:

1. **`mem_int` (Primary interior synaptic inertia, $\mu = 6.5 < 12.5$)**: Continuous $P_3$ plaquette Phase 1 (`J1 = -108, alpha1 = 14, eta1 = 4, beta1 = 45`) $\to$ strictly-local Phase 2 at $\mu = 6.5$ (universal across both sizes; minimum flat-sheet `LS` barrier $+2.4 > 0$).
2. **`mem0` (Memoryless baseline, $\mu = 0.0$)**: Identical Phase 1 (`A1, S1`) $\to$ memoryless Phase 2 at $\mu = 0.0$ (exact `EXP-066c` erasure-wall control on the same seeds).
3. **`mem_over` (Over-pinned Lean-4 boundary control, $\mu = 22.0 > 12.5$)**: Identical Phase 1 (`A1, S1`) $\to$ Phase 2 at $\mu = 22.0$ (strictly above $\mu^* = 12.5$; constructive downhill `LS` defect witness $\Delta H_{\mathrm{LS}} = -3.8 < 0$).
4. **`shuf_mem_int` (Shuffled-start equilibrium-anchoring control, $\mu = 6.5$)**: Identical `(W0, S1)` and $\mu = 6.5$, but Phase 2 starts from a connected bipartition-and-degree-preserving Maslov–Sneppen shuffle `A1_shuf` of `A1` (separating thermodynamic $W^{(0)}$-orbit anchoring from path-dependent Phase-1 hysteresis).
5. **`ablate_b0_mem_int` (Plaquette-ablated Phase-1 control, $\mu = 6.5$)**: Ablated Phase 1 (`J1 = -98, beta1 = 0`) $\to$ strictly-local Phase 2 at $\mu = 6.5$ (separating continuous 2D plaquette pre-wiring from pure `W0` selection on `rho_S(D_A1, D_A2)`).

---

## 3. Observables & Zero-Import Verification Requirements

For every terminal graph $A$ (archived in `results/EXP-066d/final_graphs.npz` and `runs.csv`):
- Exact flat 2D manifold certification (`is_closed`): connected, bipartite, strictly 4-regular (`frac_d4 == 1.0`), `sum_cong == 0`, `rms_kappa < 1e-8`, certified by `A01` surface classifier (`a01_key != ""`), and independently verified on **100% of closed sheets** by zero-import SciPy HiGHS LP Ollivier–Ricci curvature (`max_err < 1e-12`).
- **Within-bipartition `W0` memory** (immune to `EXP-066c`'s bipartition-cut confound!): restricted exclusively to opposite-spin vertex pairs `opp = (s_u != s_v)`, compute `w0_diff_bip = mean(W0[opp & edge]) - mean(W0[opp & non-edge])` and one-sided Welch $t$-test `w0_bip_p`.
- **Microscopic `A1` link retention**: `edge_retention = |E(A1) ∩ E(A)| / |E(A1)|` (exact random bipartite floor `8 / N`: `0.1667` at `N = 48`, `0.1250` at `N = 64`).
- **Mesoscopic geometric memory**: Spearman rank correlation `rho_S = spearmanr(D_A1, D_A)` across all $\binom{N}{2}$ shortest-path distances.
- **Mechanical integrity**: `100%` of `120` runs connected; `max_inc_err < 1e-10` on terminal incremental-vs-recomputed energy; AST static check confirming zero global moves/Tarjan/BFS/Wolff; `2/2` bit-exact fresh subprocess replays.

---

## 4. Pre-Registered Primary Hypotheses & Strict Pass/Fail Gates (`H100g`, `H100h`, `H100i`)

All subchecks inside a gate must pass for that gate to be `OBSERVED`; any failing subcheck renders that gate `REFUTED`.

### `H100g` — Simultaneous Exact Flat 2D Closure and Initial-Coupling / Geometric Memory Retention
1. **`s1_closure_yield`**: `mem_int` ($\mu = 6.5$) achieves exact `is_closed` flat 2D manifolds on **`>= 5/12` at `N = 48`**, **`>= 4/12` at `N = 64`**, and **`>= 10/24` pooled**.
2. **`s2_closed_w0_memory`**: Across closed `mem_int` sheets, mean within-bipartition `w0_diff_bip >= +0.025` at BOTH `N = 48` and `N = 64`, **every** closed `mem_int` sheet has `w0_bip_p < 1e-3`, AND across all `24` paired seeds `mem_int > mem0` on `w0_diff_bip` in **`>= 22/24` seeds** (exact sign `p < 1e-4`).
3. **`s3_closed_ret_and_rho`**: Across closed `mem_int` sheets, mean `edge_retention >= 0.27` (`N = 48`) and `>= 0.20` (`N = 64`, both `> 1.6×` random bipartite floor) AND mean `rho_S >= +0.08` at BOTH sizes; across all `24` paired seeds, `mem_int > mem0` on BOTH `edge_retention` and `rho_S` (exact Wilcoxon `p < 1e-3`).

### `H100h` — Sharp Lean 4 Over-Pinning Boundary (`mem_int` $\mu = 6.5 < 12.5$ vs. `mem_over` $\mu = 22.0 > 12.5$)
1. **`s1_overpin_kills_closure`**: `mem_int` closes strictly more exact flat 2D manifolds than `mem_over` pooled across `24` paired seeds (one-sided Fisher exact `p < 0.01`) AND `mem_over` achieves **`<= 3/24`** closures total.
2. **`s2_overpin_raises_curvature_while_pinning_w0`**: Across `24` paired seeds, `mem_over` has strictly higher terminal `rms_kappa` than `mem_int` (`>= 20/24` wins, exact Wilcoxon `p < 1e-3`) AND strictly higher `w0_diff_bip` (`>= 20/24` wins, confirming true over-pinning rather than coupling failure).

### `H100i` — Mechanistic Separation: Thermodynamic $W^{(0)}$-Orbit Anchoring vs. Continuous Plaquette Pre-Wiring
1. **`s1_shuf_equilibrium_anchoring`**: `shuf_mem_int` (shuffled start, identical `W0, S1, mu = 6.5`) achieves **`>= 6/24`** exact closed flat 2D manifolds AND beats `mem0` on within-bipartition `w0_diff_bip` in **`>= 22/24` paired seeds** (`p < 1e-4`), proving equilibrium $W^{(0)}$-orbit anchoring directly from initial all-to-all couplings.
2. **`s2_plaq_beats_ablate_rho`**: Across `24` paired seeds at identical $\mu = 6.5$, `mem_int` achieves strictly higher mesoscopic `rho_S(D_A1, D_A)` than `ablate_b0_mem_int` (exact Wilcoxon `p < 0.05`). The paired contrast `mem_int - shuf_mem_int` on `edge_retention`, `rho_S`, and `steps_to_close` is reported transparently without claiming hysteresis unless `p < 0.01`.

---

## 5. Pre-Declared Stage 3 `LOCALITY` Ledger Rule

- Stage 3 **`LOCALITY: 3/4 -> 4/4`** may be submitted for independent hostile referee adjudication **ONLY IF** all `3/3` primary gates (`H100g`, `H100h`, `H100i`) pass with `0` zero-import verifier mismatches, `100%` HiGHS LP curvature confirmation on every closed sheet, `2/2` bit-exact subprocess replays, and explicit disclosure of whether `mem_int` vs. `shuf_mem_int` shows equilibrium anchoring or path-dependent hysteresis.
- If any gate fails or the independent referee withholds `4/4` (for instance, citing finite size `N <= 64` or awaiting cross-model audit), **`LOCALITY` stays strictly at `3/4`**.
