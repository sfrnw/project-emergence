# EXP-008g Specification: Breaking the $K_{k+1}$-Clique Gas with Coordinate-Free Spectral Connectivity Gradients (`H031`, Long-Epoch `ep = 120`)

**Experiment ID**: `EXP-008g`  
**Linked Hypothesis**: `H031` (Stage 3 `LOCALITY` — Escaping the 4-Corner Locality Plasticity Quadrillema)  
**Pre-Registration Date**: 2026-12-23 (Session 8)

---

## 1. Scientific Question
Session 7 (`EXP-008f` + Role 6 long-epoch audit) established the **4-Corner Locality Plasticity Quadrillema**:
1. Unconstrained Hebbian / finite-order Rényi $H_\alpha$ $\to$ disconnected **$K_2$ dimer gas** (`EXP-008c/d/e`),
2. $\ell_\infty$ box-capped Hebbian MI ($W_{ij} \le \mathrm{cap}/k$) $\to$ transient apparent spatial growth at `ep = 40`, followed by shattering into a disconnected **$K_{k+1}$ clique gas** by `ep = 120` ($k=4 \implies 17.7$ detached $K_5$ cliques, `lcc = 0.237`, $\lambda_2 \to 0.0006$),
3. Triangle-free 4-cycle plaquette reinforcement $\to$ disconnected **bipartite $K_{a,b}$ cubes** (`EXP-008f`),
4. Box-capped `pcorr` / 2-hop inhibition $\to$ connected **random 4-regular small-world expander** (`EXP-008e`, $\mathrm{diam} \propto \ln N$).

Can adding a **strictly coordinate-free, permutation-equivariant global spectral connectivity restoring force** — specifically the exact Fréchet derivative of algebraic connectivity $\frac{\partial \lambda_2(L_W)}{\partial W_{ij}} = (v_2(i) - v_2(j))^2$ (Fiedler gradient) or the effective-resistance gradient $R_{\mathrm{eff}}(i, j) = (e_i - e_j)^T L_W^+ (e_i - e_j)$ — break the $K_5$-clique gas at converged long epochs (`ep = 120`), AND does it stabilize an **extended manifold** ($\alpha_{\mathrm{diam}} \ge 0.40$) or collapse into a **small-world expander** ($\alpha_{\mathrm{diam}} \le 0.30$)?

## 2. Experimental Design (Mandatory `ep = 120` Convergence Protocol)
- **System sizes**: $N \in \{36, 64, 100\}$ ($6\times 6$, $8\times 8$, $10\times 10$ reference tori).
- **Seeds**: `6` independent seeds per `(mode, N)` (`108` total long-epoch trials).
- **Plasticity horizon**: `n_epochs = 120` (recording checkpoints at `ep = 40, 80, 120` to expose any coarsening instability transparently!).
- **Capacity & scale-invariant shrinkage**: `capacity = 0.85`, `max_edge_frac = 0.25` ($k = 4$), $\lambda_{\mathrm{shrink}}(N) = 0.28\,\mathrm{cap}/(N-1)$.
- **Modes (all 100% coordinate-free & permutation-equivariant, verified by unit test)**:
  1. `birkhoff_box_cap_mi_ep120`: Baseline box-capped MI without spectral restoring force (expected to reproduce Role 6's $K_5$-clique detachment at `ep = 120`).
  2. `adaptive_fiedler_mi`: Box-capped MI + **thresholded Fiedler barrier** $\gamma_F(W) \cdot \widehat{(v_2(i)-v_2(j))^2}$, where $\gamma_F(W) = 0.45 \cdot \max(0, 1 - \lambda_2(L_W) / \lambda_{\mathrm{target}}(N))$ with $\lambda_{\mathrm{target}}(N) = 1.6 \cdot \mathrm{cap} / N$ (matched to 2D torus $\lambda_2 \propto 1/N$ scaling! Turns OFF once minimal global connectivity holds, minimizing artificial long-range shortcuts).
  3. `const_fiedler_mi`: Box-capped MI + constant Fiedler gradient ($0.25 \cdot \widehat{(v_2(i)-v_2(j))^2}$) every epoch.
  4. `kirchhoff_reff_mi`: Box-capped MI + adaptive effective-resistance gradient ($0.35 \cdot \max(0, 1 - \lambda_2(L_W) / \lambda_{\mathrm{target}}(N)) \cdot \widehat{R_{\mathrm{eff}}(i,j)}$).
  5. `random_4reg_ctrl`: Fixed 4-regular random expander control.
  6. `fixed_2d_torus_ref`: Fixed 2D periodic square torus reference.

## 3. Pre-Registered Observables & Decision Criteria (`ep = 120`)
- **Primary observables**: `lcc_fraction_active`, `n_components_active`, `weighted_spectral_gap` ($\lambda_2(L_W)$), `n_k5_cliques` (exact count of maximal cliques of size $\ge 5$), `frac_nodes_in_k5`, `avg_clustering_active`, `lcc_diameter_active`, `lcc_aspl_active`, `diam_exponent_alpha`, `aspl_exponent`, `spectral_dim_mid` (Laplacian heat-kernel $d_S(t)$), `oos_ce_gain_bits`, `oos_mi_locality_ratio`, `active_edge_jaccard`.
- **Confirmation criteria for `H031` (Genuine Extended Manifold Escape)**:
  At **`ep = 120`** across all $N \in \{36, 64, 100\}$, at least one coordinate-free spectral mode achieves simultaneously:
  1. Global connectivity preserved: `lcc_fraction_active >= 0.98` and $\lambda_2(L_W) \ge 0.005$,
  2. Non-clique structure: `frac_nodes_in_k5 < 0.25` and `avg_clustering_active < 0.55`,
  3. Genuine predictive locality: `oos_ce_gain_bits >= +0.015` bits,
  4. Extended spatial scaling: `diam_exponent_alpha >= 0.40` (strictly exceeding `random_4reg_ctrl`).
- **Falsification / 5th-Corner No-Go Outcome**:
  If every global spectral restoring force either (a) still leaves a weakly bridged necklace/gas of $K_5$ cliques (`frac_nodes_in_k5 >= 0.50` or `avg_clustering_active >= 0.65`) or (b) shortcuts antipodal Fiedler poles into a small-world expander (`diam_exponent_alpha <= 0.30`), then `H031` is **`[REFUTED]`** and the Quadrillema sharpens into a **5-Corner Locality Plasticity No-Go** (local mutual information + global spectral connectivity cannot synthesize a low-dimensional manifold without an explicit topological-genus or local-plaquette metric constraint).

## Session 8 execution note (before this run)

Use the original six seeds (0 through 5) and coefficients above. The interrupted draft runner instead used four seeds and different gains and target. No EXP-008g results were present at restart. Primary decisions use arithmetic seed means per size, active threshold 0.08, the unnormalized weighted gap, and log-log OLS on the three registered sizes only. A missing required statistic cannot pass. Report individual trials, seed ranges, and size 144 as a separate stress test excluded from fits. Record endpoint sensitivity at 0.04 and 0.12. Archive checkpoint weights. The adaptive terms are imposed global priors. Near degeneracies use a projector averaged over the spectral cluster within 1e-4, excluding the constant mode. Resistance uses an eigenvalue floor of 1e-4. Neither approximation is an exact derivative in general. Epoch 120 is a fixed horizon. A failed gate does not imply a universal obstruction.
