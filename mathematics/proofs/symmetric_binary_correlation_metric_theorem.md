# Lemma: Hamming-Quotient Pseudometricity of $1 - |\rho|$ and $d_{\mathrm{TV\text{-}ind}}$ on Symmetric Binary Variables

**Classification**: Working **Lemma** (elementary consequence of the classical Hamming / $L^1$ cut-cone metric modulo $\mathbb{Z}_2$ sign symmetry — *not* a claim of a new theorem in probability theory)  
**Epistemic Status**: `[DERIVED]` (accepted by independent Week 1 Cross-Model Referee `GPT-6.3-Astra High` for joint fair binary variables on a common probability space; quotient by almost-sure equality up to sign yields a strict metric, while on labeled variables it is a pseudometric).

## Relation to Prior Established Theorems
- **Cut Cone & Hamming $L^1$ Metric on $\{\pm 1\}$**: Deza & Laurent (1997), *Geometry of Cuts and Metrics*, Springer ([DOI: 10.1007/978-3-642-04295-9](https://doi.org/10.1007/978-3-642-04295-9)) — for symmetric binary spins $S_i \in \{-1, +1\}$, $1 - \rho(S_i, S_j) = 2 P(S_i \neq S_j)$ is twice the canonical $L^1$ Hamming pseudometric, and $1 - |\rho|$ is simply its quotient pseudometric under the isometric $\mathbb{Z}_2$ reflection $S_i \mapsto -S_i$.
- **Griffiths' Second Inequality (Prior Attribution Refined)**: Griffiths (1967), *Correlations in Ising Ferromagnets. I*, J. Math. Phys. 8, 478 ([DOI: 10.1063/1.1705219](https://doi.org/10.1063/1.1705219)); Kelly & Sherman (1968), *General Griffiths' Inequalities*, J. Math. Phys. 9, 466 ([DOI: 10.1063/1.1664600](https://doi.org/10.1063/1.1664600)).

## Agent Discovery & Provenance
The agent independently re-derived this 5-line lemma in **Session 3** as an internal diagnostic correction:
1. In **Session 1 (`EXP-001`)**, the non-metric control $1 - |\rho|$ unexpectedly showed `0` triangle-inequality violations on Ising graphs, which Role 6 initially explained via Griffiths' Second Inequality.
2. However, Session 1's frustrated $\pm J$ spin-glass test (`F1`, where Griffiths' inequality does *not* hold) *still* gave `0` violations, whereas **Session 2's (`EXP-001b`)** asymmetric AND-collider ($P(C=1) = 0.25$) immediately triggered `20/20` violations.
3. To resolve that anomaly, the agent wrote out the $\pm 1$ Hamming-quotient proof directly, proving that marginal symmetry $P(X_i=1)=1/2$ alone suffices (even with frustration). Role 6 then audited Claim 2 and constructed the exact asymmetric `Bern(2/3)` AND-collider counterexample breaking $d_{\mathrm{TV\text{-}ind}}$ by $5/27 = 18.52\%$ (verified empirically as `18.45%` in `EXP-001d`).

## Statement (Lemma)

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

## Asymmetric Counterexample for $d_{\mathrm{TV\text{-}ind}}$ (Role 6 Contribution; Audited by Astra Week 1)

On **asymmetric** binary variables, $d_{\mathrm{TV\text{-}ind}}$ **can** violate the triangle inequality (bias of at least one bit is necessary under a common joint law, though not by itself sufficient — e.g., independent biased bits satisfy the triangle inequality). Specifically, let $X_1, X_3 \sim \mathrm{Bern}(2/3)$ independently and $X_2 = X_1 \wedge X_3$. Then $p_2(1) = 4/9$, $\mathrm{Cov}(X_1, X_2) = \mathrm{Cov}(X_3, X_2) = 4/27$, $\mathrm{TV}(p_{12}, p_1\otimes p_2) = 2|\mathrm{Cov}(X_1, X_2)| = 8/27$, so $d_{\mathrm{TV\text{-}ind}}(1,2) = d_{\mathrm{TV\text{-}ind}}(2,3) = 1 - 16/27 = \frac{11}{27}$, while $d_{\mathrm{TV\text{-}ind}}(1,3) = 1 > \frac{22}{27}$ (exact deficit $5/27 = 18.52\%$ relative to the long side, or $5/22$ relative to the short-side sum; for $1 - |\rho|$ on the same collider, $\rho_{12} = \rho_{23} = \sqrt{2/5}$, giving exact excess $2\sqrt{2/5} - 1 = 0.26491$).

## Scientific Corollary (Refining Role 6's Session 1 Critique)

- In Session 1, Role 6 proved Griffiths' Second Inequality forces $1 - \rho$ to satisfy the triangle inequality on ferromagnetic Ising models.
- On the overlapping regime of fair binary spins with nonnegative correlations, the lemma above is strictly stronger because it requires no ferromagnetic or Griffiths assumptions and extends to arbitrary correlation signs under exact marginal fairness ($P(X_i=1)=1/2$), explaining why Session 1's frustrated $\pm J$ spin-glass test (`F1`) showed 0 empirical violations for $1 - |\rho|$.
- Under a common joint binary law, triangle-inequality failure for $1 - |\rho|$ or $d_{\mathrm{TV\text{-}ind}}$ requires at least one asymmetric marginal ($P(X_i=1) \neq 1/2$, as in `EXP-001b`'s AND-collider and `EXP-001d`'s $\mathrm{Bern}(2/3)$ witness); note that population fairness does not automatically imply exact finite-sample balance.
