# Curvature Coupling and Replica Exchange on Finite Graphs

**Aleksandr Safronov** · *in collaboration with AI*

**Abstract.** We study a graph model in which particles couple to the curvature of incident edges. We compute the energy cost of moving a particle and derive a lower bound for the full energy. If edge curvatures can vary independently, minimizing over them gives an attractive term for adjacent particles. We show why this term alone cannot predict binding when the graph determines its own curvature. Finally, we derive the exact exchange probability for two replicas at a common temperature and different coupling strengths.

## 1. Definitions

Let $G=(V,E)$ be a connected simple graph on $N\ge2$ vertices, with adjacency matrix $A$, degrees $d_v$ and shortest-path distance $d_G$. Each vertex carries a spin $s_v\in\{-1,1\}$ and an occupation $\phi_v\in\{0,1\}$. The number of particles $\sum_v\phi_v$ is fixed. For the half-lazy random walk put
$$m_v=\tfrac12\delta_v+\frac{1}{2d_v}\sum_{w\sim v}\delta_w,\qquad
\kappa_{uv}=1-W_1(m_u,m_v),\qquad R_v=\sum_{w\sim v}\kappa_{vw}.$$
Here $uv$ is an edge and $W_1$ is the minimum expected distance $d_G$ over all couplings of its two arguments. This is the unit-edge specialization of Ollivier curvature [1].

For $X=(G,s,\phi)$, write $\Phi(X)=\sum_v\phi_v R_v$ and $H_g(X)=B(X)-g\Phi(X)$. We take $g,\eta\ge0$, $\lambda,\gamma>0$ and $J\in\mathbb R$, with
$$B(X)=-J\sum_{uv\in E}s_us_v+\lambda\sum_v(d_v-4)^2
+\gamma\sum_{uv\in E}\kappa_{uv}^2+\eta\sum_{\substack{u<v\\uv\notin E}}\max(0,(A^2)_{uv}-2)^2.$$
Each edge occurs once. The last sum runs over unordered nonedges. The geometric terms depend on the graph, and $B$ is independent of the occupations.

## 2. Motion and the variational bound

**Proposition 1.** Exchanging the occupations at adjacent vertices $u,v$ while keeping the graph and spins fixed changes the energy by
$$\Delta H_g=-g(\phi_v-\phi_u)(R_u-R_v).$$
For $g>0$, moving a particle from $u$ to an empty $v$ lowers the energy exactly when $R_v>R_u$.

**Proof.** Subtracting the two affected terms gives $-g(\phi_v R_u+\phi_u R_v-\phi_u R_u-\phi_v R_v)$. Factoring proves both statements. In particular a constant scalar curvature contributes no bias to these moves. $\square$

**Proposition 2.** For any edge $uv$ and any real $k$,
$$\gamma k^2-g(\phi_u+\phi_v)k
=\gamma\left(k-\frac{g}{2\gamma}(\phi_u+\phi_v)\right)^2
-\frac{g^2}{4\gamma}(\phi_u+\phi_v+2\phi_u\phi_v).$$
Consequently,
$$\gamma\sum_{uv\in E}\kappa_{uv}^2-g\Phi(X)
\ge-\frac{g^2}{4\gamma}\sum_v d_v\phi_v
-\frac{g^2}{2\gamma}\sum_{uv\in E}\phi_u\phi_v.$$
Equality requires $\kappa_{uv}=g(\phi_u+\phi_v)/(2\gamma)$ on every edge.

**Proof.** Expand the square and use $\phi_v^2=\phi_v$. In the sum, each occupied vertex contributes its degree and $\Phi(X)=\sum_{uv\in E}(\phi_u+\phi_v)\kappa_{uv}$. The gap is a sum of squares with a positive coefficient. $\square$

**Remark.** Independent real edge variables would attain this bound. A fixed graph may forbid those values. For example, on a cycle of length at least six, moving the half-lazy law forward one edge costs one. On the four consecutive support vertices the unwrapped coordinate is 1-Lipschitz and its expectation increases by one, so no coupling costs less. Thus every edge has zero curvature. Adjacent and separated pairs have identical energy on this graph, although the lower bound is smaller for an adjacent pair.

## 3. Stability and exchange

**Proposition 3.** Set $a=|J|/2+g$. Then $H_g(X)\ge-N(4a+a^2/(4\lambda))$.

**Proof.** A coupling through the two endpoints has mean cost at most $\tfrac12+1+\tfrac12=2$. Hence $-1\le\kappa_{uv}\le1$ and $|R_v|\le d_v$. The spin energy is at least $-|J|\sum_v d_v/2$. Discard the two nonnegative penalties and use
$$\lambda(d-4)^2-ad=\lambda\left(d-4-\frac{a}{2\lambda}\right)^2-4a-\frac{a^2}{4\lambda}.$$
Summation gives the bound. It controls energy per vertex and imposes no hard cap on individual degrees. $\square$

**Theorem 4.** Consider two replicas at inverse temperature $\beta>0$ with couplings $g_i$ and $g_j$. A symmetric proposal to exchange configurations $X_i,X_j$ satisfies detailed balance for the product Gibbs distribution when accepted with probability $\min(1,e^L)$, where
$$L=\beta(g_i-g_j)(\Phi(X_j)-\Phi(X_i)).$$

**Proof.** Use the product-weight ratio for replica exchange [2]. Its logarithm is
$$\beta\big(H_{g_i}(X_i)+H_{g_j}(X_j)-H_{g_i}(X_j)-H_{g_j}(X_i)\big).$$
Both copies of each common term cancel. Exchanging only the configurations reverses the sign of $L$, so the forward and reverse acceptance probabilities have ratio $e^L$. This proves detailed balance. If $g_i>g_j$ and $\Phi(X_j)>\Phi(X_i)$, acceptance is certain. Equal couplings or two flat configurations give $L=0$. $\square$

## 4. Formal verification

In Lean 4.37.1 the module **DiscreteEinsteinHilbert** checks the integer forms of the occupation difference, square completion, binary cross term and quadratic lower bound. The module **GHremdCancellation** checks six rational statements covering cancellation, sign reversal, simultaneous relabeling, two zero cases and positivity. The transport arguments and the interpretation of the Gibbs ratio are proved above.

## References

[1] Y. Ollivier. Ricci curvature of Markov chains on metric spaces. *Journal of Functional Analysis* **256** (2009), 810–864.

[2] K. Hukushima and K. Nemoto. Exchange Monte Carlo method and application to spin glass simulations. *Journal of the Physical Society of Japan* **65** (1996), 1604–1608.
