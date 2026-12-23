# Project Emergence — Current Research State

**Last Updated**: 2026-12-23 (End of Session 2)
**Repository**: `project-emergence` (local Git tracked; isolated Python 3.13.2 `.venv`; ready for GitHub multi-agent collaboration via `CONTRIBUTING_AGENTS.md`)
**Verified Literature**: **45 primary papers** verified live via Crossref & arXiv APIs (`literature/index.md`, `literature/bibliography.bib`)
**Knowledge Graph**: `knowledge/knowledge_graph.json` (schema-validated; covers all 8 completed suites + adversarial counterexamples)
**Automated Test Suite**: **39/39 `pytest` tests passing** (`tests/test_exp001.py`, `test_exp001b.py`, `test_exp002.py`, `test_exp003.py`, `test_exp004_008.py`, `test_exp005.py`)
**Interactive Dashboard**: `dashboard/app.py` (Streamlit v2, 11 tabs covering EXP-001 through EXP-008 + live simulations, localhost-bound)

---

## Completed Experiments & Post-Audit Empirical State

1. **EXP-001 & EXP-001b — Information Geometry & Confounder Resolution** (`results/EXP-001/`, `results/EXP-001b/`):
   - `[REPRODUCED]` Hidden interaction edges recover cleanly (`AUROC = 0.87–1.00`), strictly framed as classical MRF/Ising inverse estimation, not ex-nihilo geometry.
   - `[OBSERVED]` **H006**: Wolff cluster sampling ($T_{\mathrm{eff}} \sim 660$–$1468$) confirms high-$\beta$ collapse on cyclic graphs (`lattice_2d`, `regular`, `scale_free`) is genuine equilibrium correlation saturation ($\bar{\rho} \to 0.98$), whereas Session 1's negative `scale_free` correlations (`-0.180`) were a Glauber MCMC trapping artifact. Acyclic trees ($\beta_c = \infty$) never collapse.
   - `[REFUTED]` **H007**: Linear collapse onto $\mathrm{diam}/\xi$ failed ($R^2 = 0.353$), yet matching $\bar{\rho}_{\mathrm{nn}} \ge 0.50$ cleanly restored topological superiority of `lattice_2d` (`0.912`) and `tree` (`0.977` at $\bar{\rho}_{\mathrm{nn}}=0.75$) over expanders (`0.579`–`0.687`).
   - `[REFUTED]` **H008**: Permutation-thresholded pairwise MI stitching admits $6\times$–$28\times$ too many indirect multi-hop edges (`1,658` vs `264` on $N=144$ `lattice_2d`), proving conditional independence (CMI / Graphical Lasso) is strictly necessary to break the correlation-length horizon.
   - `[OBSERVED]` **H009**: Breaking Griffiths' Second Inequality via an AND-collider breaks `1-|rho|` in `20/20` runs while all 5 proven metrics AND Miller-Madow bias-corrected NVI maintain `0` violations (`100%` pass).
   - `[OBSERVED]` Fixed `dynamic_rewiring` evaluation: sliding-window observers track instantaneous topology (`AUROC = 0.951` vs $G_{\mathrm{final}}$) while long-memory observers recover time-averaged distances (`0.780`).
2. **EXP-002 & EXP-002b — Emergent Dimensionality & Causal-Invariance Failure** (`results/EXP-002/`, `results/EXP-002b/`):
   - `[OBSERVED]` **H010**: Large-$N$ lazy-RW spectral calibration passed cleanly (`1D ring 1024 = 0.995`, `2D torus 1024 = 2.002`, `3D torus 1728 = 3.052`). **0 out of 10** coordinate-free rewriting rules pass strict manifold criteria at $N=1024$.
   - `[OBSERVED]` **Major Causal-Invariance Finding**: Every tested non-confluent rule swings by **`1.5` to `5.7` dimensions** purely from changing the update schedule (`newest_first` vs `random_async` vs `oldest_first` — e.g., `R05`: `0.965` vs `2.052` vs `2.568`; `R07`: `0.949` vs `2.553` vs `6.655`).
   - *Open Fix*: `ctrl_erdos_renyi_1024` silently dropped because $p = 4.5/1023 < \ln(1024)/1024$; must re-run at $\langle k \rangle = 8$ in Session 3.
3. **EXP-003 — Emergent Arrow of Time & Causal Light Cone** (`results/EXP-003/`):
   - `[REPRODUCED]` **H11a/H11b**: Exact `0` bit reversal errors over 200 forward+backward steps, `0` conservation errors, strong Boltzmann coarse entropy growth on `margolus_gas` ($\Delta S_{B4} = +0.445$, $p = 1.5 \times 10^{-11}$ vs equilibrium `+0.002`), $10\times$ slower on `margolus_critters` (`+0.043`) due to emergent droplet cohesion/gliders.
   - `[REFUTED]` **H11c (chaotic Loschmidt breakdown)**: Light-cone bound holds (`0` violations), but at 20% density 1-bit damage stayed sub-chaotic (`4.06%` gas, `0.15%` critters), so 1-bit perturbed Loschmidt echoes still unwound macroscopic entropy.
4. **EXP-004 — Observer-Dependent Reality** (`results/EXP-004/`):
   - `[REPRODUCED]` **H12b**: On the exact same deterministic `margolus_gas`, `Obs_Micro_Exact_2x2` achieves `100.0%` (`0.0002` bits) while `Obs_Coarse_Density_dt2` (`1.29` bits) and `Obs_Subsampled_dt4` (`2.15` bits) see irreducible apparent randomness.
   - `[OBSERVED]` **H12a/H12c**: Properly normalized by target entropy ($1 - \mathrm{CE}/H_{\mathrm{target}}$), $3\times 3$ Kadanoff block coarse-graining improves predictability near criticality (`65.0%` vs `52.5%` at $\beta=0.44$), while a 5-parameter mean-field observer fails for $\beta \le 0.35$ yet ties local accuracy at $\beta=0.65$ (`0.992`).
5. **EXP-005 — Discrete Curvature & Information Flow** (`results/EXP-005/`):
   - `[OBSERVED]` **H13a/H13b**: Plain Forman-Ricci is 100% a degree artifact (`r_part_deg = 0.000`). Exact Ollivier-Ricci retains strong degree-controlled partial correlation with edge MI (`+0.702` `sbm_modular`, `+0.658` `small_world`, `+0.569` `rgg_2d`), TE (`+0.698`), and effective resistance (`-0.908`), surviving degree+triangle control on `sbm_modular` (`+0.472`)—driven by combinatorial 3-/4-cycle path redundancy (fails vs null on `scale_free`). Explicitly NOT equated with gravitational curvature (`[ANALOGY]` only).
6. **EXP-008 — Spontaneous Emergence of Locality (Anti-Circularity Test)** (`results/EXP-008/`):
   - `[OBSERVED]` **H14a** (in-sample caveat) / **`[REFUTED]` H14b**: Starting from 100% permutation-symmetric all-to-all couplings, pure Hebbian MI reinforcement + Sinkhorn capacity breaks symmetry (`Jaccard = 0.661` vs `0.062` random rewiring; spectral gap `1.024 -> 0.221`), **yet FAILS to spontaneously form a sparse extended low-dimensional lattice** (`k_eff = 30.4` vs lattice `3.3`, `diam = 5.07`, incipient fragmentation into `1.87` components).
