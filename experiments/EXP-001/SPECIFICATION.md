# EXP-001 Specification — Emergent Geometry from Information

**Pre-registration Timestamp**: 2026-12-23 (written BEFORE running simulations or observing results)
**Linked Research Questions**: RQ01, RQ10, RQ14, RQ15
**Epistemic Classification of Target Claims**: `[HYPOTHESIS]`

---

## 1. Research Question

Can an external or internal observer—given **only** binary state histories $\{X_i(t)\}_{i=1..N, t=1..T}$ with zero coordinate information—construct an information-theoretic or statistical distance matrix that:
1. Satisfies the mathematical axioms of a metric (specifically the triangle inequality),
2. Monotonically and quantitatively recovers the hidden interaction graph's geodesic distance $d_G$ and diffusion distance $d_{\mathrm{diff}}$, and
3. Reconstructs the hidden interaction edges and low-dimensional metric embedding better than shuffled-history and randomized-graph null controls?

Equally importantly (RQ15): **Across which topologies, coupling strengths, and sample sizes does this geometric reconstruction fail?**

---

## 2. Hypotheses & Null Hypotheses

- **H1 (Metricity)**: Proven information-theoretic metrics ($d_{\mathrm{VI}}$, $d_{\mathrm{NVI}}$, $d_{\mathrm{JSD\text{-}prof}}$) and Euclidean correlation metrics ($d_{\mathrm{corr}}$, $d_{|\mathrm{corr}|}$) will exhibit zero triangle-inequality violations ($f_{\triangle} = 0$, up to floating-point tolerance $10^{-10}$) across all topologies and seeds, whereas non-metric dissimilarities ($d_{\mathrm{naive}} = 1 - |\rho|$, $d_{\mathrm{TV\text{-}ind}}$, and $d_{-\log I}$) will exhibit strictly positive violation rates ($f_{\triangle} > 0$) on realistic finite-sample graphs.
- **H2 (Geometry Recovery vs. Nulls)**: In an intermediate (paramagnetic, non-frozen) coupling regime $\beta$, observer-computable distances will achieve significantly higher Spearman correlation $\rho_S(D_{\mathrm{obs}}, d_G)$ and edge-recovery AUROC than both shuffled-history and randomized-graph negative controls (Bonferroni-corrected $p < 0.001$), with strongest recovery on sparse geometric/acyclic positive controls (`lattice_2d`, `tree`).
- **H3 (Topology Degradation & Metric–Linearity Tradeoff)**: On non-Euclidean small-diameter graphs (`erdos_renyi`, `regular`, `scale_free`, `small_world`) and `dynamic_rewiring` graphs, global geodesic recovery $\rho_S(D_{\mathrm{obs}}, d_G)$ will be substantially degraded relative to `lattice_2d` and `tree`. Furthermore, logarithmic-decay proxies ($d_{-\log I}$, $d_{-\log |\rho|}$) will show higher linear correlation with $d_G$ on trees/lattices than bounded metrics ($d_{\mathrm{VI}}$, $d_{\mathrm{NVI}}$), even when $d_{-\log I}$ violates the triangle inequality (a direct tradeoff between metricity and geodesic linearity).
- **H4 (Failure Boundaries / Phase Collapse, RQ15)**: Geometric reconstruction will fail in **both** extreme coupling limits: (a) weak coupling ($\beta \to 0$, finite-sample noise floor) and (b) strong coupling ($\beta \gg \beta_c$, ferromagnetic domain locking where spins freeze together and pairwise mutual information collapses or saturates globally).

- **H0 (Null Hypothesis)**: Information-theoretic and correlation-based pairwise distances computed from binary agent state histories provide no statistically significant recovery of hidden graph distances or interaction edges above shuffled-history and randomized-graph null models, or show no consistent dependence on topology or coupling regime.

---

## 3. Mathematical Definitions & Model

### Microscopic Dynamics (Minimal Viable Model)
- $N$ agents with binary states $s_i \in \{-1, +1\}$ (recorded as $X_i = (s_i + 1)/2 \in \{0,1\}$) coupled along an undirected hidden graph $G = (V, E)$ with zero spatial coordinates provided to agents or observer.
- **Primary Dynamics (Asynchronous Glauber / Kinetic Ising sweeps)**: At each Monte Carlo sweep $t$, $N$ random single-spin update proposals occur; spin $i$ is updated to $+1$ with probability:
  $$P(s_i = +1 \mid s_{\mathcal{N}(i)}) = \frac{1}{1 + \exp\left(-2 \beta \sum_{j \in \mathcal{N}(i)} s_j\right)}.$$
  After a burn-in of $T_{\mathrm{burn}} = 200$ sweeps, we record $T$ samples thinned by $k_{\mathrm{thin}}$ sweeps (default $k_{\mathrm{thin}} = 2$, $T = 1500$ recorded states) so temporal autocorrelation is controlled while remaining computationally realistic.
- **Secondary Rule Sensitivity Check (Noisy Majority / Threshold Binary Rule)**: $s_i(t+1) = \mathrm{sign}(\sum_{j \in \mathcal{N}(i)} s_j(t))$ with flip-noise probability $\eta \in (0, 0.5)$ (tie broken uniformly at random). Tests whether conclusions depend on Boltzmann-Ising equilibrium assumptions.

### Candidate Distance Matrices (9 Observer-Computable + 2 Hidden Ground Truths)
See `mathematics/definitions/metric_and_information_distances.md` for full equations:
1. Ground truths (hidden): $d_G$ (shortest path), $d_{\mathrm{diff},\tau=4}$ (lazy random-walk diffusion distance).
2. Information-theoretic: $d_{\mathrm{VI}}$, $d_{\mathrm{NVI}}$, $d_{-\log I}$ ($\delta = 10^{-4}$).
3. Statistical distinguishability: $d_{\mathrm{TV\text{-}ind}} = 1 - 2\,\mathrm{TV}(p_{ij}, p_i \otimes p_j)$, $d_{\mathrm{JSD\text{-}prof}} = \sqrt{\mathrm{JSD}(w_i \| w_j)}$.
4. Correlation-based: $d_{\mathrm{corr}} = \sqrt{2(1-\rho)}$, $d_{|\mathrm{corr}|} = \sqrt{1-\rho^2}$, $d_{\mathrm{naive}} = 1 - |\rho|$, $d_{-\log|\rho|} = -\log(\max(|\rho|, 10^{-4}))$.

---

## 4. Independent Variables

1. **Graph Family (7 families, baseline $N=36$, mean degree $\approx 3.3 - 4.0$)**:
   - `lattice_2d`: $6 \times 6$ 2D grid (open boundary; positive geometric control, exact known 2D coordinates for visual comparison only, never fed to observer).
   - `tree`: Balanced/random tree ($N=36$; analytical Ising control $\rho_{ij} = (\tanh \beta)^{d_T(i,j)}$).
   - `regular`: Random 4-regular graph ($N=36$; matches 2D lattice degree without Euclidean geometry!).
   - `small_world`: Watts-Strogatz ($N=36, k=4, p=0.15$).
   - `scale_free`: Barabási-Albert ($N=36, m=2$).
   - `erdos_renyi`: Connected $G(N, p)$ with $p = 4/(N-1)$.
   - `dynamic_rewiring`: Starts from $6 \times 6$ 2D lattice; every 50 recorded samples performs 2 degree-preserving double-edge swaps (evaluated against initial, final, and time-averaged graph distances).
2. **Coupling Strength $\beta$ (Sensitivity Sweep)**: $\beta \in \{0.05, 0.15, 0.25, 0.35, 0.44, 0.65, 1.00\}$ (default baseline $\beta = 0.30$ in paramagnetic regime below 2D Ising $\beta_c \approx 0.4407$, avoiding global freezing on degree-4 graphs while giving strong local signal).
3. **Sample Size $T$ (Sensitivity Sweep)**: $T \in \{150, 500, 1500, 4000\}$ (default $T = 1500$).
4. **System Size $N$ (Scaling Sweep)**: $N \in \{16, 36, 64\}$ (for `lattice_2d`, `tree`, `regular`, `erdos_renyi`, `scale_free`).

---

## 5. Dependent Variables

1. **Metric Axiom Audit**: Triangle inequality violation fraction $f_{\triangle}$ and max relative excess $\Delta_{\triangle}$ over all $N(N-1)(N-2)$ triples; symmetry error; non-negativity error.
2. **Geodesic Geometry Recovery**: Spearman rank correlation $\rho_S(D_{\mathrm{obs}}, d_G)$ and Pearson correlation $r(D_{\mathrm{obs}}, d_G)$ over all $\binom{N}{2}$ unordered node pairs.
3. **Diffusion Geometry Recovery**: Spearman correlation $\rho_S(D_{\mathrm{obs}}, d_{\mathrm{diff}})$.
4. **Interaction Graph Recovery**: Edge AUROC, Average Precision (AUPRC), Top-$|E|$ edge F1 score, plus Chow-Liu MST edge F1.
5. **MDS Reconstruction Fidelity**: 2D and 3D classical MDS Kruskal normalized Stress-1 against $D_{\mathrm{obs}}$ and correlation between MDS Euclidean distances and $d_G$.

---

## 6. Control Conditions

1. **Positive Controls**: `lattice_2d` (known 2D Euclidean grid) and `tree` (exact analytical correlation-distance identity $\rho_{ij} = (\tanh \beta)^{d_T(i,j)}$).
2. **Degree-Matched Non-Geometric Control**: `regular` (4-regular random graph vs. `lattice_2d`).
3. **Negative Control 1 (`shuffled_histories`)**: Independent random temporal permutation of each agent's state series $X_i(t)$ (preserves exact marginals $H(X_i)$, destroys all true inter-agent couplings).
4. **Negative Control 2 (`randomized_graph`)**: Compare observer distances against a random degree-matched / ER graph $G_{\mathrm{null}}$ with same $N$ and $|E|$.

---

## 7. Falsification Criteria

- **Falsify H1** if any theoretically proven metric ($d_{\mathrm{VI}}$, $d_{\mathrm{NVI}}$, $d_{\mathrm{JSD\text{-}prof}}$, $d_{\mathrm{corr}}$, $d_{|\mathrm{corr}|}$) shows $f_{\triangle} > 0$ beyond floating-point tolerance $10^{-10}$, OR if non-metric controls ($d_{\mathrm{naive}}$, $d_{\mathrm{TV\text{-}ind}}$) consistently achieve $f_{\triangle} = 0$.
- **Falsify H2** if observer metrics fail to exceed `shuffled_histories` and `randomized_graph` controls by a statistically significant margin ($p \ge 0.001$ after Bonferroni correction across families/metrics) on positive controls (`lattice_2d`, `tree`) at baseline $\beta = 0.30, T = 1500$.
- **Falsify H3** if non-Euclidean graphs (`erdos_renyi`, `scale_free`, `regular`) match or exceed `lattice_2d` and `tree` in global geodesic recovery $\rho_S(D_{\mathrm{obs}}, d_G)$.
- **Falsify H4** if geometric recovery $\rho_S(D_{\mathrm{obs}}, d_G)$ remains high ($> 0.7$) across both $\beta = 0.05$ and $\beta = 1.00$ without collapsing.

---

## 8. Statistical Analysis Plan & Compute Budget

- **Replicates**: $R = 30$ independent random seeds per graph family in the main comparison ($7 \times 30 = 210$ primary runs + 210 shuffled controls + 210 randomized-graph comparisons).
- **Sensitivity Sweeps**: $R = 10$ seeds per grid point for $\beta$-sweep (7 values $\times$ 4 topologies), $T$-sweep (4 values $\times$ 4 topologies), $N$-sweep (3 sizes $\times$ 5 topologies), and noisy-majority rule check (4 topologies $\times$ 10 seeds).
- **Uncertainty**: Report mean, SD, median, IQR, and 95% bootstrap confidence intervals (2,000 resamples); Wilcoxon/Mann-Whitney U tests with Bonferroni correction for null comparisons.
- **Compute Budget**: Numba-accelerated Glauber sweeps + vectorized pairwise histograms/correlations on CPU; target wall time < 3 minutes, RAM < 1 GB, storage < 50 MB.
