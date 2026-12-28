# EXP-056: Strictly Local Radius-3 Topological Conservation and Single-Universe 2D Manifold Crystallization

**Status**: `PRE-REGISTERED (FROZEN BEFORE CODE AND PRIMARY DATA)`  
**Date**: 2026-12-28  
**Companion Proof**: [Proposed Theorem 20 (`strictly_local_topological_conservation_theorem.md`)](../../mathematics/proofs/strictly_local_topological_conservation_theorem.md)  
**Predecessors**: `EXP-050` (unconstrained topology), `EXP-052` (Theorem 18 equilibrium fission & macro-fusion), `EXP-054` (Theorem 19 zero-target-4 wedge-Ricci staircase)

---

## 1. Scientific Question and Motivation

Prior emergent-space experiments removed the hard global connectivity check (`EXP-050`, `EXP-052`) and the hardcoded target degree `4` (`EXP-054`), yet every dynamics implementation still relied on **four non-local algorithmic operations**:
1. Global uniform pair sampling (proposing edges between arbitrarily distant vertices and correcting detailed balance using the global edge count $|E(G)|$ in a Hastings ratio),
2. Global random 2-edge switches across arbitrary disconnected edges in $E(G)$,
3. Global Tarjan/BFS connectivity checks (or, without them, equilibrium topological fission proved in Theorem 18), and
4. Global Wolff spin-cluster flips (`wolff_every = 80`) spanning arbitrary graph distances.

**Proposed Theorem 20** proves that a **100% strictly local radius-$\le 3$ Markov kernel** $\mathcal{K}_{\mathrm{loc}}(p_2, p_3, p_s)$ — combining local 2-hop triadic toggles (`L2`), local 3-hop cycle toggles (`L3`), local $z$-bridged 2-edge switches (`LS`), and radius-1 single-spin heat-bath updates — satisfies:
1. Exact proposal symmetry $Q(G \to G') = Q(G' \to G)$ with Hastings ratio $\equiv 1$ and zero global $|E|$ counter,
2. Exact connected-component partition conservation $\Pi(G') = \Pi(G)$ with zero Tarjan/BFS checks,
3. Global irreducibility, aperiodicity, and exact single-universe Boltzmann ergodicity on $\{-1, +1\}^N \times \mathcal{C}_N$ for all $N \ge 3, T > 0, p_2 > 0$ — dynamically eliminating Theorem 18's equilibrium fission without any global component penalty, and
4. Strict necessity of $p_2 > 0$ ($K_{1, N-1}$ is an isolated fixed point of `L3 + LS` alone for all $N \ge 3$).

Furthermore, under strictly local edge deletion (`L2`), eliminating an odd-cycle / triangle edge $\{u, v\}$ between two frustrated same-spin vertices ($S_u S_v = +1$) at degree $d_u = d_v = 4$ temporarily reduces both degrees to $3$, facing a local degree-penalty barrier
$$\Delta H_{\mathrm{tri\text{-}del}} \approx 2\lambda - 2|J| \quad (\text{neglecting curvature/congestion}).$$
At the legacy coupling $J = -3.0, \lambda = 7.5$, this local triangle-annihilation barrier is $+9.0$, trapping odd cycles locally when global pair-deletion is removed. Raising $|J|$ to $J = -6.5$ (remaining strictly inside Theorem 1's exact flat-surface ground-state domain $2\lambda = 15.0 > 6.5 = |J|$) lowers the local triangle-deletion barrier from $+9.0$ to $+2.0$ without modifying the exact ground-state manifold family.

`EXP-056` tests all three predictions on paired connected Erdős–Rényi initial graphs at $N = 36$ and $N = 48$ with **zero Tarjan/BFS checks, zero global pair picks, zero global 2-switches, zero global $|E|$ Hastings factors, and zero Wolff cluster flips** on the primary arm.

---

## 2. Frozen Hamiltonian, Dynamics, and Arms

### 2.1 Hamiltonian (Constant Theorem 1 Family, Zero Size-Scaled Parameters)

For $(S, G) \in \{-1, +1\}^N \times \mathcal{G}_N$ ($q = 1$),
$$H(S, G) = -J \sum_{\{u, v\} \in E(G)} S_u S_v - \mu |E(G)| + \lambda \sum_{v \in V} (d_v - 4)^2 + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}^{(1/2)}(e)^2 + \eta \sum_{\{u, v\} \notin E(G)} \max(0, c(u, v) - 2)^2,$$
with fixed constants $\lambda = 7.5$, $\gamma = 10.0$, $\eta = 2.0$ across all sizes and arms. Note $2\lambda = 15.0 > 6.5 = |J|$ strictly satisfies Theorem 1's flat-surface ground-state condition.

### 2.2 Strictly Local Kernel $\mathcal{K}_{\mathrm{loc}}(p_2, p_3, p_s)$

Every graph step samples a single vertex $z \in V$ uniformly and applies:
- With probability $p_2$: `L2` (2-hop triadic toggle of $\{u, v\}$ for distinct $u, v \in N_G(z)$),
- With probability $p_3$: `L3` (3-hop cycle toggle of $\{u, v\}$ along $u - z_1 - z_2 - v$),
- With probability $p_s = 1 - p_2 - p_3$: `LS` ($z$-bridged 2-edge switch replacing $\{a, c\}, \{b, d\}$ with $\{a, d\}, \{b, c\}$ for distinct $a, b \in N_G(z)$, $c \in N_G(a)\setminus\{z\}$, $d \in N_G(b)\setminus\{z\}$, $|\{z, a, b, c, d\}| = 5$, $\{a, d\}, \{b, c\} \notin E(G)$).

Acceptance uses exact symmetric Metropolis $\min(1, e^{-\Delta H / T})$ (Hastings ratio $\equiv 1$). Preceding each graph step on active-spin arms ($J \neq 0$), `spin_picks = 4` vertices are sampled uniformly and updated by exact radius-1 single-spin heat-bath inspecting only $N_G(v)$. On all three strictly local arms, `wolff_every = 0`. Zero connectivity checks (Tarjan/BFS) are executed anywhere inside the MCMC loop.

### 2.3 Frozen Deterministic Schedule and Paired Seeds

- **Master RNG**: `numpy.random.SeedSequence([56056, 117])` (strictly disjoint from all prior experiments and scratch calibration seeds `999560..999575`).
- **Paired Initial States**: At each $(N, \text{seed})$, one connected Erdős–Rényi graph $G_0 \sim G(N, 4.5 / (N - 1))$ (resampled until connected) and one uniform random spin vector $S_0 \in \{-1, +1\}^N$ are generated and shared identically across all arms at that $(N, \text{seed})$.
- **Annealing Schedule** (identical across all arms at each $N$):
  - **Phase 0 (local bipartition & degree formation, `64,000` steps)**: `(3.2, 6000, 0.25, 0.35)`, `(2.2, 8000, 0.25, 0.35)`, `(1.5, 10000, 0.20, 0.40)`, `(1.05, 14000, 0.15, 0.40)`, `(0.80, 14000, 0.10, 0.35)`, `(0.65, 12000, 0.05, 0.25)`.
  - **Phase 1 (local annealing waves)**: $W = 5$ waves at $N = 36$ with $T_{\mathrm{hi}} \in \{0.64, 0.595, 0.55, 0.505, 0.46\}$ (`420,000` steps); $W = 6$ waves at $N = 48$ with $T_{\mathrm{hi}} \in \{0.66, 0.62, 0.58, 0.54, 0.50, 0.46\}$ (`504,000` steps). Each wave runs `(T_hi, 12000, 0.01, 0.04)` followed by `(0.46, 18000, 0.002, 0.010)`, `(0.38, 18000, 0.002, 0.010)`, `(0.30, 18000, 0.002, 0.010)`, `(0.24, 18000, 0.002, 0.010)`.
  - **Phase 2 (low-$T$ quench, `26,000` steps)**: `(0.12, 14000, 0.001, 0.005)`, `(0.04, 12000, 0.001, 0.005)`.
  - Total steps per run: `510,000` at $N = 36$, `594,000` at $N = 48$.

### 2.4 Four Experimental Arms (`50` Primary Runs Total)

| Arm | Sizes & Seeds | $J$ | $\mu$ | `wolff_every` | Role |
|---|---|---:|---:|---:|---|
| `strictly_local_j65` | $N=36$ (`s=0..9`), $N=48$ (`s=0..5`) | `-6.5` | `0.0` | `0` | Primary 100% strictly local AF crystallization arm |
| `strictly_local_edge_ctrl` | $N=36$ (`s=0..9`), $N=48$ (`s=0..5`) | `0.0` | `6.5` | `0` | Spinless matched edge-reward control (identical $-13N$ flat-surface energy) |
| `strictly_local_j3_barrier` | $N=36$ (`s=0..9`) | `-3.0` | `0.0` | `0` | Local triangle-annihilation barrier arm ($2\lambda - 2|J| = +9.0$ vs $+2.0$) |
| `local_plus_wolff_j65` | $N=36$ (`s=0..7`) | `-6.5` | `0.0` | `80` | Non-local Wolff spin-cluster comparison arm (paired on `s=0..7`) |

---

## 3. Pre-Registered Hypotheses and Pass/Fail Gates

### `H090a`: Strictly Local Single-Universe Conservation & Flat 2D Crystallization
- **Gate `H090a.1` (Exact Topological Conservation)**: `50/50` (`100%`) primary runs finish with `n_components == 1` (`lcc_frac == 1.0`) with zero Tarjan/BFS calls in the MCMC kernel; all pre-data Theorem 20 unit tests pass (`N=5` exact 728-connected-graph Boltzmann for both AF and spinless controls, disconnected 2-component partition conservation, $K_{1,4}$ fixed-point proof, and source-code lock).
- **Gate `H090a.2` ($N=36$ Strictly Local Crystallization)**: In `strictly_local_j65` at $N=36$, at least `5/10` (`>= 50%`) runs reach exact A01-certified non-thin flat 2D square-tiled manifolds (`conn, bip, d4 == 1.0, rms_k < 1e-9, sc == 0, L_sys >= 6`), at least `9/10` reach exact bipartition (`bip == 1, frust == 0`), and `100%` of exact crystals satisfy exact spin balance `|M| == 0` with `wolff_every = 0`.
- **Gate `H090a.3` ($N=48$ Strictly Local 2D Emergence)**: In `strictly_local_j65` at $N=48$, at least `5/6` runs reach exact bipartition (`bip == 1, frust == 0`) with `|M| == 0`, mean `frac_d4 >= 0.90`, mean `rms_k <= 0.12`, mean `frac_flat >= 0.70`, mean `d_s_loc_15 >= 1.65`, mean `reeb_mean_width >= 5.20`, and `6/6` exact MILP balanced-cut certificates `dual_lb >= 10` (`cert_2d_cut`).

### `H090b`: Causal Necessity of AF Spins Under Strictly Local Dynamics
- **Gate `H090b.1`**: `strictly_local_edge_ctrl` produces `0/16` exact flat 2D crystals (`0/10` at $N=36$, `0/6` at $N=48$) and `0/16` bipartite graphs.
- **Gate `H090b.2`**: Paired exact one-sided sign test comparing `strictly_local_j65` vs `strictly_local_edge_ctrl` achieves `p < 0.01` on exact flat 2D crystallization at $N=36$ AND `6/6` paired lower `rms_k` at $N=48$ (`p = 0.015625 < 0.02`).

### `H090c`: Analytic Local Triangle-Annihilation Barrier & Zero-Wolff Self-Balancing
- **Gate `H090c.1` (Local Barrier `2*lam - 2*|J|`)**: On the `10` paired $N=36$ seeds, `strictly_local_j65` ($2\lambda - 2|J| = +2.0$) strictly beats `strictly_local_j3_barrier` ($2\lambda - 2|J| = +9.0$) on exact bipartition (`bip == 1`, one-sided paired exact sign test `p < 0.02`) AND produces at least `+4` more exact flat 2D crystals.
- **Gate `H090c.2` (Zero-Wolff Non-Inferiority)**: On the `8` paired $N=36$ seeds (`s=0..7`), `strictly_local_j65` (`wolff = 0`) achieves at least as many exact flat 2D crystals as `local_plus_wolff_j65` (`wolff = 80`) and mean `|M| <= 2.0`.

---

## 4. Verification, Artifacts, and Evidence Ledger Policy

- **Pre-Data Unit Tests (`tests/test_exp056.py`)**: Must pass `100%` and be committed BEFORE executing primary data.
- **Standalone Verifier (`reports/verification/check_056.py`)**: Independently recomputes exact HiGHS Ollivier-Ricci curvature, congestion, spectral dimension, Reeb width, A01 surface class, and exact MILP balanced-cut lower bounds from archived adjacency `.npz` files with `0` mismatches, plus bit-exact deterministic replays.
- **Visualizations**: Warm-paper (`#FAF7F0`) 4-panel scientific figure (`assets/exp056-strictly-local-dynamics.png`) and unit-sphere normalized 3D animation (`assets/exp056-strictly-local-crystallization.gif`) showing real-data strictly local crystallization vs spinless control and local barrier.
- **Evidence Ledger Policy**: `EXP-056` holds the audited evidence ledger at `14/28` (`SPACE 3/4`, `LOCALITY 2/4`) pending independent hostile Role 6 review. If Role 6 certifies Proposed Theorem 20 as `[DERIVED]`, certified theorems advance `19 -> 20`.
- **Resource & Disk Budget**: Target wall time `<= 240 s` (`ProcessPoolExecutor(max_workers=min(12, os.cpu_count() or 8))`), archived results `<= 15 MB`.
