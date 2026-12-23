# NEXT_SESSION — Session 7 Continuation Plan (Project Emergence)

**Prepared**: 2026-12-23 (Post-Session 6 Role 6 Audit)  
**Active Mode**: Continuous autonomous research under `/goal` (auto-push every completed session to `https://github.com/sfrnw/project-emergence` + auto-update live GitHub Pages dashboard!).

## Session 7 High-Information-Gain Execution Plan

1. **`EXP-008f` (`H028` — Breaking the Expander vs Clique Trilemma with 4-Cycle Plaquette Plasticity across $N = 36, 64, 100$)**:
   - Directly follows Role 6's Session 6 finding: `birkhoff_box_cap_mi` builds interlinked $K_4$/$K_5$ cliques (`diam ~ ln N`), while `birkhoff_box_cap_pcorr_inhib` suppresses 3-cycles into a triangle-free random 4-regular expander (`diam ~ ln N`).
   - Test **coordinate-free Trugenberger-style 4-cycle plaquette reinforcement with 3-cycle suppression**:
     $$\text{drive}_{ij} = \mathrm{norm}(|\mathrm{pcorr}_{ij}|) + c_4\,\mathrm{norm}((P^3)_{ij}) - c_3\,\mathrm{norm}((P^2)_{ij}),$$
     paired with **scale-invariant box-Birkhoff projection** ($0 \le W_{ij} \le \mathrm{cap}/4$, shrinkage scaled as $\lambda \cdot \mathrm{cap}/(N-1)$!).
   - Run across **$N \in \{36, 64, 100\}$** against `birkhoff_box_cap_mi`, `random_4reg_ctrl`, and `fixed_2d_torus_ref` — measuring exact scaling exponent $\alpha$ in $\mathrm{diam}(N) \sim N^\alpha$ (2D manifold $\alpha = 0.50$, 1D $\alpha = 1.00$, small-world expander $\alpha \approx 0$ / $\ln N$) AND spectral dimension $d_S$!

2. **`EXP-009c` (`H029` — True Asymptotic Kesten–Stigum Phase Transition via Global Belief-Propagation Root Reconstruction)**:
   - Measure **exact tree Belief Propagation (BP)** MAP root-spin accuracy and exact root-boundary mutual information $I(\sigma_{\mathrm{root}}; \sigma_{\partial T_h})$ on $p = 2$ ($\beta_c^{\mathrm{KS}} = 0.8814$) and $p = 3$ ($\beta_c^{\mathrm{KS}} = 0.6585$) Bruhat–Tits trees across depths $h \in \{2, 3, 4, 5, 6\}$ and $\beta \in \{0.50, 0.66, 0.78, 0.88, 1.00, 1.15\}$!
   - At matched $\beta = 0.78$ (strictly between $\beta_c^{\mathrm{KS}}(3) = 0.6585$ and $\beta_c^{\mathrm{KS}}(2) = 0.8814$), verify that $p = 2$ root mutual information decays exponentially to $0$ with depth $h$ while $p = 3$ plateaus strictly above $0$!

3. **`EXP-007e` (`H030` — Settling Stage 5 `OBJECTS` to `4/4`)**:
   - Pass explicit `(b_mask, s_mask)` into `velocity_matched_iou_survival` (fixing `EXP-007d`'s `random_bs_null` RNG misalignment), enforce `fg <= 0.25` consistently, and test BOTH:
     - Internal 1-bit perturbation IoU on composite/static structures (`conway_life`, `highlife`, `margolus_critters` soup), AND
     - Near-field ($r = 3$ vacuum/background bit flip) soliton trajectory survival on mobile gliders (`margolus_critters` droplet, `conway_life`, `highlife`) vs `0.000` nulls!

4. **Session 7 Closing Gates**:
   - Add `tests\test_session7.py` (permutation-equivariance test for box-Birkhoff, exact BP root-recovery check on $T_{2,3}$, explicit `(b_mask, s_mask)` replay identity test for `random_bs_null`).
   - Run full `.venv\Scripts\pytest.exe -q tests`, independent Role 6 audit (`reports\negative_results\adversarial_review_session7.md`), rebuild KG + banner + live `docs\index.html`, write Russian Session 7 reports, commit & `git push origin main`!
