# EXP-008e Specification: Box-Constrained Birkhoff Projection ($W_{ij} \le \mathrm{cap}/4$) & Rényi-2 Collision Homeostasis (H026)

**Status**: PRE-REGISTERED (Session 6 Active Frontier — Closing the Bimodal Dimer Loophole on RQ03)  
**Research Questions**: RQ03 (Spontaneous Locality), RQ15 (Dimer vs Expander vs Manifold Obstructions)  
**Hypothesis Tested**: `H026` (Closing `EXP-008d`'s bimodal dimer loophole via coordinate-free **box-constrained doubly-stochastic Birkhoff projection** $0 \le W_{ij} \le \mathrm{cap}/4$ or **Rényi-2 collision homeostasis** $1/\sum_j p_{ij}^2 = 4.0$ yields a globally connected, sparse, stable, out-of-sample predictive graph — and cleanly distinguishes **extended geometric manifold (`diam >= 6`)** from **random 4-regular small-world expander (`diam <= 4.7`)**!)

## 1. Mathematical Mechanism (100% Coordinate-Free)
1. **Box-Constrained Birkhoff Projection (`birkhoff_box_cap_mi`, `birkhoff_box_cap_pcorr`, `birkhoff_box_cap_pcorr_inhib`)**:
   - Every edge weight is strictly bounded by $0 \le W_{ij} \le u_{\max} = \mathrm{cap} / 4$ with $\sum_j W_{ij} = \mathrm{cap}$ and $W = W^T, W_{ii} = 0$, enforced via iterative symmetric capped-Sinkhorn projection (`W = np.minimum(W, u_max)` alternated with row/column capacity scaling).
   - **Mathematically impossible** to form a 1-partner dimer ($W_{ij}$ can carry at most $25\%$ of a node's capacity, forcing every node to recruit at least **4 distinct active neighbors**!).
2. **Rényi-2 Collision Homeostasis (`renyi2_homeo_pcorr`)**:
   - Solves per-row inverse temperature $\tau_i$ so the exact Rényi-2 collision effective degree $k_2(i) = 1 / \sum_j p_{ij}^2 = 4.0$, mathematically forcing $\max_j p_{ij} \le 0.50$ (closing the `70%`-dimer loophole!).

## 2. Modes ($N = 36$, `capacity = 0.85`, 15 seeds, 35 epochs, High-Precision OOS `n_te = 3000` frames)
1. `birkhoff_box_cap_mi`
2. `birkhoff_box_cap_pcorr`
3. `birkhoff_box_cap_pcorr_inhib` (with 2-hop $P^2$ triangle suppression)
4. `renyi2_homeo_pcorr`
5. `random_4reg_ctrl` (static random 4-regular expander benchmark)
6. `fixed_2d_torus_ref` (static periodic $6 \times 6$ 2D torus benchmark, `diam = 6.0`, `clust = 0.0`)
7. `fixed_uniform_ctrl` (static all-to-all control)

## 3. Pre-Registered Falsification Criteria
- **Benchmark gate**: With `n_te = 3000` frames, `fixed_2d_torus_ref` MUST achieve $\ge 14/15$ pass on `CE_gain >= 0.013` bits.
- **Support `H026a` (Connected Sparse Locality)**: Any coordinate-free rule achieves across $\ge 80\%$ of seeds: `lcc >= 0.95`, `k_eff in [3.5, 5.5]`, `top1_share <= 0.30` (zero dimers!), `active_edge_jaccard >= 0.70`, `oos_mi_ratio >= 8.0`, AND `oos_ce_gain_bits >= 0.013` (matching/beating `random_4reg_ctrl`!).
- **Support `H026b` (Extended Manifold vs Expander)**: Additionally achieves `lcc_diameter_active >= 6.0` (matching `fixed_2d_torus_ref`, vs `random_4reg_ctrl` `diam ~ 4.67`). If `H026a` passes while `diam <= 4.8`, we record a **critical structural discovery**: forbidding dimers cures fragmentation, yielding a **small-world expander** rather than a low-dimensional geometric manifold!
