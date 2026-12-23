# EXP-009 Specification: Hierarchical / $p$-Adic Bruhat–Tits Ultrametric Information Geometry & Bulk Reconstruction (RQ07)

**Status**: PRE-REGISTERED (Session 5 Novel Frontier — First Direct Investigation of RQ07)  
**Research Questions**: RQ07 (Hierarchical / $p$-adic / Hyperbolic Geometry), RQ01 (Information Geometry), RQ10 (Observer-Computable Invariants)  
**Hypothesis Tested**: `H023` (Observing ONLY boundary leaves of a $p$-adic Bruhat–Tits tree spin system induces an approximately **ultrametric, Gromov $\delta$-hyperbolic** observer information metric from which an internal observer can reconstruct the hidden bulk hierarchy via Neighbor-Joining/UPGMA—sharply separated from Euclidean 1D/2D boundary geometries!)

## 1. Scientific Motivation & Epistemic Discipline
In $p$-adic AdS/CFT (Gubser et al. 2017; Heydeman et al. 2018), the bulk spacetime is a regular Bruhat–Tits tree $T_p$ whose boundary is the ultrametric space $\mathbb{Q}_p$. Here we test the strictly classical statistical-physics counterpart (labeled **`[OBSERVED]` / `[ANALOGY]`**, never equating it to quantum gravity!):
- A spin system (Ising model with coupling $\beta$) lives on the full bulk graph $G_{\mathrm{bulk}}$, but the **boundary observer** sees ONLY the $N_{\partial}$ boundary leaf spins (for $p$-adic trees $T_{p,h}$: the $p^h$ leaves; for Euclidean controls: the perimeter of a 2D square lattice or nodes of a 1D ring / random regular graph).
- On a tree, exact correlation between boundary leaves $x, y$ satisfies $\rho(x, y) = \tanh(\beta)^{d_{\mathrm{tree}}(x, y)} = \tanh(\beta)^{2\ell(x,y)}$ where $\ell(x,y)$ is the height of their lowest common ancestor—making $-\ln|\rho(x,y)|$ an **exact ultrametric** with Gromov $\delta = 0$! Do finite-sample observer metrics (`d_NVI`, `d_VI`, `d_neglog_corr`, `d_JSD_prof`) preserve this ultrametric $\delta$-hyperbolic signature and enable exact bulk tree reconstruction?

## 2. Systems & Controls ($10$ seeds each, $N$-scaled Wolff sampling at $\beta = 0.55$)
1. `padic_tree_p2_h5` ($p = 2, h = 5 \implies N_{\partial} = 32$ leaves, $63$ bulk nodes)
2. `padic_tree_p2_h6` ($p = 2, h = 6 \implies N_{\partial} = 64$ leaves, $127$ bulk nodes)
3. `padic_tree_p3_h3` ($p = 3, h = 3 \implies N_{\partial} = 27$ leaves, $40$ bulk nodes)
4. `padic_tree_p3_h4` ($p = 3, h = 4 \implies N_{\partial} = 81$ leaves, $121$ bulk nodes)
5. `ctrl_1d_ring_32` (Euclidean 1D ring, $N = 32$, $\beta = 0.55$)
6. `ctrl_2d_grid_boundary_32` (perimeter $N_{\partial} = 32$ of a $9 \times 9$ 2D Ising bulk lattice at $\beta = 0.38$)
7. `ctrl_random_regular_32` ($3$-regular non-hierarchical expander, $N = 32$, $\beta = 0.30$)

## 3. Observables
1. **Exact 4-Point Gromov $\delta$-Hyperbolicity** ($\delta_{\mathrm{rel}} = 2\delta_{\max} / \mathrm{diam}$ and mean $\bar{\delta}_{\mathrm{rel}}$ over sampled 4-tuples; exact tree = `0.000`, Euclidean circle/grid $\gg 0.25$).
2. **Ultrametricity Score**: Exact strong-triangle relative violation $\max (d(x,z) - \max(d(x,y), d(y,z))) / \max(d(x,y), d(y,z))$ and fraction of boundary triples within $10\%$ of ultrametricity.
3. **Bulk Hierarchy Reconstruction from Boundary Spins Only**: Apply UPGMA (`scipy.cluster.hierarchy.linkage(..., method="average")`) to observer boundary distance matrix (`d_NVI`, `d_neglog_corr`) and compute **cophenetic Spearman & Pearson correlation** against true bulk lowest-common-ancestor distances $d_{\mathrm{tree}}(x, y)$ + **exact clade / split recovery F1**!

## 4. Pre-Registered Falsification Criteria
- **Support `H023` (`[OBSERVED]` / `[ANALOGY]`)** if on all four $p$-adic trees:
  1. Boundary observer metrics (`d_NVI`, `d_neglog_corr`) achieve **Gromov $\bar{\delta}_{\mathrm{rel}} \le 0.08$** (at least $3\times$ more hyperbolic than `ctrl_1d_ring_32` and `ctrl_2d_grid_boundary_32`),
  2. Ultrametricity within $10\%$ holds on **$\ge 85\%$** of boundary triples (vs $< 35\%$ on Euclidean controls), AND
  3. UPGMA bulk tree reconstruction purely from boundary spins achieves **cophenetic $\rho_S \ge 0.90$** and **true clade F1 $\ge 0.85$** on `p=2, h=5` and `p=3, h=3`!
