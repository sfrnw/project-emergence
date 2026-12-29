# EXP-062c Specification — Exact Strictly Local $O(N)$-Canceling Coupling-Ladder `g`-H-REMD for Discrete Einstein–Hilbert Back-Reaction & Emergent Gravity

**Date**: 2026-12-29  
**Experiment ID**: `EXP-062c`  
**Status**: `PRE-REGISTERED` (frozen and committed strictly before runner, test, verifier, and visualizer implementation)  
**Predecessor & Forensic Basis**: `EXP-062b` and Role 6's independent audit [`reports/negative_results/adversarial_review_exp062b.md`](../../reports/negative_results/adversarial_review_exp062b.md) (§5.1)  
**Certified Companion Theorems**:
- Theorem 23 ([`mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md`](../../mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md))
- Lean 4 Exact Cancellation Proof ([`mathematics/lean/EmergenceProofs/GHremdCancellation.lean`](../../mathematics/lean/EmergenceProofs/GHremdCancellation.lean): `g_hremd_swap_cancellation_exact`)

**Primary Seed Stream**: `np.random.SeedSequence([62063, 251])` (strictly disjoint from `EXP-062`'s `[62062, 131]`, `EXP-062b`'s `[62062, 239]`, all prior `EXP-*` streams, and scratch calibration seeds `999620..999637`)

---

## 1. Scientific Motivation & Exact Prescribed Cure for `EXP-062b`

In [`reports/negative_results/adversarial_review_exp062b.md`](../../reports/negative_results/adversarial_review_exp062b.md), Role 6 certified `H095a [OBSERVED]` (`4/4` subchecks: `18/18` Direction 1 wells, `10/10` persistent $M = 1$ $+1.0$ caps `R_r0 = +0.976`, `deg_matter == 4.000`) and `H095b [OBSERVED]` (`2/2` subchecks: `10/10` Direction 2 exact peak captures `d_well = 0.000` vs. `3.383`, exact frozen-flat zero-force control), while holding Stage 7 `REALITY` strictly at `0/4` (`H095c [REFUTED]`) due to a three-part statistical-mechanics breakdown in pure-temperature 4-replica Parallel Tempering:

1. **Starved pure-temperature PT mixing (`pt_swap_rate = 3.5%–5.5%`, only `0–4` round-trips)**: Extensive $O(N)$ bulk curvature heat capacity ($C_V \approx 22\text{–}33$) across $T \in [0.19, 1.18]$ collapsed adjacent replica energy overlap to `0.6%–10.6%`.
2. **Defect-sector locking (`+8.5` extra-edge / `+13.0` spin-frustration quanta)**: Massive discrete bulk energy quanta ($4\times\text{–}12\times$ larger than the dimer binding gap) blocked bound dimers in warmer replicas from swapping into lower-defect separated states in $r = 0$.
3. **Defect-assisted collar pinning (`|E| = 2N + 1` extra edges on `5/5` trapped `N = 36` seeds)**: Negative-curvature `deg = 5` vertices left over from pre-quench absorbed separated-cap collars on `N = 36`.

**EXP-062c** preserves the **exact unmodified** unified coordinate-free, strictly local radius-$\le 3$ Einstein–Hilbert Hamiltonian $H_{\mathrm{EH}}(S, \phi, G)$ from Theorem 23 (zero direct $\phi_u \phi_v$ term, zero Tarjan/BFS, zero Wolff, zero global $|E|$ counter):
$$H_{\mathrm{EH}}(S, \phi, G) = \underbrace{-J \sum_{\{u, v\} \in E(G)} S_u S_v + \lambda_4 \sum_{v \in V} (d_v - 4)^2 + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}^{(1/2)}(e)^2 + \eta \sum_{\{u, v\} \notin E(G)} \max(0, c(u, v) - 2)^2}_{H_{\mathrm{geom}}(S, G)} \;-\; g \sum_{v \in V} \phi_v \, R_v(G),$$
and implements Role 6's exact mathematically prescribed cure (§5.1):

1. **Exact Strictly Local $O(N)$-Canceling Coupling-Ladder `g`-H-REMD (`K = 5` replicas at constant cold $T_0 = 0.32$)**:
   - Every replica $r \in \{0, 1, 2, 3, 4\}$ runs **identical** geometric constants $(J = -6.5, \lambda_4 = 11.0, \gamma = 5.0, \eta = 2.0)$, **identical** constant cold temperature $T_0 = 0.32$, and **only** strictly local radius-$\le 3$ updates (`L2 + L3 + LS` + radius-1 single-spin heat-bath + radius-1 1-hop conserved Kawasaki matter swaps).
   - Only the matter–curvature coupling $g_r$ is tempered across the 5-replica ladder:
     $$g_{\mathrm{ladder}} = (4.75,\; 3.60,\; 2.50,\; 1.30,\; 0.00), \qquad H_r(S, \phi, G) = H_{\mathrm{geom}}(S, G) - g_r \Phi_R(\phi, G), \qquad \Phi_R(\phi, G) := \sum_{v \in V} \phi_v R_v(G).$$
   - The exact Metropolis replica-exchange exponent between adjacent replicas $(i, j)$ is:
     $$\Delta_{\mathrm{swap}}(X_i \leftrightarrow X_j) = \beta_0 (g_i - g_j) \bigl(\Phi_R(X_j) - \Phi_R(X_i)\bigr), \qquad \beta_0 = 1 / T_0.$$
   - As formally machine-verified in [`mathematics/lean/EmergenceProofs/GHremdCancellation.lean`](../../mathematics/lean/EmergenceProofs/GHremdCancellation.lean) (`g_hremd_swap_cancellation_exact`), **every $O(N)$ bulk spin, degree, curvature-squared, and congestion energy cancels identically**, making swap overlap completely independent of system size $N$ and completely immune to `+8.5 / +13.0` defect-sector locking.
   - Intermediate rung $r = 1$ ($g_1 = 3.60$, $g_1 / \gamma = 0.720$) sits inside the dimer-only nucleation window $(0.625, 0.85)$ while $r = 4$ ($g_4 = 0.00$) dissolves polaron traps on a cold solid 2D manifold; physical target replica $r = 0$ ($g_0 = 4.75$, $g_0 / \gamma = 0.950 > 0.875$) samples the **exact** equilibrium Boltzmann distribution of $H_{\mathrm{EH}}$ with $M = 1$ cap ground-state stability ($\Delta H_{1\text{p}} = 0.875 \times 5.0 - 4.75 = -0.375 < 0$).
2. **Clean `|E| = 2N` Pre-Quench Annealing ($\lambda_4 = 11.0$)**:
   - Increasing the degree-regularity penalty from $\lambda_4 = 7.5$ to $\lambda_4 = 11.0$ leaves every 4-regular manifold energy identically zero ($E_{\mathrm{deg}} \equiv 0$) while raising the extra-edge creation barrier $2\lambda_4 - |J|$ from $+8.5$ to $+15.5$, annealing out `|E| = 2N + 1` (`deg = 5`) collar-pinning defects cleanly during the $g = 0$ pre-quench before entering `g`-H-REMD.

---

## 2. Exact Frozen Model Parameters & Strictly Local `g`-H-REMD Schedule

- **Hamiltonian constants**: $J = -6.5$, $\lambda_4 = 11.0$, $\gamma = 5.0$, $\eta = 2.0$, target coupling $g_0 = 4.75$ on coupled arms (`g_0 = 0.0` on uncoupled null arms).
- **Strictly local single-replica kernel (`_run_stage_eh_local_numba`)**:
  - `spin_picks = 4` radius-1 single-spin heat-bath updates per step (`wolff_every = 0`),
  - `matter_picks = 12` radius-1 conserved 1-hop Kawasaki particle swaps $\phi_u \leftrightarrow \phi_v$ along $\{u, v\} \in E(G)$ per step ($u \sim \mathrm{Unif}(V), v \sim \mathrm{Unif}(N_G(u))$, Hastings ratio $\equiv 1$, zero global $|E|$ counter),
  - `1` radius-$\le 3$ strictly local graph move per step (`L2` weight $p_2$, `L3` weight $p_3$, `LS` weight $1 - p_2 - p_3$; Theorem 20, exact symmetric Hastings ratio $\equiv 1$, zero Tarjan/BFS, zero global $|E|$ counter) when `do_graph = 1`.
- **5-Replica Constant-Temperature `g`-H-REMD Ladder**:
  - Constant cold temperature $T_0 = 0.32$ across all $K = 5$ replicas, with `(p2, p3) = (0.004, 0.012)` on every dynamic replica.
  - Coupled arms (`coupled_2p`, `coupled_1p_halo`, `frozen_flat_g475_2p`, `fixed_curved_well_probe`):
    `G_LADDER = (4.75, 3.60, 2.50, 1.30, 0.00)`
  - Uncoupled null arms (`null_g0_2p`, `fixed_curved_g0_probe`):
    `G_LADDER_NULL = (0.00, 0.00, 0.00, 0.00, 0.00)` (identical compute/replica structure, $\Delta_{\mathrm{swap}} \equiv 0$).
- **Dynamic Trajectory Schedule** (identical across `coupled_2p`, `null_g0_2p`, and `coupled_1p_halo`):
  1. *Pre-REMD flat-manifold quench* (single replica at $g = 0.0$ from random connected `ER(N, 4.5/(N-1))`):
     - `p1`: $T = 4.20$, `4,000` steps, $(p_2, p_3) = (0.25, 0.35)$
     - `p2`: $T = 2.60$, `10,000` steps, $(p_2, p_3) = (0.25, 0.35)$
     - `p3`: $T = 1.80$, `14,000` steps, $(p_2, p_3) = (0.22, 0.35)$
     - `p4`: $T = 1.25$, `14,000` steps, $(p_2, p_3) = (0.16, 0.32)$
     - `p5`: $T = 0.90$, `10,000` steps, $(p_2, p_3) = (0.08, 0.20)$
  2. *5-Replica `g`-H-REMD Burn-in*: clone quenched manifold into $r = 0, 1, 2, 3, 4$ and execute `1,600` `g`-H-REMD rounds $\times$ `25` local steps per replica (`200,000` replica-steps; `1,600` alternating even/odd exact $O(N)$-canceling Metropolis swap rounds).
  3. *5-Replica `g`-H-REMD Equilibrium Sampling*: `30` equilibrium snapshots measured on physical target replica $r = 0$ ($g_0 = 4.75$, $T_0 = 0.32$), spaced by `10` rounds $\times$ `25` local steps per replica (`37,500` replica-steps; `1,900` total exchange rounds, `289,500` total local steps per dynamic trajectory).
  4. *Replica-Exchange Mixing Diagnostics*: Archive `pt_swap_prop`, `pt_swap_acc`, `pt_swap_rate`, and exact `full_round_trips` (complete $0 \to K-1 \to 0$ / $K-1 \to 0 \to K-1$ walker cycles) on every trajectory.
- **Frozen-Geometry Control Schedule (`do_graph = 0`, `spin_picks = 0`, `matter_picks = 12`)**:
  - Identical 5-replica `g`-H-REMD ladder at constant $T_0 = 0.32$ with `80` burn rounds $\times$ `40` local steps per replica followed by `30` equilibrium snapshots on replica $r = 0$, spaced by `4` rounds $\times$ `40` local steps per replica.

---

## 3. Experimental Arms, Deterministic Seed Derivation, & Paired Design (`84` Total Trajectories)

All paired initial connected Erdős–Rényi graphs `ER(N, 4.5/(N-1))`, initial spins $S_0$, and initial particle positions $\phi_0$ are generated deterministically from `SeedSequence([62063, 251, tag, n, seed_idx])`, where `tag = 100` for $M = 2$ and `tag = 200` for $M = 1$. Per-run RNG seeds are derived deterministically from `SeedSequence([62063, 251, 9000 + arm_id, n, seed_idx, slot])` (`slot = 0` pre-REMD, `slot = 1..5` replicas $r = 0..4$, `slot = 99` exchange swap RNG).

| Arm | `arm_id` | $N$ | Seeds | $M$ | $g_0$ | Geometry | Purpose |
|---|---:|---:|---:|---:|---:|---|---|
| `coupled_2p` | `1` | `36`, `48` | `10`, `8` | `2` | `4.75` | Dynamic `g`-H-REMD (`L2+L3+LS`) | Primary bidirectional co-evolution ($M \leftrightarrow G$) |
| `null_g0_2p` | `2` | `36`, `48` | `10`, `8` | `2` | `0.00` | Dynamic `g`-H-REMD (`L2+L3+LS`) | Paired uncoupled dynamic-geometry null |
| `frozen_flat_g475_2p` | `3` | `36`, `48` | `10`, `8` | `2` | `4.75` | Frozen flat torus ($C_6 \square C_6$, $C_6 \square C_8$) | Frozen-flat zero-force control ($g_0 = 4.75$ ON, $R_v \equiv 0$) |
| `coupled_1p_halo` | `4` | `36` | `10` | `1` | `4.75` | Dynamic `g`-H-REMD (`L2+L3+LS`) | Single-mass radial curvature halo $R(r = 0, 1, 2, \ge 3)$ |
| `fixed_curved_well_probe` | `5` | `36` | `10` | `1` | `4.75` | Frozen terminal $r=0$ graph of paired `coupled_1p_halo` | Direction 2 ($G \to M$) capture from `far_v` |
| `fixed_curved_g0_probe` | `6` | `36` | `10` | `1` | `0.00` | Identical frozen curved graph from `coupled_1p_halo` | Matched uncoupled diffusion null on same curved graph |

For `fixed_curved_well_probe` and `fixed_curved_g0_probe`, let $V^* = \{v \in V : R_v \ge \max_w R_w - 10^{-9}\}$ be the exact global scalar-curvature peak set and $d(v, V^*) := \min_{w \in V^*} d_G(v, w)$. Both probes initialize at the deterministic maximum-distance vertex `far_v = max(range(N), key=lambda v: (d(v, V*), -v))` and measure equilibrium mean `R_probe` and `d_well = mean d(phi, V*)`.

Exact analytical uniform baselines on canonical Ricci-flat tori:
- $C_6 \square C_6$ ($N = 36$): $d_{\mathrm{unif}} = 108 / 35 = 3.085714$, $P_{\mathrm{unif}}(d_G = 1) = 4 / 35 = 0.114286$, $P_{\mathrm{unif}}(d_G \le 2) = 12 / 35 = 0.342857$.
- $C_6 \square C_8$ ($N = 48$): $d_{\mathrm{unif}} = 168 / 47 = 3.574468$, $P_{\mathrm{unif}}(d_G = 1) = 4 / 47 = 0.085106$, $P_{\mathrm{unif}}(d_G \le 2) = 12 / 47 = 0.255319$.

---

## 4. Pre-Registered Primary Hypotheses & Strict Unmoved Pass/Fail Gates (`H098a`, `H098b`, `H098c`)

All quantitative thresholds are **100% unmoved** from `EXP-062` / `EXP-062b` (including Role 6's tightened `R_r0 > 0.0` halo check). All subchecks inside a gate must pass for that gate to be declared `OBSERVED`; any single failing subcheck renders that gate `REFUTED`.

### `H098a` — Strictly Local Joint Integrity, Bulk 2D Flatness Preservation, & Direction 1 ($M \to G$) Curvature Back-Reaction
1. **`s1_integrity`**: `46/46` dynamic trajectories stay strictly connected (`n_comp == 1`), conserve exact particle count ($\sum_v \phi_v = M$), maintain exact incremental vs. from-scratch Hamiltonian agreement (`max_inc_err < 1e-10`), and execute with `wolff_every == 0`, zero Tarjan/BFS, zero global $|E|$ counter, and zero direct $\phi_u \phi_v$ term.
2. **`s2_bulk_flatness`**: In `coupled_2p`, at **both** $N = 36$ and $N = 48$: mean `frac_d4 >= 0.90`, mean matter-vertex degree `3.70 <= deg_matter <= 4.30` (zero star-hub/clique collapse), mean bulk edge RMS curvature (edges with both endpoints at distance $\ge 2$ from matter) `bulk_rms_kappa <= 0.16`, and mean triangle ratio `tri_count / |E| < 0.05`. (Secondary 2D manifold diagnostics `reeb_1width` and `d_s_loc_15` are also archived on all 84 final graphs.)
3. **`s3_dir1_well`**: In `coupled_2p`, at **both** $N = 36$ and $N = 48$: mean scalar curvature at matter vertices `R_matter >= +0.50` and contrast `R_matter - R_bulk >= +0.55`; paired `R_matter(coupled_2p) > R_matter(null_g0_2p)` in `>= 17/18` paired seeds (two-sided exact sign test $p < 0.001$).
4. **`s4_single_mass_halo`**: In `coupled_1p_halo` ($N = 36$, $M = 1$, `10` seeds): mean `R(r=0) >= +0.55`, mean radial drop `R(r=1) - R(r>=2) >= +0.10`, and strict positive-well monotonic ordering **`R(r=0) > 0.0` AND `R(r=0) > R(r=1) > R(r>=2)`** in `>= 9/10` seeds (exact two-sided sign test $p < 0.025$).

### `H098b` — Direction 2 ($G \to M$) Curved-Well Capture & Frozen-Flat Zero-Force Control
1. **`s1_dir2_capture`**: On frozen curved equilibrium graphs (`fixed_curved_well_probe` vs. `fixed_curved_g0_probe`, $N = 36$, `10` paired seeds, initialized at `far_v`): `fixed_curved_well_probe` achieves mean `R_probe >= +0.50` and mean `d_well <= 1.20` (vs. `fixed_curved_g0_probe` mean `d_well >= 2.20`), beating paired `fixed_curved_g0_probe` on **both** higher `R_probe` and lower `d_well` in `10/10` paired seeds (exact sign test $p < 0.002$).
2. **`s2_frozen_flat_zero_force`**: On exact Ricci-flat tori with $g_0 = 4.75$ active (`frozen_flat_g475_2p`), at **both** $N = 36$ and $N = 48$: `|mean_d12 - d_unif| <= 0.25` and `|mean_P1 - P_unif(1)| <= 0.05`.

### `H098c` — Closed Bidirectional Loop ($M \leftrightarrow G$): Curvature-Mediated Gravitational Attraction
1. **`s1_pair_attraction`**: `coupled_2p` strictly reduces equilibrium two-particle graph separation relative to **both** controls:
   - At $N = 36$ (`10` paired seeds): `mean_d12(coupled_2p) <= 2.10` while `mean_d12(null_g0_2p) >= 2.60` and `mean_d12(frozen_flat_g475_2p) >= 2.80`.
   - At $N = 48$ (`8` paired seeds): `mean_d12(coupled_2p) <= 2.30` while `mean_d12(null_g0_2p) >= 2.90` and `mean_d12(frozen_flat_g475_2p) >= 3.20`.
   - Paired dominance across all `18` paired seeds: `d12(coupled_2p) < d12(null_g0_2p)` in `>= 14/18` seeds (exact sign test $p < 0.035$ AND two-sided Wilcoxon signed-rank $p < 0.005$) AND `d12(coupled_2p) < d12(frozen_flat_g475_2p)` in `>= 14/18` seeds (exact sign test $p < 0.035$ AND Wilcoxon $p < 0.005$), with non-overlapping `10,000`-resample bootstrap 95% CIs on pooled `mean_d12`.
2. **`s2_binding_enhancement`**: In `coupled_2p`, at **both** $N = 36$ and $N = 48$: `mean_P1 >= 0.55` (and `>= 4.0x` higher than both `null_g0_2p` and `frozen_flat_g475_2p`) and `mean_Ple2 >= 0.65`, beating both controls in `>= 14/18` paired seeds (exact sign test $p < 0.035$ AND Wilcoxon $p < 0.005$) for both `mean_P1` and `mean_Ple2`.
3. **`s3_active_coevolution`**: In `18/18` `coupled_2p` trajectories, accepted local graph moves in replica $r = 0$ during equilibrium sampling are strictly positive (`eq_graph_acc > 0`), total accepted Kawasaki particle swaps are strictly positive (`total_matter_acc > 0`), and total accepted `g`-H-REMD replica swaps are strictly positive (`pt_swap_acc > 0`).

### Pre-Declared Stage 7 `REALITY` Milestone Rule
Stage 7 **`REALITY: 0/4 -> 1/4`** may be proposed for advancement **ONLY IF** all `3/3` primary gates (`H098a`, `H098b`, `H098c`) pass cleanly with `0` verifier mismatches **AND** Role 6 independently audits and certifies the experiment. Any single failing gate keeps `REALITY` strictly at `0/4`.

---

## 5. Budgets, Pre-Data Unit Tests, Standalone Verifier, & Deliverables

- **Compute & storage budgets**: `ProcessPoolExecutor(max_workers=4)`, realistic total runtime budget `<= 480 s`, total archived `results/EXP-062c/` size `<= 15 MB`.
- **Pre-data unit tests (`tests/test_exp062c.py`, `>= 6` tests passing `100%` BEFORE primary data)**:
  1. Exact $N = 5$ `728`-connected-graph $\times$ `10`-particle-placement $\times$ `32`-spin joint Boltzmann equilibrium verification for the **5-replica strictly local `g`-H-REMD kernel** (verifying target replica $r = 0$ matches exact Boltzmann expectations `E[|E|]`, `E[phi*R]`, `E[d_G]` within `< 3.5 sigma`, with `pt_swap_acc > 100` and `full_round_trips > 10`).
  2. Exact $O(N)$ base-energy cancellation identity test verifying numerically to `< 1e-13` that `beta0 * ((H_i(X_i) + H_j(X_j)) - (H_i(X_j) + H_j(X_i))) == beta0 * (g_i - g_j) * (Phi_R(X_j) - Phi_R(X_i))` across randomized adversarial graph/spin/degree/congestion defects.
  3. Exact Kawasaki 1-hop swap proposal symmetry on an irregular graph + exact component & per-component particle-number conservation on disconnected $C_4 \sqcup C_4$.
  4. Exact incremental vs. from-scratch `H_EH`, `sum_k2`, `sum_phiR`, `sum_cong`, and fast neighbor-only `_exact_orc_edge_int_mcf_fast` vs. SciPy HiGHS LP agreement (`< 1e-12`) across `L2`, `L3`, `LS`, `K_M`, `K_5`, and irregular graphs.
  5. Frozen-flat zero-force identity ($g_0 = 4.75$ on $C_6 \square C_6$ gives $R_v \equiv 0$, $\Delta H \equiv 0$) and Theorem 23 Part 4 sharp curvature upper bounds.
  6. Source-code lock confirming zero Tarjan/BFS/Wolff/global-$|E|$/direct-$\phi_u\phi_v$ tokens in `_run_stage_eh_local_numba`.
- **Standalone zero-import verifier (`reports/verification/check_062c.py`)**:
  - Independently recomputes exact $\alpha = 1/2$ Ollivier–Ricci curvature via SciPy HiGHS LP on all `84` archived graphs (`final_graphs.npz`) without importing `run_exp062c`, verifies `n_comp`, `tri_final`, `n_part`, `d12_final`, `R_vec`, `H_final`, verifies **ALL** `arm_summary` columns (`19` columns including `pt_swap_rate` and `full_round_trips`), recomputes exact sign tests, Wilcoxon tests, `10,000`-resample bootstrap CIs, and all `H098a/b/c` subchecks & gates, verifies movie trajectory integrity, AND executes `2/2` bit-exact subprocess seed replays (`coupled_2p` and `null_g0_2p`).
- **Warm-paper visuals (`#FAF7F0`, `min_corner_luma >= 210`)**:
  - 4-panel scientific summary figure: `assets/exp062c-ghremd-emergent-gravity.png` (`src/emergence/visualize_exp062c.py`), with non-overlapping labels and bounded bootstrap CIs in `[0, 1]` on Panel D so no error bar exceeds `1.0`.
  - 4-panel real-data 3D co-evolution movie: `assets/exp062c-ghremd-gravity-binding.gif` (`assets/render_exp062c_movie.py`, kept `<= 1.5 MB`).
