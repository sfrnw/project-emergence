# Counterexamples: Non-Metric Statistical & Information Dissimilarities

**Classification**: `[ESTABLISHED]` elementary counterexamples + `[DERIVED]` diagnostic remarks (verified computationally in `tests/test_exp001.py`).  
**Prior Art**: Non-metricity of $1 - |\rho|$ on general (continuous/asymmetric) random variables is standard (contrast with $L^1$ Hamming cut-cone metrics in Deza & Laurent 1997, [DOI: 10.1007/978-3-642-04295-9](https://doi.org/10.1007/978-3-642-04295-9)); $-\log I$ proxies are tested directly against Cao, Carroll & Michalakis (2017) ([DOI: 10.1103/PhysRevD.95.024031](https://doi.org/10.1103/PhysRevD.95.024031)).  
**Agent Provenance**: Assembled in **Session 1** to pre-register exact analytical controls for `EXP-001`. Note that Section 2's initial comment on $d_{\mathrm{TV\text{-}ind}}$ inheriting $1 - |\rho|$ failures was *corrected* in **Session 3** by the [Symmetric-Binary Metric Lemma](../proofs/symmetric_binary_correlation_metric_theorem.md): on symmetric binary spins, both $1 - |\rho|$ and $d_{\mathrm{TV\text{-}ind}}$ are exact pseudometrics, and violations require asymmetric marginals (as shown by Role 6's `Bern(2/3)` counterexample in `EXP-001d`) or non-binary variables (Section 1).

## 1. Naive Correlation Dissimilarity $d_{\mathrm{naive}}(X, Y) = 1 - |\rho(X, Y)|$

Consider three zero-mean, unit-variance random variables $(X_1, X_2, X_3)$ with correlation matrix:
$$R = \begin{pmatrix} 1 & 0.6 & 0 \\ 0.6 & 1 & 0.6 \\ 0 & 0.6 & 1 \end{pmatrix}.$$
Its eigenvalues are $1, 1 + 0.6\sqrt{2} \approx 1.849 > 0$, and $1 - 0.6\sqrt{2} \approx 0.151 > 0$, so $R$ is strictly positive definite and hence a valid correlation matrix of real random variables (e.g., multivariate Gaussian or discrete spin mixture).

Under $d_{\mathrm{naive}}(i,j) = 1 - |\rho_{ij}|$:
$$d_{\mathrm{naive}}(1, 3) = 1 - 0 = 1.0 > (1 - 0.6) + (1 - 0.6) = 0.8 = d_{\mathrm{naive}}(1, 2) + d_{\mathrm{naive}}(2, 3).$$
Therefore $d_{\mathrm{naive}}$ **strictly violates the triangle inequality** `[ESTABLISHED]`.

By contrast, the Euclidean correlation distance $d_{\mathrm{corr}}(i,j) = \sqrt{2(1 - \rho_{ij})}$ yields:
$$d_{\mathrm{corr}}(1, 3) = \sqrt{2} \approx 1.414 \le \sqrt{0.8} + \sqrt{0.8} \approx 1.789,$$
and the unsigned sine correlation distance $d_{|\mathrm{corr}|}(i,j) = \sqrt{1 - \rho_{ij}^2}$ yields:
$$d_{|\mathrm{corr}|}(1, 3) = 1.0 \le 0.8 + 0.8 = 1.6.$$

## 2. Joint-vs-Product Total Variation Dissimilarity $d_{\mathrm{TV\text{-}ind}}(X, Y) = 1 - 2\,\mathrm{TV}(p_{XY}, p_X \otimes p_Y)$

For symmetric binary variables ($p(X_i = 1) = 1/2$), one can verify algebraically that:
$$\mathrm{TV}(p_{XY}, p_X \otimes p_Y) = \frac{1}{2}|\rho(X, Y)|,$$
because $p_{11} - \frac{1}{4} = p_{00} - \frac{1}{4} = \frac{\rho}{4}$ and $p_{10} - \frac{1}{4} = p_{01} - \frac{1}{4} = -\frac{\rho}{4}$, so $\frac{1}{2}\sum_{a,b} |p_{ab} - \frac{1}{4}| = \frac{1}{2} \cdot 4 \cdot \frac{|\rho|}{4} = \frac{|\rho|}{2}$.
Hence for symmetric binary spins:
$$d_{\mathrm{TV\text{-}ind}}(X, Y) = 1 - 2\,\mathrm{TV}(p_{XY}, p_X \otimes p_Y) = 1 - |\rho(X, Y)| = d_{\mathrm{naive}}(X, Y)!$$
This proves `[DERIVED]` that on symmetric binary Ising agents, $d_{\mathrm{TV\text{-}ind}}$ is mathematically identical to $d_{\mathrm{naive}}$ and inherits the **exact same triangle-inequality failures**!

## 3. Negative-Log Mutual Information Proxy $d_{-\log I}(X, Y) = -\log\left(\frac{I(X;Y)+\delta}{\sqrt{H(X)H(Y)}+\delta}\right)$

On a Markov chain $X_1 - X_2 - X_3$ of symmetric binary spins with coupling $\beta$, the exact pairwise correlation is $\rho_{12} = \rho_{23} = \tau = \tanh(\beta)$ and $\rho_{13} = \tau^2$.
For small $\tau$, binary mutual information scales quadratically: $I(X_i; X_j) \approx \frac{1}{2\ln 2} \rho_{ij}^2$ (`[DERIVED]` via Taylor expansion of $1 - h_2((1+\rho)/2)$ around $\rho = 0$).
Consequently:
- $I(X_1; X_2) = I(X_2; X_3) \approx c \tau^2 \implies d_{-\log I}(1,2) \approx -\log c - 2\log \tau$,
- $I(X_1; X_3) \approx c \tau^4 \implies d_{-\log I}(1,3) \approx -\log c - 4\log \tau$.
Wait: because $-\log c = \log(2\ln 2) \approx 0.3266 > 0$:
$$d_{-\log I}(1,2) + d_{-\log I}(2,3) \approx 2(-\log c) - 4\log \tau > -\log c - 4\log \tau \approx d_{-\log I}(1,3),$$
so on a pure weak-coupling Markov chain it often *satisfies* the triangle inequality, **HOWEVER** on finite samples with noise floor $\delta$ or strong finite-sample fluctuations where $I(1;3)$ hits zero while $I(1;2), I(2;3)$ are moderate (or for non-Markovian collider / XOR structures where $I(1;2) \approx 0$ and $I(2;3) \approx 0$ while $I(1;3)$ is high, or vice versa in anti-correlated/noisy triples), $-\log(I+\delta)$ is NOT guaranteed to satisfy the triangle inequality and must be audited empirically!
