# EXP-007f Specification: Active Non-Frozen Coherent Objects & Causal-Cone Collision Dynamics (`H032`)

**Experiment ID**: `EXP-007f`  
**Linked Hypothesis**: `H032` (Stage 5 `OBJECTS` — Settling Active Emergent Objects & Causal Interaction)  
**Pre-Registration Date**: 2026-12-23 (Session 8)

---

## 1. Scientific Question
In Sessions 5–7 (`EXP-007c/d/e`), dual-phase `stride = 4` tracking verified `0.000` false gliders across `90/90` null trials, `0.000` empty-point IoU null, and the **Liouville Past-Hypothesis Law** (`margolus_critters` radiates `3.67` gliders/droplet into vacuum vs `0.00` in equilibrium soups). However, Role 6 vetoed Stage 5 `4/4` because:
1. `(gliders[:2] + pers[:2])[:3]` double-counted gliders and starved static tracks,
2. Birthless freezing rules inside `random_bs_null` scored `0.333` static 1-bit survival purely by freezing dead blobs (`fg[t+1] == fg[t]`),
3. `near_field_r3` at fixed `(y+3, x+3)` failed to causally interact with the tracked glider in `84–92%` of trials.

`EXP-007f` closes all three loopholes with a strictly disjoint object taxonomy and **explicitly verified causal-cone perturbation tests**:
1. **Strictly Disjoint Coherent Object Taxonomy** (`fg <= 0.25`, `life_steps >= 28`, `size_std <= 0.50`):
   - `glider_tracks`: ballistic mobile solitons (`net_disp >= 8.0`, `straightness >= 0.85`).
   - `active_oscillator_tracks`: localized **non-frozen** coherent breathers (`net_disp < 4.0`, NOT a glider, AND single-step foreground activity `step_change_rate > 0.0` across consecutive frames `[t0, t0+1, t0+2, t0+3]`, automatically excluding frozen birthless blobs while capturing canonical period-2/period-4 oscillators such as Conway blinkers!).
   - `frozen_static_tracks`: stationary dead blobs with `step_change_rate == 0.0`.
   - Primary emergent object metric: **`n_active_coherent = n_gliders + n_active_oscillators`**.
2. **Explicitly Verified Causal-Cone Perturbation & Scattering Protocol**:
   - **Glider In-Path Causal Collision (`in_path_causal_hit`)**: Flip 1 vacuum cell **directly ahead of the glider along its measured velocity vector**: `(pr, pc) = (round(y0 + vy * 6), round(x0 + vx * 6))` (ensuring `(pr, pc)` is outside the glider at `t0`). Evolve 20 steps and **explicitly verify** `causal_hit = int(any(fg_pert != fg_unpert))` inside the glider's forward bounding box! Measure:
     - `glider_causal_hit_rate` (manipulation check: must be high, proving genuine causal interaction!),
     - `glider_in_path_iou_surv` (elastic soliton survival through a head-on 1-bit obstacle vs `empty_point_null`),
     - `glider_post_collision_coherent` (mean number of coherent foreground objects emerging in the causal cone after impact — distinguishing reversible Critters scattering from dissipative Conway annihilation!).
   - **Active Oscillator Causal-Cone Perturbation (`osc_causal_r2`)**: Flip 1 cell at Manhattan distance 2 from an `active_oscillator` (guaranteed inside its Moore/Margolus causal light cone within 2 steps!), explicitly check `osc_causal_hit_rate`, and measure strict IoU $\ge 0.50$ survival vs `empty_point_null`.

## 2. Rules & Regimes
- **Rules (6)**: `margolus_critters`, `margolus_gas`, `conway_life`, `highlife`, `random_bs_null` (explicit deterministic `(b_mask, s_mask)` replay), `iid_white_noise_null`.
- **Regimes (2)**: `vacuum_droplet` ($L=64, T=240$, $16\times 16$ central 50% seed), `uniform_soup_d12` ($L=48, T=220$, 12% uniform seed).
- **Seeds**: `15` seeds per `(rule, regime)` = `180` trials.

## 3. Pre-Registered Decision Criteria for Stage 5 `OBJECTS` (`4/4`)
1. `iid_white_noise_null` yields **`0.000`** on `n_active_coherent`, `n_gliders`, and `n_active_oscillators` across all `30` runs.
2. `random_bs_null` collapses to near-zero active non-frozen objects (`n_active_coherent < 0.25` in both regimes, separating genuine dynamics from frozen birthless blobs!).
3. Structured physical/CA rules (`margolus_critters` in vacuum droplets, `conway_life` and `highlife` in both regimes) achieve strictly higher `n_active_coherent` than `margolus_gas`, `random_bs_null`, and `iid_white_noise_null` (Mann-Whitney $p < 10^{-4}$).
4. Causal manipulation checks succeed transparently (`glider_causal_hit_rate >= 0.75` for in-path collisions), reporting exact elastic survival vs post-collision scattering honestly with ZERO circularity.

## Implementation disclosure and census replay

The interrupted run used 24 elapsed steps and past activity. Its results remain in the original directory. After inspecting those outputs, replay the identical 180 trajectories with 28 elapsed steps and the specified four-frame activity window starting at the seventh sample. Save this census separately under census28. Keep the existing dual-phase maximum in both versions. Compare all three census criteria. The initial false positives cannot decide the corrected result. No new intervention estimates in the replay. The original phase choice and endpoint screening prevent prospective claims, and patch changes alone cannot establish periodicity.
