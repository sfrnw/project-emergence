# Mathematical Definitions: Candidate Distance Functions & Metric Axioms

Status: `[ESTABLISHED]` (standard theorems) and `[DERIVED]` (explicit formulations for binary agent trajectories $X_i \in \{0,1\}^T$).

## 1. Metric Axioms

Given a finite set of agents $V = \{1, \dots, N\}$ and a matrix $D \in \mathbb{R}^{N \times N}$:
1. **Non-negativity**: $D_{ij} \ge 0$ for all $i, j$.
2. **Identity of indiscernibles**: $D_{ij} = 0 \iff i = j$ (for random variables with distinct states, pseudometric allows $D_{ij}=0$ when $X_i = f(X_j)$ deterministically).
3. **Symmetry**: $D_{ij} = D_{ji}$ for all $i, j$.
4. **Triangle inequality**: $D_{ik} \le D_{ij} + D_{jk}$ for all $i, j, k$.

We quantify empirical triangle-inequality violations over all ordered triples $(i, j, k)$ with $i \neq j \neq k \neq i$ by:
- **Violation fraction**: $f_{\triangle} = \frac{1}{N(N-1)(N-2)} \sum_{i \neq j \neq k} \mathbf{1}[D_{ik} > D_{ij} + D_{jk} + \epsilon]$, with tolerance $\epsilon = 10^{-10}$.
- **Maximum relative excess**: $\Delta_{\triangle} = \max_{i,j,k} \frac{\max(0, D_{ik} - D_{ij} - D_{jk})}{\max(D_{ik}, \epsilon)}$.

## 2. Candidate Distance Families in EXP-001

Let $X_i(t) \in \{0, 1\}$ for $t = 1, \dots, T$. Empirical joint distribution $\hat{p}_{ij}(a,b) = \frac{1}{T}\sum_{t=1}^T \mathbf{1}[X_i(t)=a, X_j(t)=b]$ (with optional Laplace/Miller-Madow correction), marginals $\hat{p}_i(a), \hat{p}_j(b)$.

### A. Ground-Truth Graph Distances (Hidden from Observer)
1. **Shortest-path (geodesic) distance**: $d_G(i,j)$ = minimum edge count between $i$ and $j$ in $G$ ($\infty$ if disconnected). Strictly a metric on connected components `[ESTABLISHED]`.
2. **Graph Diffusion Distance** (at diffusion scale $\tau$): Using lazy random-walk matrix $P = \frac{1}{2}(I + D_{\deg}^{-1} A)$ with stationary distribution $\pi_k = \deg(k)/(2|E|)$,
   $$d_{\mathrm{diff},\tau}(i,j) = \sqrt{\sum_{k=1}^N \frac{(P^\tau_{ik} - P^\tau_{jk})^2}{\pi_k}}.$$
   Strictly a Euclidean metric on connected graphs `[ESTABLISHED]`.

### B. Observer-Computable Information-Theoretic Distances (From State Histories Alone)
1. **Variation of Information (VI)**:
   $$d_{\mathrm{VI}}(i,j) = H(X_i, X_j) - I(X_i; X_j) = H(X_i|X_j) + H(X_j|X_i) \in [0, 2] \text{ bits}.$$
   Proven pseudometric on discrete random variables `[ESTABLISHED]` (Rajski 1961; Meilă 2007). Note: if marginal entropies $H(X_i)$ vary across nodes (e.g., frozen vs. active nodes), $d_{\mathrm{VI}}(i,j)$ depends on marginal entropy even for independent nodes ($d_{\mathrm{VI}} = H(X_i) + H(X_j)$).
2. **Normalized Variation of Information (Rajski Distance, NVI)**:
   $$d_{\mathrm{NVI}}(i,j) = \begin{cases} 0 & \text{if } H(X_i, X_j) = 0 \\ 1 - \frac{I(X_i; X_j)}{H(X_i, X_j)} & \text{otherwise.} \end{cases}$$
   Proven pseudometric in $[0, 1]$ `[ESTABLISHED]` (Rajski 1961; Kraskov et al. 2005).
   *Caution*: Under Miller-Madow or other bias corrections applied independently to $I$ and $H$, triangle inequality is no longer algebraically guaranteed and must be tested empirically!
3. **Negative-Log Mutual Information Proxy (Non-metric control)**:
   $$d_{-\log I}(i,j) = -\log\left(\frac{I(X_i; X_j) + \delta}{\sqrt{H(X_i)H(X_j)} + \delta}\right).$$
   Motivated by exponential correlation decay $I(i;j) \sim e^{-d_G(i,j)/\xi}$ on lattices/trees `[DERIVED]` (for 1D Ising/tree channels, $I$ decays exponentially with graph distance, so $-\log I$ scales linearly with $d_G$!). Crucially, $d_{-\log I}$ is **not** guaranteed to satisfy the triangle inequality in general—making it an ideal test case contrasting *metricity* vs. *linearity with geodesic distance*!

### C. Statistical Distinguishability
1. **Joint-vs-Product Total Variation / Hellinger Dissimilarity**:
   Let $p_{ij}$ be the empirical joint distribution on $\{0,1\}^2$ and $q_{ij} = p_i \otimes p_j$ the independent product.
   - Total variation independence measure: $\mathrm{TV}(p_{ij}, p_i \otimes p_j) = \frac{1}{2}\sum_{a,b} |p_{ij}(a,b) - p_i(a)p_j(b)| \in [0, 0.5]$.
   - Distinguishability dissimilarity: $d_{\mathrm{TV\text{-}ind}}(i,j) = 1 - 2\,\mathrm{TV}(p_{ij}, p_i \otimes p_j) \in [0, 1]$ for $i \neq j$ ($0$ for $i=j$). *Not* generally a metric; tests whether statistical dependence distinguishability yields a metric.
2. **Conditional-Response Jensen-Shannon Distance (Causal / Predictive Distinguishability)**:
   For each node $i$, consider its empirical lagged predictive profile or pairwise state-conditional vector across all other nodes; or the Jensen-Shannon distance $d_{\mathrm{JSD}}(p_i, p_j)$ between single-node marginal distributions—Wait: on symmetric Ising dynamics all marginals are $\approx (0.5, 0.5)$! Instead, the **pair-profile Hellinger / Jensen-Shannon distance** compares node $i$'s normalized statistical-dependency row $w_i(k) = \frac{I(X_i; X_k)}{\sum_m I(X_i; X_m)}$ with node $j$'s row $w_j(k)$:
   $$d_{\mathrm{JSD\text{-}prof}}(i,j) = \sqrt{\mathrm{JSD}(w_i \,\|\, w_j)} \in [0, 1].$$
   Since $\sqrt{\mathrm{JSD}}$ is proven to be a metric on probability distributions `[ESTABLISHED]` (Endres & Schindelin 2003), $d_{\mathrm{JSD\text{-}prof}}$ is guaranteed to be a pseudometric (analogous to diffusion distance built purely from observed mutual information!).

### D. Correlation-Based Dissimilarities
1. **Euclidean Correlation Distance**:
   $$d_{\mathrm{corr}}(i,j) = \sqrt{2(1 - \rho_{ij})} \in [0, 2],$$
   where $\rho_{ij}$ is the Pearson correlation between $X_i$ and $X_j$. Strictly a Euclidean pseudometric `[ESTABLISHED]`.
2. **Unsigned Correlation Sine Distance**:
   $$d_{|\mathrm{corr}|}(i,j) = \sqrt{1 - \rho_{ij}^2} \in [0, 1].$$
   Strictly a pseudometric `[ESTABLISHED]` (invariant to spin flips $X_i \mapsto 1 - X_i$, which is crucial for antiferromagnetic or arbitrary relabelings!).
3. **Naive Correlation Dissimilarity (Non-metric control)**:
   $$d_{\mathrm{naive}}(i,j) = 1 - |\rho_{ij}|.$$
   Known to violate the triangle inequality `[ESTABLISHED]` (e.g., $\rho_{12} = \rho_{23} = 0.7$, $\rho_{13} = 0$ gives $1 > 0.3 + 0.3 = 0.6$).
4. **Negative-Log Correlation Distance (Geodesic-linear proxy)**:
   $$d_{-\log|\rho|}(i,j) = -\log(\max(|\rho_{ij}|, \delta)).$$
   For 1D/tree ferromagnetic Ising models where $\rho_{ij} = (\tanh \beta)^{d_G(i,j)}$ `[ESTABLISHED]`, $d_{-\log|\rho|}(i,j) = d_G(i,j) \cdot (-\log \tanh \beta)$ is **exact up to a multiplicative constant** on trees!

## 3. Exact Analytical Baseline (Tree / 1D Ising Theorem)

`[ESTABLISHED]` For a zero-field Ising model on a tree $T = (V, E)$ with uniform coupling $J > 0$ at inverse temperature $\beta$:
$$\langle s_i s_j \rangle = (\tanh \beta J)^{d_T(i, j)}, \qquad s_i \in \{-1, +1\}.$$
Therefore, $d_{-\log|\rho|}(i,j) = c(\beta J) \cdot d_T(i,j)$ is *exact* in the $T \to \infty$ limit, and satisfies the triangle inequality on trees! On graphs with cycles (e.g., 2D lattices), multiple paths reinforce correlations ($\rho_{ij} > (\tanh \beta J)^{d_G(i,j)}$), while near criticality ($\beta \to \beta_c$) correlations switch from exponential to power-law decay $\rho(r) \sim r^{-(d-2+\eta)}$. This gives us a crystal-clear theoretical benchmark for EXP-001!
