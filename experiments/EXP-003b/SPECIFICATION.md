# EXP-003b Specification: True Toffoli–Margolus Critters (`k==2` Identity Fix) — Chaotic Loschmidt Echo & Arrow of Time

**Status**: PRE-REGISTERED (Session 5 Remediation of Session 4 Role 6 Veto #3 on `reversible_ca.py`)  
**Research Questions**: RQ04 (Causality & Light Cone), RQ05 (Entropy & Arrow of Time), RQ12 (Reversible Computation)  
**Hypothesis Tested**: `H021a` (Fixing the `k == 2` identity rule in Toffoli–Margolus Critters preserves exact 0-error reversibility & 2-step conservation while transforming Loschmidt 1-bit echo breakdown from weak `0.15%` into macroscopic chaotic thermodynamic irreversibility!)

## 1. Motivation
Session 4 Role 6 discovered that `simulations\cellular_automata\reversible_ca.py` erroneously flipped `k == 2` blocks in `margolus_critters` instead of leaving `k == 2` invariant as defined by Toffoli & Margolus (1987). Because $4 - 2 = 2$, restoring `k == 2` identity preserves exact 16-state bijectivity and 2-step particle conservation ($N_{2t} = N_0$) while restoring genuine nonlinear scattering and chaos.

## 2. Protocol (`L = 64`, `T = 100` forward + `100` backward, `20` seeds)
- Rules: `margolus_critters` (fixed) vs `margolus_gas` (elastic gas baseline).
- Initial conditions: `low_entropy_quadrant` (`patch_density = 0.80`, global density `0.20`) and particle-matched `equilibrium_control`.
- Observables:
  1. Exact 200-step reversal bit error (must equal `0` for all seeds).
  2. Coarse-grained Boltzmann entropy trajectory $S_{B4}(t)$ (`block_size = 4`).
  3. 1-bit **Loschmidt echo** (flip 1 bit at lattice center at $t = 100$ before rewinding 100 steps): compare final Hamming error $H(t=200)$ and final coarse entropy $S_{B4}^{\mathrm{pert}}(200)$ vs unperturbed $S_{B4}^{\mathrm{exact}}(200) = S_{B4}(0)$!
  4. Single-bit damage spreading light-cone front velocity $v_{\mathrm{front}}$ and 0 light-cone violations.

## 3. Pre-Registered Falsification Criteria
- **Support `H021a` (`[REPRODUCED]`)** if true `margolus_critters` achieves: (i) `0` exact reversal errors, (ii) `0` light-cone violations, (iii) macroscopic chaotic Loschmidt echo breakdown (`final_hamming_pert >= 0.15`, $> 3\times$ higher than `margolus_gas`), and (iv) perturbed rewind entropy fails to return to $S_{B4}(0)$ ($\Delta S_{\mathrm{echo}} = S_{B4}^{\mathrm{pert}}(200) - S_{B4}(0) \ge +0.10$ bits/site).
