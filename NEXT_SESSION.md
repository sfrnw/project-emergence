# Executable Continuation Plan — Session 2

Follow `AGENTS.md` startup checklist (`AGENTS.md` -> `RESEARCH_STATE.md` -> `NEXT_SESSION.md` -> `reports/negative_results/adversarial_review_session1.md`).

## Priority 1: EXP-001b — Resolving Role 6 Confounders (H006, H007, H008, H009)
1. **Wolff Cluster Sampler**: Implement Swendsen-Wang / Wolff single-cluster Ising updates in `simulations/information_geometry/agent_network.py` and compute exact integrated autocorrelation time $\tau_{\mathrm{int}}$ and $T_{\mathrm{eff}}$ for every run to eliminate Glauber MCMC non-ergodicity confounding at $\beta \ge \beta_c$.
2. **Matched Reduced-Temperature / $\rho_{\mathrm{nn}}$ Comparison**: Re-run cross-topology comparison at matched nearest-neighbor correlation $\bar{\rho}_{\mathrm{nn}} \in \{0.25, 0.50, 0.75\}$ and regress $\rho_S(D_{\mathrm{obs}}, d_G)$ against $\mathrm{diam}(G)/\xi$ (testing H007).
3. **Local-Edge Geodesic Stitching vs. Direct Pairwise Distances**: Compare shortest-path distance on an observer-inferred local MI / conditional-MI graph against direct `d_NVI` across $N \in \{16, 36, 64, 144, 256\}$ (testing H008).
4. **Degree-Conditioned Null & Non-Ising Collider Dynamics**: Add degree/entropy-stratified null for `d_VI`, audit Miller-Madow bias correction for triangle-inequality preservation, and test a local noisy-XOR/collider binary rule violating Griffiths' inequality (testing H009).
5. **Fix `dynamic_rewiring` evaluation**: Report recovery separately against $G_{\mathrm{init}}$, $G_{\mathrm{final}}$, $D_{\mathrm{mean}}$, and windowed sliding histories.

## Priority 2: EXP-002b — Large-N Recalibration & Manifold Discrimination (H010)
1. Scale positive controls (1D ring, 2D torus $32^2$, 3D torus $10^3$–$12^3$, binary tree, ER random graph) and rewriting rules to $N \in \{512, 1024, 2048\}$ using sparse Lanczos / stochastic Hutchinson trace for $P(t)$ and BFS-sampled geodesic volumes.
2. Replace the rejected `is_exponential_growth` and `manifold_like` heuristics with:
   - Asymptotic diameter scaling $\mathrm{diam}(N)$ vs $\ln N$ (small-world/exponential) vs $N^{1/d_H}$ (polynomial),
   - Re-run the now-fixed `box_covering_dimension`,
   - Vertex-link homogeneity & local degree variance (distinguishing manifolds from Berker-Ostlund fractals `R02` and Random Apollonian Networks `R07`),
   - Update-order invariance test (random asynchronous vs BFS-parallel vs oldest-first rewriting).

## Priority 3: Pre-Register & Implement EXP-003 (Emergent Arrow of Time, H011)
1. Write `experiments/EXP-003/SPECIFICATION.md` before running code.
2. Implement an explicitly bijective 2D Margolus block cellular automaton (Critters / BBM / Q2R) in `simulations/cellular_automata/`.
3. Write automated bit-for-bit forward-then-backward reversibility unit tests (`pytest`).
4. Measure fine-grained state invariance, coarse-grained spatial block entropy, subsystem mutual information, sensitivity to 1-bit perturbation (Lyapunov-like spreading / effective causal speed limit), and low-entropy vs equilibrium initial states across 30 seeds.

## Commands to Verify Baseline Before Starting Session 2
```powershell
Set-Location project-emergence
.\.venv\Scripts\python.exe -m pytest -v tests
.\.venv\Scripts\streamlit.exe run dashboard\app.py --server.address localhost
```
