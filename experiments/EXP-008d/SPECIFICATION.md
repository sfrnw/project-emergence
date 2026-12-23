# EXP-008d Specification: Concave-Return & Entropy-Regulated Coordinate-Free Plasticity vs Sinkhorn Dimerization (H024)

**Status**: PRE-REGISTERED (Session 5 Active Frontier — Testing H024)  
**Research Questions**: RQ03 (Spontaneous Locality), RQ15 (Dimerization vs Expander Failure Modes)  
**Hypothesis Tested**: `H024` (Replacing convex correlation reinforcement + subtractive L1 with **concave diminishing-return drive + coordinate-free Shannon-entropy degree homeostasis** targeting $k_{\mathrm{eff}} \approx 4$ breaks the Birkhoff–Sinkhorn dimerization trap and produces connected, sparse, out-of-sample predictive locality—and tests whether the resulting graph is an extended manifold (`diam >= 6`) or a random 4-regular small-world expander (`diam <= 4`)!)

## 1. Mathematical Motivation
In `EXP-008c`, all 4 plasticity rules collapsed to isolated pairs (`k_eff = 1.05..2.09`, `lcc = 0.08`) because convex `pcorr^2` / `MI^1.5` + subtractive L1 shrinkage drives a sharp first-order jump into permutation/dimer corners of the Birkhoff polytope. Here we remove subtractive L1 completely and instead apply **per-node Boltzmann / Shannon-entropy homeostasis**:
$$W_{ij}^{(t+1)} \propto \exp\!\bigl(\tau_i \cdot f(S_{ij})\bigr), \qquad f(s) = \sqrt{s} \text{ (concave!)},$$
where the scalar inverse temperature $\tau_i$ is solved cleanly by 1D bisection so each node maintains Shannon effective degree $k_{\mathrm{eff}}(i) = \exp(H(W_{i,\cdot}/\sum_j W_{ij})) = k_{\mathrm{target}} = 4.0$, followed by symmetric Sinkhorn capacity normalization (`capacity = 0.85`). This rule is **100% coordinate-free**, strictly symmetric, and mathematically prevents BOTH diffuse washout (`k_eff -> 35`) AND dimer collapse (`k_eff -> 1`)!

## 2. Modes ($N = 36$, `capacity = 0.85`, 15 seeds, 35 epochs, Out-of-Sample `n_te = 2000` frames)
1. `entropy_homeo_mi_concave`: concave $\sqrt{\mathrm{MI}}$ + entropy homeostasis ($k_{\mathrm{target}} = 4$)
2. `entropy_homeo_pcorr_concave`: concave $\sqrt{|\mathrm{pcorr}|}$ + entropy homeostasis ($k_{\mathrm{target}} = 4$)
3. `entropy_homeo_pcorr_inhib`: concave $\sqrt{|\mathrm{pcorr}|} - 0.5 P^2$ + entropy homeostasis ($k_{\mathrm{target}} = 4$)
4. `random_4reg_ctrl`: static random 4-regular expander benchmark ($k_{\mathrm{eff}} = 4.0$, zero coordinates!)
5. `fixed_2d_torus_ref`: static periodic $6 \times 6$ 2D torus benchmark ($k_{\mathrm{eff}} = 4.0$, `diam = 6`, `clustering = 0.0`)
6. `fixed_uniform_ctrl`: static subcritical all-to-all control ($k_{\mathrm{eff}} = 35.0$)

## 3. Pre-Registered Falsification Criteria
- **Clean benchmark gate**: With `n_te = 2000` test frames (fixing `EXP-008c`'s 450-frame CE noise), `fixed_2d_torus_ref` MUST achieve `15/15` pass (`CE_gain >= 0.014` bits).
- **Support `H024` (Spontaneous Connected Sparse Locality)** if any entropy-homeostatic rule achieves across $\ge 80\%$ of seeds: `lcc >= 0.95`, `weighted_spectral_gap >= 0.05`, `k_eff in [3.2, 5.5]`, `active_edge_jaccard >= 0.70`, `oos_mi_ratio >= 6.0`, AND `oos_ce_gain_bits >= 0.014` (beating `fixed_uniform_ctrl` and matching `random_4reg_ctrl`!).
- **Distinguish Manifold vs Small-World Expander**: Check whether emergent graphs achieve **extended spatial geometry (`lcc_diameter_active >= 6.0`, matching `fixed_2d_torus_ref`)** vs **random 4-regular small-world collapse (`diam <= 4.5`, matching `random_4reg_ctrl`)**!
