# Theorem 23: Exact Detailed Balance, Stability, and Variational Curvature-Mediated Attraction in Strictly Local Discrete Einstein–Hilbert Dynamics

**Status**: `CERTIFIED [DERIVED]` (Independently audited in [adversarial_review_exp062.md](../../reports/negative_results/adversarial_review_exp062.md); Part 4 sharp ORC bounds verified via exact SciPy HiGHS LP across `1,772` graphs / `22,845` edges with `0` violations; non-collapse lower bound sharp with `min_slack = 0.0` across `112` adversarial tests; all 3 expositional patches applied)  
**Date**: 2026-12-28  
**Related Proofs**: [Theorem 1 (`cn2_ricci_flat_surface_theorem.md`)](cn2_ricci_flat_surface_theorem.md), [Theorem 20 (`strictly_local_topological_conservation_theorem.md`)](strictly_local_topological_conservation_theorem.md), [Theorem 21 (`coordinate_free_emergent_surface_reversibility_theorem.md`)](coordinate_free_emergent_surface_reversibility_theorem.md)  
**Companion Experiment**: [EXP-062](../../experiments/EXP-062/SPECIFICATION.md)

---

## 1. Setup and Definition of the Single Strictly Local Joint Law

Let $N \ge 3$, $V = \{1, \dots, N\}$, and $0 \le M \le N$. Define the joint spin–matter–geometry state space on a single connected universe:
$$\Omega_{N, M} := \{-1, +1\}^N \times \Phi_{N, M} \times \mathcal{C}_N, \qquad \Phi_{N, M} := \left\{\phi \in \{0, 1\}^N : \sum_{v=1}^N \phi_v = M\right\},$$
where $\mathcal{C}_N$ is the set of all connected simple undirected graphs on $V$.

For any simple graph $G = (V, E) \in \mathcal{C}_N$, let $d_v(G)$ be the degree of $v$, $c(u, v) = |N_G(u) \cap N_G(v)|$ be the common-neighbor count, and $\kappa_{\mathrm{OR}}^{(1/2)}(u, v) := 1 - W_1(\mu_u^{(1/2)}, \mu_v^{(1/2)})$ be the exact $\alpha = 1/2$ lazy Ollivier–Ricci curvature on edge $\{u, v\} \in E(G)$, where $\mu_u^{(1/2)}(u) = \frac{1}{2}$ and $\mu_u^{(1/2)}(w) = \frac{1}{2 d_u}$ for $w \in N_G(u)$. Define the purely local (radius-$\le 2$) discrete scalar Ollivier–Ricci curvature at vertex $v$:
$$R_v(G) := \sum_{u \in N_G(v)} \kappa_{\mathrm{OR}}^{(1/2)}(u, v) \qquad (\text{with } R_v(G) := 0 \text{ if } d_v(G) = 0).$$

Consider the **single coordinate-free, strictly local discrete Einstein–Hilbert Hamiltonian** on $\Omega_{N, M}$ (containing **zero direct $\phi_u \phi_v$ particle–particle interaction term**):
$$H_{\mathrm{EH}}(S, \phi, G) := -J \sum_{\{u, v\} \in E(G)} S_u S_v + \lambda \sum_{v \in V} (d_v - 4)^2 + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}^{(1/2)}(e)^2 + \eta \sum_{\{u, v\} \notin E(G)} \max(0, c(u, v) - 2)^2 \;-\; g \sum_{v \in V} \phi_v \, R_v(G),$$
with parameters $J \in \mathbb{R}$, $\lambda > 0$, $\gamma > 0$, $\eta \ge 0$, and matter–curvature coupling $g \in \mathbb{R}$.

We co-evolve $(S, \phi, G) \in \Omega_{N, M}$ in a single trajectory via the **strictly local radius-$\le 3$ Markov kernel** $\mathcal{K}_{\mathrm{EH}}$ composed of three local reversible elementary kernels (zero global pair sampling, zero global 2-switches, zero global $|E|$ counters, zero Tarjan/BFS connectivity checks, and zero global Wolff spin clusters):
1. **Radius-1 single-spin heat-bath (`K_spin`)**: Sample $v \sim \mathrm{Unif}(V)$ and resample $S_v \in \{-1, +1\}$ from its exact local conditional Boltzmann distribution given $\{S_w : w \in N_G(v)\}$.
2. **Radius-1 conserved 1-hop Kawasaki matter swap (`K_M`)**: Sample $u \sim \mathrm{Unif}(V)$. If $d_u(G) = 0$, stay; otherwise sample $v \sim \mathrm{Unif}(N_G(u))$ and propose the adjacent transposition $\phi' = \tau_{u,v}(\phi)$ swapping $\phi_u \leftrightarrow \phi_v$. Accept with symmetric Metropolis probability $\min\!\big(1, e^{-\beta \Delta H_{\mathrm{KM}}}\big)$ (Hastings ratio identically $1$), where
   $$\Delta H_{\mathrm{KM}} := H_{\mathrm{EH}}(S, \phi', G) - H_{\mathrm{EH}}(S, \phi, G) = -g(\phi_v - \phi_u)\big(R_u(G) - R_v(G)\big).$$
3. **Radius-$\le 3$ strictly local graph kernel (`K_graph = K_loc(p_2, p_3, p_s)`)**: The `L2 + L3 + LS` kernel of Theorem 20 with $p_2 > 0$, $p_3, p_s \ge 0$, $p_2 + p_3 + p_s = 1$, accepted by symmetric Metropolis $\min(1, e^{-\beta \Delta H_{\mathrm{EH}}})$ with Hastings ratio identically $1$.

---

## 2. Main Theorem

For every $N \ge 3$, $0 \le M \le N$, $\lambda > 0$, $\gamma > 0$, $\eta \ge 0$, $J, g \in \mathbb{R}$, and $T = 1/\beta > 0$:

1. **(Part 1 — Exact Kawasaki Proposal Symmetry, Conservation, Joint Detailed Balance, and Ergodicity on $\Omega_{N, M}$)**
   - For every simple graph $G$ and every distinct pair $\phi, \phi' \in \Phi_{N, M}$ differing by an adjacent swap $\phi' = \tau_{u,v}(\phi)$ along $\{u, v\} \in E(G)$ with $\phi_u \neq \phi_v$, the 1-hop Kawasaki proposal kernel satisfies exact symmetry with zero global $|E|$ counter:
     $$Q_{\mathrm{KM}}(\phi \to \phi' \mid G) = \frac{1}{N}\!\left(\frac{1}{d_u(G)} + \frac{1}{d_v(G)}\right) = Q_{\mathrm{KM}}(\phi' \to \phi \mid G).$$
   - Every transition of $\mathcal{K}_{\mathrm{EH}}$ strictly conserves both the connected-component vertex partition $\Pi(G)$ and the total matter particle number $\sum_{v \in V} \phi_v = M$.
   - Whenever $p_2 > 0$, both random mixtures $q_s \mathcal{K}_{\mathrm{spin}} + q_m \mathcal{K}_{\mathrm{M}} + q_g \mathcal{K}_{\mathrm{graph}}$ ($q_s, q_m, q_g > 0$, strictly reversible) and deterministic sweeps $\mathcal{K}_{\mathrm{spin}}^{k_s} \mathcal{K}_{\mathrm{M}}^{k_m} \mathcal{K}_{\mathrm{graph}}$ ($k_s, k_m \ge 1$, factor-wise detailed balance) are **irreducible and aperiodic** on the entire single-universe joint space $\Omega_{N, M}$, with unique stationary Boltzmann distribution
     $$\pi_\beta(S, \phi, G) = \frac{e^{-\beta H_{\mathrm{EH}}(S, \phi, G)}}{\sum_{(S', \phi', G') \in \Omega_{N, M}} e^{-\beta H_{\mathrm{EH}}(S', \phi', G')}}.$$

2. **(Part 2 — Exact Variational Curvature Shift & Curvature-Mediated Binding Identity)**
   Using $\sum_{v \in V} \phi_v R_v(G) = \sum_{e=\{u, v\} \in E(G)} (\phi_u + \phi_v)\kappa_{\mathrm{OR}}^{(1/2)}(e)$, the curvature and matter–curvature terms satisfy the exact identity
   $$\gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}^{(1/2)}(e)^2 - g \sum_{v \in V} \phi_v R_v(G) = \sum_{e=\{u, v\} \in E(G)} \gamma\!\left(\kappa_{\mathrm{OR}}^{(1/2)}(e) - \frac{g}{2\gamma}(\phi_u + \phi_v)\right)^2 - \frac{g^2}{4\gamma} \sum_{e=\{u, v\} \in E(G)} (\phi_u + \phi_v)^2.$$
   In particular, for $g > 0$:
   - **Vacuum edges** ($\phi_u = \phi_v = 0$) retain flat variational target $\kappa^*(e) = 0$.
   - **Matter–vacuum boundary edges** ($\phi_u + \phi_v = 1$) shift positively to target $\kappa^*(e) = +\frac{g}{2\gamma} > 0$, which simultaneously raises the scalar curvature $R_w(G)$ of 1-hop neighbors $w \in N_G(u)$ of an isolated mass at $u$.
   - **Matter–matter contact edges** ($\phi_u = \phi_v = 1$, $\{u, v\} \in E(G)$) double the target curvature to $\kappa^*(e) = +\frac{g}{\gamma}$, generating an unconstrained Gaussian benchmark binding shift $-\frac{g^2}{2\gamma}\phi_u\phi_v$ on dynamically curved shared edges despite the complete absence of any direct $\phi_u \phi_v$ term in $H_{\mathrm{EH}}$ (on 4-regular triangle-free graphs where Part 4 bounds $\kappa(e) \le 1/4$, this channel saturates at $\kappa(e) = 1/4$ whenever $g > \gamma/2$, yielding an actual contact-edge curvature gain proportional to $g/2$ bounded by the $R_v \le +1$ cap ceiling).

3. **(Part 3 — Exact Frozen-Flat Zero-Force Theorem & Curved-Well Attraction Inequality)**
   - **(Frozen-Flat Null)** If geometry is frozen at any Ricci-flat graph $G_{\mathrm{flat}}$ ($\kappa_{\mathrm{OR}}^{(1/2)}(e) = 0$ for all $e \in E(G_{\mathrm{flat}})$, including every flat 2D unit-square surface of Theorem 1), then $R_v(G_{\mathrm{flat}}) \equiv 0$ for all $v \in V$, so $-g \sum_{v} \phi_v R_v(G_{\mathrm{flat}}) \equiv 0$ for all $g \in \mathbb{R}$ and $\phi \in \Phi_{N, M}$. Hence the stationary matter marginal is identically uniform, $\pi_{\mathrm{flat}}(\phi) = \binom{N}{M}^{-1}$, with zero pair correlation and exact uniform mean pair distance $\mathbb{E}[d_G(\phi_1, \phi_2)] = d_{\mathrm{unif}}(G_{\mathrm{flat}})$. Dynamical curvature back-reaction is therefore strictly necessary for any attraction under $H_{\mathrm{EH}}$.
   - **(Curved-Well Capture, Direction $G \to M$)** Conversely, on any frozen connected graph $G$ whose scalar curvature $R_v(G)$ is non-constant across $V$, the stationary single-particle ($M = 1$) distribution $\pi_G(v) = e^{\beta g R_v(G)} / \sum_{w \in V} e^{\beta g R_w(G)}$ satisfies for every $\beta > 0$ and $g > 0$:
     $$\mathbb{E}_{\pi_G}[R_v(G)] - \bar{R}(G) = \int_0^{\beta g} \mathrm{Var}_{\pi_G(\alpha)}\big(R(G)\big)\,d\alpha > 0,$$
     where $\bar{R}(G) := \frac{1}{N}\sum_{v \in V} R_v(G)$ and $\pi_G(\alpha)(v) \propto e^{\alpha R_v(G)}$.

4. **(Part 4 — Universal Sharp Ollivier–Ricci Bounds, Triangle-Free $R_v \le +1$ Cap Ceiling, and Non-Collapse Stability)**
   - **(General Simple Graphs)** For every edge $\{u, v\} \in E(G)$ of any simple graph $G$,
     $$\kappa_{\mathrm{OR}}^{(1/2)}(u, v) \le \frac{1}{2} + \frac{1}{2\max(d_u, d_v)} \le 1,$$
     and for every vertex $v \in V$,
     $$R_v(G) \le \frac{d_v + 1}{2},$$
     both attained with equality on every complete graph $K_{d+1}$ ($d \ge 1$).
   - **(Triangle-Free Sector)** For every edge $\{u, v\} \in E(G)$ in any triangle-free graph ($N_G(u) \cap N_G(v) = \emptyset$),
     $$\kappa_{\mathrm{OR}}^{(1/2)}(u, v) \le \frac{1}{2 d_u} + \frac{1}{2 d_v}$$
     (attained with equality on $K_2, C_4, Q_3, Q_4, K_{d, d}$). In particular, on every **4-regular triangle-free graph**, $\kappa_{\mathrm{OR}}^{(1/2)}(e) \le \frac{1}{4}$ for every edge and
     $$R_v(G) \le +1 \qquad \forall v \in V$$
     (attained with equality on $Q_4$ and local $Q_4$-like bipartite spherical caps).
   - **(Non-Collapse Stability)** For every $\lambda > 0, \gamma \ge 0, \eta \ge 0, g \ge 0, J \in \mathbb{R}$ and every $(S, \phi, G) \in \Omega_{N, M}$,
     $$H_{\mathrm{EH}}(S, \phi, G) \ge \sum_{v \in V} \left[\lambda(d_v - 4)^2 - \frac{|J| + g\phi_v}{2} d_v - \frac{g\phi_v}{2}\right] \ge -N\left(2|J| + \frac{|J|^2}{16\lambda}\right) - M\left(\frac{5g}{2} + \frac{2|J|g + g^2}{16\lambda}\right).$$
     Because the degree penalty $\lambda(d_v - 4)^2$ is strictly quadratic in $d_v$ while both spin and matter–curvature bounds are at most linear in $d_v$, $H_{\mathrm{EH}}$ is extensive and uniformly bounded below per vertex, precluding unbounded star-hub or clique collapse as $N \to \infty$.

5. **(Part 5 — Exact Coordinate-Free Permutation Equivariance)**
   For every vertex permutation $P \in S_N$, $H_{\mathrm{EH}}(P \cdot S, P \cdot \phi, P \cdot G) = H_{\mathrm{EH}}(S, \phi, G)$ and $P \circ \mathcal{K}_{\mathrm{EH}} = \mathcal{K}_{\mathrm{EH}} \circ P$ identically (zero vertex coordinates, zero index tie-breaking).

---

## 3. Proofs

### Proof of Part 1 (Symmetry, Conservation, Detailed Balance, and Ergodicity)

**Kawasaki proposal symmetry and energy delta.** Fix $G \in \mathcal{C}_N$ and $\phi \neq \phi' \in \Phi_{N, M}$ differing by swapping $\phi_u \leftrightarrow \phi_v$ along an edge $\{u, v\} \in E(G)$ with $\phi_u \neq \phi_v$. The transition $\phi \to \phi'$ is proposed iff either $(u, v)$ is sampled (probability $\frac{1}{N}\frac{1}{d_u(G)}$) or $(v, u)$ is sampled (probability $\frac{1}{N}\frac{1}{d_v(G)}$). Thus
$$Q_{\mathrm{KM}}(\phi \to \phi' \mid G) = \frac{1}{N}\!\left(\frac{1}{d_u(G)} + \frac{1}{d_v(G)}\right).$$
Because swapping $\phi_u \leftrightarrow \phi_v$ does not alter $G$ or any vertex degree, $Q_{\mathrm{KM}}(\phi' \to \phi \mid G)$ equals the exact same expression. Moreover, since $G$ and $S$ are fixed during `K_M`,
$$H_{\mathrm{EH}}(S, \phi', G) - H_{\mathrm{EH}}(S, \phi, G) = -g\big[(\phi_v R_u + \phi_u R_v) - (\phi_u R_u + \phi_v R_v)\big] = -g(\phi_v - \phi_u)(R_u - R_v).$$
Hence symmetric Metropolis acceptance $\min(1, e^{-\beta \Delta H_{\mathrm{KM}}})$ satisfies exact detailed balance with respect to $\pi_\beta$ at fixed $(S, G)$, while strictly conserving $\sum_{v \in V} \phi_v = M$.

**Component conservation and factor-wise detailed balance.** By Theorem 20 Parts 1–2, `K_graph = K_loc(p_2, p_3, p_s)` conserves $\Pi(G)$ and satisfies exact detailed balance with respect to $\pi_\beta$ at fixed $(S, \phi)$ (Hastings ratio $\equiv 1$), and `K_spin` satisfies exact detailed balance at fixed $(\phi, G)$. Neither `K_spin` nor `K_M` modifies $G$, and neither `K_spin` nor `K_graph` modifies $\phi$. Thus $\Omega_{N, M}$ is strictly invariant under $\mathcal{K}_{\mathrm{EH}}$, and $\pi_\beta$ is invariant under both random mixtures (strictly reversible) and deterministic sweeps $\mathcal{K}_{\mathrm{sweep}} = \mathcal{K}_{\mathrm{spin}}^{k_s} \mathcal{K}_{\mathrm{M}}^{k_m} \mathcal{K}_{\mathrm{graph}}$ (since each factor preserves $\pi_\beta$).

**Irreducibility and aperiodicity on $\Omega_{N, M}$.** Fix $N \ge 3$, $0 \le M \le N$, $T > 0$, and $p_2 > 0$. Let $\mathcal{K}$ denote either a random mixture with $q_s, q_m, q_g > 0$ or a deterministic sweep $\mathcal{K}_{\mathrm{spin}}^{k_s} \mathcal{K}_{\mathrm{M}}^{k_m} \mathcal{K}_{\mathrm{graph}}$ ($k_s, k_m \ge 1$).
1. *Constructive self-loop state on $K_{1, N-1}$*: Let $K_{1, N-1} \in \mathcal{C}_N$ be the star graph with center $0$ and leaves $1, \dots, N-1$. Construct $\phi^* \in \Phi_{N, M}$ as follows: if $M \in \{0, N\}$, take the unique constant vector; if $1 \le M \le N - 2$, set $\phi^*_0 = 0$ and assign $1$ to $M$ leaves (leaving $N - 1 - M \ge 1$ leaf $\ell$ with $\phi^*_\ell = 0 = \phi^*_0$); if $M = N - 1$, set $\phi^*_0 = 1$ and assign $1$ to $N - 2 \ge 1$ leaves (since $N \ge 3$, at least one leaf $\ell$ has $\phi^*_\ell = 1 = \phi^*_0$). In every case, there exists a leaf $\ell$ with $\phi^*_\ell = \phi^*_0$. At any $(S, \phi^*, K_{1, N-1})$:
   - `K_graph` stays at $K_{1, N-1}$ with probability $\ge (N-1)/N > 0$ (picking any degree-1 leaf as center $z$),
   - `K_M` stays at $\phi^*$ with probability $\ge 1/N > 0$ (picking $u = \ell$, forcing $v = 0$, with $\phi^*_\ell = \phi^*_0$),
   - `K_spin` stays at $S$ with strictly positive probability since $T > 0$.
   Thus $(S, \phi^*, K_{1, N-1})$ has a strictly positive 1-step self-loop under both random mixtures and deterministic sweeps.
2. *Reachability to the star hub $(S^*, \phi^*, K_{1, N-1})$*: From any $(S, \phi, G) \in \Omega_{N, M}$, Theorem 20 Part 3 gives a finite path of `L2` edge additions/deletions $G \to K_N \to K_{1, N-1}$ of strictly positive graph-transition probability. Executing this sequence of graph moves (allowing `K_spin` and `K_M` to take any positive-probability transitions along the way) reaches some $(S_1, \phi_1, K_{1, N-1})$ with strictly positive probability. Once at $K_{1, N-1}$, `K_graph` can remain fixed at $K_{1, N-1}$ on every subsequent step/sweep (probability $\ge (N-1)/N > 0$). While holding $G = K_{1, N-1}$ fixed, `K_spin` steers $S_1 \to S^*$ in at most $N$ spin updates, and `K_M` can apply any star edge transposition $\tau_{0, i}$ ($i \in \{1, \dots, N-1\}$) with strictly positive probability at $T > 0$ (and remain fixed on $\phi^*$ once reached; for deterministic sweeps with $k_m \ge 2$ at $g = 0$ on a state where $\phi_0 \neq \phi_\ell$ for all leaves $\ell$, a single transposition $\tau_{0, 1}$ moves to a state having a same-occupancy leaf $\ell' \neq 1$ since $N \ge 3$, allowing any remaining $k_m - 1$ sub-steps to idle with positive probability $\ge 1/N$). Because the $N - 1$ star transpositions $\{(0, 1), \dots, (0, N-1)\}$ generate the full symmetric group $S_N$ via $(i, j) = (0, i)(0, j)(0, i)$, and $S_N$ acts transitively on $\Phi_{N, M}$, $(S_1, \phi_1, K_{1, N-1})$ reaches $(S^*, \phi^*, K_{1, N-1})$ in finitely many steps with strictly positive probability.
3. *Reverse reachability via $\pi_\beta$-adjoint*: Because each elementary kernel is $\pi_\beta$-reversible with $\pi_\beta > 0$ everywhere, the $\pi_\beta$-adjoint $\mathcal{K}^*$ of $\mathcal{K}$ (which equals $\mathcal{K}$ for random mixtures and equals the reversed sweep $\mathcal{K}_{\mathrm{graph}} \mathcal{K}_{\mathrm{M}}^{k_m} \mathcal{K}_{\mathrm{spin}}^{k_s}$ for deterministic sweeps) satisfies $(\mathcal{K}^*)^t(y, x) = \frac{\pi_\beta(x)}{\pi_\beta(y)} \mathcal{K}^t(x, y)$. Applying Step 2 verbatim to $\mathcal{K}^*$ shows that any target state $(S', \phi', G') \in \Omega_{N, M}$ reaches $(S^*, \phi^*, K_{1, N-1})$ in finitely many steps under $\mathcal{K}^*$, hence $(S^*, \phi^*, K_{1, N-1})$ reaches $(S', \phi', G')$ in finitely many steps under $\mathcal{K}$.

Concatenating $(S, \phi, G) \to (S^*, \phi^*, K_{1, N-1}) \to (S', \phi', G')$ establishes irreducibility on $\Omega_{N, M}$; the positive self-loop at $(S^*, \phi^*, K_{1, N-1})$ establishes aperiodicity; invariance of $\pi_\beta$ then guarantees $\pi_\beta$ is the unique stationary distribution. $\square$

---

### Proof of Part 2 (Variational Curvature Shift & Quadratic Completion)

Every undirected edge $e = \{u, v\} \in E(G)$ contributes $\kappa_{\mathrm{OR}}^{(1/2)}(e)$ once to $R_u(G)$ (multiplied by $\phi_u$) and once to $R_v(G)$ (multiplied by $\phi_v$), so
$$\sum_{v \in V} \phi_v R_v(G) = \sum_{v \in V} \phi_v \sum_{u \in N_G(v)} \kappa_{\mathrm{OR}}^{(1/2)}(u, v) = \sum_{e=\{u, v\} \in E(G)} (\phi_u + \phi_v)\,\kappa_{\mathrm{OR}}^{(1/2)}(e).$$
For $\gamma > 0$, completing the square edge by edge yields
$$\gamma \kappa(e)^2 - g(\phi_u + \phi_v)\kappa(e) = \gamma\!\left(\kappa(e) - \frac{g}{2\gamma}(\phi_u + \phi_v)\right)^2 - \frac{g^2}{4\gamma}(\phi_u + \phi_v)^2.$$
Summing over $e \in E(G)$ gives the stated identity. Since $\phi_u, \phi_v \in \{0, 1\}$, we have $(\phi_u + \phi_v)^2 = \phi_u + \phi_v + 2\phi_u\phi_v$. Thus:
- If $\phi_u = \phi_v = 0$, the quadratic minimum lies at $\kappa^*(e) = 0$.
- If $\phi_u + \phi_v = 1$, the minimum lies at $\kappa^*(e) = \frac{g}{2\gamma}$, and curving $e = \{u, w\}$ positively increases both $R_u(G)$ and $R_w(G)$ by $\kappa(u, w) > 0$.
- If $\phi_u = \phi_v = 1$ with $\{u, v\} \in E(G)$, the minimum doubles to $\kappa^*(e) = \frac{g}{\gamma}$ and the constant completion term contributes an extra $-\frac{g^2}{2\gamma}\phi_u\phi_v$ binding gain relative to separated particles whenever geometry curves to track $\kappa^*(e)$. $\square$

---

### Proof of Part 3 (Frozen-Flat Zero-Force Identity & Curved-Well Attraction)

**Frozen-flat null.** If $\kappa_{\mathrm{OR}}^{(1/2)}(e) = 0$ for all $e \in E(G_{\mathrm{flat}})$, then $R_v(G_{\mathrm{flat}}) = \sum_{u \in N(v)} 0 = 0$ for every $v \in V$, so $H_{\mathrm{EH}}(S, \phi, G_{\mathrm{flat}})$ has zero dependence on $\phi \in \Phi_{N, M}$. Consequently the Boltzmann weight is constant across $\Phi_{N, M}$, giving $\pi_{\mathrm{flat}}(\phi) = \binom{N}{M}^{-1}$ for every $g \in \mathbb{R}$.

**Curved-well capture.** Fix a connected graph $G$ with non-constant $R(G) = (R_1, \dots, R_N)$, and set $Z(\alpha) := \sum_{v=1}^N e^{\alpha R_v}$ and $\pi_G(\alpha)(v) := e^{\alpha R_v}/Z(\alpha)$. Standard cumulant differentiation gives
$$\frac{d}{d\alpha} \mathbb{E}_{\pi_G(\alpha)}[R_v] = \frac{d^2}{d\alpha^2} \log Z(\alpha) = \mathrm{Var}_{\pi_G(\alpha)}(R_v).$$
Because $\pi_G(\alpha)(v) > 0$ for all $v \in V$ and $R_v$ is non-constant, $\mathrm{Var}_{\pi_G(\alpha)}(R_v) > 0$ for every $\alpha \in \mathbb{R}$. Integrating from $\alpha = 0$ (where $\pi_G(0)$ is uniform, so $\mathbb{E}_{\pi_G(0)}[R_v] = \bar{R}(G)$) to $\alpha = \beta g > 0$ yields
$$\mathbb{E}_{\pi_G(\beta g)}[R_v] - \bar{R}(G) = \int_0^{\beta g} \mathrm{Var}_{\pi_G(\alpha)}(R_v)\,d\alpha > 0. \qquad \square$$

---

### Proof of Part 4 (Universal Sharp Curvature Bounds & Non-Collapse Stability)

**General simple graphs.** Let $\{u, v\} \in E(G)$ with $d_u, d_v \ge 1$. Consider the $\{0, 1\}$-valued function $f_u(w) := \mathbf{1}_{\{w = u\}}$. Since $f_u$ takes values in $\{0, 1\}$, $|f_u(a) - f_u(b)| \le 1 \le d_G(a, b)$ for all $a \neq b$, so $f_u$ is 1-Lipschitz on $(V, d_G)$. By Kantorovich–Rubinstein duality,
$$W_1(\mu_u^{(1/2)}, \mu_v^{(1/2)}) \ge \sum_{w \in V} f_u(w)\big(\mu_u^{(1/2)}(w) - \mu_v^{(1/2)}(w)\big) = \frac{1}{2} - \frac{1}{2 d_v} = \frac{d_v - 1}{2 d_v}.$$
Symmetrically, $-f_v(w) := -\mathbf{1}_{\{w = v\}}$ (equivalently $f_v$ by symmetry of $W_1$) gives $W_1(\mu_u^{(1/2)}, \mu_v^{(1/2)}) \ge \frac{d_u - 1}{2 d_u}$. Taking the maximum gives $W_1 \ge \frac{\max(d_u, d_v) - 1}{2\max(d_u, d_v)}$, hence
$$\kappa_{\mathrm{OR}}^{(1/2)}(u, v) = 1 - W_1(\mu_u^{(1/2)}, \mu_v^{(1/2)}) \le \frac{1}{2} + \frac{1}{2\max(d_u, d_v)} \le 1.$$
On $K_{d+1}$ ($d \ge 1$), $\mu_u^{(1/2)}$ and $\mu_v^{(1/2)}$ agree on all $d - 1$ common neighbors, so moving mass $\frac{d-1}{2d}$ directly from $u$ to $v$ (distance $1$) achieves $W_1 = \frac{d-1}{2d}$ and equality $\kappa = \frac{1}{2} + \frac{1}{2d}$. For any vertex $v$ with $d_v \ge 1$, $\max(d_u, d_v) \ge d_v$ for every $u \in N_G(v)$, so
$$R_v(G) = \sum_{u \in N_G(v)} \kappa_{\mathrm{OR}}^{(1/2)}(u, v) \le d_v\left(\frac{1}{2} + \frac{1}{2 d_v}\right) = \frac{d_v + 1}{2}$$
(and for $d_v = 0$, $R_v(G) = 0 < \frac{1}{2}$), again sharp on $K_{d+1}$.

**Triangle-free graphs.** Assume $G$ is triangle-free, so $N_G(u) \cap N_G(v) = \emptyset$ for every edge $\{u, v\} \in E(G)$. Set $S_u := \{u\} \cup (N_G(u)\setminus\{v\})$ and $f(w) := \mathbf{1}_{S_u}(w)$. Again $f \in \{0, 1\}$ is automatically 1-Lipschitz on $(V, d_G)$. Because $N_G(u)\setminus\{v\}$ is disjoint from $\{v\} \cup N_G(v)$, we have
$$\mu_u^{(1/2)}(S_u) = \frac{1}{2} + \frac{d_u - 1}{2 d_u} = 1 - \frac{1}{2 d_u}, \qquad \mu_v^{(1/2)}(S_u) = \mu_v^{(1/2)}(u) = \frac{1}{2 d_v}.$$
By Kantorovich–Rubinstein duality,
$$W_1(\mu_u^{(1/2)}, \mu_v^{(1/2)}) \ge \mu_u^{(1/2)}(S_u) - \mu_v^{(1/2)}(S_u) = 1 - \frac{1}{2 d_u} - \frac{1}{2 d_v} \implies \kappa_{\mathrm{OR}}^{(1/2)}(u, v) \le \frac{1}{2 d_u} + \frac{1}{2 d_v}.$$
Equality holds whenever every $x \in N_G(u)\setminus\{v\}$ can be matched bijectively at distance $1$ to $y \in N_G(v)\setminus\{u\}$ (for equal degrees $d_u = d_v = d$, e.g., $K_2, C_4, Q_3, Q_4, K_{d,d}$). On any 4-regular triangle-free graph, $d_u = d_v = 4$ gives $\kappa_{\mathrm{OR}}^{(1/2)}(e) \le \frac{1}{8} + \frac{1}{8} = \frac{1}{4}$ and $R_v(G) \le 4 \cdot \frac{1}{4} = +1$ (attained on $Q_4$).

**Non-collapse stability bound.** Since $\gamma \sum_e \kappa(e)^2 \ge 0$, $\eta \sum \max(0, c-2)^2 \ge 0$, and $\big|-J \sum_{\{u, v\} \in E} S_u S_v\big| \le |J||E| = \sum_{v \in V} \frac{|J|}{2} d_v$, applying $R_v(G) \le \frac{d_v + 1}{2}$ with $g \ge 0$ gives
$$H_{\mathrm{EH}}(S, \phi, G) \ge \sum_{v \in V} \left[\lambda(d_v - 4)^2 - \frac{|J| + g\phi_v}{2} d_v - \frac{g\phi_v}{2}\right].$$
Minimizing the quadratic $q(d) = \lambda(d - 4)^2 - \alpha d - c$ over $d \in \mathbb{R}$ gives $\min_d q(d) = -4\alpha - \frac{\alpha^2}{4\lambda} - c$. Substituting $\alpha = \frac{|J| + g\phi_v}{2}$ and $c = \frac{g\phi_v}{2}$ (with $\phi_v \in \{0, 1\}$ and $\sum_v \phi_v = M$) yields
$$\min_{d \in \mathbb{R}} q_v(d) = -2|J| - \frac{|J|^2}{16\lambda} - \phi_v\left(\frac{5g}{2} + \frac{2|J|g + g^2}{16\lambda}\right).$$
Summing over $v \in V$ proves the stated extensive lower bound and guarantees quadratic degree confinement $d_v = O(1)$ uniformly in $N$. $\square$

---

### Proof of Part 5 (Coordinate-Free Permutation Equivariance)

Every term of $H_{\mathrm{EH}}(S, \phi, G)$ depends solely on adjacency incidence, vertex degrees $d_v$, common-neighbor counts $c(u, v)$, graph shortest-path distances entering $\kappa_{\mathrm{OR}}^{(1/2)}$, spin products $S_u S_v$, and scalar products $\phi_v R_v$, all of which are strictly invariant under vertex relabeling $P \in S_N$. Likewise, `K_spin`, `K_M`, and `K_graph = K_loc` draw vertices uniformly from $V$ and neighbors uniformly from $N_G(\cdot)$ with zero vertex-index tie-breaking, hence $P \circ \mathcal{K}_{\mathrm{EH}} = \mathcal{K}_{\mathrm{EH}} \circ P$. $\square$

---

## 4. Scope and Honest Caveats

1. **Statistical-mechanics equilibrium vs. deterministic Hamiltonian/quantum gravity**: $\mathcal{K}_{\mathrm{EH}}$ is a stochastic thermal Markov dynamics converging to the discrete Einstein–Hilbert Gibbs measure $\pi_\beta \propto e^{-\beta H_{\mathrm{EH}}}$, not a deterministic unitary or symplectic relativistic field theory.
2. **Short-range contact vs. long-range $1/r$ Newtonian potential**: Because $\kappa_{\mathrm{OR}}^{(1/2)}(e)$ is strictly radius-2 local and the curvature action is $\gamma \sum \kappa(e)^2$ (quadratic in curvature rather than a massless graviton propagator in $D \ge 3$ spatial dimensions), the emergent curvature-mediated attraction operates over the discrete curvature-well scale ($r = 0, 1, 2$ hops, accompanied by a finite-volume Gauss–Bonnet negative-curvature collar on closed 2D surfaces) rather than a $1/r$ 3D inverse-square law.
3. **Strong-coupling polaron self-trapping**: Although equilibrium favors coalesced pairs at all $g > 0$, at excessively large $g / T$ individual particles can self-trap in isolated private curvature wells ($R_v \approx +1$) during finite-time cooling before encountering each other; dynamical binding therefore occurs inside a finite thermal coupling window $g$.
