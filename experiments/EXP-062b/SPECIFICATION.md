# EXP-062b Specification — Separation-of-Scales Strictly Local Parallel Tempering for Discrete Einstein–Hilbert Back-Reaction & Emergent Gravity

**Date**: 2026-12-29  
**Experiment ID**: `EXP-062b`  
**Status**: `PRE-REGISTERED` (frozen and committed strictly before runner, test, verifier, and visualizer implementation)  
**Predecessor & Forensic Basis**: `EXP-062` and Role 6's independent audit [`reports/negative_results/adversarial_review_exp062.md`](../../reports/negative_results/adversarial_review_exp062.md)  
**Certified Companion Theorem**: Theorem 23 ([`mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md`](../../mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md))  
**Primary Seed Stream**: `np.random.SeedSequence([62062, 239])` (strictly disjoint from `EXP-062`'s `[62062, 131]`, all prior `EXP-*` streams, and scratch calibration seeds `999628..999635`)

---

## 1. Scientific Motivation & Exact Two-Part Physical Cure for `EXP-062`

In [`reports/negative_results/adversarial_review_exp062.md`](../../reports/negative_results/adversarial_review_exp062.md), Role 6 certified Theorem 23 and confirmed genuine non-collapsed strictly local bidirectional back-reaction in `EXP-062` (`16/16` Direction 1 curvature wells, `7/7` Direction 2 captures on curved graphs, `6/6` `N = 48` binding with `80.6%` contact, `deg_matter == 4.000`, zero collapse), while holding Stage 7 `REALITY` at `0/4` (`H093a/b/c [REFUTED]`, `5/9` subchecks passed) due to two exact diagnosed mechanisms:

1. **Single-mass ($M = 1$) cap metastability (`H093a s4` & `H093b s1`)**: At $\gamma = 10.0, g = 6.5$ ($g/\gamma = 0.65$), an isolated $+1.0$ spherical cap on a closed 4-regular torus ($\sum_e \kappa^2 = 0.875$, $R_0 = +1.0$) costs $+8.75$ in curvature energy against $-6.50$ in matter energy — **`+2.25` higher than the Ricci-flat torus** — causing `3/10` `coupled_1p_halo` runs to evaporate to flat tops (`max_v R_v == 0`).
2. **Two-body ($M = 2$) polaron self-trapping (`H093c s1/s2`)**: At cold single-chain $T_{\mathrm{eq}} = 0.42$ with $g = 6.5$, `4/10` $N = 36$ trajectories froze into separated private positive-curvature pockets behind $+3.25$ to $+6.50$ single-hop barriers ($\exp(-3.25/0.42) = 4.36 \times 10^{-4}$), even though coalesced dimers sit strictly lower in energy.

**EXP-062b** preserves the **exact same** single coordinate-free, strictly local radius-$\le 3$ Hamiltonian $H_{\mathrm{EH}}(S, \phi, G)$ from Theorem 23 (zero direct $\phi_u \phi_v$ term, zero Tarjan/BFS, zero Wolff, zero global $|E|$ counter):
$$H_{\mathrm{EH}}(S, \phi, G) = -J \sum_{\{u, v\} \in E(G)} S_u S_v + \lambda \sum_{v \in V} (d_v - 4)^2 + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}^{(1/2)}(e)^2 + \eta \sum_{\{u, v\} \notin E(G)} \max(0, c(u, v) - 2)^2 \;-\; g \sum_{v \in V} \phi_v \, R_v(G),$$
and introduces an exact two-part statistical-mechanics cure derived from first principles and validated on disjoint scratch calibration seeds `999628..999635`:

1. **Thermodynamic Ground-State Well Regime with Scale Separation ($\gamma = 4.2, g = 3.95$, $g / \gamma = 0.9405 > 0.875$)**:
   - Retaining the stiff 2D manifold formation scale ($J = -6.5, \lambda = 7.5, \eta = 2.0$; 4-regular bipartite manifold remains solid up to $T \approx 1.5$), lowering the curvature–matter energy scale to $\gamma = 4.2, g = 3.95$ achieves simultaneously:
     - **True $M = 1$ ground-state curvature well**: $\Delta H_{1\text{p}} = 4.2(0.875) - 3.95 = -0.275 < 0$ (`-1.45 kT` at $T_0 = 0.19$), eliminating spontaneous well evaporation.
     - **Strong $M = 2$ dimer binding advantage**: bound `(+0.5, +1.0)` dimers ($\sum \kappa^2 = 0.875$) beat two separated `+1.0` caps ($\sum \kappa^2 = 1.500$) by $\Delta H = 0.625(4.2) - 0.5(3.95) = +0.650$ (`+3.42 kT` at $T_0 = 0.19$), and bound `(+1.0, +1.0)` dimers ($\sum \kappa^2 = 1.125$) beat two separated caps by $\Delta H = 0.375(4.2) = +1.575$ (`+8.29 kT` at $T_0 = 0.19$).
     - **Flat 2D vacuum bulk**: cold bulk stiffness $\gamma / T_0 = 4.2 / 0.19 = 22.1$ preserves low bulk curvature (`bulk_rms_kappa ~ 0.11–0.13 <= 0.16`), `frac_d4 >= 0.95`, `deg_matter == 4.000`, and near-zero triangles.
     - **Polaron melting below lattice melting**: $T_{\mathrm{melt}} = g / \ln(N - 1) \approx 1.11 < T_{\mathrm{lattice}} \approx 1.50$.
2. **Exact Pure-Temperature 4-Replica Strictly Local Parallel Tempering ($T = (0.19, 0.35, 0.64, 1.18)$)**:
   - Every replica $r \in \{0, 1, 2, 3\}$ runs **identical** Hamiltonian constants $(J, \lambda, \gamma, \eta, g)$ and **only** strictly local radius-$\le 3$ updates (`L2+L3+LS` + radius-1 spin heat-bath + radius-1 1-hop Kawasaki swaps; zero non-local graph/matter moves).
   - Between rounds, alternating adjacent pairs `(0,1),(2,3)` (even rounds) and `(1,2)` (odd rounds) attempt exact Metropolis replica exchanges:
     $$P_{\mathrm{swap}}(X_i \leftrightarrow X_j) = \min\!\Big(1,\; \exp\!\big((\beta_i - \beta_j)(H_{\mathrm{EH}}(X_i) - H_{\mathrm{EH}}(X_j))\big)\Big).$$
   - Because each replica kernel satisfies exact detailed balance with respect to $\pi_r(X) \propto e^{-\beta_r H_{\mathrm{EH}}(X)}$ (Theorem 23, Part 1) and the symmetric swap satisfies exact detailed balance with respect to the product measure $\Pi(X_0, \dots, X_3) = \prod_{r=0}^3 \pi_r(X_r)$, the cold physical target replica $r = 0$ ($T_0 = 0.19$) samples the **exact** target Boltzmann equilibrium of $H_{\mathrm{EH}}$, while the warm replica $r = 3$ ($T_3 = 1.18 > T_{\mathrm{melt}} = 1.11$) melts separated polaron traps without melting the 2D 4-regular manifold.

---

## 2. Exact Frozen Model Parameters & Strictly Local PT Schedule

- **Hamiltonian constants**: $J = -6.5$, $\lambda = 7.5$, $\gamma = 4.2$, $\eta = 2.0$, coupling $g = 3.95$ on coupled arms (`g = 0.0` on uncoupled null arms).
- **Strictly local single-replica kernel (`_run_stage_eh_local_numba`)**:
  - `spin_picks = 4` radius-1 single-spin heat-bath updates per step (`wolff_every = 0`),
  - `matter_picks = 12` radius-1 conserved 1-hop Kawasaki particle swaps $\phi_u \leftrightarrow \phi_v$ along $\{u, v\} \in E(G)$ per step ($u \sim \mathrm{Unif}(V), v \sim \mathrm{Unif}(N_G(u))$, Hastings ratio $\equiv 1$, zero global $|E|$ counter),
  - `1` radius-$\le 3$ strictly local graph move per step (`L2` weight $p_2$, `L3` weight $p_3$, `LS` weight $1 - p_2 - p_3$; Theorem 20, exact symmetric Hastings ratio $\equiv 1$, zero Tarjan/BFS, zero global $|E|$ counter) when `do_graph = 1`.
- **4-Replica Pure-Temperature PT Ladder** (identical across all dynamic arms):
  - $r = 0$ (physical target): $T_0 = 0.19$, $(p_2, p_3) = (0.004, 0.015)$
  - $r = 1$: $T_1 = 0.35$, $(p_2, p_3) = (0.010, 0.035)$
  - $r = 2$: $T_2 = 0.64$, $(p_2, p_3) = (0.025, 0.075)$
  - $r = 3$: $T_3 = 1.18$, $(p_2, p_3) = (0.060, 0.150)$
- **Dynamic Trajectory Schedule** (identical across `coupled_2p`, `null_g0_2p`, and `coupled_1p_halo`):
  1. *Pre-PT manifold quench* (single replica from random connected `ER(N, 4.5/(N-1))`):
     - `p1`: $T = 3.20$, `2,500` steps, $(p_2, p_3) = (0.25, 0.35)$
     - `p2`: $T = 2.00$, `3,500` steps, $(p_2, p_3) = (0.25, 0.35)$
     - `p3`: $T = 1.18$, `6,500` steps, $(p_2, p_3) = (0.14, 0.28)$
  2. *4-Replica PT Burn-in*: clone quenched manifold into $r = 0, 1, 2, 3$ and execute `260` PT rounds $\times$ `115` local steps per replica (`119,600` replica-steps; `260` alternating even/odd Metropolis swap rounds).
  3. *4-Replica PT Equilibrium Sampling*: `30` equilibrium snapshots measured on cold physical target replica $r = 0$ ($T_0 = 0.19$), spaced by `2` PT rounds $\times$ `90` local steps per replica (`21,600` replica-steps; total `153,700` local steps per dynamic trajectory).
- **Frozen-Geometry Control Schedule (`do_graph = 0`, `spin_picks = 0`, `matter_picks = 12`)**:
  - Identical 4-replica PT temperature ladder $T = (0.19, 0.35, 0.64, 1.18)$ with `40` burn rounds $\times$ `60` local steps per replica followed by `30` equilibrium snapshots on replica $r = 0$, spaced by `2` PT rounds $\times$ `60` local steps per replica.

---

## 3. Experimental Arms, Deterministic Seed Derivation, & Paired Design (`84` Total Trajectories)

All paired initial connected Erdős–Rényi graphs `ER(N, 4.5/(N-1))`, initial spins $S_0$, and initial particle positions $\phi_0$ are generated deterministically from `SeedSequence([62062, 239, tag, n, seed_idx])`, where `tag = 100` for $M = 2$ and `tag = 200` for $M = 1$. Per-run RNG seeds are derived deterministically from `SeedSequence([62062, 239, 9000 + arm_id, n, seed_idx, slot])` (`slot = 0` pre-PT, `slot = 1..4` replicas $r = 0..3$, `slot = 99` PT swap RNG).

| Arm | `arm_id` | $N$ | Seeds | $M$ | $g$ | Geometry | Purpose |
|---|---:|---:|---:|---:|---:|---|---|
| `coupled_2p` | `1` | `36`, `48` | `10`, `8` | `2` | `3.95` | Dynamic PT (`L2+L3+LS`) | Primary bidirectional co-evolution ($M \leftrightarrow G$) |
| `null_g0_2p` | `2` | `36`, `48` | `10`, `8` | `2` | `0.00` | Dynamic PT (`L2+L3+LS`) | Paired uncoupled dynamic-geometry null |
| `frozen_flat_g395_2p` | `3` | `36`, `48` | `10`, `8` | `2` | `3.95` | Frozen flat torus ($C_6 \square C_6$, $C_6 \square C_8$) | Frozen-flat zero-force control ($g = 3.95$ ON, $R_v \equiv 0$) |
| `coupled_1p_halo` | `4` | `36` | `10` | `1` | `3.95` | Dynamic PT (`L2+L3+LS`) | Single-mass radial curvature halo $R(r = 0, 1, 2, \ge 3)$ |
| `fixed_curved_well_probe` | `5` | `36` | `10` | `1` | `3.95` | Frozen terminal $r=0$ graph of paired `coupled_1p_halo` | Direction 2 ($G \to M$) capture from `far_v` |
| `fixed_curved_g0_probe` | `6` | `36` | `10` | `1` | `0.00` | Identical frozen curved graph from `coupled_1p_halo` | Matched uncoupled diffusion null on same curved graph |

For `fixed_curved_well_probe` and `fixed_curved_g0_probe`, let $V^* = \{v \in V : R_v \ge \max_w R_w - 10^{-9}\}$ be the exact global scalar-curvature peak set and $d(v, V^*) := \min_{w \in V^*} d_G(v, w)$. Both probes initialize at the deterministic maximum-distance vertex `far_v = max(range(N), key=lambda v: (d(v, V*), -v))` and measure equilibrium mean `R_probe` and `d_well = mean d(phi, V*)`.

Exact analytical uniform baselines on canonical Ricci-flat tori:
- $C_6 \square C_6$ ($N = 36$): $d_{\mathrm{unif}} = 108 / 35 = 3.085714$, $P_{\mathrm{unif}}(d_G = 1) = 4 / 35 = 0.114286$, $P_{\mathrm{unif}}(d_G \le 2) = 12 / 35 = 0.342857$.
- $C_6 \square C_8$ ($N = 48$): $d_{\mathrm{unif}} = 168 / 47 = 3.574468$, $P_{\mathrm{unif}}(d_G = 1) = 4 / 47 = 0.085106$, $P_{\mathrm{unif}}(d_G \le 2) = 12 / 47 = 0.255319$.

---

## 4. Pre-Registered Primary Hypotheses & Strict Pass/Fail Gates (`H095a`, `H095b`, `H095c`)

All subchecks inside a gate must pass for that gate to be declared `OBSERVED`; any single failing subcheck renders that gate `REFUTED`.

### `H095a` — Strictly Local Joint Integrity, Bulk 2D Flatness Preservation, & Direction 1 ($M \to G$) Curvature Back-Reaction
1. **`s1_integrity`**: `46/46` dynamic trajectories stay strictly connected (`n_comp == 1`), conserve exact particle count ($\sum_v \phi_v = M$), maintain exact incremental vs. from-scratch Hamiltonian agreement (`max_inc_err < 1e-10`), and execute with `wolff_every == 0`, zero Tarjan/BFS, zero global $|E|$ counter, and zero direct $\phi_u \phi_v$ term.
2. **`s2_bulk_flatness`**: In `coupled_2p`, at **both** $N = 36$ and $N = 48$: mean `frac_d4 >= 0.90`, mean matter-vertex degree `3.70 <= deg_matter <= 4.30` (zero star-hub/clique collapse), mean bulk edge RMS curvature (edges with both endpoints at distance $\ge 2$ from matter) `bulk_rms_kappa <= 0.16`, and mean triangle ratio `tri_count / |E| < 0.05`. (Secondary 2D manifold diagnostics `reeb_1width` and `d_s_loc_15` are also archived on all 84 final graphs.)
3. **`s3_dir1_well`**: In `coupled_2p`, at **both** $N = 36$ and $N = 48$: mean scalar curvature at matter vertices `R_matter >= +0.50` and contrast `R_matter - R_bulk >= +0.55`; paired `R_matter(coupled_2p) > R_matter(null_g0_2p)` in `>= 17/18` paired seeds (two-sided exact sign test $p < 0.001$).
4. **`s4_single_mass_halo`** *(tightened per Role 6 §5.2 #3)*: In `coupled_1p_halo` ($N = 36$, $M = 1$, `10` seeds): mean `R(r=0) >= +0.55`, mean radial drop `R(r=1) - R(r>=2) >= +0.10`, and strict positive-well monotonic ordering **`R(r=0) > 0.0` AND `R(r=0) > R(r=1) > R(r>=2)`** in `>= 9/10` seeds (exact two-sided sign test $p < 0.025$).

### `H095b` — Direction 2 ($G \to M$) Curved-Well Capture & Frozen-Flat Zero-Force Control
1. **`s1_dir2_capture`**: On frozen curved equilibrium graphs (`fixed_curved_well_probe` vs. `fixed_curved_g0_probe`, $N = 36$, `10` paired seeds, initialized at `far_v`): `fixed_curved_well_probe` achieves mean `R_probe >= +0.50` and mean `d_well <= 1.20` (vs. `fixed_curved_g0_probe` mean `d_well >= 2.20`), beating paired `fixed_curved_g0_probe` on **both** higher `R_probe` and lower `d_well` in `10/10` paired seeds (exact sign test $p < 0.002$).
2. **`s2_frozen_flat_zero_force`**: On exact Ricci-flat tori with $g = 3.95$ active (`frozen_flat_g395_2p`), at **both** $N = 36$ and $N = 48$: `|mean_d12 - d_unif| <= 0.25` and `|mean_P1 - P_unif(1)| <= 0.05`.

### `H095c` — Closed Bidirectional Loop ($M \leftrightarrow G$): Curvature-Mediated Gravitational Attraction
1. **`s1_pair_attraction`**: `coupled_2p` strictly reduces equilibrium two-particle graph separation relative to **both** controls:
   - At $N = 36$ (`10` paired seeds): `mean_d12(coupled_2p) <= 2.10` while `mean_d12(null_g0_2p) >= 2.60` and `mean_d12(frozen_flat_g395_2p) >= 2.80`.
   - At $N = 48$ (`8` paired seeds): `mean_d12(coupled_2p) <= 2.30` while `mean_d12(null_g0_2p) >= 2.90` and `mean_d12(frozen_flat_g395_2p) >= 3.20`.
   - Paired dominance across all `18` paired seeds: `d12(coupled_2p) < d12(null_g0_2p)` in `>= 14/18` seeds (exact sign test $p < 0.035$ AND two-sided Wilcoxon signed-rank $p < 0.005$) AND `d12(coupled_2p) < d12(frozen_flat_g395_2p)` in `>= 14/18` seeds (exact sign test $p < 0.035$ AND Wilcoxon $p < 0.005$), with non-overlapping `10,000`-resample bootstrap 95% CIs on pooled `mean_d12`.
2. **`s2_binding_enhancement`**: In `coupled_2p`, at **both** $N = 36$ and $N = 48$: `mean_P1 >= 0.55` (and `>= 4.0x` higher than both `null_g0_2p` and `frozen_flat_g395_2p`) and `mean_Ple2 >= 0.65`, beating both controls in `>= 14/18` paired seeds (exact sign test $p < 0.035$ AND Wilcoxon $p < 0.005$) for both `mean_P1` and `mean_Ple2`.
3. **`s3_active_coevolution`**: In `18/18` `coupled_2p` trajectories, accepted local graph moves in replica $r = 0$ during equilibrium sampling are strictly positive (`eq_graph_acc > 0`), total accepted Kawasaki particle swaps are strictly positive (`total_matter_acc > 0`), and total accepted PT replica swaps are strictly positive (`pt_swap_acc > 0`).

### Pre-Declared Stage 7 `REALITY` Milestone Rule
Stage 7 **`REALITY: 0/4 -> 1/4`** may be proposed for advancement **ONLY IF** all `3/3` primary gates (`H095a`, `H095b`, `H095c`) pass cleanly with `0` verifier mismatches **AND** Role 6 independently audits and certifies the experiment. Any single failing gate keeps `REALITY` strictly at `0/4`.

---

## 5. Budgets, Pre-Data Unit Tests, Standalone Verifier, & Deliverables

- **Compute & storage budgets**: `ProcessPoolExecutor(max_workers=4)`, total runtime `<= 210 s`, total archived `results/EXP-062b/` size `<= 15 MB`.
- **Pre-data unit tests (`tests/test_exp062b.py`)**:
  1. Exact $N = 5$ `728`-connected-graph $\times$ `10`-particle-placement $\times$ `32`-spin joint Boltzmann equilibrium verification for the **4-replica strictly local Parallel Tempering kernel** (verifying cold target replica $r = 0$ matches exact Boltzmann expectations `E[|E|]`, `E[phi*R]`, `E[d_G]` within `< 3.5 sigma`, with `pt_swap_acc > 0`).
  2. Exact Kawasaki 1-hop swap proposal symmetry on irregular graphs + exact component & per-component particle-number conservation on disconnected $C_4 \sqcup C_4$.
  3. Exact incremental vs. from-scratch `H_EH`, `sum_k2`, `sum_phiR`, `sum_cong`, and fast neighbor-only `_exact_orc_edge_int_mcf_fast` agreement (`< 1e-12`) across `L2`, `L3`, `LS`, `K_M`, and `K_5` / irregular graphs.
  4. Frozen-flat zero-force identity ($g = 3.95$ on $C_6 \square C_6$ gives $R_v \equiv 0$, $\Delta H \equiv 0$) and Theorem 23 Part 4 sharp curvature upper bounds.
  5. Source-code lock confirming zero Tarjan/BFS/Wolff/global-$|E|$/direct-$\phi_u\phi_v$ tokens in `_run_stage_eh_local_numba`.
- **Standalone zero-import verifier (`reports/verification/check_062b.py`)**:
  - Independently recomputes exact $\alpha = 1/2$ Ollivier–Ricci curvature via SciPy HiGHS LP on all `84` archived graphs (`final_graphs.npz`) without importing `run_exp062b`, verifies `n_comp`, `tri_final`, `n_part`, `d12_final`, `R_vec`, `H_final`, verifies **ALL** `arm_summary` columns (closing the 7-column gap Role 6 noted in `check_062.py`!), recomputes exact sign tests, Wilcoxon tests, `10,000`-resample bootstrap CIs, and all `H095a/b/c` subchecks & gates, verifies movie trajectory integrity, AND executes `2/2` bit-exact subprocess seed replays (`coupled_2p` and `null_g0_2p`).
- **Warm-paper visuals (`#FAF7F0`)**:
  - 4-panel scientific summary figure: `assets/exp062b-pt-emergent-gravity.png` (`src/emergence/visualize_exp062b.py`), with clean non-overlapping bar labels and scatter dots.
  - 4-panel real-data 3D co-evolution movie: `assets/exp062b-pt-gravity-binding.gif` (`assets/render_exp062b_movie.py`, kept `<= 1.5 MB`).
