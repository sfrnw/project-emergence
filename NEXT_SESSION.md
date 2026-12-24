# NEXT_SESSION — Session 21 Plan (`EXP-007j`: Pre-Registered Kinematic 1-Cell Radiation-Channel Test & Clean Minimal-Period Soliton Scattering — Stage 5 `OBJECTS` `1/4 -> 2/4` Test)

**Prepared**: 2026-12-24 (Post-Session 20 Role 6 Audit; Credited Evidence Ledger `11/28`, `SCALE` promoted `1/4 -> 2/4`)  
**Policy**: No additional weekly `GPT-6.3-Astra High` cross-model audit before `2026-12-30 17:32 UTC` (`logs/astra_weekly_audit_ledger.json`). Enforce all 5 Golden Library verification rules in `AGENTS.md`. Keep all public repository files 100% English. Publish each completed session to `origin/main` after routine independent Role 6 review and full verification.

## Session 21 Primary Objective — `EXP-007j` (`H045a` & `H045b`, Stage 5 `OBJECTS`)

Session 18 (`EXP-007i`) uncovered the exact physical mechanism behind elastic two-body soliton pair survival in reversible 2×2 Margolus CAs and exposed two specific detector implementation defects (`adversarial_review_session18.md`):
1. **Kinematic 1-Cell Radiation-Channel Mechanism**: Among all `128` $C_4$ complement-conserving reversible rules, `6` rules across `3` conjugacy classes emit composite solitons:
   - **Closed 1-cell ballistic channel (`r1 = 0, r3 = 2`, `Critters` class)**: single isolated foreground cells have velocity `0` (cannot radiate ballistically). Colliding 4-cell gliders are forced into `5/9` exact 2-to-2 elastic pairs + `4/9` clean 1-glider + stationary oscillator captures (`9/9` survival, `0` photon dissociation).
   - **Open 1-cell ballistic channel (`r1 = 1, r3 = 3`, classes `1_0_0_3` and `1_1_0_3`)**: single isolated foreground cells propagate at speed $c = 1$. Colliding `1×3` bars dissociate into free 1-cell photons (`0/6` and `0/8` exact pairs!).
2. **Exact Session 18 Detector Fixes**:
   - Restore the `8`-line intermediate-frame claiming loop so `Conway Life` / `HighLife` gliders are NEVER double-counted (`1×` exact count, zero false-pair risk).
   - Enforce **minimal period** (`P_min`) inside `verify_vacuum_soliton` (rejecting period aliasing `P = 4, 6, 8` when `P_min = 2` holds!) so `c4comp_1_0_0_3`, `c4comp_3_0_0_1`, and `c4comp_1_1_0_3` are all uniformly classified at their true `P_min = 2`!
   - Align the co-primary tracker and full-orbit verifier on the exact same late-window support condition (`t = 56..96`, unbroken 41-tick trajectory from `t = 56`, while separately logging late-emitted `t0 > 56` methuselah gliders as a secondary diagnostic!) -> guaranteeing **`0` classifier disagreements**!

### Pre-Registered Design for `EXP-007j`
- Test **all 3 reversible $C_4$-comp conjugacy classes** (`critters (0,0,0,2)` [closed 1-cell channel] vs `c4comp_1_0_0_3` & `c4comp_1_1_0_3` [open 1-cell channel]) PLUS **both dissipative benchmarks** (`conway_life`, `highlife`) with:
  1. Direct programmatic certification of the **1-cell kinematic channel** (`is_1cell_ballistic` in empty vacuum: `False` for `Critters`, `True` for `c4comp_1_0_0_3` and `c4comp_1_1_0_3`!),
  2. Clean minimal-period, single-count detector passing **`0/120`** fresh independent-source nulls (`60` white noise + `60` independent-source shuffles) and **`58/58`** multi-rule bystander immunity (`Gate B0+`),
  3. Centered, zero-truncation, $D_4$/$C_4$+exchange-complete two-body scattering across ALL `5` rules (including `c4comp_1_0_0_3` at its true `P_min = 2`!) proving quantitatively that:
     - Closed 1-cell channel (`Critters`): `0%` free-1-cell photon emission, `>= 50%` exact 2-to-2 elastic pair survival (`5/9`), `>= 90%` any-soliton survival (`9/9`);
     - Open 1-cell channel (`c4comp_1_0_0_3` and `c4comp_1_1_0_3`): `100%` of colliding classes emit free 1-cell ballistic photons (`0%` exact 2-to-2 pairs!);
     - Dissipative (`Conway Life` and `HighLife`): `<= 5%` full-orbit survival, `0%` exact pairs, `max_mass_error > 0`.
- Passing `H045a` & `H045b` cleanly + surviving independent Role 6 audit earns Stage 5 **`OBJECTS` `1/4 -> 2/4`** (`11/28 -> 12/28`, hard-capped at `2/4` on supplied periodic lattices!).
