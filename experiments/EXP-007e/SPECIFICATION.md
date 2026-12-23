# EXP-007e Specification: Explicit B/S Replay, `fg <= 0.25` Filter & Near-Field ($r=3$) Soliton Stability (H030)

**Status**: PRE-REGISTERED (Session 7 Final Polish to Settle Stage 5 `OBJECTS` to `4/4`)  
**Research Questions**: RQ05 (Past Hypothesis), RQ11 (Persistent Mobile Objects), RQ12 (Reversible Computation)  
**Hypothesis Tested**: `H030` (Passing explicit `(b_mask, s_mask)` for `random_bs_null`, enforcing `fg <= 0.25`, and separating **near-field $r=3$ background perturbation** on mobile gliders from **internal 1-bit excision** on static structures cleanly validates BOTH minimal-soliton stability against external noise and static-object robustness over `0.000` nulls!)

## 1. Fixes Over `EXP-007d`
1. **Explicit `(b_mask, s_mask)` Passing**: Eliminates `EXP-007d`'s RNG misalignment on `random_bs_null vacuum_droplet` (verified by unit test in `tests\test_session7.py`).
2. **Consistent `fg <= 0.25` Sparse-Object Filter**: Applied identically across all rules and regimes before computing IoU survival and empty-point null.
3. **Two Clean Perturbation Regimes**:
   - **`near_field_r3_glider_survival`**: Flip 1 bit at Manhattan/Euclidean distance $r = 3$ from a detected mobile glider at `t0` and check whether the glider continues along its ballistic trajectory (`IoU >= 0.50` at extrapolated `t0 + 20`) vs `0.000` empty-point null!
   - **`internal_1bit_static_survival`**: Flip 1 bit inside a coherent static/oscillating object (`life >= 28`, `net_disp < 1.5`) and check `IoU >= 0.50` at `t0 + 20` vs `0.000` empty-point null!

## 2. Pre-Registered Falsification Criteria
- **Zero-Null Gate**: `0.000` gliders across all nulls (`iid_white_noise_null`, `margolus_gas`, `random_bs_null`); `empty_point_iou_null < 0.05` across every rule and regime.
- **Support `H030` (Settles Stage 5 `OBJECTS` to `4/4`)** if:
  1. `margolus_critters` radiates $\ge 2.5$ gliders/droplet (`str >= 0.95`) vs `0.00` uniform soup (Liouville law),
  2. Near-field ($r = 3$) glider survival on `margolus_critters`, `conway_life`, and `highlife` ALL exceed `0.50` (vs `0.000` null), AND
  3. Internal 1-bit static survival on `conway_life`, `highlife`, and `margolus_critters` soup beats `0.000` null by $\ge +0.15$.
