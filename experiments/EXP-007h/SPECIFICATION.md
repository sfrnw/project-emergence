# EXP-007h Specification — Automated Reversible Rule Search (ASAL-Style) & Bystander-Safe Two-Body Soliton Scattering

**Status**: Pre-registered (committed prior to experiment code and execution)  
**Date**: 2026-12-23  
**Session**: 17  
**Target Stage**: Stage 5 — `OBJECTS` (currently `1/4` under the conservative Week 1 Astra rubric)  
**Target Hypotheses**: `H041a` (Detector Zero-FP Null & Automated Non-Trivial Soliton Rule Discovery), `H041b` (Bystander-Safe Shift-Tolerant Two-Body Soliton Survival in Reversible Mass-Conserving vs Irreversible Rules)

---

## 1. Scientific Motivation & 2024–2025 Frontier Context

Following the Week 1 Astra cross-model audit (`reports/negative_results/cross_model_audit_astra_week1.md`) and the Session 11 Role 6 review of `EXP-007g` (`reports/negative_results/adversarial_review_session11.md`), Stage 5 (`OBJECTS`) remains capped at `1/4` for three specific, unresolved reasons:

1. **Automated detector false positives (`EXP-007f`)**: The greedy centroid-jump tracker (`max_jump = 3.2`) produced a non-zero false-positive glider track on `iid_white_noise_null`.
2. **Assay degeneracies in `EXP-007g`**: All 16 `block` trials reduced to a single physical impact geometry shifted in time; 23 non-interacting bystander placements falsely failed `recovered` by entering the late measurement box; exact pixel lock conflated deflected/phase-shifted surviving solitons with mutual annihilation; and `recovered_after_contact` was `0/16` in Conway Life.
3. **Manual rule selection**: Prior CA sweeps tested only a handful of hand-picked rules.

Two 2024–2025 frontier research directions motivate `EXP-007h`:
- **ASAL** (Kumar et al. / Sakana AI, 2024–2025, `arXiv:2412.17799`): automated search over local artificial-life rule spaces rather than manual cherry-picking.
- **Flow-Lenia** (Plantec et al., 2025, `arXiv:2505.15998`, `arXiv:2506.08569`): mass-conserving local dynamics that sustain spatially localized coherent solitons capable of surviving genuine multi-body collisions.

In discrete 2D cellular automata, the exact discrete counterpart of locally reversible, mass-conserving physics is the **2×2 Margolus block-CA rule space** ($414{,}720$ strictly particle-conserving bijections plus $414{,}720$ two-step complement-conserving bijections).

---

## 2. Exact Algorithmic Definitions

### 2.1 Foreground Polarity Normalization
For any rule $R$ and trajectory $\mathrm{traj}[0..T]$ on an $H \times W$ periodic torus (with $H, W$ even), let $v_R(t) \in \{0, 1\}$ be the uniform state of an all-zero board evolved under $R$ for $t$ steps (`0` for static-vacuum rules; alternating `0, 1, 0, 1, ...` for complement-conserving rules). The exact foreground frame is
$$\mathrm{fg}(t) = \mathrm{traj}[t] \oplus v_R(t).$$
No majority-density heuristic is used.

### 2.2 Morphology-Locked Exact Periodic Composite Soliton Detector
To eliminate greedy-jump noise artifacts completely:
1. At candidate start tick $t_0 \in [t_{\text{start}}, t_{\text{end}} - 24]$, extract all 8-connected components $C$ of $\mathrm{fg}(t_0)$ satisfying **composite size** $3 \le |C| \le 16$ and torus bounding-box span $\le 12$ in both axes (preventing torus wrap ambiguity).
2. Let $H(C)$ be the 1-cell Moore halo of $C$ (all 8-neighbors of $C$ outside $C$). By construction of an 8-connected component, $\mathrm{fg}(t_0)|_C \equiv 1$ and $\mathrm{fg}(t_0)|_{H(C)} \equiv 0$.
3. Test candidate periods $p \in \{2, 4\}$ with duration $D = 24$ steps ($K = D / p \in \{12, 6\}$ consecutive intervals). For each period $p$, inspect the candidate displacement $(\Delta r, \Delta c) \in \mathbb{Z}^2 \setminus \{(0, 0)\}$ deduced from exact component match at $t_0 + p$ within the causal cone $|\Delta r| \le p, |\Delta c| \le p$ and requiring **net displacement over 24 steps**
   $$\sqrt{(K \Delta r)^2 + (K \Delta c)^2} \ge 6.0.$$
4. A candidate is certified as an **Exact Periodic Composite Ballistic Soliton** at certification tick $t_{\text{cert}} = t_0 + 24$ (strictly prospective: ZERO lookahead past $t_{\text{cert}}$) iff for **every** $m \in \{1, 2, \dots, K\}$:
   $$\mathrm{fg}(t_0 + m p)\big|_{C + m(\Delta r, \Delta c)} \equiv 1 \quad \text{and} \quad \mathrm{fg}(t_0 + m p)\big|_{H(C) + m(\Delta r, \Delta c)} \equiv 0.$$
5. Deduplicate overlapping detections of the same continuous soliton trajectory (same `(p, dr, dc)` whose shifted cell sets coincide at the later start tick).

### 2.3 Non-Triviality (Anti-Affine-Shift) Filter
Any affine bit-permutation / sublattice-shift 2×2 Margolus rule preserves Hamming weight `1` under any single-bit flip for all $t \ge 0$ (`damage == 1` everywhere). A rule $R$ passes the **Non-Triviality (Nonlinear Interaction) Gate** iff, across 3 independent `16×16` random droplets ($p = 0.50$) on a `64×64` torus, flipping a single interior bit at the droplet center produces maximum Hamming damage $\ge 4$ within 32 steps in at least `2/3` trials. Rules failing this gate are explicitly labeled `trivial_linear_or_frozen` and excluded from soliton discovery claims.

### 2.4 Rule Library (56 Pre-Registered Rules)
1. **6 Canonical Benchmarks**:
   - Irreversible non-conserving: `conway_life` (`B3/S23`), `highlife` (`B36/S23`).
   - Reversible strictly particle-conserving: `margolus_gas`, `margolus_bbm` (Margolus 1984 Billiard-Ball Model), `margolus_single_rot` (Single-Rotation: `k=1` rotates $90^\circ$ CW, all others identity).
   - Reversible two-step complement-conserving: `margolus_critters` (Toffoli–Margolus 1987 Critters).
2. **50 Automated ASAL-Sampled Reversible 2×2 Margolus Rules** (generated deterministically from `SeedSequence(20261223017)`):
   - `asal_mass_00`..`asal_mass_24`: 25 uniformly sampled strictly particle-conserving bijections (`k=0, 4` fixed; random permutations on `k=1, 2, 3`).
   - `asal_comp_00`..`asal_comp_24`: 25 uniformly sampled two-step complement-conserving bijections (`0 <-> 15`, random bijection `k=1 -> k=3`, random bijection `k=3 -> k=1`, random permutation on `k=2`).

Every Margolus rule is verified by exact assertion to satisfy `len(set(lut)) == 16`, exact 1-step invertibility (`step_backward(step_forward(g, t), t) == g`), and exact 2-step particle conservation.

---

## 3. Experimental Protocol

### Pillar 1 — Zero-FP Null Validation & Automated Soliton Screening (`H041a`)
1. **Null Validation Suite (60 independent null trajectories on `64×64`, `T = 160`, `t_start = 40`)**:
   - 30 `iid_white_noise_null` trajectories (10 each at densities `0.05, 0.10, 0.15`).
   - 30 `matched_mass_permuted_null` trajectories (taking real `margolus_critters` and `conway_life` droplet trajectories and independently permuting pixel coordinates uniformly at random on every frame).
2. **56-Rule Droplet Discovery Screen (`64×64`, `T = 160`, `t_start = 40`)**:
   - 6 independent localized `16×16` random droplets ($p = 0.50$, centered) per rule (`336` trajectories) + 2 matched-mass spatially uniform controls per rule (`112` trajectories), using deterministic child seeds from `SeedSequence(2026122301701)`.
   - Record per rule: `nonlinear_max_damage`, `is_nontrivial`, exact `n_solitons_droplet`, `n_solitons_uniform`, distinct soliton speeds/sizes, and first certification tick.

### Pillar 2 — Bystander-Safe, Shift-Tolerant Two-Body Scattering Assay (`H041b`)
Applied to every **non-trivial rule** that yields $\ge 1$ spontaneously discovered composite soliton in Pillar 1 (up to the top 6 rules: always including `conway_life`, `highlife`, `margolus_critters` if discovered, plus up to 3 top-ranked newly discovered non-trivial ASAL rules!).
- Take the first prospectively certified soliton $S$ from Pillar 1 (isolated at $t_{\text{cert}}$ with its exact template $C$, period $p$, velocity $(\Delta r/p, \Delta c/p)$, and starting Margolus parity $t_{\text{cert}} \bmod 2$).
- Place $S$ on a clean `96×96` torus so its unperturbed trajectory crosses the board center `(48, 48)` around tick `t_hit = 24` (strictly within the contact window `t in [1, 48]`).
- Construct two distinct collision families with **genuinely distinct impact parameters** (avoiding Session 11's time-shift degeneracy):
  1. **Soliton–Soliton Two-Body Scattering (`soliton_pair`)**: A second identical soliton $S'$ placed at 90° rotated heading (or 180° head-on if orthogonal) timed to intersect $S$ at `(48, 48)` at `t = 24`, across **5 perpendicular transverse impact offsets** $d \in \{-2, -1, 0, +1, +2\}$ (5 distinct physical impact geometries; verified pairwise non-equivalent under time-shift!).
  2. **Soliton–2×2-Block Scattering (`block_target`)**: A `2×2` target patch positioned across **5 transverse offsets** $d \in \{-2, -1, 0, +1, +2\}$ perpendicular to $S$'s velocity vector at the `t = 24` impact point.
  3. **Bystander & Sham Controls (`bystander` × 3, `sham` × 1)**:
     - 3 inert `2×2` bystander placements placed near the late-window trajectory (Chebyshev distance `4–6` from the unperturbed soliton path during `t in [64, 120]`, verified non-interacting via `fg(trial) == fg(ref_A) | fg(ref_B)` across `[0, 128]`), directly testing Session 11's bystander trap.
     - 1 `sham` trial (no partner).
- **Evolution & Disjoint Windows**: Evolve `ref_A`, `ref_B`, and `trial` for `T = 128` ticks.
  - **Contact Window**: `t in [1, 56]`. Physical contact occurs iff $\exists t \in [1, 56]$ such that $\mathrm{fg}(\mathrm{trial}(t)) \neq (\mathrm{fg}(\mathrm{ref}_A(t)) \lor \mathrm{fg}(\mathrm{ref}_B(t)))$.
  - **Late Post-Collision Window**: `t in [64, 128]`. Run the exact Morphology-Locked Periodic Composite Soliton Detector on `trial[64:129]` (and for `bystander`/`sham`, also check `fg(trial) ^ fg(ref_B)` inside $S$'s box).
- **Mutually Exclusive Outcome Classification for Verified Contacts (`contact == 1`)**:
  1. `exact_elastic`: unperturbed $S$ reappears in exact position & phase in `[64, 128]` (after masking bare `ref_B` if still separated).
  2. `surviving_soliton`: NOT `exact_elastic`, AND the Morphology-Locked Detector certifies $\ge 1$ composite ballistic soliton ($s \ge 3$, exact periodicity $\ge 24$ steps, net disp $\ge 6.0$) in `[64, 128]`. Record `n_outgoing_solitons`.
  3. `bound_or_debris`: `0` outgoing composite ballistic solitons in `[64, 128]`, foreground mass $> 0$.
  4. `annihilated`: `0` outgoing composite ballistic solitons in `[64, 128]`, foreground mass $= 0$.

---

## 4. Pre-Registered Acceptance & Falsification Criteria

- **`H041a` (Zero-FP Detector & Non-Trivial Soliton Rule Discovery)** is **ACCEPTED (`[OBSERVED]`)** iff ALL of the following hold:
  1. Exact **`0/60`** false-positive composite solitons across all 60 null trajectories (`30` `iid_white_noise_null` + `30` `matched_mass_permuted_null`).
  2. Both canonical benchmarks `conway_life` and `margolus_critters` pass the Non-Triviality Gate (`nonlinear_max_damage >= 4`) AND spontaneously produce $\ge 1$ certified composite soliton from `16×16` droplets.
  3. At least `1` newly discovered non-trivial ASAL-sampled reversible rule (`asal_mass_*` or `asal_comp_*`) passes the Non-Triviality Gate AND spontaneously produces $\ge 1$ certified composite soliton from `16×16` droplets (OR if `0/50` ASAL rules succeed, `H041a` is **REFUTED** on automated discovery and the rarity bound `< 1/50` is logged honestly!).

- **`H041b` (Bystander-Safe Two-Body Soliton Survival Advantage in Reversible Mass-Conserving Rules)** is **ACCEPTED (`[OBSERVED]`)** iff ALL of the following hold:
  1. **Zero bystander false failures**: across every tested rule's `sham` and `bystander` trials where `contact == 0`, `100%` certify exact unperturbed soliton recovery (`0` false non-recoveries from inert bystanders).
  2. **Non-degenerate multi-geometry contacts**: at least `3` distinct non-time-shift-equivalent `contact == 1` impact geometries are verified in `soliton_pair` for both `conway_life` and `margolus_critters` (and any qualifying ASAL rule).
  3. **Genuine post-collision composite soliton survival**: at least one reversible mass-conserving rule (`margolus_critters` or a discovered non-trivial ASAL rule) achieves **$\ge 40\%$ post-collision composite soliton survival** (`exact_elastic` + `surviving_soliton`, with $\ge 2$ distinct impact geometries yielding surviving composite solitons in `[64, 128]`) across verified-contact `soliton_pair` collisions, strictly exceeding `conway_life`'s survival fraction on the identical assay.

- **Stage Promotion Policy**: Even if both `H041a` and `H041b` pass, `OBJECTS` (`1/4`) will NOT be promoted without an independent Session 17 Role 6 audit verifying exact simulator replay, zero false positives, genuine non-degenerate two-body survival, and strict compliance with the conservative evidence rubric.

---

## 5. Budgets & Artifacts
- **Compute budget**: `< 240 s` wall-clock on single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`).
- **Storage budget**: `< 15 MB` under `results/EXP-007h/`.
- **Outputs**: `results/EXP-007h/rule_screen.csv`, `results/EXP-007h/null_validation.csv`, `results/EXP-007h/scattering_trials.csv`, `results/EXP-007h/summary.json`, `results/EXP-007h/provenance.json`, `results/EXP-007h/snapshots/` (archived `.npz` trajectories for Role 6 independent replay), `visualizations/figures/exp007h_asal_soliton_scattering.png`, and `tests/test_session17.py`.
