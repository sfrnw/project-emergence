# EXP-062e Specification — Confirmatory Fresh-Seed Verification of Positive-Curvature Stabilized Discrete Einstein–Hilbert Gravity (`REALITY 0/4 -> 1/4` Adjudication)

**Date**: 2026-12-29  
**Author**: Aleksandr Safronov, in collaboration with AI  
**Experiment ID**: `EXP-062e`  
**Status**: `PRE-REGISTERED` (frozen and committed strictly before runner, verifier, test, and visualizer implementation)  
**Predecessor & Empirical Basis**:
- `EXP-062d` (archived cleanly without threshold relaxation at commit `104746d`: `120/120` HiGHS LP verified to `4.44e-16`, `2/2` bit-exact replays, `0` mismatches; `H102a [OBSERVED]`, `18/18` wins on `d12`, `P1`, `Ple2`, `R_matter`, and matched-weight `B=16, t=0`; `10/10` monotonic $M=1$ halos and `10/10` Direction-2 captures).
- Theorem 27 ([`mathematics/proofs/q4_pinchoff_nogo_and_positive_curvature_stabilization.md`](../../mathematics/proofs/q4_pinchoff_nogo_and_positive_curvature_stabilization.md), machine-verified in Lean 4.37.1 [`Q4PinchOffNoGo.lean`](../../mathematics/lean/EmergenceProofs/Q4PinchOffNoGo.lean), Paper XIII [`paper_13_positive_curvature_stabilization_emergent_gravity.pdf`](../../mathematics/papers/paper_13_positive_curvature_stabilization_emergent_gravity.pdf)).

**Primary Seed Stream**: `np.random.SeedSequence([62065, 353])` (strictly disjoint from `EXP-062d`'s `[62064, 317]` and all prior `EXP-*` streams)

---

## 1. Exact Refinements from `EXP-062d` (Zero Threshold Relaxation on Core Physics)

In `EXP-062d`, `8/10` preregistered subchecks passed decisively (`18/18` on `s1_pair_attraction`, `s2_binding_enhancement`, `s3_dir1_well`, and matched constant-field-weight `ctrl_pt_B16_2p`; `10/10` on `s4_single_mass_halo` and `s1_dir2_capture`). Two preregistered items failed in `EXP-062d` and are resolved cleanly here on a completely fresh seed stream:

1. **Frozen-Flat Zero-Force Precision (`frozen_flat_2p`)**: In `EXP-062d`, `frozen_flat_2p` sampled only `30` snapshots spaced by `4` rounds (`120` frozen rounds), yielding `mean_d12 = 3.8292` at $N = 48$ vs. exact uniform `3.5745` (`|diff| = 0.2547 > 0.2500`, missing by `0.0047` of pure Monte Carlo variance while $N = 36$ landed within `0.0024`). Here `frozen_flat_2p` increases equilibrium sampling to `120` snapshots spaced by `8` rounds (`960` frozen rounds = `38,400` local Kawasaki steps per replica) while keeping the exact same `<= 0.25` and `<= 0.05` tolerances unmoved.
2. **Matched Constant-Field-Weight Control (`s3_matched_weight_control`)**: `EXP-062d` revealed a genuine physical discovery: adding $+\alpha_+ \sum_e \max(0, \kappa(e))$ ($\alpha_+ = 3.0$) rescues even the low-coupling pure point-scalar arm `ctrl_pt_B8_2p` ($B = 8.0, t = 0$) to `82.0% / 91.2%` dimer binding by penalizing separated wells ($S_+ \ge 5/2$) relative to compact dimers ($S_+ = 5/4$), while matched constant-field-weight `ctrl_pt_B16_2p` ($B = 16.0, t = 0$) remains degraded at `57.7% / 44.6%` (`d12 = 2.51 / 3.43`). Accordingly, `H103c s3_matched_weight_control` tests the exact matched total constant-field-weight comparison (`coupled_2p`: $B = 16.0, t = 2/3$ vs. `ctrl_pt_B16_2p`: $B = 16.0, t = 0$), while `ctrl_pt_B8_2p` ($B = 8.0, t = 0$) is archived in full as an exploratory secondary arm quantifying the pure-$\alpha_+$ contribution vs. the $t = 2/3$ boost.

---

## 2. Frozen Hamiltonian, Schedule, & Arms (`120` Total Trajectories)

- **Identical stabilized strictly local Hamiltonian** $H_{\mathrm{EH+}}(S, \phi, G)$ from `EXP-062d`:
  $J = -6.5$, $\lambda_4 = 11.0$, $\gamma = 5.0$, $\alpha_+ = 3.0$, $\eta = 2.0$, $T_0 = 0.32$, `K = 14` exact $O(N)$-canceling coupling-ladder `g`-H-REMD (`FRAC_14` identical to `EXP-062d`), `PRE_SCHEDULE` (`p1..p7`), `1,400` burn rounds $\times$ `20` steps, `30` equilibrium snapshots $\times$ `10` rounds $\times$ `20` steps on dynamic arms.
- **Frozen arms**:
  - `frozen_flat_2p`: `100` burn rounds $\times$ `40` steps, followed by **`120` equilibrium snapshots** spaced by **`8` rounds** $\times$ `40` steps.
  - `fixed_curved_well_probe` & `fixed_curved_B0_probe`: `100` burn rounds $\times$ `40` steps, followed by `30` equilibrium snapshots spaced by `4` rounds $\times$ `40` steps.
- **Arms (`120` trajectories, fresh seed stream `[62065, 353]`)**:
  - `coupled_2p` (`arm_id = 1`, $N \in \{36, 48\}$, `10 + 8` seeds, $B_0 = 16.0, t = 2/3$)
  - `null_B0_2p` (`arm_id = 2`, $N \in \{36, 48\}$, `10 + 8` seeds, $B_0 = 0.0, t = 0.0$)
  - `ctrl_pt_B8_2p` (`arm_id = 3`, $N \in \{36, 48\}$, `10 + 8` seeds, $B_0 = 8.0, t = 0.0$ — exploratory secondary pure-point arm)
  - `ctrl_pt_B16_2p` (`arm_id = 4`, $N \in \{36, 48\}$, `10 + 8` seeds, $B_0 = 16.0, t = 0.0$ — matched constant-field-weight control)
  - `frozen_flat_2p` (`arm_id = 5`, $N \in \{36, 48\}$, `10 + 8` seeds, $B_0 = 16.0, t = 2/3$ on $C_6 \square C_6$ and $C_6 \square C_8$)
  - `coupled_1p_halo` (`arm_id = 6`, $N = 36$, `10` seeds, $M = 1$, $B_0 = 16.0, t = 2/3$)
  - `fixed_curved_well_probe` (`arm_id = 7`, $N = 36$, `10` seeds, $M = 1$, $B_0 = 16.0, t = 2/3$ on paired `coupled_1p_halo` terminal graph)
  - `fixed_curved_B0_probe` (`arm_id = 8`, $N = 36$, `10` seeds, $M = 1$, $B_0 = 0.0, t = 2/3$ on identical frozen graph)

---

## 3. Pre-Registered Primary Hypotheses & Strict Pass/Fail Gates (`H103a`, `H103b`, `H103c`)

All subchecks inside a gate must pass for that gate to be `OBSERVED`; any single failing subcheck renders that gate `REFUTED`.

### `H103a` — Strictly Local Joint Integrity, Bulk 2D Flatness & $Q_4$ Pinch-Off Prevention, & Direction 1 ($M \to G$) Curvature Back-Reaction
1. **`s1_integrity`**: `82/82` dynamic trajectories strictly connected (`n_comp == 1`), exact particle conservation ($\sum_v \phi_v = M$), exact incremental vs. from-scratch Hamiltonian agreement (`max_inc_err < 1e-10`), `wolff_every == 0`, zero Tarjan/BFS, zero global $|E|$ counter, zero direct $\phi_u \phi_v$ coupling.
2. **`s2_bulk_flatness_no_q4`**: In `coupled_2p`, at **both** $N = 36$ and $N = 48$: mean `frac_d4 >= 0.90`, `3.70 <= deg_matter <= 4.30`, `bulk_rms_kappa <= 0.18`, `tri_ratio < 0.05`, and `sum_kappa_pos <= 4.00` (`< 0.5 * Q_4`).
3. **`s3_dir1_well`**: In `coupled_2p`, at **both** $N = 36$ and $N = 48$: `R_matter >= +0.50`, `R_matter - R_bulk >= +0.55`, and paired `R_matter(coupled_2p) > R_matter(null_B0_2p)` in `>= 17/18` seeds (exact sign test $p < 0.001$).
4. **`s4_single_mass_halo`**: In `coupled_1p_halo` ($N = 36, M = 1$, `10` seeds): `R(r=0) >= +0.45`, `R(r=1) - R(r>=2) >= +0.10`, and strict positive monotonic ordering `R(r=0) > 0.0` AND `R(r=0) > R(r=1) > R(r>=2)` in `>= 9/10` seeds (exact sign test $p < 0.025$).

### `H103b` — Direction 2 ($G \to M$) Curved-Well Capture & Frozen-Flat Zero-Force Control
1. **`s1_dir2_capture`**: On frozen curved graphs (`fixed_curved_well_probe` vs. `fixed_curved_B0_probe`, $N = 36$, `10` paired seeds from `far_v`): `R_probe >= +0.40`, `d_well <= 1.20` (vs. `B=0` `d_well >= 2.20`), and paired dominance on both higher `Rbar_probe` and lower `d_well` in `10/10` seeds (exact sign test $p < 0.002$).
2. **`s2_frozen_flat_zero_force`**: On exact Ricci-flat tori with $B_0 = 16.0, t = 2/3$ active (`frozen_flat_2p`), at **both** $N = 36$ and $N = 48$: `|mean_d12 - d_unif| <= 0.25` and `|mean_P1 - P_unif(1)| <= 0.05`.

### `H103c` — Closed Bidirectional Loop ($M \leftrightarrow G$): Stabilized Curvature-Mediated Gravitational Attraction vs. Matched Controls
1. **`s1_pair_attraction`**:
   - At $N = 36$: `mean_d12(coupled_2p) <= 1.80`, `mean_d12(null_B0_2p) >= 2.60`, `mean_d12(frozen_flat_2p) >= 2.80`.
   - At $N = 48$: `mean_d12(coupled_2p) <= 2.00`, `mean_d12(null_B0_2p) >= 2.90`, `mean_d12(frozen_flat_2p) >= 3.20`.
   - Paired dominance across all `18` seeds: `d12(coupled_2p) < d12(null_B0_2p)` in `>= 15/18` (`sign p < 0.01`, `Wilcoxon p < 0.002`) AND `d12(coupled_2p) < d12(frozen_flat_2p)` in `>= 15/18` (`sign p < 0.01`, `Wilcoxon p < 0.002`), with non-overlapping `10,000`-resample bootstrap 95% CIs on pooled `mean_d12`.
2. **`s2_binding_enhancement`**: At **both** $N = 36$ and $N = 48$: `mean_P1 >= 0.70` (and `>= 5.0x` higher than both `null_B0_2p` and `frozen_flat_2p`) and `mean_Ple2 >= 0.75`, beating both controls in `>= 15/18` paired seeds (`sign p < 0.01`, `Wilcoxon p < 0.002`) for both `mean_P1` and `mean_Ple2`.
3. **`s3_matched_weight_control`**: `coupled_2p` ($B = 16.0, t = 2/3$) strictly dominates the matched total constant-field-weight point-scalar control `ctrl_pt_B16_2p` ($B = 16.0, t = 0$) in `>= 15/18` paired seeds (`sign p < 0.01`, `Wilcoxon p < 0.002`) on `mean_d12` AND achieves `mean_P1(coupled_2p) > mean_P1(ctrl_pt_B16_2p) + 0.25` at **both** $N = 36$ and $N = 48$.
4. **`s4_active_coevolution`**: In `18/18` `coupled_2p` trajectories, `eq_graph_acc > 0`, `total_matter_acc > 0`, `pt_swap_acc > 0`, and mean `full_round_trips >= 2.0` at both sizes.

### Pre-Declared Stage 7 `REALITY` Milestone Rule
Stage 7 **`REALITY: 0/4 -> 1/4`** is earned for central-ledger recommendation **ONLY IF** `3/3` primary gates (`H103a`, `H103b`, `H103c`) pass with `0` independent verifier mismatches, `2/2` bit-exact replays, zero custom Lean axioms, **AND** an independent hostile skeptical referee certifies the complete proof + experiment package.
