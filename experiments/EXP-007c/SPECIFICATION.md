# EXP-007c Specification: True Critters Gliders & Strict $\ge 50\%$ Cell-Overlap Perturbation Survival vs Empty-Point Null

**Status**: PRE-REGISTERED (Session 5 Remediation of Role 6 Vetoes #2 & #3 on EXP-007b)  
**Research Questions**: RQ11 (Persistent Localized Objects), RQ12 (Reversible Computation)  
**Hypothesis Tested**: `H021b` (True Toffoli–Margolus Critters `k==2` generates coherent ballistic gliders in sparse soups `dens=0.04` unlike nulls, while strict $\ge 50\%$ cell-overlap perturbation survival cleanly beats random empty-point null survival!)

## 1. Remediation of Session 4 Role 6 Vetoes
1. **True Toffoli–Margolus Critters (`k == 2` identity)** tested across `init_density in {0.04, 0.12, 0.25}` (because Critters gliders propagate cleanly in sparse soups `0.04` where mean free path exceeds `8` cells, while dense soups `0.25` thermalize rapidly!).
2. **Conditional Glider Straightness**: Reported strictly over *detected* gliders (fixing `EXP-007b`'s averaging of `0.0` from glider-free seeds).
3. **Strict $\ge 50\%$ Cell-Overlap Perturbation Survival vs Random Empty-Point Null**:
   - At `t0` (when a coherent track reaches `life = 24` steps), compare the unperturbed object's exact cell set $C_{\mathrm{unpert}}(t_0 + 20)$ at the object's trajectory position vs the 1-bit-perturbed grid $G_{\mathrm{pert}}(t_0 + 20)$: survival requires an object at $t_0 + 20$ having **$\ge 50\%$ overlap (intersection / $|C_{\mathrm{unpert}}|$)** with the unperturbed object's cells (or if the object moved, matching its unperturbed cell set at `t0 + 20` within `2` cells!).
   - Directly measure the **uniformly random empty-point null survival rate** using the exact same cell-set overlap test on random non-object regions, guaranteeing the null is near `0.00` (eliminating `EXP-007b`'s `80%–100%` radius-8 artifact!).

## 2. Pre-Registered Falsification Criteria
- **Null calibration gate**: `iid_white_noise_null` MUST give `0.000` gliders & `0.000` persistent objects; random empty-point overlap null MUST be `< 0.10`.
- **Support `H021b`** if `conway_life`, `highlife`, and true sparse `margolus_critters` (`dens=0.04`) all produce strictly more coherent mobile gliders than `iid_white_noise_null`, `margolus_gas`, and `random_bs_null` (which must stay `~0.00`), AND strict overlap survival exceeds empty-point null by $\ge +0.15$.
