# Project Emergence — Current Research State

**Last Updated**: 2026-12-23 (End of Session 1)
**Repository**: `project-emergence` (local Git tracked; isolated Python 3.13.2 `.venv`)
**Verified Literature**: 33 primary papers verified live via Crossref & arXiv APIs (`literature/index.md`, `literature/bibliography.bib`)
**Knowledge Graph**: `knowledge/knowledge_graph.json` (updated with Session 1 observations, counterexamples, and adversarial verdicts)
**Automated Test Suite**: 25/25 `pytest` tests passing (`tests/test_exp001.py`, `tests/test_exp002.py`)
**Interactive Dashboard**: `dashboard/app.py` (Streamlit v1, localhost-bound, verified importable)

---

## Summary of Session 1 Scientific Findings (Post-Adversarial Audit)

### 1. EXP-001 — Emergent Geometry from Information (`results/EXP-001/`)
- **Epistemic Reframing `[ESTABLISHED]` / `[REPRODUCED]`**: Because the hidden interaction graph $G$ is fixed beforehand in the microscopic Hamiltonian, recovering $d_G$ or edges from state histories is a **classical graphical-model / Ising inverse problem** (Chow-Liu 1968; Santhanam-Wainwright 2012; Bresler 2015), *not* emergence of spacetime geometry ex nihilo.
- **Metricity Audit `[REPRODUCED]` + Partial `[REFUTED]` (H001)**:
  - All 5 theoretically proven metrics (`d_VI`, `d_NVI`, `d_JSD_prof`, `d_corr_euclid`, `d_corr_sine`) passed 100% of all-triples triangle-inequality checks (0 violations across 5,670 main trials + F1 frustrated $\pm J$ test).
  - Log-decay proxies (`d_neglog_MI`, `d_neglog_corr`, inspired by Cao-Carroll-Michalakis) failed heavily in finite samples (65.7% and 99.7% of runs had violations; max relative excess 41.2% and 66.7%; 780–1,232 violations in F1).
  - *Unexpected Negative Result*: `d_corr_naive` ($1 - |\rho|$) and `d_TV_ind` had 0 violations across all 5,670 ferromagnetic Ising runs—proven by Role 6 to be enforced algebraically by **Griffiths' Second Inequality** ($\rho_{ik} \ge \rho_{ij}\rho_{jk} \implies 1-\rho_{ik} \le (1-\rho_{ij})+(1-\rho_{jk})$).
- **Geometry & Edge Recovery vs. Nulls `[REPRODUCED]` with Major Caveats (H002, H003 `[REFUTED]`)**:
  - Edge recovery AUROC = `0.868–1.000` across all 7 families ($p_{\mathrm{Bonf}} < 10^{-10}$ vs shuffled/randomized controls); persists under non-equilibrium noisy-majority dynamics (`AUROC = 1.000`).
  - **Refutation of H003**: `tree` ranked dead last in global geodesic Spearman at $\beta=0.30$ (`d_NVI` `0.388` vs `small_world` `0.842`, `lattice_2d` `0.821`, `regular` `0.803`) because $86.5\%$ of tree pairs have $d_T \ge 3$ where $\tanh(0.30)^3 = 0.025$ is drowned in sampling noise.
  - **Observer-Computable Diffusion Metric (`d_JSD_prof`) `[OBSERVED]`**: Comparing normalized mutual-information profiles via $\sqrt{\mathrm{JSD}}$ (proven Hilbertian metric) outperformed pairwise `d_NVI` on `lattice_2d` ($\rho_S = 0.916$ vs `0.821`, Pearson $r = 0.804$ vs `0.633`) and `tree` (`0.612` vs `0.388`).
  - **Confounder Discovered (Role 6)**: Unnormalized `d_VI` leaks hub degree via marginal entropy even on *temporally shuffled* `scale_free` histories (`AUROC = 0.627`, $\rho_S = +0.226$). Always prefer normalized `d_NVI` or degree-conditioned nulls.
  - **Classical 2D MDS Failure `[OBSERVED]`**: Stress-1 on `lattice_2d` is `0.584–0.753` for all proven metrics (severe non-Euclidean distortion).
- **Failure Boundaries — RQ15 (`[OBSERVED]` on cyclic graphs, H004 `[REFUTED]` universally)**:
  - **Topological Phase-Transition Law**: Cyclic graphs (`lattice_2d`, `regular`, `scale_free`) peak near their critical coupling $\beta_c$ and collapse at high $\beta$ (partly confounded with single-spin Glauber MCMC non-ergodicity, $T_{\mathrm{eff}} \sim 9$–$15$). Acyclic trees have $\beta_c = \infty$ and monotonically improve to $\rho_S = 0.919$ at $\beta = 1.00$.
  - **Epistemic Correlation-Length Horizon**: At fixed $\beta = 0.30, T = 1500$, increasing $N = 16 \to 36 \to 64$ steadily degrades global $\rho_S$ across all topologies (`lattice_2d`: `0.907 -> 0.695`; `tree`: `0.697 -> 0.250`) even while local edge AUROC remains `1.000`.

### 2. EXP-002 — Emergent Dimensionality (`results/EXP-002/`)
- **Calibration Failure (`H5a [REFUTED]`)**: At $N \approx 180$–$216$, the $6^3$ 3D torus suffered UV lattice overshoot ($\hat{d}_S = 3.576$, violating pre-registered $\pm 0.35$ tolerance), while $\hat{d}_V$ had severe downward finite-size bias (`2D torus: 1.585`, `3D torus: 1.977`). Crucially, an **Erdős–Rényi random graph** at $N=180$ gave $\hat{d}_S = 3.535$ ($\hat{d}_{S,\mathrm{rw}} = 3.286$), demonstrating that finite-$N$ spectral estimates can falsely mimic 3D space!
- **Rejected Estimators & Bug Fixes**:
  - `d_B_est` in Session 1 CSVs is **REJECTED** due to a diameter-mapping bug (`rad = max(1, (lb-1)//2)`). The bug has been **fixed** in `simulations/graph_rewriting/dimension.py` and locked with a 1D-ring regression test (`tests/test_exp002.py`), ready for Session 2 re-runs.
  - `is_exponential_growth` (0% sensitivity on binary tree and ER controls) and `manifold_like_d_ge_1_5` (rejected both 2D and 3D tori while accepting Berker-Ostlund fractal `R02` and Random Apollonian small-world `R07`) are **REJECTED**.
- **Surviving Narrow Observations (`[OBSERVED]`)**:
  - Across 420 valid runs of 10 coordinate-free rewriting rules, median $\hat{d}_S = 1.85$ (IQR `[1.44, 2.51]`), median $\hat{d}_V = 1.91$ (IQR `[1.68, 2.45]`) — no preference for $d = 3$.
  - Size-scaling drift ($N = 80 \to 320$) exposed runaway $\hat{d}_V$ growth in hub-forming rules (`R07_tri_barycentric`: `+0.908`; `R09_local_triad_attach`: `+0.790`), leaving **0/10 rules** converging to a genuine $d \ge 1.5$ Euclidean manifold.

---

## Immediate Priorities for Session 2

1. Execute **EXP-001b** (Wolff cluster sampling to fix $T_{\mathrm{eff}}$ confounding, matched $\rho_{\mathrm{nn}}$ / $\mathrm{diam}/\xi$ scaling, local-edge geodesic stitching, collider dynamics breaking GKS).
2. Execute **EXP-002b** at $N \in \{512, 1024, 2048\}$ with sparse Lanczos/Hutchinson spectral estimator, fixed box-covering, $\mathrm{diam}(N)$ vs $N^{1/d}$ scaling, and vertex-link homogeneity tests.
3. Pre-register and implement **EXP-003 (Emergent Arrow of Time)** using explicitly bijective Margolus block cellular automata.
