# EXP-002 Specification — Emergent Dimensionality in Coordinate-Free Graph Rewriting

**Pre-registration Timestamp**: 2026-12-23 (written BEFORE running EXP-002 simulations)
**Linked Research Questions**: RQ02, RQ09, RQ15
**Epistemic Classification of Target Claims**: `[HYPOTHESIS]`

---

## 1. Research Question

Can a stable, scale-invariant spatial dimensionality emerge from purely local, coordinate-free graph rewriting rules—without predefined coordinates or a hand-chosen target dimension? Furthermore, do independent intrinsic dimension estimators (volume-growth $d_V$, spectral dimension $d_S$, and box-covering $d_B$) agree on generated graphs, and what is the **entire** distribution of outcomes across diverse rules, initial conditions, and system sizes?

---

## 2. Hypotheses & Null Hypotheses

- **H5a (Calibration on Positive Controls)**: On finite Euclidean lattices ($d=1, 2, 3$) of size $N \approx 180$–$343$, spectral dimension $d_S(t)$ and volume-growth dimension $d_V(r)$ will recover the known continuum dimension within finite-size boundary bias (systematic downward bias at small $N$ due to open boundaries/finite diameter), while binary trees and Erdős–Rényi graphs will be clearly separated by superior exponential vs. power-law volume fits ($\Delta R^2_{\mathrm{exp-pow}} > 0$).
- **H5b (Scarcity of Manifold-Like Plateaus)**: Across 10 diverse coordinate-free local rewriting rules, generic rules will predominantly yield either 1D chains ($d \approx 1$), exponential/tree-like/hyperbolic growth (no finite volume-growth dimension), or fractal/anomalous scaling where $d_V \neq d_S$ (Alexander-Orbach / fractal discrepancy); stable integer manifold-like plateaus with $d_V \approx d_S \ge 2$ will be rare and sensitive to rule structure and update order.
- **H5c (No Spontaneous Preference for $d=3$)**: The unbiased distribution of estimated dimensions across the rule ensemble will show no preferential concentration around $d = 3$.

- **H0 (Null Hypothesis)**: All tested local graph rewriting rules converge to well-defined, estimator-consistent integer spatial dimensions ($|d_V - d_S| < 0.25$) independent of initial condition, observation scale, and update ordering.

---

## 3. Mathematical Definitions

1. **Volume-Growth Dimension $d_V(r)$**:
   For average geodesic ball cardinality $\bar{V}(r) = \frac{1}{N}\sum_{u \in V} |\{v \in V : d_G(u, v) \le r\}|$:
   - Local log-derivative: $d_V(r) = \frac{\ln \bar{V}(r+1) - \ln \bar{V}(r)}{\ln(r+1) - \ln r}$ for $r \ge 1$.
   - Windowed estimate $\hat{d}_V$: OLS slope of $\ln \bar{V}(r)$ vs. $\ln r$ across the intermediate scaling regime $r \in [1, r_{\mathrm{hi}}]$ where $\bar{V}(r) \le 0.5 N$ (avoids boundary saturation at $r \sim \mathrm{diam}(G)$).
   - **Power-law vs. Exponential diagnostic**: Compare $R^2_{\mathrm{pow}}$ (fit $\ln \bar{V}(r) = a + d \ln r$) against $R^2_{\mathrm{exp}}$ (fit $\ln \bar{V}(r) = a + \alpha r$). If $R^2_{\mathrm{exp}} > R^2_{\mathrm{pow}} + 0.02$ and $\hat{d}_V$ grows with $N$, the graph exhibits exponential (non-Euclidean / tree-like / hyperbolic) growth rather than finite polynomial dimension!
2. **Spectral Dimension $d_S(t)$**:
   Let $L_{\mathrm{norm}} = I - D^{-1/2} A D^{-1/2}$ be the normalized graph Laplacian with eigenvalues $0 = \lambda_1 \le \lambda_2 \le \dots \le \lambda_N \le 2$.
   - Exact heat-kernel return probability: $P(t) = \frac{1}{N} \sum_{k=1}^N e^{-t \lambda_k}$.
   - Scale-dependent spectral dimension:
     $$d_S(t) = -2 \frac{d \ln P(t)}{d \ln t} = 2 t \frac{\sum_{k=1}^N \lambda_k e^{-t \lambda_k}}{\sum_{k=1}^N e^{-t \lambda_k}}.$$
   - Cross-check with discrete lazy random-walk return probability $P_{\mathrm{rw}}(t) = \frac{1}{N} \mathrm{Tr}(P_{\mathrm{lazy}}^t)$ where $P_{\mathrm{lazy}} = \frac{1}{2}(I + D^{-1}A)$.
   - Summary $\hat{d}_S$: median and plateau width/SD of $d_S(t)$ over the intermediate diffusive window where $0.05 \le (P(t) - 1/N)/(1 - 1/N) \le 0.60$ (avoiding both UV lattice discreteness $t \to 0$ and IR finite-size zero-mode saturation $P(t) \to 1/N$).
3. **Greedy Box-Covering Dimension $d_B$**:
   Minimum box count $N_B(\ell_B)$ covering $V$ with boxes of diameter $< \ell_B$ for $\ell_B \in \{2, 3, \dots, \min(10, \mathrm{diam})\}$, $\hat{d}_B = -\text{slope}(\ln N_B(\ell_B) \text{ vs } \ln \ell_B)$.

---

## 4. Independent Variables

1. **Rewriting Rules (10 coordinate-free local rules)**: `R01_edge_subdiv`, `R02_edge_diamond`, `R03_edge_tri_split`, `R04_edge_fork`, `R05_wedge_closure`, `R06_wedge_mesh`, `R07_tri_barycentric`, `R08_tri_extrude`, `R09_local_triad_attach`, `R10_local_2hop_chord`.
2. **Initial Seed Graphs (3)**: `K3` (triangle), `C4` (4-cycle), `K4` (tetrahedron). (For triangle-based rules on `C4`, include one diagonal or record null-application/halting honestly!)
3. **Target Sizes ($N$)**: $N \in \{80, 180, 320\}$ (rules stop once $|V| \ge N_{\mathrm{target}}$ or after step cap).
4. **Random Seeds**: $R = 15$ independent seeds per (rule, initial condition) at baseline $N = 180$, plus size-scaling runs across $N \in \{80, 180, 320\}$ ($R = 5$ seeds).
5. **Positive & Non-Euclidean Calibration Controls**: 1D ring ($N=180$), 2D periodic torus ($14 \times 14 = 196$) & 2D open grid ($14 \times 14 = 196$), 3D periodic torus ($6^3 = 216$) & 3D open grid ($6^3 = 216$), binary tree ($N=191$), connected ER random graph ($N=180, \langle k \rangle \approx 4$).

---

## 5. Falsification Criteria & Statistical Plan

- **Falsify H5a** if positive controls fail to rank $d(\text{1D}) < d(\text{2D}) < d(\text{3D})$ on both $\hat{d}_S$ and $\hat{d}_V$, or if periodic tori deviate by $> 0.35$ from their true integer dimension in $\hat{d}_S$.
- **Falsify H5b** if $> 50\%$ of tested rules exhibit stable manifold-like scaling ($|d_V - d_S| < 0.25$, $R^2_{\mathrm{pow}} > R^2_{\mathrm{exp}}$, and spectral plateau SD $< 0.20$) across initial conditions and sizes.
- **Falsify H5c** if the empirical distribution of $\hat{d}_S$ or $\hat{d}_V$ clusters preferentially around $3.0 \pm 0.3$.
- **Compute Budget**: CPU only, exact `eigh` on $N \le 350$ takes < 15 ms per graph; full sweep < 90 seconds, RAM < 500 MB.
