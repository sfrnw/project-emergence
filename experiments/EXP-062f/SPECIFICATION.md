# EXP-062f Specification — 2×2 Crossed Factorial Separation of Positive-Curvature Stiffness and Neighbor Averaging, Connected $Q_4$-Handle Stabilization, Literal Same-Walker Trips, and Coarsening/Seed-Dependence Audit

**Date**: 2027-01-02  
**Author**: Aleksandr Safronov, in collaboration with AI  
**Experiment ID**: `EXP-062f`  
**Status**: `PRE-REGISTERED` (frozen and committed strictly before `ConnectedQ4Handle.lean`, `run_exp062f.py`, `check_062f.py`, and `test_exp062f.py` are implemented)  
**Predecessor & Open Requirements Addressed**:
- `EXP-062d` (honest partial refutation preserved at `104746d`) and `EXP-062e` (`ff87a79`, earned Stage 7 `REALITY 1/4`).
- Directly addresses every requirement listed in `NEXT_SESSION.md` Section 1 (*Gravity*) and `reports/negative_results/adversarial_review_exp062e.md`:
  1. **Crossed 2×2 factorial separation** of positive-curvature stiffness ($\alpha_+ \in \{0.0, 3.0\}$) from 1-ball neighbor averaging ($t \in \{0.0, 2/3\}$) at matched total constant-field weight $B = 16.0$.
  2. **Connected-sector mathematical obstruction & tighter stabilization window** (Theorem 29, frozen challenge `mathematics/lean/challenges/ConnectedQ4HandleChallenge.lean.in`, SHA-256 `6527036d03fbc200acad4cdc06476f8187626af57209869498ee494cba31ad5b`; shared defs `ConnectedQ4HandleDefs.lean`, SHA-256 `46e2f25a8701c3f8bcb07772496b337ea9d19c72f69f671c747dbac73b60ce00`; zero-LP primal-dual graph certificate `reports/verification/check_connected_q4_graphs.py`).
  3. **Literal complete same-walker round-trip logging** (tracking each individual walker ID `w` across genuine `0 -> K-1 -> 0` and `K-1 -> 0 -> K-1` round-trips, plus per-gap swap acceptance rates `min_gap_swap_rate`, replacing the `half_trips / 2` proxy).
  4. **Coarsening, stationarity, and bipartiteness audit** across early (`0..19`) vs. late (`20..39`) halves of the `40` equilibrium snapshots, plus full incremental vs. exact energy check on **every** snapshot (`40/40`, not just first and last).
  5. **Seed-dependence & leave-one-seed-out (LOSO) robustness** across strictly disjoint development (`[620660, 101]`), pre-data unit test (`[620669, 77]`), and pre-registered evaluation (`[62066, 409]`) seed streams.

---

## 1. Strictly Disjoint Seed Streams & Statistical Power

- **Development pilot stream (already run, NEVER reused)**: `np.random.SeedSequence([620660, 101])`.
- **Unit test stream (pre-data tests only, NEVER intersects evaluation)**: `np.random.SeedSequence([620669, 77])`.
- **Primary evaluation stream (unseen before freeze)**: `np.random.SeedSequence([62066, 409])`.
- **Sample sizes**: `10` paired seeds at $N = 36$ (`seed_idx = 0..9`) and `8` paired seeds at $N = 48$ (`seed_idx = 0..7`), yielding $M = 18$ independent paired seeds pooled across both sizes.
- **Pre-registered power calculation ($M = 18$)**:
  - Exact two-sided binomial sign test: `>= 15/18` gives $p = 0.00754 < 0.01$; `>= 16/18` gives $p = 0.00131 < 0.002$; `18/18` gives $p = 7.63 \times 10^{-6}$.
  - At true per-seed dominance rate $p_{\mathrm{win}} = 0.90$, power to attain `>= 15/18` is `90.2%`; at $p_{\mathrm{win}} = 0.95$, power is `98.9%`.
  - From the disjoint DEV pilot (`32 + 16` runs on `[620660, 101]`):
    - Within-seed main effect of averaging $t$ on `d12` had mean $\approx -1.4$ to $-2.5$ (`SD ~ 0.7`, $d_z > 2.0$, power $> 99.9\%$).
    - Within-seed main effect of positive-curvature stiffness $\alpha_+$ on `sum_kappa_pos` had mean $\approx -2.3$ (`-3.3` at $t = 2/3$, `-1.3` at $t = 0$; `SD ~ 0.6`, $d_z > 3.0$, power $> 99.99\%$).

---

## 2. Frozen Hamiltonian, 16-Replica Ladder, & Arms (`126` Total Trajectories)

- **Strictly local Hamiltonian** $H_{\mathrm{EH+}}(S, \phi, G)$ identical in functional form to `EXP-062d/e`:
  $J = -6.5$, $\lambda_4 = 11.0$, $\gamma = 5.0$, $\eta = 2.0$, $T_0 = 0.32$, `SPIN_PICKS = 4`, `MATTER_PICKS = 12`, `P2_REMD = 0.004`, `P3_REMD = 0.012`, `wolff_every = 0`, zero Tarjan/BFS, zero global $|E|$ counter, zero direct $\phi_u \phi_v$ coupling.
- **Smooth 16-replica exact $O(N)$-canceling `g`-H-REMD ladder (`FRAC_16`)** (refined in the low-$B$ transition region identified in the DEV pilot to eliminate per-gap swap bottlenecks):
  ```
  FRAC_16 = (1.000, 0.935, 0.870, 0.805, 0.740, 0.675, 0.605, 0.535,
             0.460, 0.385, 0.310, 0.240, 0.175, 0.115, 0.055, 0.000)
  ```
- **Dynamic sampling schedule**:
  - Identical `PRE_SCHEDULE` (`p1..p7`) as `EXP-062d/e` (with arm-specific $\alpha_+$ and $B = 0$ during pre-quench).
  - `REMD_BURN_ROUNDS = 1600` $\times$ `20` steps/round.
  - `N_EQ_SAMPLES = 40` equilibrium snapshots spaced by `REMD_SAMPLE_ROUNDS_PER_SNAP = 10` $\times$ `20` steps/round (`2000` total H-REMD rounds).
  - Early-half snapshots `0..19` vs. late-half snapshots `20..39` are archived separately for coarsening/drift evaluation.
  - Incremental vs. from-scratch Hamiltonian check is executed on **all `40/40` snapshots**.
- **Frozen flat control (`frozen_flat_2p`)**:
  - `100` burn rounds $\times$ `40` steps, followed by `120` equilibrium snapshots spaced by `8` rounds $\times$ `40` steps on exact flat tori $C_6 \square C_6$ ($N = 36$) and $C_6 \square C_8$ ($N = 48$) with $B_0 = 16.0, t = 2/3$.
- **Arms (`7` arms $\times$ `18` paired seeds = `126` trajectories)**:
  1. `cell_a0_t0` (`arm_id = 1`, $\alpha_+ = 0.0, B_0 = 16.0, t = 0.0$) — 2×2 factorial cell `(0, 0)`
  2. `cell_a0_t23` (`arm_id = 2`, $\alpha_+ = 0.0, B_0 = 16.0, t = 2/3$) — 2×2 factorial cell `(0, 1)`
  3. `cell_a3_t0` (`arm_id = 3`, $\alpha_+ = 3.0, B_0 = 16.0, t = 0.0$) — 2×2 factorial cell `(1, 0)`
  4. `cell_a3_t23` (`arm_id = 4`, $\alpha_+ = 3.0, B_0 = 16.0, t = 2/3$) — 2×2 factorial cell `(1, 1)`
  5. `null_B0_2p` (`arm_id = 5`, $\alpha_+ = 3.0, B_0 = 0.0, t = 0.0$) — dynamic zero-coupling null
  6. `frozen_flat_2p` (`arm_id = 6`, $\alpha_+ = 3.0, B_0 = 16.0, t = 2/3$) — exact Ricci-flat zero-force control
  7. `interior_a3_t12` (`arm_id = 7`, $\alpha_+ = 3.0, B_0 = 16.0, t = 1/2$) — **secondary exploratory arm** at Theorem 29's strictly interior connected-handle stability point ($Bt = 8 \in (5, 28/3)$)

---

## 3. Within-Seed 2×2 Factorial Contrast Definitions

For each paired seed $s \in \{1, \dots, 18\}$ and any observable $Q \in \{d_{12}, P_1, P_{\le 2}, S_+ = \sum_e \max(0, \kappa)\}$:
- **Averaging main effect**:
  $$\mathrm{ME}_t(Q; s) = \frac{1}{2}\Big[\big(Q(\text{a0\_t23}, s) - Q(\text{a0\_t0}, s)\big) + \big(Q(\text{a3\_t23}, s) - Q(\text{a3\_t0}, s)\big)\Big].$$
- **Positive-curvature stiffness main effect**:
  $$\mathrm{ME}_{\alpha_+}(Q; s) = \frac{1}{2}\Big[\big(Q(\text{a3\_t0}, s) - Q(\text{a0\_t0}, s)\big) + \big(Q(\text{a3\_t23}, s) - Q(\text{a0\_t23}, s)\big)\Big].$$
- **Interaction contrast** (reported transparently, not required to vanish):
  $$\mathrm{INT}_{\alpha_+ \times t}(Q; s) = \big(Q(\text{a3\_t23}, s) - Q(\text{a3\_t0}, s)\big) - \big(Q(\text{a0\_t23}, s) - Q(\text{a0\_t0}, s)\big).$$

---

## 4. Pre-Registered Primary Hypotheses & Strict Pass/Fail Gates (`H104a`, `H104b`, `H104c`)

All subchecks inside a gate must pass for that gate to be `OBSERVED`; any single failing subcheck renders that gate `REFUTED`.

### `H104a` — Orthogonal 2×2 Factorial Separation of Neighbor Averaging ($t$) and Positive-Curvature Stiffness ($\alpha_+$)
1. **`s1_averaging_drives_binding`**:
   - Pooled main effect $\mathrm{ME}_t(d_{12}) < 0$ in `>= 15/18` paired seeds (`exact sign p < 0.01`, `two-sided Wilcoxon p < 0.002`) AND $\mathrm{ME}_t(P_1) > 0$ in `>= 15/18` paired seeds (`sign p < 0.01`, `Wilcoxon p < 0.002`).
   - Simple effects hold in **both** slices: `cell_a3_t23` beats `cell_a3_t0` on `d12` in `>= 15/18` seeds (`sign p < 0.01`, `Wilcoxon p < 0.002`) with `mean_P1(a3_t23) - mean_P1(a3_t0) >= +0.20` at both $N = 36$ and $N = 48$; AND `cell_a0_t23` beats `cell_a0_t0` on `d12` in `>= 15/18` seeds (`sign p < 0.01`, `Wilcoxon p < 0.002`).
2. **`s2_alpha_suppresses_q4_bloat`**:
   - Pooled main effect $\mathrm{ME}_{\alpha_+}(S_+) < 0$ in `>= 16/18` paired seeds (`exact sign p < 0.002`, `two-sided Wilcoxon p < 0.001`).
   - Simple effects hold in **both** slices: `cell_a3_t23` reduces `sum_kappa_pos` below `cell_a0_t23` in `>= 16/18` seeds (`sign p < 0.002`, `Wilcoxon p < 0.001`) by at least `1.50` units in mean `sum_kappa_pos` at **both** $N = 36$ and $N = 48$; AND `cell_a3_t0` reduces `sum_kappa_pos` below `cell_a0_t0` in `>= 15/18` seeds (`sign p < 0.01`, `Wilcoxon p < 0.002`).
3. **`s3_joint_synergy_unique_cell`**:
   - `cell_a3_t23` is the **only** cell in the 2×2 factorial whose size-level means simultaneously satisfy **both** tight binding (`mean_d12 <= 1.60` at $N=36$, `<= 1.80` at $N=48$, `mean_P1 >= 0.80` at both sizes) **and** positive-curvature stabilization (`mean_sum_kappa_pos <= 3.50` at both sizes).

### `H104b` — Joint Stabilized Attraction vs. Dynamic Null and Frozen-Flat Zero-Force Controls
1. **`s1_beats_null_and_frozen`**:
   - `cell_a3_t23` strictly beats `null_B0_2p` AND `frozen_flat_2p` in `>= 16/18` paired seeds (`sign p < 0.002`, `Wilcoxon p < 0.001`) on `mean_d12`, `mean_P1`, and `mean_Ple2`, with non-overlapping `10,000`-resample bootstrap 95% CIs on pooled `mean_d12`.
2. **`s2_frozen_flat_zero_force`**:
   - On exact Ricci-flat tori (`frozen_flat_2p`), at **both** $N = 36$ and $N = 48$: `|mean_d12 - d_unif| <= 0.25` and `|mean_P1 - P_unif(1)| <= 0.05`.
3. **`s3_bulk_geometry_integrity`**:
   - In `cell_a3_t23` at **both** $N = 36$ and $N = 48$: `frac_d4 >= 0.90`, `3.70 <= deg_matter <= 4.30`, `bulk_rms_kappa <= 0.18`, `tri_ratio < 0.05`, `R_matter >= +0.50`, and `R_matter - R_bulk >= +0.55`.

### `H104c` — Mechanical Integrity, Literal Same-Walker Round-Trips, Coarsening Stationarity, and Seed-Dependence Robustness
1. **`s1_strict_integrity_40snaps`**:
   - `108/108` dynamic trajectories strictly connected (`n_comp == 1`), exact particle conservation (`n_part_final == 2`), `max_inc_err < 1e-10` verified across **all `40/40` snapshots**, zero Tarjan/BFS, zero global $|E|$ counter, zero direct $\phi_u \phi_v$ coupling.
2. **`s2_literal_same_walker_trips`**:
   - `eq_graph_acc > 0`, `total_matter_acc > 0`, `pt_swap_acc > 0` in `108/108` dynamic runs.
   - Using the literal per-walker state machine (`0 -> K-1 -> 0` or `K-1 -> 0 -> K-1` by the same walker ID `w`): mean `literal_round_trips >= 1.0` in `cell_a3_t23` at **both** $N = 36$ and $N = 48$ (literal round-trips, `walkers_completing_trip`, and `min_gap_swap_rate` are archived and reported honestly for all 6 dynamic arms).
3. **`s3_coarsening_stationarity`**:
   - Comparing early (`0..19`) vs. late (`20..39`) equilibrium snapshots in `cell_a3_t23`, at **both** $N = 36$ and $N = 48$: `|mean(d12_late - d12_early)| <= 0.30` and `|mean(skp_late - skp_early)| <= 0.40`. Full bipartiteness fraction (`frac_bipartite_snaps`, `is_bipartite_final`) is logged honestly across all arms without cherry-picking.
4. **`s4_seed_dependence_loso`**:
   - Across all `18` leave-one-seed-out (LOSO) subsets of size `17`, worst-case two-sided Wilcoxon $p < 0.005$ holds for **both** primary orthogonal main effects (`ME_t(d12)` and `ME_alpha(S_+)`).

---

## 5. Secondary Exploratory Analysis (`interior_a3_t12`) & Ledger Scope

- `interior_a3_t12` ($\alpha_+ = 3.0, B_0 = 16.0, t = 1/2$, $Bt = 8 \in (5, 28/3)$) tests Theorem 29's strictly interior connected-handle stability point. Its `d12`, `P1`, `sum_kappa_pos`, `literal_round_trips`, `d12_drift`, and bipartiteness fraction are archived and reported alongside the 2×2 factorial without gating `H104a–c`.
- **Stage 7 `REALITY` Epistemic Discipline**: Even if `3/3` primary gates pass and Theorem 29 is independently certified, this study characterizes a finite-model equilibrium/co-evolving curvature-mediated interaction on $N \in \{36, 48\}$ and does **not** claim a unified single rule for space, reversible time, and moving particles. Any Stage 7 ledger update remains subject to independent skeptical audit.
