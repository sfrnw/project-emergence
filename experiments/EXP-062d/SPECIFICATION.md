# EXP-062d Specification — Positive-Curvature Stabilized Discrete Einstein–Hilbert Gravity & 1-Ball Curvature Back-Reaction Under Strictly Local `g`-H-REMD

**Date**: 2026-12-29  
**Author**: Aleksandr Safronov, in collaboration with AI  
**Experiment ID**: `EXP-062d`  
**Status**: `PRE-REGISTERED` (frozen and committed strictly before runner, test, verifier, Lean proof, and visualizer implementation)  
**Predecessor & Mathematical Basis**:
- `EXP-062c` and its independent review ([`reports/negative_results/adversarial_review_exp062c.md`](../../reports/negative_results/adversarial_review_exp062c.md))
- Finite-archive neighborhood-coupling screens ([`reports/verification/062d_screen/REVIEW.md`](../../reports/verification/062d_screen/REVIEW.md), [`envelope/REVIEW.md`](../../reports/verification/062d_screen/envelope/REVIEW.md), [`normalized/REVIEW.md`](../../reports/verification/062d_screen/normalized/REVIEW.md))
- Frozen Lean 4.37.1 Challenge for Theorem 27 ([`mathematics/lean/EmergenceProofs/Q4PinchOffChallenge.lean`](../../mathematics/lean/EmergenceProofs/Q4PinchOffChallenge.lean), verified via [`mathematics/lean/comparator_q4.json`](../../mathematics/lean/comparator_q4.json))

**Primary Seed Stream**: `np.random.SeedSequence([62064, 317])` (strictly disjoint from `EXP-062`, `EXP-062b`, `EXP-062c`, all prior `EXP-*` streams, and all exploratory calibration seeds)

---

## 1. Scientific Motivation: Two Exact Obstructions & One Strictly Local Cure

`EXP-062c` established Direction 1 ($M \to G$) curvature wells (`H098a [OBSERVED]`) and Direction 2 ($G \to M$) fixed-geometry capture (`H098b [OBSERVED]`), while refuting `H098c` (`s1_pair_attraction`: `13/18` vs. null) due to an exact **bipartite point-scalar obstruction**: under pure point coupling $-g \sum_v \phi_v R_v$, a 13-vertex bipartite $d_{12} = 4$ shared-saddle (`c/3`: $K_2 = 1.000, \Phi_R = 2.000$) strictly beats the ideal bipartite $d_{12} = 1$ dimer (`b/0`: $K_2 = 1.250, \Phi_R = 2.000$) by $-\frac{1}{4}\gamma$ for all $g, \gamma > 0$.

Replacing $R_v$ by the normalized 1-ball neighborhood average $\bar{R}_v^{(t)}(G) := (1 - t) R_v(G) + t \cdot \frac{1}{d_v} \sum_{w \in N_G(v)} R_w(G)$ (`t in [0, 1]`) introduces a **second exact obstruction** when the gravitational action is purely quadratic ($\alpha_+ = 0$):

1. **Three-Point Convexity Obstruction ($Q_4$ Hypercube Pinch-Off No-Go, Theorem 27 Part 1)**:
   At both $N = 36$ and $N = 48$, the disconnected 4-regular bipartite zero-frustration zero-congestion graph $Q_4 \sqcup T_{N-16}$ (using the exact Ricci-flat skewed torus $T_{20} = \mathbb{Z}^2/\langle (4,2),(-2,4)\rangle$ for $N = 36$ and $T_{32} = \mathbb{Z}^2/\langle (4,4),(-4,4)\rangle$ for $N = 48$) has exact rational invariants $(K_2, \sum_e \kappa_+, \Phi_R, \Phi_{R_{\mathrm{nbr}}}) = (2, 8, 2, 2)$, where $\kappa_+ := \max(0, \kappa_{\mathrm{OR}}^{(1/2)}(e))$. Comparing against the archived witnesses `c/3` $(1, \frac{5}{2}, 2, \frac{1}{4})$ and `b/0` $(\frac{5}{4}, \frac{5}{2}, 2, \frac{1}{2})$ yields the exact algebraic identity for **every** $(B, t) \in \mathbb{R}^2$ and $\gamma > 0$:
   $$\frac{6}{7} E(\text{c/3}) + \frac{1}{7} E(Q_4 \sqcup T_{N-16}) = E(\text{b/0}) - \frac{3}{28}\gamma < E(\text{b/0}).$$
   Hence, under pure quadratic curvature ($\alpha_+ = 0$), **no** linear 1-ball coupling $(B, t)$ can make the localized bipartite dimer `b/0` simultaneously lower in energy than both the $d_{12} = 4$ shared-saddle (`B*t > gamma`) and the disconnected 4D hypercube bubble $Q_4 \sqcup T_{N-16}$ (`B*t < gamma / 2`), where particles experience zero pairwise attraction.

2. **Exact Strictly Local Stabilization (Theorem 27 Part 2)**:
   Adding the strictly local, coordinate-free, radius-$\le 3$ positive-curvature Einstein–Hilbert stiffness $+\alpha_+ \sum_{e \in E(G)} \max\bigl(0, \kappa_{\mathrm{OR}}^{(1/2)}(e)\bigr)$ defines the stabilized unified Hamiltonian:
   $$H_{\mathrm{EH+}}(S, \phi, G) = \underbrace{-J \sum_{\{u, v\} \in E} S_u S_v + \lambda_4 \sum_{v \in V} (d_v - 4)^2 + \gamma \sum_{e \in E} \kappa_{\mathrm{OR}}^{(1/2)}(e)^2 + \alpha_+ \sum_{e \in E} \max\!\bigl(0, \kappa_{\mathrm{OR}}^{(1/2)}(e)\bigr) + \eta \sum_{\{u, v\} \notin E} \max(0, c(u, v) - 2)^2}_{H_{\mathrm{geom+}}(S, G)} \;-\; B \sum_{v \in V} \phi_v \, \bar{R}_v^{(t)}(G),$$
   with **zero** direct $\phi_u \phi_v$ interaction, **zero** coordinates, **zero** global edge counter, and **zero** global graph algorithms. This single local term:
   - preserves the Ricci-flat vacuum ($\kappa \equiv 0$) as the **unique** $M = 0$ minimizer for all $\gamma > 0, \alpha_+ \ge 0$;
   - leaves the dimer-vs.-saddle gap $E(\text{c/3}) - E(\text{b/0}) = \frac{1}{4}(B t - \gamma)$ strictly invariant in $\alpha_+$;
   - raises $Q_4 \sqcup T_{N-16}$ by $+8\alpha_+$ versus $+\frac{5}{2}\alpha_+$ on the dimer, opening the exact open stability window $\gamma < B t < \frac{1}{2}\gamma + \frac{11}{3}\alpha_+$ whenever $\alpha_+ > \frac{3}{22}\gamma$.
   - At our frozen primary parameters $(\gamma = 5.0,\; \alpha_+ = 3.0,\; B = 16.0,\; t = 2/3)$:
     * $B t = \frac{32}{3} = 10.667 \in (5.0,\; 13.5)$,
     * $E(\text{b/0}) = -2.25 < E(\text{c/3}) = -0.833 < 0 < E(Q_4 \sqcup T_{N-16}) = +2.00$ ($Q_4$ pinch-off is thermodynamically forbidden above the flat vacuum!),
     * across all 36 archived coupled terminal graphs of `EXP-062b` + `EXP-062c`, adjacent pairs strictly beat separated pairs at **both** $N = 36$ (margin `+1.625`) and $N = 48$ (margin `+0.500`), in both full and restricted pools.

3. **Exact $O(N)$-Canceling Coupling-Ladder `g`-H-REMD (`K = 14` replicas)**:
   At constant cold temperature $T_0 = 0.32$ and identical bulk constants $(J, \lambda_4, \gamma, \alpha_+, \eta)$ across all $K = 14$ replicas, tempering only the overall coupling strength $B_r = B_0 \cdot f_r$ cancels all $O(N)$ bulk terms—including $\alpha_+ \sum_e \kappa_+$—identically in the Metropolis swap exponent:
   $$\Delta_{\mathrm{swap}}(X_i \leftrightarrow X_j) = \beta_0 (B_i - B_j)\bigl(\Phi_{\bar{R}^{(t)}}(X_j) - \Phi_{\bar{R}^{(t)}}(X_i)\bigr), \qquad \Phi_{\bar{R}^{(t)}}(\phi, G) := \sum_{v \in V} \phi_v \bar{R}_v^{(t)}(G).$$

---

## 2. Exact Frozen Model Parameters & Strictly Local `g`-H-REMD Schedule

- **Hamiltonian constants**:
  - $J = -6.5$, $\lambda_4 = 11.0$, $\gamma = 5.0$, $\alpha_+ = 3.0$, $\eta = 2.0$.
  - Primary neighborhood-coupled arms: $B_0 = 16.0$, $t = 2/3$.
  - Matched constant-field-weight point-scalar control (`ctrl_pt_B16_2p`): $B_0 = 16.0$, $t = 0.0$ (identical constant-field weight $B_0 = 16.0$ and identical $\alpha_+ = 3.0$).
  - Matched dimer-well-energy point-scalar control (`ctrl_pt_B8_2p`): $B_0 = 8.0$, $t = 0.0$ (identical coupling energy $-16.0$ on the canonical bipartite dimer `b/0`, isolating the causal role of $t = 2/3$ without violent point-coupling frustration).
  - Uncoupled dynamic-geometry null (`null_B0_2p`): $B_0 = 0.0$, $t = 0.0$ (identical bulk constants including $\alpha_+ = 3.0$).
- **Strictly local single-replica kernel (`_run_stage_eh_stabilized_numba`)**:
  - `spin_picks = 4` radius-1 single-spin heat-bath updates per step (`wolff_every = 0`),
  - `matter_picks = 12` radius-1 conserved 1-hop Kawasaki particle swaps $\phi_u \leftrightarrow \phi_v$ along $\{u, v\} \in E(G)$ per step (Hastings ratio $\equiv 1$),
  - `1` radius-$\le 3$ strictly local graph move per step (`L2` weight $p_2$, `L3` weight $p_3$, `LS` weight $1 - p_2 - p_3$, Hastings ratio $\equiv 1$, zero Tarjan/BFS, zero global $|E|$ counter) when `do_graph = 1`.
  - Vertex coupling field $\bar{R}_v^{(t)}(G)$ has exact intrinsic locality radius $\le 4$ (edge curvatures within distance 3 of $w \in N_G(v)$), zero coordinates, zero direct $\phi_u \phi_v$ coupling.
- **14-Replica Constant-Temperature `g`-H-REMD Ladder ($T_0 = 0.32$)**:
  - Fractional ladder:
    `FRAC_14 = (1.000, 0.935, 0.870, 0.805, 0.740, 0.670, 0.595, 0.515, 0.430, 0.340, 0.250, 0.165, 0.080, 0.000)`
  - Dynamic replica graph-move mix: `(p2, p3) = (0.004, 0.012)`.
  - For each arm with target $B_0 > 0$: $B_r = B_0 \cdot \mathrm{FRAC\_14}[r]$; for `B_0 = 0.0`: $B_r \equiv 0.0$.
- **Dynamic Trajectory Schedule** (identical across `coupled_2p`, `null_B0_2p`, `ctrl_pt_B8_2p`, `ctrl_pt_B16_2p`, and `coupled_1p_halo`):
  1. *Pre-REMD flat-manifold quench* (single replica at $B = 0.0$ from paired connected `ER(N, 4.5/(N-1))`):
     - `p1`: $T = 4.20$, `4,000` steps, $(p_2, p_3) = (0.25, 0.35)$
     - `p2`: $T = 2.60$, `10,000` steps, $(p_2, p_3) = (0.25, 0.35)$
     - `p3`: $T = 1.80$, `14,000` steps, $(p_2, p_3) = (0.22, 0.35)$
     - `p4`: $T = 1.25$, `16,000` steps, $(p_2, p_3) = (0.16, 0.32)$
     - `p5`: $T = 0.90$, `16,000` steps, $(p_2, p_3) = (0.08, 0.20)$
     - `p6`: $T = 0.62$, `14,000` steps, $(p_2, p_3) = (0.04, 0.12)$
     - `p7`: $T = 0.42$, `10,000` steps, $(p_2, p_3) = (0.02, 0.06)$
  2. *14-Replica `g`-H-REMD Burn-in*: clone quenched manifold into $r = 0, \dots, 13$ and execute `1,400` rounds $\times$ `20` local steps per replica (`392,000` replica-steps; `1,400` alternating even/odd Metropolis swap rounds).
  3. *14-Replica `g`-H-REMD Equilibrium Sampling*: `30` equilibrium snapshots measured on physical target replica $r = 0$ ($B_0, T_0 = 0.32$), spaced by `10` rounds $\times$ `20` local steps per replica (`84,000` replica-steps; `1,700` total exchange rounds).
- **Frozen-Geometry Control Schedule (`do_graph = 0`, `spin_picks = 0`, `matter_picks = 12`)**:
  - Identical 14-replica `g`-H-REMD ladder at $T_0 = 0.32$ with `100` burn rounds $\times$ `40` local steps per replica followed by `30` equilibrium snapshots on $r = 0$, spaced by `4` rounds $\times$ `40` local steps per replica.

---

## 3. Experimental Arms & Deterministic Paired Design (`120` Total Trajectories)

All paired initial connected Erdős–Rényi graphs `ER(N, 4.5/(N-1))`, initial spins $S_0$, and initial particle positions $\phi_0$ are generated deterministically from `SeedSequence([62064, 317, tag, n, seed_idx])`, where `tag = 100` for $M = 2$ and `tag = 200` for $M = 1$. Per-run RNG seeds are derived deterministically from `SeedSequence([62064, 317, 9000 + arm_id, n, seed_idx, slot])`.

| Arm | `arm_id` | $N$ | Seeds | $M$ | $B_0$ | $t$ | Geometry | Purpose |
|---|---:|---:|---:|---:|---:|---:|---|---|
| `coupled_2p` | `1` | `36`, `48` | `10`, `8` | `2` | `16.0` | `2/3` | Dynamic 14-rep `g`-H-REMD | Primary stabilized bidirectional gravity ($M \leftrightarrow G$) |
| `null_B0_2p` | `2` | `36`, `48` | `10`, `8` | `2` | `0.0` | `0.0` | Dynamic 14-rep `g`-H-REMD | Paired uncoupled dynamic-geometry null ($\alpha_+ = 3.0$) |
| `ctrl_pt_B8_2p` | `3` | `36`, `48` | `10`, `8` | `2` | `8.0` | `0.0` | Dynamic 14-rep `g`-H-REMD | Matched dimer-energy point-scalar control ($t = 0$) |
| `ctrl_pt_B16_2p` | `4` | `36`, `48` | `10`, `8` | `2` | `16.0` | `0.0` | Dynamic 14-rep `g`-H-REMD | Matched constant-field-weight point-scalar control ($t = 0$) |
| `frozen_flat_2p` | `5` | `36`, `48` | `10`, `8` | `2` | `16.0` | `2/3` | Frozen flat torus ($C_6 \square C_6$, $C_6 \square C_8$) | Frozen-flat zero-force control ($B_0 = 16.0, t = 2/3$ ON, $R_v \equiv 0$) |
| `coupled_1p_halo` | `6` | `36` | `10` | `1` | `16.0` | `2/3` | Dynamic 14-rep `g`-H-REMD | Single-mass radial curvature halo $R(r = 0, 1, 2, \ge 3)$ |
| `fixed_curved_well_probe` | `7` | `36` | `10` | `1` | `16.0` | `2/3` | Frozen terminal $r=0$ graph of paired `coupled_1p_halo` | Direction 2 ($G \to M$) capture from `far_v` |
| `fixed_curved_B0_probe` | `8` | `36` | `10` | `1` | `0.0` | `2/3` | Identical frozen curved graph from `coupled_1p_halo` | Matched uncoupled diffusion null on same curved graph |

For `fixed_curved_well_probe` and `fixed_curved_B0_probe`, let $V^* = \{v \in V : \bar{R}_v^{(2/3)} \ge \max_w \bar{R}_w^{(2/3)} - 10^{-9}\}$ be the exact global effective-curvature peak set and $d(v, V^*) := \min_{w \in V^*} d_G(v, w)$. Both probes initialize at `far_v = max(range(N), key=lambda v: (d(v, V*), -v))` and measure equilibrium mean `Rbar_probe`, `R_probe`, and `d_well = mean d(phi, V*)`.

Exact analytical uniform baselines on canonical Ricci-flat tori:
- $C_6 \square C_6$ ($N = 36$): $d_{\mathrm{unif}} = 108/35 = 3.085714$, $P_{\mathrm{unif}}(d_G = 1) = 4/35 = 0.114286$, $P_{\mathrm{unif}}(d_G \le 2) = 12/35 = 0.342857$.
- $C_6 \square C_8$ ($N = 48$): $d_{\mathrm{unif}} = 168/47 = 3.574468$, $P_{\mathrm{unif}}(d_G = 1) = 4/47 = 0.085106$, $P_{\mathrm{unif}}(d_G \le 2) = 12/47 = 0.255319$.

---

## 4. Pre-Registered Primary Hypotheses & Strict Pass/Fail Gates (`H102a`, `H102b`, `H102c`)

All subchecks inside a gate must pass for that gate to be declared `OBSERVED`; any single failing subcheck renders that gate `REFUTED`. No threshold may be relaxed after primary data are generated.

### `H102a` — Strictly Local Joint Integrity, Bulk 2D Flatness & $Q_4$ Pinch-Off Prevention, & Direction 1 ($M \to G$) Curvature Back-Reaction
1. **`s1_integrity`**: `82/82` dynamic trajectories stay strictly connected (`n_comp == 1`, excluding any $Q_4$ pinch-off!), conserve exact particle count ($\sum_v \phi_v = M$), maintain exact incremental vs. from-scratch Hamiltonian agreement (`max_inc_err < 1e-10`), and execute with `wolff_every == 0`, zero Tarjan/BFS, zero global $|E|$ counter, and zero direct $\phi_u \phi_v$ term.
2. **`s2_bulk_flatness_no_q4`**: In `coupled_2p`, at **both** $N = 36$ and $N = 48$: mean `frac_d4 >= 0.90`, mean matter-vertex degree `3.70 <= deg_matter <= 4.30`, mean bulk edge RMS curvature (edges with both endpoints at distance $\ge 2$ from matter) `bulk_rms_kappa <= 0.18`, mean triangle ratio `tri_count / |E| < 0.05`, AND mean positive-curvature sum `sum_kappa_pos <= 4.00` (strictly below half the $Q_4$ hypercube value `8.00`, confirming localized dimple geometry rather than hypercube collapse).
3. **`s3_dir1_well`**: In `coupled_2p`, at **both** $N = 36$ and $N = 48$: mean scalar curvature at matter vertices `R_matter >= +0.50` and contrast `R_matter - R_bulk >= +0.55`; paired `R_matter(coupled_2p) > R_matter(null_B0_2p)` in `>= 17/18` paired seeds (exact sign test $p < 0.001$).
4. **`s4_single_mass_halo`**: In `coupled_1p_halo` ($N = 36$, $M = 1$, `10` seeds): mean `R(r=0) >= +0.45`, mean radial drop `R(r=1) - R(r>=2) >= +0.10`, and strict positive-well monotonic ordering **`R(r=0) > 0.0` AND `R(r=0) > R(r=1) > R(r>=2)`** in `>= 9/10` seeds (exact sign test $p < 0.025$).

### `H102b` — Direction 2 ($G \to M$) Curved-Well Capture & Frozen-Flat Zero-Force Control
1. **`s1_dir2_capture`**: On frozen curved equilibrium graphs (`fixed_curved_well_probe` vs. `fixed_curved_B0_probe`, $N = 36$, `10` paired seeds, initialized at `far_v`): `fixed_curved_well_probe` achieves mean `R_probe >= +0.40` and mean `d_well <= 1.20` (vs. `fixed_curved_B0_probe` mean `d_well >= 2.20`), beating paired `fixed_curved_B0_probe` on **both** higher `Rbar_probe` and lower `d_well` in `10/10` paired seeds (exact sign test $p < 0.002$).
2. **`s2_frozen_flat_zero_force`**: On exact Ricci-flat tori with $B_0 = 16.0, t = 2/3$ active (`frozen_flat_2p`), at **both** $N = 36$ and $N = 48$: `|mean_d12 - d_unif| <= 0.25` and `|mean_P1 - P_unif(1)| <= 0.05`.

### `H102c` — Closed Bidirectional Loop ($M \leftrightarrow G$): Stabilized Curvature-Mediated Gravitational Attraction vs. All Three Controls
1. **`s1_pair_attraction`**: `coupled_2p` strictly reduces equilibrium two-particle graph separation relative to `null_B0_2p` AND `frozen_flat_2p`:
   - At $N = 36$ (`10` paired seeds): `mean_d12(coupled_2p) <= 1.80` while `mean_d12(null_B0_2p) >= 2.60` and `mean_d12(frozen_flat_2p) >= 2.80`.
   - At $N = 48$ (`8` paired seeds): `mean_d12(coupled_2p) <= 2.00` while `mean_d12(null_B0_2p) >= 2.90` and `mean_d12(frozen_flat_2p) >= 3.20`.
   - Paired dominance across all `18` paired seeds: `d12(coupled_2p) < d12(null_B0_2p)` in `>= 15/18` seeds (exact sign test $p < 0.01$ AND two-sided Wilcoxon $p < 0.002$) AND `d12(coupled_2p) < d12(frozen_flat_2p)` in `>= 15/18` seeds (exact sign test $p < 0.01$ AND Wilcoxon $p < 0.002$), with non-overlapping `10,000`-resample bootstrap 95% CIs on pooled `mean_d12`.
2. **`s2_binding_enhancement`**: In `coupled_2p`, at **both** $N = 36$ and $N = 48$: `mean_P1 >= 0.70` (and `>= 5.0x` higher than both `null_B0_2p` and `frozen_flat_2p`) and `mean_Ple2 >= 0.75`, beating both controls in `>= 15/18` paired seeds (exact sign test $p < 0.01$ AND Wilcoxon $p < 0.002$) for both `mean_P1` and `mean_Ple2`.
3. **`s3_point_control_dominance`**: `coupled_2p` ($t = 2/3$) strictly outperforms **both** point-scalar controls ($t = 0$) at the same $\alpha_+ = 3.0$:
   - Pooled across all `18` paired seeds: `mean_d12(coupled_2p) < mean_d12(ctrl_pt_B8_2p)` AND `mean_d12(coupled_2p) < mean_d12(ctrl_pt_B16_2p)` with paired dominance in `>= 14/18` seeds against `ctrl_pt_B8_2p` AND `>= 14/18` seeds against `ctrl_pt_B16_2p` (two-sided Wilcoxon $p < 0.01$ against each!), AND `mean_P1(coupled_2p) > mean_P1(ctrl_pt_B8_2p) + 0.25` AND `mean_P1(coupled_2p) > mean_P1(ctrl_pt_B16_2p) + 0.25` at **both** $N = 36$ and $N = 48$.
4. **`s4_active_coevolution`**: In `18/18` `coupled_2p` trajectories, `eq_graph_acc > 0`, `total_matter_acc > 0`, `pt_swap_acc > 0`, and mean `full_round_trips >= 2.0` at both sizes.

### Pre-Declared Stage 7 `REALITY` Milestone Rule
Stage 7 **`REALITY: 0/4 -> 1/4`** may be recommended for central-ledger integration **ONLY IF** all `3/3` primary gates (`H102a`, `H102b`, `H102c`) pass cleanly with `0` verifier mismatches, the frozen Lean 4 challenge passes `lake comparator` with only `[propext, Quot.sound, Classical.choice]`, **AND** an independent hostile skeptical review certifies the experiment and Theorem 27.

---

## 5. Budgets, Pre-Data Unit Tests, Standalone Verifier, & Deliverables

- **Compute & storage budgets**: `ProcessPoolExecutor(max_workers=8)`, total runtime budget `<= 420 s`, total archived `results/EXP-062d/` size `<= 20 MB`.
- **Pre-data unit tests (`tests/test_exp062d.py`, `>= 7` tests passing `100%` BEFORE primary data)**:
  1. Exact $N = 5$ joint Boltzmann equilibrium verification for the stabilized `g`-H-REMD kernel ($\alpha_+ > 0$, $t = 2/3$) against full exact enumeration of all `728` connected graphs $\times$ `10` particle placements $\times$ `32` spin assignments (`< 3.5 sigma` on `E[|E|]`, `E[sum_kp]`, `E[Phi_Rbar]`, `E[d_G]`).
  2. Exact $O(N)$ base-energy cancellation (including $\alpha_+ \sum_e \kappa_+$) to `< 1e-13`.
  3. Exact rational verification of the Three-Point Convexity No-Go witnesses (`Q4 + T20` at $N = 36$, `Q4 + T32` at $N = 48$, `b/0`, `c/3`) and the exact identity `(6/7)E(c/3) + (1/7)E(Q4) == E(b/0) - (3/28)gamma`.
  4. Exact incremental vs. from-scratch `H_EH+`, `sum_k2`, `sum_kp`, `sum_phiRbar`, `sum_cong`, and HiGHS LP agreement (`< 1e-12`).
  5. Exact permutation equivariance under random vertex relabeling (rebuilding adjacency matrices from scratch).
  6. Frozen-flat zero-force identity ($B_0 = 16.0, t = 2/3$ on $C_6 \square C_6$ yields $\bar{R}_v^{(2/3)} \equiv 0$, $\Delta H \equiv 0$).
  7. Source-code lock confirming zero Tarjan/BFS/Wolff/global-$|E|$/direct-$\phi_u\phi_v$ tokens in `_run_stage_eh_stabilized_numba`.
- **Standalone zero-import verifier (`reports/verification/check_062d.py`)**:
  - Independently recomputes exact $\alpha = 1/2$ Ollivier–Ricci curvature via SciPy HiGHS LP on all `120` archived graphs (`final_graphs.npz`) without importing `run_exp062d`, verifies `n_comp`, `tri_final`, `n_part`, `d12_final`, `R_vec`, `Rbar_vec`, `sum_kp`, `H_final`, recomputes all arm summaries, exact sign tests, Wilcoxon tests, `10,000`-resample bootstrap CIs, and all `H102a/b/c` subchecks & gates, verifies the exact $Q_4$ no-go witnesses, AND executes `2/2` bit-exact subprocess seed replays (`coupled_2p` and `ctrl_pt_B8_2p`).
- **Warm-paper visual (`#FAF7F0`, `min_corner_luma >= 210`)**:
  - 4-panel scientific summary figure `assets/exp062d-stabilized-emergent-gravity.png` (`src/emergence/visualize_exp062d.py`).
