# EXP-005 Specification — Discrete Curvature & Local Information Flow (Controlled for Degree & Randomization)

**Pre-registration Timestamp**: 2026-12-23 (written BEFORE running EXP-005)
**Linked Research Questions**: RQ08, RQ15

---

## 1. Research Question

Are discrete graph curvatures—exact **Ollivier-Ricci curvature** $\kappa_{\mathrm{OR}}(u,v)$ and **Forman-Ricci curvature** $F(u,v), F_{\mathrm{aug}}(u,v)$—reliably correlated with local information-theoretic observables (edge mutual information $I(X_u; X_v)$, directed Transfer Entropy $T_{u \to v} + T_{v \to u}$, and random-walk effective resistance $R_{\mathrm{eff}}(u,v)$), and **do these relationships survive controlling for node degree and Maslov-Sneppen degree-preserving randomization**?

*Epistemic boundary*: Even if robust correlations exist on discrete graphs, we explicitly do **not** equate Ollivier-Ricci or Forman-Ricci graph curvature with Einsteinian gravitational curvature without a proven manifold limit (`vanderhoorn2021ollivier`).

---

## 2. Hypotheses & Null Hypotheses

- **H13a (Positive Curvature $\leftrightarrow$ Redundant Parallel Paths $\leftrightarrow$ Higher Edge MI & Lower Effective Resistance)**: Edges with higher Ollivier-Ricci curvature $\kappa_{\mathrm{OR}}(u,v)$ (embedded in dense local triangles/communities) will exhibit significantly higher equilibrium mutual information $I(X_u; X_v)$ and lower random-walk effective resistance $R_{\mathrm{eff}}(u,v)$ than negative-curvature bridge edges (connecting distinct communities or long-range shortcuts).
- **H13b (Degree Confounding Audit)**: Plain Forman-Ricci curvature $F(u,v) = 4 - \deg(u) - \deg(v)$ is algebraically determined by node degrees alone; therefore its correlation with $I(X_u; X_v)$ will largely collapse after controlling for $\deg(u) + \deg(v)$ and will **not** distinguish true geometric/modular graphs from Maslov-Sneppen degree-preserving null graphs. By contrast, Ollivier-Ricci curvature $\kappa_{\mathrm{OR}}$ (sensitive to triangles and 4-cycles beyond degree) will retain statistically significant partial correlation with $I(X_u; X_v)$ and $R_{\mathrm{eff}}(u,v)$ after controlling for degree!
- **H13c (Directed Transfer Entropy vs. Curvature)**: On heterogeneous graphs under Glauber dynamics, test whether lagged Transfer Entropy $T_{u \to v} + T_{v \to u}$ increases or decreases on negative-curvature bottleneck bridges vs positive-curvature triangles (two-sided exploratory test!).
- **H0 (Null)**: Once node degree is controlled (via OLS partial correlation and Maslov-Sneppen degree-preserving randomization), neither $\kappa_{\mathrm{OR}}$ nor $F_{\mathrm{aug}}$ exhibits statistically significant correlation ($|r_{\mathrm{partial}}| < 0.15$ or $p_{\mathrm{Bonf}} \ge 0.001$) with edge MI, Transfer Entropy, or effective resistance.

---

## 3. Experimental Design & Compute Budget

- **Graph Families (5 families, $N=48$, $R=20$ seeds each + 20 Maslov-Sneppen degree-preserving rewired controls each)**:
  1. `rgg_2d`: 2D Random Geometric Graph (positive manifold-like control).
  2. `sbm_modular`: 3-block Stochastic Block Model (16 nodes/block, $p_{\mathrm{in}}=0.30, p_{\mathrm{out}}=0.02$ — stark positive intra-cluster vs negative inter-cluster curvature!).
  3. `small_world`: Watts-Strogatz ($N=48, k=4, p=0.15$).
  4. `scale_free`: Barabási-Albert ($N=48, m=2$).
  5. `rewriting_R05`: EXP-002 `R05_wedge_closure` graph ($N=48$).
- **Exact Curvature Solver**: Exact 1-Wasserstein optimal transport via `scipy.optimize.linprog` (HiGHS) with idleness $\alpha = 0.5$.
- **Compute Budget**: ~100 edges/graph $\times$ 200 graphs $\implies$ fast LP on local neighborhood supports (size $\le 20$); target runtime < 60 seconds on CPU.
