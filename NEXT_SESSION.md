# NEXT_SESSION — Session 6 Continuation Plan (Project Emergence)

**Prepared**: 2026-12-23 (Post-Session 5 Role 6 Audit)  
**Active Mode**: Continuous autonomous research under `/goal` (auto-push every completed session to `https://github.com/sfrnw/project-emergence` + auto-rebuild `assets\emergence-progress.png` & `docs\index.html` for GitHub Pages!).

## Immediate High-Information-Gain Execution Order for Session 6

1. **`EXP-009b` (`H025` — The Kesten–Stigum Phase Transition of $p$-Adic Bulk-Boundary Geometry, RQ07)**:
   - Sweep $\beta \in \{0.40, 0.55, 0.75, 0.88, 1.00, 1.15, 1.30\}$ across the exact Kesten–Stigum threshold $\beta_c^{\mathrm{KS}}(p=2) = \mathrm{arctanh}(1/\sqrt{2}) = 0.8814$ and $\beta_c^{\mathrm{KS}}(p=3) = \mathrm{arctanh}(1/\sqrt{3}) = 0.6585$.
   - Compare `padic_tree_p2_h5`, `padic_tree_p3_h3` against Euclidean `ctrl_1d_ring_32`, `ctrl_2d_grid_boundary_32`, and `ctrl_random_regular_32` using unbounded `d_neglog_corr = -log|rho|` (explicitly excluding saturated `d_NVI` as ultrametricity detector!) and reporting **exact clade recall** (not capped binary F1 on ternary trees!) + cophenetic Spearman + Gromov $\delta_{\mathrm{rel}}$ + `ultra10%`.
   - **Goal**: Map the exact sharp phase transition where emergent $p$-adic ultrametric geometry switches ON above $\beta_c^{\mathrm{KS}}$!

2. **`EXP-008e` (`H026` — Closing the Bimodal Entropy Loophole on RQ03 Spontaneous Locality)**:
   - Test two strictly coordinate-free mechanisms that mathematically forbid 70% single-edge dimers:
     1. **Box-constrained doubly-stochastic Birkhoff projection** ($0 \le W_{ij} \le \mathrm{cap}/4$, Dykstra/capped-Sinkhorn alternating projection with concave `sqrt(MI)` and `sqrt(|pcorr|)` drives),
     2. **Rényi-2 collision homeostasis** ($k_2(i) = 1/\sum_j p_{ij}^2 = 4.0$, which mathematically bounds $\max_j p_{ij} \le 0.50$, closing the 70%-dimer loophole!).
   - Compare directly against `random_4reg_ctrl` (`diam = 4.67`), `fixed_2d_torus_ref` (`diam = 6.00`), and `fixed_uniform_ctrl` (`n_te = 3000` frames so `fixed_2d_torus_ref` passes `15/15`!).
   - **Decisive question**: Once dimers are mathematically forbidden, does coordinate-free plasticity self-organize into a **connected degree-4 graph (`lcc >= 0.95`)** — and if so, does it become an **extended geometric manifold (`diam >= 6`)** or a **random 4-regular expander (`diam <= 4.7`)**?!

3. **`EXP-007d` (`H027` — Closing Stage 5 `OBJECTS`: `stride=4` Phase-Aware Tracker & Liouville Past-Hypothesis Law)**:
   - Implement dual-phase `stride = 4` tracking (phases `t mod 4 == 0` and `t mod 4 == 2`) so period-4 Critters gliders are detected with `100%` accuracy (`1.0` on canonical glider, `0.000` on `iid_white_noise_null` and `margolus_gas`).
   - Run head-to-head comparison of **non-equilibrium vacuum droplets** (`low_entropy_quadrant` evaporating into vacuum) vs **uniform equilibrium soups** (`d = 0.04, 0.12, 0.25`) across `margolus_critters`, `margolus_gas`, `conway_life`, `highlife`, `random_bs_null`, and `iid_white_noise_null`.
   - Fix dense-soup perturbation survival via **strict IoU $\ge 0.50$ matched to the object's extrapolated velocity position** (testing mobile gliders AND static objects cleanly!).

4. **Session 6 Closing Gates**:
   - Add `tests\test_session6.py` (including odd-grid `ValueError` test for `reversible_ca.py`, canonical `stride=4` Critters glider detection, box-constrained Birkhoff cap `max(W) <= cap/4`, and Kesten–Stigum exact analytical formula check).
   - Run full `pytest -q tests` via BOTH `python -m pytest` AND `.venv\Scripts\pytest.exe`.
   - Independent Role 6 + Role 7 audit (`reports\negative_results\adversarial_review_session6.md`).
   - Rebuild KG, update `assets\progress.json` + `assets\emergence-progress.png` + `docs\index.html`, write Russian Session 6 reports, commit & `git push origin main`!
