# Hamming-Quotient Pseudometricity of Correlation Distances on Symmetric Binary Variables

**Aleksandr Safronov** · *in collaboration with AI*

**Abstract.** We give an elementary proof that for jointly distributed binary random variables $X_1, \dots, X_N \in \{0, 1\}$ with symmetric marginals $\mathbb{P}(X_i = 1) = 1/2$, both the correlation dissimilarity $d_{\mathrm{corr}}(X_i, X_j) := 1 - |\rho(X_i, X_j)|$ and the total-variation independence distance $d_{\mathrm{TV\text{-}ind}}(X_i, X_j) := 1 - 2\,\mathrm{TV}(p_{ij}, p_i \otimes p_j)$ coincide identically with a $\mathbb{Z}_2$-quotient of the Hamming $L^1$ metric and therefore satisfy the triangle inequality without any ferromagnetic, Markov, or graphical assumptions. We show that the triangle inequality can fail for biased marginals by exhibiting an explicit $\mathrm{Bern}(2/3)$ AND-collider whose triple violates the triangle inequality for $d_{\mathrm{TV\text{-}ind}}$ by exactly $5/27$ and for $d_{\mathrm{corr}}$ by $2\sqrt{2/5} - 1$. Lean checks the finite Hamming inequality and the arithmetic of the total-variation example.

## 1. Introduction and main results

Reconstructing metric geometry purely from binary observables requires identifying which correlation-based dissimilarities satisfy the metric axioms. While classical ferromagnetic correlation inequalities (Griffiths [1], Kelly–Sherman [2]) control signed covariances on Ising models, sign-invariant distances on fair binary variables obey a much more general structural identity connected to the cut cone on $\{\pm 1\}$ (Deza–Laurent [3]).

Let $(\Omega, \mathcal{F}, \mathbb{P})$ be a probability space carrying binary random variables $X_1, \dots, X_N \in \{0, 1\}$ with joint laws $p_{ij}$ and marginals $p_i$. Write $\rho(X_i, X_j)$ for the Pearson correlation coefficient and define
$$d_{\mathrm{corr}}(X_i, X_j) := 1 - |\rho(X_i, X_j)|, \qquad d_{\mathrm{TV\text{-}ind}}(X_i, X_j) := 1 - 2\,\mathrm{TV}(p_{ij}, p_i \otimes p_j),$$
where $\mathrm{TV}(p, q) := \frac{1}{2} \sum_{a, b \in \{0, 1\}} |p(a, b) - q(a, b)|$.

**Theorem 1 (Symmetric-binary pseudometricity).** *Assume that every $X_i$ has strictly symmetric marginal $\mathbb{P}(X_i = 1) = \mathbb{P}(X_i = 0) = 1/2$. Then:*
1. *$d_{\mathrm{corr}}(X_i, X_j) = 2 \min\bigl(\mathbb{P}(X_i \neq X_j),\; \mathbb{P}(X_i = X_j)\bigr)$ is a valid pseudometric on $\{X_1, \dots, X_N\}$ (and a metric modulo almost-sure sign equality $X_i = X_j$ or $X_i = 1 - X_j$).*
2. *$d_{\mathrm{TV\text{-}ind}}(X_i, X_j) = d_{\mathrm{corr}}(X_i, X_j)$ identically for all pairs $(i, j)$, and hence $d_{\mathrm{TV\text{-}ind}}$ is also a valid pseudometric.*

**Proposition 2 (A violation with biased marginals).** *The universal triangle inequalities need not hold for biased marginals. Let $X_1, X_3 \sim \mathrm{Bern}(2/3)$ be independent and set $X_2 := X_1 \wedge X_3$. Then the triple $(X_1, X_2, X_3)$ violates the triangle inequality for both dissimilarities:*
$$d_{\mathrm{TV\text{-}ind}}(X_1, X_3) - d_{\mathrm{TV\text{-}ind}}(X_1, X_2) - d_{\mathrm{TV\text{-}ind}}(X_2, X_3) = \frac{5}{27} \approx 0.1852,$$
$$d_{\mathrm{corr}}(X_1, X_3) - d_{\mathrm{corr}}(X_1, X_2) - d_{\mathrm{corr}}(X_2, X_3) = 2\sqrt{\frac{2}{5}} - 1 \approx 0.2649.$$

## 2. Proofs

**Proof of Theorem 1.** Map each bit $X_i \in \{0, 1\}$ to a spin $S_i := 2 X_i - 1 \in \{-1, +1\}$. Since $\mathbb{P}(X_i = 1) = 1/2$, we have $\mathbb{E}[S_i] = 0$ and $\mathrm{Var}(S_i) = 1$, so
$$\rho(X_i, X_j) = \mathbb{E}[S_i S_j] = \mathbb{P}(S_i = S_j) - \mathbb{P}(S_i \neq S_j) = 1 - 2\mathbb{P}(S_i \neq S_j).$$
Consequently $1 - \rho(X_i, X_j) = 2\mathbb{P}(S_i \neq S_j)$ and $1 + \rho(X_i, X_j) = 2\mathbb{P}(S_i = S_j) = 2\mathbb{P}(S_i \neq -S_j)$, yielding
$$d_{\mathrm{corr}}(X_i, X_j) = 1 - |\rho(X_i, X_j)| = 2 \min\bigl(\mathbb{P}(S_i \neq S_j),\; \mathbb{P}(S_i \neq -S_j)\bigr).$$
Symmetry and nonnegativity with $d_{\mathrm{corr}}(X_i, X_i) = 0$ are immediate. For the triangle inequality, fix any triple $(i, j, k)$ and choose signs $\sigma_{ij}, \sigma_{jk} \in \{-1, +1\}$ attaining the respective minima:
$$d_{\mathrm{corr}}(X_i, X_j) = 2\mathbb{P}(S_i \neq \sigma_{ij} S_j), \qquad d_{\mathrm{corr}}(X_j, X_k) = 2\mathbb{P}(S_j \neq \sigma_{jk} S_k) = 2\mathbb{P}(\sigma_{ij} S_j \neq \sigma_{ij} \sigma_{jk} S_k).$$
By the union bound on the event $\{S_i \neq \sigma_{ij}\sigma_{jk} S_k\} \subseteq \{S_i \neq \sigma_{ij} S_j\} \cup \{\sigma_{ij} S_j \neq \sigma_{ij}\sigma_{jk} S_k\}$, and since $\sigma_{ij}\sigma_{jk} \in \{-1, +1\}$,
$$d_{\mathrm{corr}}(X_i, X_k) = 2 \min_{\sigma \in \{\pm 1\}} \mathbb{P}(S_i \neq \sigma S_k) \le 2\mathbb{P}(S_i \neq \sigma_{ij}\sigma_{jk} S_k) \le d_{\mathrm{corr}}(X_i, X_j) + d_{\mathrm{corr}}(X_j, X_k).$$

For the second assertion, under symmetric marginals $p_i(0) = p_i(1) = 1/2$, the joint distribution $p_{ij}$ satisfies $p_{11} = p_{00} = (1 + \rho_{ij})/4$ and $p_{10} = p_{01} = (1 - \rho_{ij})/4$, while $(p_i \otimes p_j)(a, b) = 1/4$ for all $(a, b) \in \{0, 1\}^2$. Hence
$$\mathrm{TV}(p_{ij}, p_i \otimes p_j) = \frac{1}{2} \sum_{a, b \in \{0, 1\}} \left|p_{ij}(a, b) - \frac{1}{4}\right| = \frac{1}{2} \cdot 4 \cdot \frac{|\rho_{ij}|}{4} = \frac{|\rho_{ij}|}{2},$$
so $d_{\mathrm{TV\text{-}ind}}(X_i, X_j) = 1 - 2\,\mathrm{TV}(p_{ij}, p_i \otimes p_j) = 1 - |\rho_{ij}| = d_{\mathrm{corr}}(X_i, X_j)$. $\square$

**Proof of Proposition 2.** With $X_1, X_3 \sim \mathrm{Bern}(2/3)$ independent and $X_2 = X_1 \wedge X_3$, we have $\mathbb{P}(X_2 = 1) = 4/9$ and $\mathrm{Cov}(X_1, X_2) = \mathrm{Cov}(X_2, X_3) = 4/9 - (2/3)(4/9) = 4/27$. For binary variables, the four differences between joint and product probabilities are the covariance on the diagonal and its negative off the diagonal. Thus $\mathrm{TV}(p_{ij}, p_i \otimes p_j) = 2|\mathrm{Cov}(X_i, X_j)|$, giving $\mathrm{TV}(p_{12}, p_1 \otimes p_2) = \mathrm{TV}(p_{23}, p_2 \otimes p_3) = 8/27$, while independence of $(X_1, X_3)$ gives $\mathrm{TV}(p_{13}, p_1 \otimes p_3) = 0$. Therefore $d_{\mathrm{TV\text{-}ind}}(X_1, X_2) = d_{\mathrm{TV\text{-}ind}}(X_2, X_3) = 1 - 16/27 = 11/27$ and $d_{\mathrm{TV\text{-}ind}}(X_1, X_3) = 1$, whence $d_{\mathrm{TV\text{-}ind}}(X_1, X_3) - d_{\mathrm{TV\text{-}ind}}(X_1, X_2) - d_{\mathrm{TV\text{-}ind}}(X_2, X_3) = 1 - 22/27 = 5/27$. Likewise $\mathrm{Var}(X_1) = 2/9$ and $\mathrm{Var}(X_2) = 20/81$, so $\rho(X_1, X_2) = \rho(X_2, X_3) = \frac{4/27}{\sqrt{(2/9)(20/81)}} = \sqrt{2/5}$ and $\rho(X_1, X_3) = 0$, giving excess $1 - 2(1 - \sqrt{2/5}) = 2\sqrt{2/5} - 1$. $\square$

## 3. Formal verification in Lean 4

The probability identities and the passage to the quotient by signs are proved in Section 2. Lean checks the Hamming count inequality on finite lists and the integer arithmetic giving the $5/27$ excess in `EmergenceProofs/SymmetricBinaryMetric.lean` (`hammingSum_triangle`, `bern_two_thirds_and_collider_violation_5_27`).

## References

1. R. B. Griffiths, *Correlations in Ising ferromagnets. I*, J. Math. Phys. **8** (1967), 478–483.
2. D. G. Kelly and S. Sherman, *General Griffiths' inequalities on correlations in Ising ferromagnets*, J. Math. Phys. **9** (1968), 466–484.
3. M. M. Deza and M. Laurent, *Geometry of Cuts and Metrics*, Springer, 1997.
