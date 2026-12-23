# NEXT_SESSION — Session 8 Continuation Plan (Project Emergence)

**Prepared**: 2026-12-23 (Post-Session 7 Role 6 Audit; Weekly `GPT-6.3-Astra High` Cross-Model Audit Active in `@thread:thr_d42gpg3u2w`)  
**Active Mode**: Continuous autonomous research under `/goal` (auto-sync every completed session to `https://github.com/sfrnw/project-emergence` + GitHub Pages `docs/index.html`; English-only public repo).

## Session 8 Execution Plan

1. **`EXP-008g` (`H031` — Global Algebraic Connectivity / Fiedler Gradient vs the $K_5$-Clique Gas at `ep = 120`)**:
   - Directly tests the theoretical escape from Session 7's 4-Corner Locality Plasticity Quadrillema: add the strictly coordinate-free spectral Fiedler gradient $\Delta_{ij}^{\mathrm{Fiedler}} = (v_2(i) - v_2(j))^2$ (the exact Fréchet derivative of algebraic connectivity $\lambda_2(L_W)$, which reinforces only cross-bottleneck bridges without any coordinates!) to `birkhoff_box_cap_mi` and `birkhoff_box_cap_pcorr`!
   - Mandatory **long-epoch convergence gate (`ep = 120`)** across $N \in \{36, 64, 100\}$ verifying: (i) zero $K_5$-clique detachment (`lcc >= 0.98`, $\lambda_2(W) \ge 0.05$ at `ep = 120`), AND (ii) exact diameter & ASPL scaling exponent $\alpha$ vs $N$ (`fixed_2d_torus_ref` vs `random_4reg_ctrl`)!

2. **`EXP-007f` (`H032` — Settling Stage 5 `OBJECTS` to `4/4` Cleanly)**:
   - Fix `EXP-007d/e` duplicate-track bug (strictly disjoint `glider_tracks` vs `active_oscillator_tracks` vs `static_tracks`).
   - Exclude trivial frozen birthless rules by measuring **active non-frozen coherent objects** (`period >= 2` oscillators + ballistic mobile gliders with `net_disp >= 8.0, str >= 0.85`).
   - Verify **causal-cone interaction explicitly** (`max_diff_from_perturbation_at_glider > 0`) and test genuine **two-body droplet collision / soliton survival rate** (do colliding Critters droplets and Life gliders produce strictly higher coherent mobile + oscillating object flux than `margolus_gas`, `random_bs_null`, and `iid_white_noise_null`?).

3. **Ingest & Remediate Week 1 Cross-Model Audit (`GPT-6.3-Astra High`)**:
   - As soon as `@thread:thr_d42gpg3u2w` completes `reports\negative_results\cross_model_audit_astra_week1.md`, read every veto/recommendation and update `logs\astra_weekly_audit_ledger.json` (`status: completed`), formal proofs, KG, and dashboard accordingly.
   - Note: Next eligible weekly `GPT-6.3-Astra High` cross-model audit is **`2026-12-30`** (enforced strictly `<= 1 / 7 days`).

4. **Session 8 Closing Gates**:
   - Add `tests\test_session8.py` (testing Fiedler gradient permutation equivariance, track deduplication, and active period>=2 oscillator detection on a canonical Conway blinker!).
   - Run full `.venv\Scripts\pytest.exe -q tests`, independent Role 6 audit (`reports\negative_results\adversarial_review_session8.md`), rebuild KG + banner + live `docs\index.html`, write Session 8 reports in `reports\daily\`, commit & `git push origin main`!
