# Proof: Exact Pseudometricity of $1 - |\rho|$ and $d_{\mathrm{TV\text{-}ind}}$ on Symmetric Binary Variables

**Epistemic Status**: `[DERIVED]` (exact elementary proof, explaining Session 1 F1 spin-glass & Session 2 EXP-001b collider observations).

## Theorem

Let $X_1, \dots, X_N \in \{0, 1\}$ be binary random variables with **strictly symmetric marginals** $P(X_i = 1) = P(X_i = 0) = \frac{1}{2}$ on a common probability space $(\Omega, \mathcal{F}, P)$—with **no** Ising, ferromagnetic, or Griffiths positivity assumptions whatsoever. Then:
1. $d_{\mathrm{naive}}(X_i, X_j) := 1 - |\rho(X_i, X_j)|$ is a **valid pseudometric** (satisfies the triangle inequality for all triples $(i, j, k)$).
2. $d_{\mathrm{TV\text{-}ind}}(X_i, X_j) := 1 - 2\,\mathrm{TV}(p_{ij}, p_i \otimes p_j) = d_{\mathrm{naive}}(X_i, X_j)$ is identically a valid pseudometric.

## Proof

Map each bit $X_i \in \{0,1\}$ to spin $S_i = 2 X_i - 1 \in \{-1, +1\}$. Since $P(X_i = 1) = \frac{1}{2}$, we have $\mathbb{E}[S_i] = 0$ and $\mathrm{Var}(S_i) = 1$, so the Pearson correlation is:
$$\rho(X_i, X_j) = \mathbb{E}[S_i S_j] = P(S_i = S_j) - P(S_i \neq S_j) = 1 - 2 P(S_i \neq S_j).$$
Therefore:
$$1 - \rho(X_i, X_j) = 2 P(S_i \neq S_j), \qquad 1 + \rho(X_i, X_j) = 2 P(S_i = S_j) = 2 P(S_i \neq -S_j),$$
and consequently:
$$d_{\mathrm{naive}}(X_i, X_j) = 1 - |\rho(X_i, X_j)| = 2 \min\!\big(P(S_i \neq S_j),\, P(S_i \neq -S_j)\big).$$
Now let $(i, j, k)$ be any three indices. Choose signs $\sigma_{ij}, \sigma_{jk} \in \{-1, +1\}$ attaining the respective minima:
$$d_{\mathrm{naive}}(i, j) = 2 P(S_i \neq \sigma_{ij} S_j), \qquad d_{\mathrm{naive}}(j, k) = 2 P(S_j \neq \sigma_{jk} S_k) = 2 P(\sigma_{ij} S_j \neq \sigma_{ij}\sigma_{jk} S_k).$$
By the union bound (exact Hamming triangle inequality on $\{\pm 1\}$):
$$P(S_i \neq \sigma_{ij}\sigma_{jk} S_k) \le P(S_i \neq \sigma_{ij} S_j) + P(\sigma_{ij} S_j \neq \sigma_{ij}\sigma_{jk} S_k).$$
Since $\sigma_{ij}\sigma_{jk} \in \{-1, +1\}$, we have:
$$d_{\mathrm{naive}}(i, k) = 2 \min_{\sigma \in \{\pm 1\}} P(S_i \neq \sigma S_k) \le 2 P(S_i \neq \sigma_{ij}\sigma_{jk} S_k) \le d_{\mathrm{naive}}(i, j) + d_{\mathrm{naive}}(j, k).$$

For Claim 2 ($d_{\mathrm{TV\text{-}ind}} = d_{\mathrm{naive}}$ under symmetric marginals $p_i(0)=p_i(1)=\frac{1}{2}$): note $p_{11} = p_{00} = \frac{1+\rho_{ij}}{4}$ and $p_{10} = p_{01} = \frac{1-\rho_{ij}}{4}$, whereas $(p_i \otimes p_j)(a,b) = \frac{1}{4}$ for all $(a,b) \in \{0,1\}^2$. Hence:
$$\mathrm{TV}(p_{ij}, p_i \otimes p_j) = \frac{1}{2} \sum_{a,b \in \{0,1\}} \left|p_{ij}(a,b) - \frac{1}{4}\right| = \frac{1}{2} \cdot 4 \cdot \frac{|\rho_{ij}|}{4} = \frac{|\rho_{ij}|}{2},$$
so $d_{\mathrm{TV\text{-}ind}}(X_i, X_j) = 1 - 2\,\mathrm{TV}(p_{ij}, p_i \otimes p_j) = 1 - |\rho_{ij}| = d_{\mathrm{naive}}(X_i, X_j)$, inheriting exact pseudometricity. $\quad \blacksquare$

## Asymmetric Counterexample for $d_{\mathrm{TV\text{-}ind}}$ (Role 6 Contribution)

On **asymmetric** binary variables, $d_{\mathrm{TV\text{-}ind}}$ strictly violates the triangle inequality: let $X_1, X_3 \sim \mathrm{Bern}(2/3)$ independently and $X_2 = X_1 \wedge X_3$. Then $p_2(1) = 4/9$, $\mathrm{TV}(p_{12}, p_1\otimes p_2) = 2 \cdot |4/9 - (2/3)(4/9)| = 8/27$, so $d_{\mathrm{TV\text{-}ind}}(1,2) = d_{\mathrm{TV\text{-}ind}}(2,3) = 1 - 16/27 = \frac{11}{27}$, while $d_{\mathrm{TV\text{-}ind}}(1,3) = 1 > \frac{22}{27}$ ($18.52\%$ excess!).

## Scientific Corollary (Refining Role 6's Session 1 Critique)

- In Session 1, Role 6 proved Griffiths' Second Inequality forces $1 - \rho$ to satisfy the triangle inequality on ferromagnetic Ising models.
- The theorem above is **strictly stronger**: for symmetric binary spins ($P(X_i=1)=1/2$), $1 - |\rho|$ satisfies the triangle inequality **even in frustrated $\pm J$ spin glasses** (explaining why Session 1's F1 $\pm J$ test STILL showed 0 violations for $1 - |\rho|$!).
- Violations of $1 - |\rho|$ on binary variables **require asymmetric marginals** ($P(X_i=1) \neq 1/2$, as observed in EXP-001b's AND-collider where $P(C=1) = 0.25$, causing 20/20 failures!) or non-binary/continuous variables!
