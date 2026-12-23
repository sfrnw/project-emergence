# EXP-007b Specification — White-Noise-Immune Coherent Object & Glider Tracker + Perturbation Survival

**Pre-registration Timestamp**: 2026-12-23
**Linked Hypothesis**: H018 (remediated after Session 3 white-noise veto)

## Mandatory Protocol Fixes
1. **Exact Periodic Torus 8-Connected Labeling** (union-find wrapping horizontal, vertical, and diagonal torus boundaries).
2. **Strict Coherence Criteria for True Localized Particles/Gliders**:
   - Lifetime $\ge 24$ steps (`12` stride-2 frames)
   - Shape stability: size standard deviation $\le 0.50$ AND size in $[3, 20]$ (excludes single-pixel ballistic dots in `margolus_gas` AND noisy fluctuating soup blobs!)
   - Step-to-step matching radius `max_jump = 2.5` with size-difference gate `|sz_t - sz_{t-1}| <= 1`
   - **Ballistic straightness coherence** for mobile objects: $\frac{\|\vec{r}_{\mathrm{end}} - \vec{r}_{\mathrm{start}}\|}{\sum_t \|\Delta \vec{r}_t\|} \ge 0.85$ AND net displacement $\ge 8.0$ cells!
3. **Mandatory White-Noise Negative Control (`iid_white_noise_null`)**: Both unit test (`tests/test_session4.py`) and experiment include IID white noise at `dens = 0.12` and `0.25`; tracker MUST produce **0.0 coherent mobile objects** on white noise!
4. **Actual 1-Bit Perturbation Survival Test**: For each detected persistent object (lifetime $\ge 24$), flip 1 random bit inside its bounding cluster at step $t_{\mathrm{mid}}$, evolve 20 steps, and verify whether a coherent cluster remains within radius 6 of the unperturbed trajectory!
