# EXP-007d Specification: Dual-Phase `stride=4` Glider Tracker, Liouville Past-Hypothesis Law & Velocity-Matched Strict IoU Survival (H027)

**Status**: PRE-REGISTERED (Session 6 Remediation of Role 6 Vetoes #1 & #2 on EXP-007c — Closing Stage 5 `OBJECTS`)  
**Research Questions**: RQ05 (Past Hypothesis / Low-Entropy Gradient), RQ11 (Persistent Mobile Objects), RQ12 (Reversible Computation)  
**Hypothesis Tested**: `H027` (A dual-phase `stride = 4` periodic ballistic tracker cleanly detects canonical period-4 Critters gliders with `0.000` white-noise false positives and proves the **Liouville Past-Hypothesis Law**: reversible `margolus_critters` emits `0.00` gliders from uniform equilibrium soups yet radiates multiple high-straightness ballistic gliders from low-entropy vacuum droplets—unlike `margolus_gas` and `iid_white_noise_null`!)

## 1. Remediation of Session 5 Role 6 Vetoes
1. **Dual-Phase `stride = 4` Tracking**: Runs periodic 8-connected rigid tracking separately on phases `t % 4 == 0` and `t % 4 == 2` (taking the phase with more coherent mobile gliders), fixing `stride = 2`'s 100% blindness to period-4 Critters gliders that split into `[1, 1, 2]` on alternating even steps.
2. **Non-Equilibrium Vacuum Droplet vs Uniform Equilibrium Soup**:
   - `vacuum_droplet`: $24 \times 24$ dense patch (`patch_density = 0.65`) centered in a $64 \times 64$ vacuum torus ($T = 240$).
   - `uniform_soup_d12` (`dens = 0.12`, $L = 48, T = 220$).
   - Rules: `margolus_critters` (true `k==2`), `margolus_gas`, `conway_life`, `highlife`, `random_bs_null`, `iid_white_noise_null` (15 seeds each).
3. **Velocity-Matched Strict IoU $\ge 0.50$ Perturbation Survival vs Density-Controlled Null**:
   - Evaluates exact cell-set IoU (`|P \cap U| / |P \cup U| >= 0.50`) at `t0 + 20` matching the unperturbed object's *extrapolated* position `(y + v_y * 20, x + v_x * 20)` (so BOTH moving gliders and static structures are tested!).
   - Excludes boiling `random_bs_null` frames whose foreground density exceeds `0.25` from the sparse-object IoU null comparison (logging foreground density explicitly!).

## 2. Pre-Registered Falsification Criteria
- **Zero-False-Positive Gate**: `iid_white_noise_null` and `margolus_gas` MUST give `0.000` mobile gliders on BOTH `vacuum_droplet` and `uniform_soup_d12`.
- **Canonical Glider Gate**: Isolated canonical Conway glider AND isolated canonical Critters glider MUST both be detected (`n_gliders == 1.0, straightness >= 0.90`).
- **Support `H027` (`[OBSERVED]`)** if: (i) `margolus_critters` radiates `>= 2.0` gliders/droplet (`straightness >= 0.90`) on `vacuum_droplet` vs `0.00` on `uniform_soup_d12` (Liouville Past-Hypothesis separation!), AND (ii) `conway_life`, `highlife`, and `margolus_critters` all beat empty-point IoU null by $\ge +0.15$.
