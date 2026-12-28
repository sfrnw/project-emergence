# EXP-052 Specification — Unconstrained-Topology Parallel Tempering: Macro-Component Fusion vs First-Order Two-Universe Hysteresis & Exact Equilibrium Fission (`N = 48, 64`)

**Status**: `PRE-REGISTERED (FROZEN STRICTLY BEFORE CODE & PRIMARY DATA)`  
**Date**: 2026-12-28  
**Companion Proof**: [Theorem 18: Asymptotic Equilibrium Topological Fission (`mathematics/proofs/unconstrained_flat_surface_fission_theorem.md`)](../../mathematics/proofs/unconstrained_flat_surface_fission_theorem.md)  
**Parent Experiment**: `EXP-050` (`5bb46fc`, unconstrained-topology annealing: `24/24` self-connected from singleton-disconnected ER starts, `9/12` `N=48` & `2/12` compact `N=64` vs `0/24` `-3|E|` control, exposing `30+34`/`28+36` connected-sum dumbbell traps `s4, s6` and raising the question of macro-component fusion vs true Boltzmann equilibrium).  
**Seed Stream**: `np.random.SeedSequence([52052, 109])` (strictly disjoint from all prior experiments and calibrations `[99052, 1..2]`).  
**Compute & Output Budgets**: Wall-clock `<= 240 s`, total saved outputs `<= 15 MB`.

---

## 1. Scientific Questions

1. **Exact $T \to 0$ Equilibrium Fission (`Theorem 18` numerical verification)**: Compute exact reduced connected mass $a_N$ and exact total exponential-formula mass $z_N = [x^N]\exp(\sum_{k \ge 18} a_k x^k)$ across all even $N \in [18, 120]$, testing whether exact $T \to 0$ equilibrium single-component share $P_{\mathrm{eq}}(\text{conn} \mid H = -6N)$ flips below `50%` by $N = 96$ and below `30%` by $N = 120$.
2. **Macro-Component Fusion Under Unconstrained Parallel Tempering**: Under the frozen constant Theorem 1 Hamiltonian ($J = -3.0, \gamma = 10.0, \lambda = 7.5, \eta = 2.0$, zero connectivity guard) on an `R = 12` replica-exchange ladder spanning `T = [0.28, 0.36, 0.44, 0.52, 0.60, 0.68, 0.76, 0.85, 0.95, 1.07, 1.20, 1.35]`, do **balanced two-component disordered graphs $G_{N/2} \sqcup G_{N/2}$** (`pt_from_two_lobe_er`) spontaneously fuse into a single connected sheet matching unconstrained ER starts (`pt_from_er`) with healthy replica-exchange round trips?
3. **First-Order Crystal-Fluid Latent-Heat Hysteresis**: Starting all replicas from an **exact zero-energy two-universe ground state $T_{N/2} \sqcup T_{N/2}$** (`pt_from_two_tori`: two disjoint exact flat tori `torus-6-2-4` at `N=48` and `torus-8-2-4` at `N=64`, exact $H = -6N$ at step `0`), does the first-order crystal-fluid transition create a severe hysteresis barrier that keeps the cold replica locked in `2` disconnected tori (`cold_conn_frac == 0.0`) with collapsed hot-to-cold round trips despite the exact same `R = 12` PT ladder?

---

## 2. Exact Protocol & Arms (`3` Start Arms x `2` Sizes `N = 48, 64` x `6` Fresh Paired Seeds = `36` PT Ladders)

- **Hamiltonian**: Identical frozen constant Theorem 1 Hamiltonian on ALL simple graphs $\mathcal{G}_N$ (connected or disconnected; ZERO Tarjan/BFS connectivity checks):
  $$H(S, G) = 3.0 \sum_{\{i,j\}\in E} S_i S_j + 10.0 \sum_{e\in E} \kappa_{\mathrm{OR}}(e)^2 + 7.5 \sum_{i=1}^N (d_i - 4)^2 + 2.0 \sum_{u<v} \max\!\big(0, (A^2)_{uv} - 2\big)^2.$$
- **Parallel Tempering Ladder**: `R = 12` replicas at `T = [0.28, 0.36, 0.44, 0.52, 0.60, 0.68, 0.76, 0.85, 0.95, 1.07, 1.20, 1.35]`.
- **Per-replica move mix** (exact detailed balance on all of $\mathcal{G}_N$ at every replica temperature):
  - `T >= 0.90`: `(p_add_del, p_local_sw, p_global_sw) = (0.35, 0.50, 0.15)`
  - `0.60 <= T < 0.90`: `(0.06, 0.84, 0.10)`
  - `T < 0.60`: `(0.01, 0.94, 0.05)`
  - Every step: `4` uniform single-spin heat-bath picks; AF Wolff cluster flip every `80` steps.
- **Schedule**: `240` PT rounds $\times$ `1,200` MC steps/replica/round (`288,000` steps/replica, `3,456,000` total steps/ladder) with alternating even/odd adjacent replica swaps (`P_acc = min(1, exp((beta_r - beta_{r+1})(E_r - E_{r+1})))`), followed by a `20,000`-step terminal quench on the coldest replica (`T = 0.12, 0.04` for `10,000` steps each, `(0.002, 0.968, 0.030)`).
- **Observables measured on the second half of the PT chain (`rd in [120, 239]`, sampled every `10` rounds = `12` samples/ladder)**:
  - `cold_conn_frac`: fraction of second-half cold-replica (`T = 0.28`) samples that are single-component connected.
  - `t052_conn_frac`: fraction of second-half `T = 0.52` samples that are single-component connected.
  - `cold_mean_gap`: mean energy gap $H + 6N$ of the cold replica over the second half.
  - `round_trips`: exact number of complete `r=0 <-> r=11` hot-to-cold round trips.
  - `min_swap_acc`, `med_swap_acc`: minimum and median adjacent-pair swap acceptance rates.
  - Terminal quenched state metrics (`n_components`, `lcc_frac`, `final_energy`, `rms_kappa`, `frac_flat_edges`, `odd_cycle_free`, `node_connectivity`, `bal_cut_dual_lb`, `reeb_1width`, `d_s_loc_15`, `perfect_flat_surface`, `a01_key`).
- **Three Start Arms**:
  1. `pt_from_er`: All 12 replicas initialized from independent unconstrained ER graphs $G(N, 4/(N-1))$.
  2. `pt_from_two_lobe_er`: All 12 replicas initialized from **balanced two-component disjoint ER graphs $G(N/2, 4/(N/2-1)) \sqcup G(N/2, 4/(N/2-1))$** (`init_n_components >= 2`, `init_lcc_frac <= 0.50`).
  3. `pt_from_two_tori`: All 12 replicas initialized from **exact zero-energy disjoint flat tori $T_{N/2} \sqcup T_{N/2}$** (`torus-6-2-4` $\sqcup$ `torus-6-2-4` at `N = 48`; `torus-8-2-4` $\sqcup$ `torus-8-2-4` at `N = 64`, exact `init_energy_gap == 0.0`, `init_n_components == 2`, `init_lcc_frac == 0.50`).

---

## 3. Pre-Registered Hypotheses & Pass/Fail Gates (`H088a`, `H088b`, `H088c`)

### `H088a` (`H088a_exact_equilibrium_fission_theorem18_table`)
Passes **if and only if ALL** hold on the exact `N = 18..120` bipartite Theorem 1 census & EGF recursion:
1. `N = 18, 24, 32`: `P_eq(conn) == 1.0` (`100%` connected, no bipartite flat surface exists for $N < 18$).
2. `N = 48`: `P_eq(conn) in [0.85, 0.86]` (`85.34%`); `N = 64`: `P_eq(conn) in [0.62, 0.63]` (`62.14%`).
3. Crossover to **majority disconnected**: `P_eq(conn) < 0.40` at `N = 96` AND `P_eq(conn) < 0.30` at `N = 120`.
4. Universal upper bound $a_N \le \frac{5}{2}\frac{\sigma_1(N)}{N}$ holds for `100%` of even $N \in [18, 120]$, and explicit `diagonal-6-q-0` achieves `|Aut| == 24`, bipartite, `max_cn == 2`, `sum_k2 == 0` for all $q \in \{3, \dots, 20\}$.

### `H088b` (`H088b_spontaneous_macro_fusion_and_pt_mixing_from_two_lobe_er`)
Passes **if and only if ALL** hold simultaneously across `pt_from_two_lobe_er` and `pt_from_er` at BOTH `N = 48` and `N = 64`:
1. **Spontaneous macro-component fusion (`pt_from_two_lobe_er`)**: `cold_conn_frac.mean >= 0.95` AND `final_single_comp_count == 6/6` at BOTH `N = 48` and `N = 64` (starting from `6/6` balanced `init_lcc_frac <= 0.50` two-lobe ER starts!).
2. **Healthy replica-exchange mixing in disordered starts**: `min_swap_acc.mean >= 0.20`, `med_swap_acc.mean >= 0.40`, AND `round_trips.mean >= 3.0` in BOTH `pt_from_er` and `pt_from_two_lobe_er` at BOTH `N = 48` and `N = 64`.
3. **Convergence between `pt_from_er` and `pt_from_two_lobe_er`**: `|cold_conn_frac.mean(two_lobe) - cold_conn_frac.mean(er)| <= 0.05` AND `|cold_mean_gap.mean(two_lobe) - cold_mean_gap.mean(er)| <= 3.0` at BOTH `N = 48` and `N = 64`.
4. **Deep flat 2D geometry of fused sheets**: `bipartite_count == 6/6`, `frac_flat_edges.mean >= 0.85`, `d_s_loc_15.mean >= 1.70`, and `reeb_1width.mean >= 5.50` in `pt_from_two_lobe_er` at BOTH `N = 48` and `N = 64`.

### `H088c` (`H088c_first_order_two_universe_hysteresis_vs_disordered_fusion`)
Tests the predicted first-order crystal-fluid hysteresis barrier separating `pt_from_two_tori` from `pt_from_two_lobe_er`. Passes **if and only if ALL** hold simultaneously at BOTH `N = 48` and `N = 64`:
1. **Persistent two-universe lock (`pt_from_two_tori`)**: `cold_conn_frac.mean <= 0.15` AND `final_two_comp_count >= 5/6` AND `cold_mean_gap.mean <= 1.0`.
2. **Round-trip collapse relative to disordered starts**: `round_trips.mean(two_tori) < 0.5 * round_trips.mean(two_lobe_er)` (quantifying the crystal-fluid latent-heat swap barrier).
3. **Statistically significant hysteresis split**: Exact one-sided paired sign-test (`pt_from_two_lobe_er` fused `cold_conn_frac > 0.5` vs `pt_from_two_tori` locked `cold_conn_frac < 0.5`) achieves pooled `p < 0.001` (`12/12` or `11/12` paired splits across `N = 48, 64`).

---

## 4. Ledger Policy, Unit Tests, Verifier & Visuals

- **Ledger Policy**: Conservative — Stage 2 `SPACE` stays **`3/4` (`14/28`)** regardless of outcome (Theorem #18 is submitted for independent audit toward `proved_theorems: 17 -> 18`).
- **Pre-data unit tests** (`tests/test_exp052.py`, committed before primary data):
  1. Exact `nodelist=range(h)` `H = -6N` (`gap == 0.0`, `n_components == 2`, `sum_k2 == 0`, `sum_cong == 0`) lock on `make_two_tori(48)` and `make_two_tori(64)`.
  2. Exact Theorem 18 `diagonal-6-q-0` verification across `q = 3..12` (`|Aut| == 24`, bipartite, simple 4-regular, `max_cn == 2`, `sum_k2 == 0`) + Proposition 1 upper bound & Proposition 3 cure inequality check.
  3. Exact `N = 5` **ALL-1,024-GRAPH** 2-replica Parallel Tempering Boltzmann marginal test (verifying replica-exchange swap acceptance preserves exact joint Boltzmann distribution across `T = 2.60, 3.20` on connected + disconnected graphs!).
- **Standalone zero-import verifier** (`reports/verification/check_052.py`): Independently verifies ALL `36/36` archived terminal graphs (HiGHS LP curvature, MILP min-bisection, Reeb 1-width, components, 2-manifold) AND independently recomputes the exact `N = 18..120` EGF table and all 3 gates (`H088a/b/c`).
- **Visuals**: 4-panel warm-paper figure (`visualizations/figures/exp052_free_topology_pt_fission.png`), warm-paper 3D GIF (`assets/exp052-macro-fusion-vs-two-tori.gif`), and interactive HTML5 viewer (`visualizations/interactive/exp052_macro_fusion_vs_two_tori_live.html`).
