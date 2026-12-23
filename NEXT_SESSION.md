# NEXT_SESSION — Session 5 Continuation Plan (Project Emergence)

**Prepared**: 2026-12-23 (Post-Session 4 Role 6 Audit)  
**Active Mode**: Continuous autonomous research under `/goal` (auto-push every completed session to `https://github.com/sfrnw/project-emergence` per user directive).

## Immediate Execution Order for Session 5

1. **Critical Cross-Session Bug Fix (`simulations\cellular_automata\reversible_ca.py`) + `EXP-003b` & `EXP-007c` (`H021`)**:
   - Fix `margolus_critters` to leave `k == 2` blocks strictly invariant (Toffoli & Margolus 1987).
   - Add mandatory regression test in `tests\test_session5.py` verifying 40-step 1-bit damage at `dens=0.25` jumps from `1` cell to `> 200` cells and exact bijective reversibility (`0` bit errors) still holds!
   - Run `EXP-003b` (re-testing chaotic Loschmidt echo & Boltzmann entropy growth on true Toffoli–Margolus Critters vs `margolus_gas`).
   - Run `EXP-007c` (true Critters spontaneous gliders at `dens in {0.04, 0.12, 0.25}` + strict $\ge 50\%$ cell-overlap perturbation survival compared directly against uniformly random empty-point null!).

2. **`EXP-006c` (`H022` — Closing 2D $\mathbb{Z}_2$ Universality Properly)**:
   - Equilibrate 2D Noisy Majority CA at $p_c = 0.075$ using $L^2$-scaled sweeps (`n_burn = 4000..12000`, `n_samples = 12000..28000`) for $L \in \{12, 16, 24, 32\}$ with explicit $T_{\mathrm{eff}}$ logging (`T_eff >= 50` gate!) + disordered `p = 0.25` control.
   - Replace continuous CDF with exact **discrete Hurwitz-zeta / truncated discrete power-law MLE** on periodic FK clusters so `KS` is unbiased (`< 0.02`).

3. **`EXP-009` (`H023` — Novel Frontier: RQ07 Hierarchical / $p$-adic Bruhat–Tits Ultrametric Geometry)**:
   - Compare boundary-node information metrics (`d_NVI`, `d_VI`, `d_JSD_prof`, `d_neglog_corr`) on regular $p$-adic Bruhat–Tits trees ($p = 2, 3$, depth $h = 3..6$, up to $N = 256$ leaves) vs. 1D rings, 2D tori, and random regular graphs!
   - Measure **exact Gromov $\delta$-hyperbolicity** ($\delta / \mathrm{diam}$), **ultrametric triangle-excess ratio** (fraction of boundary triples satisfying the strong ultrametric inequality $d(x,z) \le \max(d(x,y), d(y,z))$), and **bulk tree reconstruction** via Neighbor-Joining / UPGMA purely from boundary spin correlations (testing classical $p$-adic AdS/CFT bulk-boundary analogy strictly labeled `[ANALOGY]` / `[OBSERVED]`).

4. **`EXP-008d` (`H024` — Breaking Birkhoff–Sinkhorn Dimerization with Concave / Entropy-Regularized Plasticity)**:
   - Directly test why all L1/convex correlation rules dimerized in `EXP-008c`: replace convex reinforcement $r^p$ (`p >= 1.5`) + subtractive L1 with **concave diminishing-return plasticity** (`drive = pcorr^0.5` or `log(1 + c * pcorr)`) + **per-node Shannon entropy target / temperature regularization** (`k_eff_target ~ 4`), testing whether a strictly coordinate-free rule can finally beat `random_rewiring_ctrl` on BOTH connectivity (`lcc >= 0.95, gap >= 0.05`) AND out-of-sample cross-entropy gain (`CE_gain` with `n_te = 2000` frames)!

5. **Mandatory Session 5 Closing Gates**:
   - Full `pytest -q tests` including `tests\test_session5.py` (all 5 Role 6 regression gates!).
   - Independent Role 6 + Role 7 audit (`reports\negative_results\adversarial_review_session5.md`).
   - Update KG, `hypothesis_registry.json`, Dashboard v4, Russian Session 5 reports, commit & `git push origin main`!
