# Established Result & Analytical Corollary: Geodesic Recovery on Tree Ising Models & MI Saturation

**Classification**: `[ESTABLISHED]` textbook identity (Section 1) + `[DERIVED]` elementary asymptotic corollary & finite-sample diagnostic (Sections 2–3).

## Relation to Prior Established Theorems
- **Exact Tree Ising Correlation Identity**: Classical Bethe-lattice / tree Ising identity; see e.g. Evans, Kenyon, Peres & Schulman (2000), *Broadcasting on trees and the Ising model*, Ann. Appl. Probab. 10(2), 410–433 ([DOI: 10.1214/aoap/1019487349](https://doi.org/10.1214/aoap/1019487349)) and Gubser et al. (2017), *p-Adic AdS/CFT*, Commun. Math. Phys. 352, 1019–1059 ([DOI: 10.1007/s00220-016-2813-6](https://doi.org/10.1007/s00220-016-2813-6)) for ultrametric boundary correlations on Bruhat–Tits trees.
- **Information-Theoretic Metrics (VI / NVI)**: Rajski (1961), *A metric space of discrete probability distributions*, Inf. Control 4(4), 371–377 ([DOI: 10.1016/S0019-9958(61)80055-7](https://doi.org/10.1016/S0019-9958(61)80055-7)); Kraskov et al. (2005), *Hierarchical clustering using mutual information*, Europhys. Lett. 70, 278 ([DOI: 10.1209/epl/i2004-10483-y](https://doi.org/10.1209/epl/i2004-10483-y)); Meilă (2007), *Comparing clusterings—an information based distance*, J. Multivar. Anal. 98, 873 ([DOI: 10.1016/j.jmva.2006.11.013](https://doi.org/10.1016/j.jmva.2006.11.013)).

## Agent Provenance
Written in **Session 1** as the analytical baseline for `EXP-001` (and later reused in `EXP-009`/`EXP-009b` to diagnose why bounded `d_NVI` saturates into spurious 100% ultrametricity on Euclidean rings). Section 1 restates the standard tree identity verbatim; Sections 2–3 apply an elementary Taylor expansion of binary entropy to quantify the finite-sample saturation horizon observed in the simulations.

## 1. Exact Tree Ising Identity (`[ESTABLISHED]`)

Let $T = (V, E)$ be any finite tree with zero-field ferromagnetic Ising Hamiltonian:
$$\mathcal{H}(s) = -\sum_{(u,v) \in E} s_u s_v, \qquad s_u \in \{-1, +1\}, \qquad P(s) = \frac{1}{Z} \exp\left(\beta \sum_{(u,v) \in E} s_u s_v\right).$$
Using the identity $\exp(\beta s_u s_v) = \cosh(\beta)\big(1 + s_u s_v \tanh\beta\big)$ and summing over all spins $s \in \{-1,+1\}^{|V|}$, because $T$ has no cycles, the only surviving term in the expectation $\langle s_i s_j \rangle$ is the unique geodesic path $\gamma_{ij}$ connecting $i$ and $j$ of length $d_T(i,j)$:
$$\rho_{ij} = \langle s_i s_j \rangle = (\tanh \beta)^{d_T(i, j)}.$$
Hence, in the infinite-sample limit $T_{\mathrm{obs}} \to \infty$ for any $\beta \in (0, \infty)$:
$$d_{-\log|\rho|}(i, j) = -\ln |\rho_{ij}| = \big(-\ln \tanh \beta\big)\, d_T(i, j).$$
Thus $d_{-\log|\rho|}$ recovers the hidden tree geodesic metric $d_T$ **exact up to a single global scale factor** $c(\beta) = -\ln\tanh\beta > 0$!

## 2. Exact Mutual Information & Variation of Information on Symmetric Binary Spins

For symmetric binary spins ($\langle s_i \rangle = 0$) with correlation $\rho_{ij}$:
- Marginal entropy: $H(X_i) = 1$ bit.
- Joint probabilities: $p_{11} = p_{00} = \frac{1+\rho_{ij}}{4}$, $p_{10} = p_{01} = \frac{1-\rho_{ij}}{4}$.
- Mutual information:
  $$I(X_i; X_j) = 1 - h_2\!\left(\frac{1+\rho_{ij}}{2}\right), \qquad h_2(q) = -q\log_2 q - (1-q)\log_2(1-q).$$
- Variation of Information & Normalized VI:
  $$d_{\mathrm{VI}}(i, j) = 2 h_2\!\left(\frac{1+\rho_{ij}}{2}\right), \qquad d_{\mathrm{NVI}}(i, j) = \frac{2 h_2\big((1+\rho_{ij})/2\big)}{1 + h_2\big((1+\rho_{ij})/2\big)}.$$

**Crucial Geometric Consequence** `[DERIVED]`:
Because $I(X_i; X_j) \approx \frac{1}{2\ln 2} \rho_{ij}^2$ as $\rho_{ij} \to 0$, both $d_{\mathrm{VI}}$ and $d_{\mathrm{NVI}}$ **saturate exponentially fast** toward their upper bounds ($2$ and $1$) as $d_T(i,j)$ increases! Specifically:
$$1 - d_{\mathrm{NVI}}(i, j) \approx \frac{1}{4\ln 2} (\tanh \beta)^{2 d_T(i, j)}.$$
Therefore:
1. $d_{\mathrm{VI}}$ and $d_{\mathrm{NVI}}$ preserve **exact monotonic ordering** (Spearman $\rho_S \to 1$ as $T \to \infty$),
2. **BUT** they severely compress large distances (low Pearson linearity $r$ with $d_G$, and high finite-sample vulnerability once $(\tanh \beta)^{2 d_T} \lesssim 1/T$)!
3. Conversely, $d_{-\log|\rho|}$ restores exact linear proportionality to $d_T(i,j)$ on trees, at the cost of losing guaranteed metricity on general cyclic/noisy graphs!

## 3. Why Geometry Collapses in Both Coupling Extremes (RQ15)

1. **Weak Coupling ($\beta \to 0$)**: Nearest-neighbor correlation $\rho \sim \beta$ falls below the finite-sample estimation noise floor $\sigma_{\hat{\rho}} \sim 1/\sqrt{T_{\mathrm{eff}}}$. Beyond distance $d_{\max} \approx \frac{\ln(1/\sqrt{T_{\mathrm{eff}}})}{\ln \tanh \beta}$, true correlations are drowned in sampling noise.
2. **Strong Coupling ($\beta \gg \beta_c$ on graphs with cycles)**: Below the ferromagnetic critical temperature, finite-time Markov dynamics undergo spontaneous symmetry breaking and freeze into a single magnetized basin ($s_i \approx +1$ or $-1$ globally). Marginal entropy $H(X_i) \to 0$, spin flips become exponentially rare (ergodicity breaking / critical slowing down), and pairwise mutual information collapses—destroying spatial distinguishability!
