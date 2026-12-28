# EXP-062 Specification — Strictly Local Discrete Einstein–Hilbert Back-Reaction & Curvature-Mediated Gravitational Attraction

**Date**: 2026-12-28  
**Experiment ID**: `EXP-062`  
**Status**: `PRE-REGISTERED` (frozen strictly before primary runner implementation and execution)  
**Companion Proposed Theorem**: [`mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md`](../../mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md)  
**Primary Seed Stream**: `np.random.SeedSequence([62062, 131])` (strictly disjoint from all prior `EXP-*` streams and from scratch calibration seeds `999620..999629`)

---

## 1. Scientific Question & Direct Response to Role 6 (`REALITY: 0/4 -> 1/4` Blueprint)

In [`reports/negative_results/adversarial_review_exp058.md`](../../reports/negative_results/adversarial_review_exp058.md), Role 6 held Stage 7 (`REALITY`) at `0/4` because `EXP-058` ran separate probe rules on static pre-grown graphs with zero dynamical matter–geometry back-reaction, and stated the exact bar for advancement:
> *"a **single** coordinate-free law jointly co-evolving both internal bits/excitations and graph edges in one trajectory with bidirectional matter-geometry coupling and clean primary gate passage."*

**EXP-062** tests whether ONE single strictly local, coordinate-free radius-$\le 3$ Hamiltonian and Markov kernel on $(S, \phi, G) \in \{-1, +1\}^N \times \Phi_{N, M} \times \mathcal{C}_N$ (ZERO global moves, ZERO Tarjan/BFS, ZERO Wolff, ZERO global $|E|$ counters, and **ZERO direct $\phi_u \phi_v$ particle–particle interaction term**):
$$H_{\mathrm{EH}}(S, \phi, G) = -J \sum_{\{u, v\} \in E(G)} S_u S_v + \lambda \sum_{v \in V} (d_v - 4)^2 + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}^{(1/2)}(e)^2 + \eta \sum_{\{u, v\} \notin E(G)} \max(0, c(u, v) - 2)^2 \;-\; g \sum_{v \in V} \phi_v \, R_v(G),$$
where $R_v(G) := \sum_{u \in N_G(v)} \kappa_{\mathrm{OR}}^{(1/2)}(u, v)$ is the purely local discrete Ollivier–Ricci scalar curvature at vertex $v$, jointly produces in ONE single trajectory from random connected Erdős–Rényi graphs:
1. **Flat 2D emergent vacuum bulk** away from matter (4-regular, low bulk curvature, bipartite-dominated, zero clique/star-hub collapse),
2. **Direction 1 ($M \to G$: Matter Curves Space)**: a localized positive scalar-curvature well around mobile matter particles ($R(r=0) \gg R(r=1) > R(r \ge 2)$),
3. **Direction 2 ($G \to M$: Curved Space Attracts Matter)**: mobile probe particles migrating into positive-curvature wells on curved equilibrium geometry, while experiencing **exact zero force** on frozen flat geometry even with $g > 0$ active, and
4. **Closed Bidirectional Loop ($M \leftrightarrow G$: Curvature-Mediated Gravitational Attraction)**: two conserved particles ($\sum_v \phi_v = 2$) with zero direct interaction binding together purely via their shared dynamical curvature well — strictly beating BOTH uncoupled dynamic geometry (`g = 0`) AND frozen flat geometry (`g > 0` active, $R_v \equiv 0$).

---

## 2. Exact Frozen Model Parameters & Strictly Local Kernel

- **Hamiltonian constants**: $J = -6.5$, $\lambda = 7.5$, $\gamma = 10.0$, $\eta = 2.0$, coupling $g = 6.5$ on coupled arms (`g = 0.0` on uncoupled null arms).
- **Single strictly local radius-$\le 3$ kernel (`_run_stage_eh_local_numba`)**:
  - `spin_picks = 4` radius-1 single-spin heat-bath updates per step (`wolff_every = 0`),
  - `matter_picks = 6` radius-1 conserved 1-hop Kawasaki particle swaps $\phi_u \leftrightarrow \phi_v$ along edges $\{u, v\} \in E(G)$ per step (sampling $u \sim \mathrm{Unif}(V)$, $v \sim \mathrm{Unif}(N_G(u))$; exact symmetric Hastings ratio $\equiv 1$, zero global $|E|$ counter),
  - `1` radius-$\le 3$ graph move per step from Theorem 20 (`L2` weight $p_2$, `L3` weight $p_3$, `LS` weight $1 - p_2 - p_3$; exact symmetric Hastings ratio $\equiv 1$, zero Tarjan/BFS, zero global $|E|$ counter) when `do_graph = 1` (omitted when `do_graph = 0` on frozen-geometry controls).
- **Annealing + Equilibrium Sampling Schedule** (identical across all dynamic arms):
  1. `p1`: $T = 3.20$, $4{,}000$ steps, $(p_2, p_3) = (0.25, 0.35)$
  2. `p2`: $T = 2.00$, $6{,}000$ steps, $(p_2, p_3) = (0.25, 0.35)$
  3. `p3`: $T = 1.20$, $10{,}000$ steps, $(p_2, p_3) = (0.20, 0.35)$
  4. `p4`: $T = 0.85$, $14{,}000$ steps, $(p_2, p_3) = (0.10, 0.25)$
  5. `p5`: $T = 0.65$, $18{,}000$ steps, $(p_2, p_3) = (0.03, 0.10)$
  6. `p6`: $T = 0.50$, $20{,}000$ steps, $(p_2, p_3) = (0.01, 0.04)$
  7. `eq_burn`: $T = 0.42$, $16{,}000$ steps, $(p_2, p_3) = (0.005, 0.020)$
  8. `eq_sample`: `30` equilibrium snapshots at $T_{\mathrm{eq}} = 0.42$, spaced by `600` steps each (`18,000` measurement steps; total `106,000` steps per dynamic trajectory) with $(p_2, p_3) = (0.005, 0.020)$.
- **Frozen-geometry control schedule (`do_graph = 0`)**:
  - `eq_burn`: $T_{\mathrm{eq}} = 0.42$, $4{,}000$ steps (`matter_picks = 6`, `spin_picks = 0`, `do_graph = 0`)
  - `eq_sample`: `30` snapshots spaced by `600` steps at $T_{\mathrm{eq}} = 0.42$.

---

## 3. Experimental Arms & Paired Design (`78` Total Trajectories)

All dynamic 2-particle arms share exact paired initial connected Erdős–Rényi graphs `ER(N, 4.5/(N-1))`, initial spins $S_0$, and initial particle positions $\phi_0$ generated deterministically from `SeedSequence([62062, 131, n, seed_idx])`.

| Arm | $N$ | Seeds | $M$ | $g$ | Geometry | Purpose |
|---|---:|---:|---:|---:|---|---|
| `coupled_2p` | `36`, `48` | `10`, `6` | `2` | `6.5` | Dynamic (`L2+L3+LS`) | Primary bidirectional co-evolution ($M \leftrightarrow G$) |
| `null_g0_2p` | `36`, `48` | `10`, `6` | `2` | `0.0` | Dynamic (`L2+L3+LS`) | Paired uncoupled dynamic-geometry null |
| `frozen_flat_g65_2p` | `36`, `48` | `10`, `6` | `2` | `6.5` | Frozen flat torus ($C_6 \square C_6$, $C_6 \square C_8$) | Frozen-flat zero-force control ($g = 6.5$ ON, $R_v \equiv 0$) |
| `coupled_1p_halo` | `36` | `10` | `1` | `6.5` | Dynamic (`L2+L3+LS`) | Single-mass radial curvature halo $R(r = 0, 1, 2, \ge 3)$ |
| `fixed_curved_well_probe` | `36` | `10` | `1` | `6.5` | Frozen equilibrium graph of paired `coupled_1p_halo` | Direction 2 ($G \to M$) capture from `far_v` |
| `fixed_curved_g0_probe` | `36` | `10` | `1` | `0.0` | Identical frozen curved graph from `coupled_1p_halo` | Matched uncoupled diffusion null on same curved graph |

Exact analytical uniform baselines on the canonical Ricci-flat tori:
- $C_6 \square C_6$ ($N = 36$): $d_{\mathrm{unif}} = 108 / 35 = 3.085714$, $P_{\mathrm{unif}}(d_G = 1) = 4 / 35 = 0.114286$, $P_{\mathrm{unif}}(d_G \le 2) = 12 / 35 = 0.342857$.
- $C_6 \square C_8$ ($N = 48$): $d_{\mathrm{unif}} = 168 / 47 = 3.574468$, $P_{\mathrm{unif}}(d_G = 1) = 4 / 47 = 0.085106$, $P_{\mathrm{unif}}(d_G \le 2) = 12 / 47 = 0.255319$.

---

## 4. Pre-Registered Primary Hypotheses & Strict Pass/Fail Gates (`H093a`, `H093b`, `H093c`)

All subchecks inside a gate must pass for that gate to be declared `OBSERVED`; any single failing subcheck renders that gate `REFUTED`.

### `H093a` — Strictly Local Joint Integrity, Bulk 2D Flatness Preservation, & Direction 1 ($M \to G$) Curvature Back-Reaction
1. **`s1_integrity`**: `42/42` dynamic trajectories stay strictly connected (`n_comp == 1`), conserve exact particle count ($\sum_v \phi_v = M$), maintain exact incremental vs. from-scratch Hamiltonian agreement (`max_inc_err < 1e-10`), and execute with `wolff_every == 0`, zero Tarjan/BFS, and zero global $|E|$ counter.
2. **`s2_bulk_flatness`**: In `coupled_2p`, at **both** $N = 36$ and $N = 48$: mean `frac_d4 >= 0.90`, mean matter-vertex degree `3.70 <= deg_matter <= 4.30` (zero star-hub/clique collapse), mean bulk edge RMS curvature (edges with both endpoints at distance $\ge 2$ from matter) `bulk_rms_kappa <= 0.16`, and mean triangle ratio `tri_count / |E| < 0.05`.
3. **`s3_dir1_well`**: In `coupled_2p`, at **both** $N = 36$ and $N = 48$: mean scalar curvature at matter vertices `R_matter >= +0.50` and contrast `R_matter - R_bulk >= +0.55`; paired `R_matter(coupled_2p) > R_matter(null_g0_2p)` in `>= 15/16` paired seeds (two-sided exact sign test $p < 0.001$).
4. **`s4_single_mass_halo`**: In `coupled_1p_halo` ($N = 36$, $M = 1$, $10$ seeds): mean `R(r=0) >= +0.55`, mean radial drop `R(r=1) - R(r>=2) >= +0.10`, and strict monotonic well-to-halo-to-bulk ordering `R(r=0) > R(r=1) > R(r>=2)` in `>= 9/10` seeds (exact sign test $p < 0.025$).

### `H093b` — Direction 2 ($G \to M$) Curved-Well Capture & Frozen-Flat Zero-Force Control
1. **`s1_dir2_capture`**: On frozen curved equilibrium graphs (`fixed_curved_well_probe` vs. `fixed_curved_g0_probe`, $N = 36$, $10$ paired seeds, initialized at maximum distance `far_v` from the curvature peak $v^* = \arg\max_v R_v$): `fixed_curved_well_probe` achieves mean `R_probe >= +0.50` and mean `d_well <= 1.20` (vs. `fixed_curved_g0_probe` mean `d_well >= 2.20`), beating paired `fixed_curved_g0_probe` on **both** higher `R_probe` and lower `d_well` in `10/10` paired seeds (exact sign test $p < 0.002$).
2. **`s2_frozen_flat_zero_force`**: On exact Ricci-flat tori with the **same** $g = 6.5$ active (`frozen_flat_g65_2p`), at **both** $N = 36$ and $N = 48$: `|mean_d12 - d_unif| <= 0.25` and `|mean_P1 - P_unif(1)| <= 0.05`, confirming zero attraction without dynamical curvature back-reaction.

### `H093c` — Closed Bidirectional Loop ($M \leftrightarrow G$): Curvature-Mediated Gravitational Attraction in ONE Single Trajectory
1. **`s1_pair_attraction`**: `coupled_2p` strictly reduces equilibrium two-particle graph separation relative to **both** controls:
   - At $N = 36$: `mean_d12(coupled_2p) <= 2.10` while `mean_d12(null_g0_2p) >= 2.60` and `mean_d12(frozen_flat_g65_2p) >= 2.80`.
   - At $N = 48$: `mean_d12(coupled_2p) <= 2.30` while `mean_d12(null_g0_2p) >= 2.90` and `mean_d12(frozen_flat_g65_2p) >= 3.20`.
   - Paired wins across all `16` paired seeds: `d12(coupled_2p) < d12(null_g0_2p)` in `>= 14/16` seeds ($p < 0.005$) AND `d12(coupled_2p) < d12(frozen_flat_g65_2p)` in `>= 14/16` seeds ($p < 0.005$), with non-overlapping 10,000-resample bootstrap 95% CIs on pooled `mean_d12`.
2. **`s2_binding_enhancement`**: In `coupled_2p`, at **both** $N = 36$ and $N = 48$: `mean_P1 >= 0.55` (and `>= 4.0x` higher than both `null_g0_2p` and `frozen_flat_g65_2p`) and `mean_Ple2 >= 0.65`, beating both controls in `>= 14/16` paired seeds ($p < 0.005$).
3. **`s3_active_coevolution`**: In `16/16` `coupled_2p` trajectories, accepted local graph moves during the $T_{\mathrm{eq}} = 0.42$ equilibrium sampling window are strictly positive (`eq_graph_acc > 0`) AND total accepted Kawasaki particle swaps across the trajectory are strictly positive (`total_matter_acc > 0`), confirming active co-evolution rather than frozen initial placement.

---

## 5. Budgets, Pre-Data Unit Tests, Standalone Verifier, & Deliverables

- **Compute & storage budgets**: `ProcessPoolExecutor(max_workers=4)`, total runtime `<= 210 s`, total archived `results/EXP-062/` size `<= 15 MB`.
- **Pre-data unit tests (`tests/test_exp062.py`)**:
  1. Exact $N = 5$ `728`-connected-graph $\times$ `10`-particle-placement $\times$ `32`-spin joint Boltzmann equilibrium verification for $(S, \phi, G)$ (`E[|E|]`, `E[phi*R]`, `E[d_G]`, `< 3.5 sigma`, zero Tarjan, zero global $|E|$).
  2. Exact Kawasaki 1-hop swap proposal symmetry on irregular graphs + exact component & particle-number conservation on disconnected $C_4 \sqcup C_4$.
  3. Exact incremental vs. from-scratch `sum_k2` and `sum_phiR` agreement (`< 1e-12`) across `L2`, `L3`, `LS`, and `K_M`.
  4. Frozen-flat zero-force identity ($g = 6.5$ on $C_6 \square C_6$ gives $R_v \equiv 0$, $\Delta H \equiv 0$) and triangle-free sharp curvature upper bound $\kappa(e) \le \frac{1}{2 d_u} + \frac{1}{2 d_v}$ (plus general bound $\kappa(e) \le \frac{1}{2} + \frac{1}{2\max(d_u, d_v)}$) across adversarial graphs ($K_4, K_5, K_{4,4}, Q_3, Q_4, C_6 \square C_6$, Petersen, irregular).
  5. Source-code lock confirming zero Tarjan/BFS/Wolff/global-$|E|$/direct-$\phi_u\phi_v$ tokens in the strictly local kernel.
- **Standalone zero-import verifier (`reports/verification/check_062.py`)**:
  - Independently recomputes exact $\alpha = 1/2$ Ollivier–Ricci curvature from raw archived adjacency matrices (`final_graphs.npz`) without importing `run_exp062` or `run_exp050`, verifies `n_comp`, `frac_d4`, `tri_count`, `R_matter`, `R_bulk`, `d12`, `H_EH` exactness, re-aggregates every arm mean, paired sign test, `10,000`-resample bootstrap CI, and all `H093a/b/c` gate booleans from `runs.csv`, AND performs bit-exact seed replays of two trajectories (`coupled_2p` and `null_g0_2p`).
- **Warm-paper visuals (`#FAF7F0`)**:
  - 4-panel scientific summary figure: `assets/exp062-emergent-gravity.png` (`src/emergence/visualize_exp062.py`).
  - 4-panel real-data 3D co-evolution movie: `assets/exp062-matter-curvature-backreaction.gif` (`assets/render_exp062_movie.py`).
