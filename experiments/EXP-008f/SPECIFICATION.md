# EXP-008f Specification: Trugenberger 4-Cycle Plaquette Plasticity Across $N \in \{36, 64, 100\}$ (H028)

**Status**: PRE-REGISTERED (Session 7 Active Frontier — Breaking the Small-World / Expander Trilemma on RQ03)  
**Research Questions**: RQ03 (Spontaneous Locality), RQ02 (Dimensionality Scaling), RQ15 (Small-World vs Manifold)  
**Hypothesis Tested**: `H028` (Reinforcing 4-cycle plaquettes via $(P^3)_{ij}$ while suppressing 3-cycles via $(P^2)_{ij}$ under **scale-invariant box-constrained Birkhoff projection** $0 \le W_{ij} \le \mathrm{cap}/4$ drives coordinate-free self-organization away from both clustered $K_4$ cliques and random 4-regular expanders toward a **2D square-plaquette manifold** with $\mathrm{diam}(N) \propto N^\alpha$, $\alpha \ge 0.35$, low clustering $< 0.15$, high 4-cycle density, and $d_S \approx 2$!)

## 1. Motivation & Scale-Invariant Fix
Session 6 (`EXP-008e`) broke the dimerization wall (`birkhoff_box_cap_mi`), yet Role 6's $N$-scaling ($N = 36 \to 64 \to 100$) showed `diam` grew only logarithmically (`6.00 -> 6.12 -> 6.50`) as interlinked $K_4$/$K_5$ cliques, while `pcorr_inhib` formed a triangle-free random 4-regular expander (`diam = 4.27`). Notice that on a 2D square lattice, every edge participates in **0 triangles (`(P^2)_{ij} = 0`) and 2 four-cycles (`(P^3)_{ij} > 0`)** (cf. Trugenberger 2015 quantum graphity / plaquette gravity). Here we test strictly coordinate-free algebraic plaquette plasticity with **scale-invariant L1 shrinkage** $\lambda(N) = 0.28 \cdot \mathrm{cap}/(N-1)$ across $N \in \{36, 64, 100\}$ ($8$ seeds/N).

## 2. Modes ($N \in \{36, 64, 100\}$, `capacity = 0.85`, 40 epochs, Out-of-Sample `n_te = 2000`)
1. `plaquette_4cycle_mild`: $\text{norm}(|\mathrm{pcorr}|) + 0.8\,\text{norm}(P^3) - 0.9\,\text{norm}(P^2)$ + box-Birkhoff ($W_{ij} \le \mathrm{cap}/4$)
2. `plaquette_4cycle_strong`: $\text{norm}(|\mathrm{pcorr}|) + 1.8\,\text{norm}(P^3) - 1.4\,\text{norm}(P^2)$ + box-Birkhoff ($W_{ij} \le \mathrm{cap}/4$)
3. `birkhoff_box_cap_mi`: Session 6 small-world clique baseline (with scale-invariant shrinkage!)
4. `random_4reg_ctrl`: static random 4-regular expander ($\mathrm{diam} \propto \ln N$)
5. `fixed_2d_torus_ref`: static periodic $L \times L$ 2D torus ($L \in \{6, 8, 10\}$, $\mathrm{diam} = 6, 8, 10 \propto N^{0.50}$, `squares_per_edge = 2.0`, `clust = 0.0`)

## 3. Pre-Registered Falsification Criteria
- **Support `H028` (Emergent 2D Plaquette Manifold)** ONLY if `plaquette_4cycle_mild` or `plaquette_4cycle_strong` achieves across $N = 36, 64, 100$:
  1. Connected & sparse: `lcc >= 0.95`, `k_eff in [3.5, 5.5]`, `top1 <= 0.26`, `J >= 0.80`,
  2. Plaquette structure: `avg_clustering_active <= 0.15` AND `squares_per_edge >= 0.80` (vs `~0.1–0.3` on `random_4reg_ctrl`),
  3. **Polynomial diameter growth**: log-log slope $\alpha$ of $\mathrm{diam}(N)$ vs $N$ satisfies **$\alpha \ge 0.35$** (strictly exceeding `random_4reg_ctrl`'s logarithmic slope!) AND `diam(N=100) >= 8.0` AND `oos_ce_gain_bits >= 0.013`.
- **Falsify `H028`** if plaquette reinforcement either disconnects (`lcc < 0.90`), collapses into isolated $K_{4,4}$ / hypercube blocks (`lcc << 1`), or stays small-world ($\alpha < 0.25$, `diam(100) < 7.5`).
