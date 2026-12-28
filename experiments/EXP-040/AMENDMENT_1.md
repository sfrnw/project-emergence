# EXP-040 Pre-Data Amendment 1 — Cross-Model Audit #2 Remediation & Non-Circular Promotion Safeguards

**Status**: `PRE-REGISTERED AMENDMENT (FROZEN STRICTLY BEFORE REVISED CODE & PRIMARY DATA)`  
**Date**: 2026-12-27  
**Branch / Worktree**: `neon/exp040-cyclic-warm-crystallization` (`project-emergence-neon`)  
**Amends**: `experiments/EXP-040/SPECIFICATION.md` (preserved verbatim at commit `03c482c`, originally `fdf073e`)  
**Triggered By**: `reports/negative_results/cross_model_audit_astra_exp020_038.md` (GPT-6.3-Astra High Cross-Model Audit #2, Section 3)  
**Primary Data Status**: `ZERO primary EXP-040 data generated prior to this amendment.`

---

## 1. Exact Preserved Elements (Zero Post-Hoc Tuning)

All original experimental arms (`cyclic_warm_eta05`, `cyclic_warm_eta10`, `no_spin_cyclic_null`), constant Hamiltonian couplings ($J \in \{-3.0, 0.0\}, \gamma = 16.0, \lambda = 7.5, \eta \in \{0.50, 1.00\}$), fresh disjoint seed stream (`np.random.SeedSequence([40040, 79])`), paired initial connected ER graphs & spins per `(N, seed)`, all `31` explicit stage temperatures and durations (`280,000` steps total), proposal branch ratio (`p_switch = 0.80`, `p_add_del = 0.20`), and all numeric thresholds of `H080a` and `H080b` are preserved **unchanged** from `SPECIFICATION.md`.

---

## 2. Six Pre-Data Amendments & Clarifications

1. **Exact Elementary Kernel Specification (Reconciling Spec vs Code)**:
   - Single-site spin updates use **uniform-site heat-bath** (`p_plus = 1 / (1 + exp(-2 J h / T))`, `4` picks per graph step) for continuity with `EXP-036` and `EXP-038` (replacing the loose word "Metropolis" in Section 2 of `SPECIFICATION.md`).
   - Exact antiferromagnetic Wolff cluster flips run at `step_idx % 10 == 0` (`wolff_every = 10`) on $J < 0$ arms and are disabled (`0`) on `no_spin_cyclic_null` ($J = 0$), where spin columns record frozen initial spins.
   - Graph 2-edge switch proposals draw uniformly from all distinct edge pairs with uniform orientation choice, treating endpoint overlap, duplicate edges, or disconnecting edits as self-loops (`acc_rate` is explicitly distinguished from `acc_per_tick = acc_count / total_steps`).
   - Graph add/delete proposals use exact state-dependent forced boundaries ($p_{\mathrm{add}} = 1$ on trees where $b = 0$; $p_{\mathrm{del}} = 1$ on $K_N$ where $a = 0$; `0.50/0.50` otherwise).
   - ER initial graph generation fails explicitly with `RuntimeError` if `1,000` rejection draws fail to connect (removing silent component stitching).
   - *Detailed-balance scope*: Each elementary move kernel (heat-bath, AF Wolff, add/delete, 2-edge switch) satisfies exact detailed balance at fixed $T$; ordered kernel composition preserves the stationary Boltzmann measure at fixed $T$, while time-varying annealing schedules are finite-time optimization trajectories rather than stationary equilibrium samples.

2. **Exact Active-Window Accounting**:
   - The `31` explicit stages (`280,000` steps) place **`18` stages (`180,000 / 280,000 = 64.29%`, `~144,000` attempted switch draws = `5.76x` `EXP-038`'s `25,000`)** inside $T \in [0.28, 0.80]$, and **`20` stages (`200,000 / 280,000 = 71.43%`)** inside $T \in [0.24, 0.80]$. Unit tests lock all `31` exact `(stage, T, steps)` entries verbatim.

3. **Exact Theorem 1 Biconditional Wording**:
   - Under $2\lambda > |J|$ and $\gamma, \eta > 0$, a connected state $(S, G)$ satisfies $H(S, G) = -2|J|N$ **if and only if** the simple 4-cycle complex $\mathcal{K}(G)$ is a closed flat Euclidean 2-manifold ($T^2$ or $K^2$) **AND** $S$ is a proper 2-coloring of $G$.

4. **Literal `perfect_flat_surface` vs Non-Circular `spin_blind_flat_surface` Outcome & Referee Promotion Gate**:
   - **`perfect_flat_surface`** (`H080a` literal predicate, with the extra `node_connectivity >= 3` removed from the predicate itself and kept in `H080b`): connected, `frac_deg4 == 1.0`, `odd_cycle_free`, `max_abs_kappa == 0` (exact integer numerator `0` on every edge), `max_cn <= 2`, `|H + 2|J|N| < 1e-9`, and strict closed flat 2-manifold (`chi == 0`, `F == N`, every edge in `2` simple 4-cycles, every vertex link $C_4$).
   - **`spin_blind_flat_surface`** (recorded on ALL `48` runs across all `3` arms with **ZERO spin, energy, or bipartition filter**, so non-bipartite twisted flat tori such as shifted-seam $C_6 \square C_6$ count fairly in `no_spin_cyclic_null`): connected, `frac_deg4 == 1.0`, `max_abs_kappa == 0`, `max_cn <= 2`, and strict closed flat 2-manifold (`chi == 0`, `F == N`, every edge in `2` simple 4-cycles, every vertex link $C_4$).
   - **Pre-registered Astra Referee Non-Circularity Gate (`H080_astra_spin_blind_advantage`)**:
     - Across paired `(N, seed)` starts, `cyclic_warm_eta05` has a **strictly positive mean paired advantage** in `spin_blind_flat_surface` incidence over `no_spin_cyclic_null` at **EACH size (`N = 36` AND `N = 48`)**, with exact Clopper–Pearson 95% CIs, exact paired discordant counts `(n10, n01)`, and exact one-sided McNemar/sign-test $p$-values reported.
   - **Additional Transparent Diagnostics**: Report joint `bipartite & zero_mag & deg4` counts, exact systole (shortest non-contractible loop length) and shortest essential loop pair for every crystallized flat 2D manifold, conditional denominators for `dist_ratio_bip_3c`, and `acc_per_tick`.

5. **Exact SciPy HiGHS MILP Min-Bisection Certificate (Eliminating the `H080b` Heuristic False-Pass Bug)**:
   - Replace the Fiedler-KL upper-bound heuristic in `H080b`'s `min_bal_cut_3c >= 8` gate with exact binary integer optimization (`scipy.optimize.milp`, $x_i \in \{0, 1\}$, $x_0 = 0$, $\sum_i x_i = N/2$, $z_{uv} \ge x_u - x_v$, $z_{uv} \ge x_v - x_u$, minimizing $\sum_{e \in E} z_e$).
   - Every run records `bal_cut_exact`, `bal_cut_dual_lb` (`ceil(mip_dual_bound - 1e-7)`), and `bal_cut_certified` (`True` iff HiGHS proves optimality `status == 0` OR proves infeasibility of `sum z_e <= 7`, in which case `bal_cut_dual_lb >= 8`). Any unresolved graph sets `bal_cut_certified = False` and fails `H080b` automatically (never accepting an uncertified upper bound).
   - Unit-test lock: Astra's 36-vertex connected bipartite 4-regular graph6 counterexample MUST return certified `exact_cut == 6` (`dual_lb == 6 < 8`).

6. **Strengthened Pre-Data Unit Tests & Complete `48/48` Standalone Verifier**:
   - `tests/test_exp040.py`: Retain the `N = 4` smoke test AND add an **independent `N = 5` connected-graph enumeration including $K_{2,3}$** (`cn = 3`, `sum_cong = 1`), testing exact joint/marginal weight shift $\exp(-\Delta\eta / T)$ between $\eta = 0.50$ and $\eta = 1.00$ at the actual **`wolff_every = 10`** cadence, plus Astra's 36-vertex MILP bisection counterexample and exact 31-stage schedule locks.
   - `reports/verification/check_040.py`: Zero project imports; verifies exact `3 x 2 x 8 = 48` key set, binary simple connected graphs, legal spins, fixed arm parameters, **ALL `48/48` graphs** via full uncancelled SciPy HiGHS LP with integer primal/dual optimality certificates (`Bx=b, B^T y<=c, c^T x=b^T y`), **ALL `48/48` graphs** via independent HiGHS MILP bisection certification, independent opposite-pair 4-cycle & oriented-incidence 2-manifold certification across **ALL `48/48` graphs** (including negatives, for both `perfect_flat_surface` and `spin_blind_flat_surface`), independent seeded bootstrap replay, and independent evaluation of `H080a`, `H080b`, and `H080_astra_spin_blind_advantage`.

---

## 3. Binding Stage 2 `SPACE` Promotion Criterion (From Astra Audit #2 Section 3.3)

Stage 2 `SPACE` advances **`2/4 -> 3/4` (`13/28 -> 14/28`)** for finite coordinate-free flat 2D manifold production (with soft valence prior and hard connectivity) **if and only if**:
1. `H080a`, `H080b` (with certified exact MILP bisection `>= 8`), AND `H080_astra_spin_blind_advantage` ALL pass cleanly on fresh terminal states (`48/48`),
2. `reports/verification/check_040.py` passes with `0` mismatches across all `48/48` graphs, and
3. An independent post-run Role 6 audit confirms all certificates, manifold topologies, and bit-exact visuals with zero defects.
