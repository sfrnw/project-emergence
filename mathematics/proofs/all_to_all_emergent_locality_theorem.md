# Theorem 22: Exact Continuous-to-Discrete Hypercube Collapse and Expander–Locality Separation From Dense All-to-All Couplings

**Status**: `CERTIFIED [DERIVED]` (Independently audited in [adversarial_review_exp060.md](../../reports/negative_results/adversarial_review_exp060.md); Part 3 cut/distance bounds verified across `526/526` bipartite `A01` surfaces, `189/189` even-$N \in [18, 64]$ surfaces, and `8/8` odd-$q$ axial Klein bottles with `0` counterexamples; core Part 3(b)/(c) ball-volume, diameter-threshold, Rayleigh edge-indicator, and Part 4 cycle-blow-up fiber-cut lemmas machine-verified in Lean 4.37.1 at [`mathematics/lean/EmergenceProofs/LocalityAndSquareBounds.lean`](../lean/EmergenceProofs/LocalityAndSquareBounds.lean) with zero `sorry` and zero custom axioms)  
**Date**: 2026-12-28  
**Related Proofs**: [Theorem 1 (`cn2_ricci_flat_surface_theorem.md`)](cn2_ricci_flat_surface_theorem.md), [Theorem 18 (`unconstrained_flat_surface_fission_theorem.md`)](unconstrained_flat_surface_fission_theorem.md), [Theorem 19 (`dimension_free_wedge_ricci_quantization_theorem.md`)](dimension_free_wedge_ricci_quantization_theorem.md), [Saturation Capacity & Dimension Obstruction (`saturation_capacity_and_dimension_obstruction.md`)](saturation_capacity_and_dimension_obstruction.md)  
**Companion Experiment**: [EXP-060](../../experiments/EXP-060/SPECIFICATION.md)

---

## 1. Setup and Unified Continuous-to-Discrete Functional

Let $V = \{1, \dots, N\}$ with $N \ge 18$ even, let $\mathcal{W}_N := \{W \in [0, 1]^{N \times N} : W = W^T,\; W_{ii} = 0\}$ denote the continuous symmetric weight hypercube $[0, 1]^{\binom{N}{2}}$, and let $S \in \{-1, +1\}^N$ be a binary spin field. For any continuous weight matrix $W \in \mathcal{W}_N$, write $d_i(W) := \sum_{j=1}^N W_{ij}$ for the weighted degree of vertex $i$ and $A(W) \in \{0, 1\}^{N \times N}$ for the binary support $A_{ij}(W) := \mathbf{1}[W_{ij} \ge 1/2]$.

Define the **coordinate-free, target-degree-free, connectivity-free** continuous Phase-1 information-cost functional on $\{-1, +1\}^N \times \mathcal{W}_N$:
$$E_{\mathrm{phase1}}(S, W) := -J \sum_{1 \le i < j \le N} W_{ij} S_i S_j + \alpha \sum_{i=1}^N \sum_{\substack{1 \le j < k \le N \\ j, k \neq i}} W_{ij} W_{ik} + \eta \sum_{1 \le u < v \le N} \max\!\big(0,\; (W^2)_{uv} - 2\big)^2 + \tau \sum_{1 \le i < j \le N} W_{ij}(1 - W_{ij}),$$
and the full unified Hamiltonian
$$H_{\mathrm{cont}}(S, W) := E_{\mathrm{phase1}}(S, W) + \gamma \sum_{e \in E(A(W))} \kappa_{\mathrm{OR}}^{(1/2)}\big(e;\, A(W)\big)^2,$$
where $\alpha > 0$ is the multilinear 1-hop wedge-congestion weight, $\eta > 0$ is the 2-hop pair-congestion weight, $\tau > 0$ is the continuous binary-channel cost, $\gamma \ge 0$ is the lazy ($\alpha_{\mathrm{lazy}} = 1/2$) Ollivier–Ricci flatness weight, and $J \neq 0$ sets the spin-information coupling sign ($J < 0$ antiferromagnetic; $J > 0$ Hebbian-positive ferromagnetic). Notice that the multilinear wedge sum satisfies the exact identity
$$\sum_{i=1}^N \sum_{\substack{j < k \\ j, k \neq i}} W_{ij} W_{ik} = \frac{1}{2} \sum_{i=1}^N \left(d_i(W)^2 - \sum_{j=1}^N W_{ij}^2\right),$$
contains zero target-degree integer (`4`), and vanishes identically on every diagonal $W_{ii} = 0$.

For any simple graph $G = (V, E)$ of even order $N$, define its **exact edge min-bisection width**
$$b(G) := \min_{\substack{U \subset V \\ |U| = N/2}} \big|E_G(U, V \setminus U)\big|,$$
its **edge expansion (Cheeger constant)** $h(G) := \min_{1 \le |U| \le N/2} \frac{|E_G(U, V \setminus U)|}{|U|}$, its **diameter** $\mathrm{diam}(G) := \max_{u, v \in V} d_G(u, v)$, and its **mean shortest-path distance** $\bar{d}(G) := \frac{1}{N(N-1)} \sum_{u \neq v} d_G(u, v)$.

---

## 2. Main Statement (Proposed Theorem)

1. **(Part 1 — Exact $S_N$ Equivariance & Continuous-to-Discrete Hypercube Collapse)**
   - **(a) Exact permutation equivariance**: For every permutation $\pi \in S_N$ with permutation matrix $P_\pi$,
     $$E_{\mathrm{phase1}}(P_\pi S,\, P_\pi W P_\pi^T) = E_{\mathrm{phase1}}(S, W), \qquad \nabla_W E_{\mathrm{phase1}}(P_\pi S,\, P_\pi W P_\pi^T) = P_\pi \nabla_W E_{\mathrm{phase1}}(S, W) P_\pi^T.$$
   - **(b) Exact discrete boundary reduction**: On the discrete hypercube vertices $W = A \in \{0, 1\}^{\binom{N}{2}} \cap \mathcal{W}_N$, the binarization penalty $\tau \sum_{i<j} W_{ij}(1 - W_{ij})$ vanishes identically, the multilinear wedge sum equals $\sum_{i=1}^N \binom{d_i}{2}$, and $H_{\mathrm{cont}}(S, A)$ coincides **identically** with the discrete zero-target-degree Hamiltonian of Theorem 19.
   - **(c) Strict coordinate concavity & hypercube collapse**: Fix $S \in \{-1, +1\}^N$ and $W \in \mathcal{W}_N$. If an entry $W_{uv} \in (0, 1)$ ($u < v$) satisfies
     $$\tau > \eta \sum_{k \notin \{u, v\}} \Big(W_{vk}^2\,\mathbf{1}\big[(W^2)_{uk} \ge 2\big] + W_{uk}^2\,\mathbf{1}\big[(W^2)_{vk} \ge 2\big]\Big)$$
     (which holds unconditionally for every $\tau > 0$ whenever $\max_{a \neq b}(W^2)_{ab} < 2$, and holds globally on $\{W \in \mathcal{W}_N : \max_i d_i(W) \le D_{\max}\}$ whenever $\tau > 2\eta D_{\max}$), then the 1D slice $w \mapsto E_{\mathrm{phase1}}(S, W^{(uv \leftarrow w)})$ has strictly negative left and right second derivatives at $w = W_{uv}$. Consequently, **no such interior point $W_{uv} \in (0, 1)$ can be a local minimum of $E_{\mathrm{phase1}}(S, \cdot)$**: every local minimum in the concavity region lies strictly on the binary hypercube $\{0, 1\}^{\binom{N}{2}}$, where $E_{\mathrm{bin}}(W) = 0$.

2. **(Part 2 — Hebbian-Positive ($J > 0$) vs Antiferromagnetic ($J < 0$) Information-Cost Asymmetry)**
   - **(a) Hebbian-positive ferromagnetic collapse**: For every $J > 0$ and every $W \in \mathcal{W}_N$,
     $$\min_{S \in \{-1, +1\}^N} E_{\mathrm{phase1}}(S, W) = -J \sum_{i < j} W_{ij} + \alpha \sum_{i=1}^N \sum_{j < k} W_{ij} W_{ik} + \eta \sum_{u < v} \max\!\big(0, (W^2)_{uv} - 2\big)^2 + \tau \sum_{i < j} W_{ij}(1 - W_{ij}),$$
     attained identically at the constant ferromagnetic spin states $S \equiv +1$ and $S \equiv -1$, imposing **zero energetic penalty on triangles or any odd cycle**. For $r := J/\alpha \in (6, 8)$ and $\gamma = 0$, every $4$-regular $(0, 2)$-graph (including non-bipartite $4$-regular expanders of girth $\ge 5$ or triangle-containing $(0, 2)$-expanders) attains the exact same minimum energy $N f(4)$ as a flat 2D torus.
   - **(b) Antiferromagnetic odd-cycle frustration & flat 2D manifold selection**: For $J < 0$ on any binary graph $A \in \{0, 1\}^{\binom{N}{2}}$, every collection of $K$ edge-disjoint odd cycles in $G(A)$ incurs irreducible spin frustration energy $\ge 2|J|K$. For $r := |J|/\alpha \in (6, 8)$ and any $\gamma > 0, \eta > 0$, all configurations $(S, A)$ satisfy $H_{\mathrm{cont}}(S, A) \ge N f(4) = N(-2|J| + 6\alpha)$, with equality **if and only if** every connected component of $G(A)$ is a bipartite closed flat Euclidean 2-manifold $\mathbb{Z}^2 / \Gamma$ ($T^2$ or $K^2$) and $S$ is properly alternating on each component.

3. **(Part 3 — Exact Expander vs 2D Spatial Locality Separation)**
   Let $G_N \cong \mathbb{Z}^2 / \Gamma$ be **any** connected simple bipartite closed flat Euclidean 2-manifold of even order $N \ge 18$ (orientable flat torus $T^2$ or non-orientable axial/diagonal flat Klein bottle $K^2$). Then:
   - **(a) Universal $O(\sqrt{N})$ spatial min-bisection upper bound**:
     $$b(G_N) \le 2\sqrt{2N} + 2.$$
   - **(b) Universal $\Omega(\sqrt{N})$ spatial diameter and mean-distance lower bounds**:
     $$\mathrm{diam}(G_N) \ge \left\lceil \frac{\sqrt{2N - 1} - 1}{2} \right\rceil, \qquad \bar{d}(G_N) \ge \frac{1}{N - 1} \left[\sum_{r=1}^{R} 4r^2 + (R + 1)\Big(N - 1 - 2R(R + 1)\Big)\right] = \frac{\sqrt{2}}{3}\sqrt{N} - O(1),$$
     where $R := \max\{r \in \mathbb{Z}_{\ge 0} : 1 + 2r(r + 1) \le N\}$. In particular, every flat 2D manifold satisfies $\bar{d}(G_{36}) \ge \frac{100}{35} \approx 2.8571$ at $N = 36$ and $\bar{d}(G_{48}) \ge \frac{155}{47} \approx 3.2979$ at $N = 48$.
   - **(c) Universal expander bounds & asymptotic locality separation**: For any $4$-regular graph $R_N$ of even order $N$ with edge expansion $h(R_N) \ge c > 0$ and algebraic connectivity $\lambda_2(R_N)$ (smallest nonzero combinatorial Laplacian eigenvalue):
     $$b(R_N) \ge \max\!\left(\frac{c}{2},\; \frac{\lambda_2(R_N)}{4}\right) N, \qquad \mathrm{diam}(R_N) \le 2 \left\lceil \frac{\ln(N/2)}{\ln(1 + c/4)} \right\rceil + 1.$$
     Consequently, along every sequence of connected flat 2D manifolds $\{G_N\}$ and every $4$-regular expander family $\{R_N\}$ with $h(R_N) \ge c > 0$:
     $$\frac{b(G_N)}{b(R_N)} = O\!\left(N^{-1/2}\right) \to 0, \qquad \frac{\mathrm{diam}(G_N)}{\mathrm{diam}(R_N)} = \Omega\!\left(\frac{\sqrt{N}}{\log N}\right) \to \infty, \qquad \frac{\bar{d}(G_N)}{\bar{d}(R_N)} = \Omega\!\left(\frac{\sqrt{N}}{\log N}\right) \to \infty.$$

4. **(Part 4 — Non-Pinched 2D Goldilocks Window)**
   Every 1D cycle blow-up tube $C_{N/2}[2K_1]$ ($N \ge 12$ divisible by $4$) has constant min-bisection $b(C_{N/2}[2K_1]) = 8$ (and $b(C_N) = 2$ for 1D cycles), whereas every rectangular compact flat torus $C_a \square C_b$ ($a, b \ge 6$ even, $b \ge a \ge \sqrt{N}/c_0$) has exact min-bisection $b(C_a \square C_b) = 2a = \Theta(\sqrt{N})$. Thus emergent compact 2D spatial manifolds occupy a unique intermediate bisection scaling class $b = \Theta(\sqrt{N})$ strictly separating them from both 1D pinched chains/tubes ($b = O(1)$) and random expanders ($b = \Theta(N)$).

---

## 3. Proofs

### Proof of Part 1 (Equivariance, Boundary Reduction & Hypercube Collapse)

**(a)** Every sum in $E_{\mathrm{phase1}}(S, W)$ is symmetric over unordered pairs $\{i, j\}$ or vertices $i$, and $(P_\pi W P_\pi^T)^2 = P_\pi W^2 P_\pi^T$, so $E_{\mathrm{phase1}}(P_\pi S, P_\pi W P_\pi^T) = E_{\mathrm{phase1}}(S, W)$. Differentiating with respect to $W$ yields $\nabla_W E_{\mathrm{phase1}}(P_\pi S, P_\pi W P_\pi^T) = P_\pi \nabla_W E_{\mathrm{phase1}}(S, W) P_\pi^T$.

**(b)** If $W = A \in \{0, 1\}^{N \times N}$ with $A_{ii} = 0$, then $A_{ij}(1 - A_{ij}) = 0$ for all $i, j$, $d_i(A) = d_i$, $\sum_j A_{ij}^2 = d_i$, so $\frac{1}{2}(d_i(A)^2 - \sum_j A_{ij}^2) = \frac{1}{2} d_i(d_i - 1) = \binom{d_i}{2}$, and $(A^2)_{uv}$ is the exact common-neighbor count. Furthermore $A(W) = A$, so $H_{\mathrm{cont}}(S, A)$ equals the exact discrete zero-target-degree Hamiltonian of Theorem 19.

**(c)** Fix $S$, $W \in \mathcal{W}_N$, and a pair $u < v$ with $W_{uv} \in (0, 1)$. Consider $g(w) := E_{\mathrm{phase1}}(S, W^{(uv \leftarrow w)})$ for $w \in [0, 1]$, where $W^{(uv \leftarrow w)}$ agrees with $W$ everywhere except at entries $(u, v)$ and $(v, u)$, which are set to $w$.
- The spin term $-J w S_u S_v$ is linear in $w$ (second derivative $0$).
- The multilinear wedge term $\alpha \sum_i \sum_{j < k} W_{ij} W_{ik}$ contains $w = W_{uv}$ only linearly (through products $w W_{uk}$ at vertex $u$ and $w W_{vk}$ at vertex $v$), so its second derivative in $w$ is identically $0$.
- The binarization term $\tau w(1 - w)$ has constant second derivative $-2\tau$.
- For the 2-hop congestion term $E_{\mathrm{cong}}(w) = \eta \sum_{a < b} \max(0, (W^{(uv \leftarrow w)})^2_{ab} - 2)^2$: since $W_{uu} = W_{vv} = 0$, the entry $(W^2)_{uv} = \sum_{k \notin \{u, v\}} W_{uk} W_{kv}$ is independent of $w$. The only unordered pairs $\{a, b\}$ whose $(W^2)_{ab}$ depends on $w$ are $\{u, k\}$ ($k \notin \{u, v\}$), where $(W^2)_{uk}(w) - 2 = W_{vk} w + (c_{uk} - 2)$ (linear in $w$ with slope $s = W_{vk} \ge 0$ and offset $c := c_{uk} - 2$), and $\{v, k\}$ ($k \notin \{u, v\}$), where $(W^2)_{vk}(w) - 2 = W_{uk} w + (c_{vk} - 2)$ (slope $s = W_{uk} \ge 0$, offset $c := c_{vk} - 2$). For each $f(w) := \max(0, s w + c)^2$ with $s \ge 0$:
  - if $s W_{uv} + c < 0$, then $f \equiv 0$ on a neighborhood of $W_{uv}$ (both one-sided second derivatives are $0$);
  - if $s W_{uv} + c > 0$, then $f''(W_{uv}) = 2 s^2$ on a neighborhood of $W_{uv}$;
  - if $s W_{uv} + c = 0$, then the left second derivative is $0$ and the right second derivative is $2 s^2$.
  Therefore, for sufficiently small $\varepsilon > 0$ (such that $W_{uv} \pm \varepsilon \in [0, 1]$ and no inactive pair with $(W^2)_{ab} < 2$ crosses $2$),
  $$\frac{g(W_{uv} + \varepsilon) + g(W_{uv} - \varepsilon) - 2 g(W_{uv})}{\varepsilon^2} \le -2\tau + 2\eta \sum_{k \notin \{u, v\}} \Big(W_{vk}^2\,\mathbf{1}\big[(W^2)_{uk} \ge 2\big] + W_{uk}^2\,\mathbf{1}\big[(W^2)_{vk} \ge 2\big]\Big) < 0.$$
  Hence $\min(g(W_{uv} + \varepsilon), g(W_{uv} - \varepsilon)) < g(W_{uv})$, proving $W$ cannot be a local minimum of $E_{\mathrm{phase1}}(S, \cdot)$. Note also that $\sum_{k \notin \{u,v\}} (W_{vk}^2 + W_{uk}^2) \le \sum_k (W_{vk} + W_{uk}) \le d_u(W) + d_v(W) \le 2 D_{\max}$, giving the sufficient global condition $\tau > 2\eta D_{\max}$. $\square$

---

### Proof of Part 2 (Hebbian-Positive vs Antiferromagnetic Asymmetry)

**(a)** Since $J > 0$ and $W_{ij} \ge 0$ for all $i < j$, $-J W_{ij} S_i S_j \ge -J W_{ij}$ term-by-term for every $S \in \{-1, +1\}^N$, with simultaneous equality across all pairs achieved by $S \equiv +1$ and $S \equiv -1$ regardless of $W$. Across the full continuous hypercube $W \in \mathcal{W}_N$, the congestion and binarization terms are nonnegative, while the multilinear spin-plus-wedge functional $E_0(W) := -J \sum_{i<j} W_{ij} + \alpha \sum_i \sum_{j<k} W_{ij} W_{ik}$ is coordinate-wise affine in each $W_{uv} \in [0, 1]$ and hence attains its global minimum at an extreme point $A \in \{0, 1\}^{\binom{N}{2}}$, giving $E_{\mathrm{phase1}}(S, W) \ge \min_A E_0(A) = \min_A \sum_{i=1}^N f(d_i) = N f(4)$, where $f(d) = -\frac{J}{2}d + \alpha \binom{d}{2}$ has its unique integer minimum at $d = 4$ for $r = J/\alpha \in (6, 8)$. Thus at $\gamma = 0$, every binary $4$-regular graph with off-diagonal $\max_{u \neq v}(A^2)_{uv} \le 2$ (including any non-bipartite $4$-regular graph of girth $\ge 5$ or any triangle-containing $(0, 2)$-graph, which can have arbitrarily strong expansion $h(G) = \Theta(1)$) achieves the global ground-state energy $N f(4)$ over all of $\{-1, +1\}^N \times \mathcal{W}_N$.

**(b)** For $J < 0$ on any binary graph $G(A)$, every odd cycle $C = (v_0, v_1, \dots, v_{2k}, v_0)$ satisfies $\prod_{r=0}^{2k} (S_{v_r} S_{v_{r+1}}) = \prod_{r=0}^{2k} S_{v_r}^2 = +1$, so at least one edge $e \in C$ has $S_u S_v = +1$, contributing $|J|(1 + S_u S_v) = 2|J|$ above the unfrustrated bound $-|J|$. For $K$ edge-disjoint odd cycles, these contributions sum to $\ge 2|J|K$. The exact ground-state characterization at $r = |J|/\alpha \in (6, 8)$ with $\gamma, \eta > 0$ follows directly from Theorem 19 Part 3 and Theorem 1. $\square$

---

### Proof of Part 3 (Exact Expander vs 2D Spatial Locality Separation)

#### Proof of (a): Universal $b(G_N) \le 2\sqrt{2N} + 2$ for Every Flat 2D Manifold
By the Bieberbach classification of torsion-free index-$N$ subgroups $\Gamma \le \mathrm{Isom}(\mathbb{Z}^2)$ (reviewed in Theorem 18 Section 2), every connected simple bipartite flat 2-manifold $G_N \cong \mathbb{Z}^2 / \Gamma$ of even order $N \ge 18$ belongs to exactly one of three geometric types:

1. **Flat Tori ($G_N = \mathbb{Z}^2 / \Lambda$, $\Lambda \le \mathbb{Z}^2$, $\det \Lambda = N$)**:
   The $\ell_1$-ball $B_1(R) := \{(x, y) \in \mathbb{R}^2 : |x| + |y| \le R\}$ is convex, centrally symmetric, and has Euclidean area $2R^2$. Setting $R = \sqrt{2N}$ gives $\mathrm{Area}(B_1(R)) = 4N = 4\det(\Lambda)$. By Minkowski's Convex Body Theorem, $\Lambda$ contains a nonzero lattice vector $v_1 = (p, q) \in \Lambda \setminus \{0\}$ with $\|v_1\|_1 = |p| + |q| \le \sqrt{2N}$. Replacing $v_1$ by a shortest nonzero vector in $\Lambda$ ensures $v_1$ is $\Lambda$-primitive (so $\Lambda = \mathbb{Z} v_1 \oplus \mathbb{Z} v_2$ for some $v_2 \in \Lambda$ with $|\det(v_1, v_2)| = N$).

   Let $g := \gcd(|p|, |q|) \ge 1$, put $(p_0, q_0) := (p/g, q/g)$ (so $\gcd(|p_0|, |q_0|) = 1$), and set $M := N / g = |\det((p_0, q_0), v_2)| \in \mathbb{Z}_{\ge 1}$. Consider the group homomorphism $h: \mathbb{Z}^2 \to \mathbb{Z}_M$ defined by $h(x, y) := q_0 x - p_0 y \pmod M$. Both $h(v_1) = g(q_0 p_0 - p_0 q_0) = 0$ and $h(v_2) = \pm M \equiv 0 \pmod M$, so $h$ descends to a surjective homomorphism $h: \mathbb{Z}^2 / \Lambda \to \mathbb{Z}_M$ (surjective because $\gcd(|p_0|, |q_0|) = 1$), whose fibers $L_r := h^{-1}(r)$ ($r \in \mathbb{Z}_M$) all have exact cardinality $|L_r| = N / M = g$.
   - Every horizontal step $(x, y) \mapsto (x + 1, y)$ shifts $h$ by $s_1 \equiv q_0 \pmod M$, and every vertical step $(x, y) \mapsto (x, y + 1)$ shifts $h$ by $s_2 \equiv -p_0 \pmod M$. Choosing the unique representatives $\tilde{s}_1, \tilde{s}_2 \in (-\frac{M}{2}, \frac{M}{2}]$ satisfies $|\tilde{s}_1| \le |q_0|$ and $|\tilde{s}_2| \le |p_0|$.
   - **Subcase $M$ even**: Define $U := \bigcup_{r=0}^{M/2 - 1} L_r$, which has exact size $|U| = g \cdot (M/2) = N/2$. For any shift $\tilde{s}$ with $|\tilde{s}| \le M/2$, a directed step $r \to r + \tilde{s} \pmod M$ crosses between $\{0, \dots, M/2 - 1\}$ and $\{M/2, \dots, M - 1\}$ for exactly $2|\tilde{s}|$ residues $r \in \mathbb{Z}_M$ (namely $|\tilde{s}|$ leaving and $|\tilde{s}|$ entering). Since each fiber $L_r$ has $g$ vertices, the exact cut size is
     $$|E(U, V \setminus U)| = 2g(|\tilde{s}_1| + |\tilde{s}_2|) \le 2g(|q_0| + |p_0|) = 2\|v_1\|_1 \le 2\sqrt{2N}.$$
   - **Subcase $M$ odd** (hence $g = N/M$ is even): Let $r^* := (M - 1)/2$. Define $U := \bigcup_{r=0}^{r^* - 1} L_r \cup H_+$, where $H_+ \subset L_{r^*}$ has size $g/2$ ($|U| = N/2$).
     - If $p_0 \neq 0$ and $q_0 \neq 0$, then since $\|v_1\|_1 = g(|p_0| + |q_0|) \le \sqrt{2N}$ and $N \ge 18$, we have $0 < |p_0|, |q_0| < \sqrt{2N}/g < N/g = M$ (because $\sqrt{2N} < N$ for all $N > 2$), so neither $q_0$ nor $-p_0$ is divisible by $M$ (hence $\tilde{s}_1 \neq 0, \tilde{s}_2 \neq 0$ and zero edges lie inside $L_{r^*}$). For each nonzero shift $\tilde{s} \in [1, (M - 1)/2]$, edges leaving $L_{r^* - \tilde{s}}$ land in $L_{r^*}$ ($g/2$ cross to $L_{r^*} \setminus H_+$), edges from the $\tilde{s} - 1$ layers $r \in [r^* - \tilde{s} + 1, r^* - 1]$ cross to $\bigcup_{r > r^*} L_r$ ($g(\tilde{s} - 1)$ edges), edges from $H_+$ cross to $L_{r^* + \tilde{s}}$ ($g/2$ edges), and edges from the $\tilde{s}$ layers $r \in [M - \tilde{s}, M - 1]$ cross to $\bigcup_{r < r^*} L_r$ ($g\tilde{s}$ edges), summing to exactly $2g|\tilde{s}|$ crossing edges. Thus $|E(U, V \setminus U)| = 2g(|\tilde{s}_1| + |\tilde{s}_2|) \le 2\|v_1\|_1 \le 2\sqrt{2N}$.
     - If $p_0 = 0$ or $q_0 = 0$, then $L_{r^*}$ is a single cycle $C_g$ (along the zero-shift coordinate), and choosing $H_+$ to be a contiguous arc of $g/2$ vertices on $C_g$ contributes exactly $2$ intra-layer edges while the nonzero-shift coordinate contributes $2g \cdot 1 = 2\|v_1\|_1$ edges, giving $|E(U, V \setminus U)| = 2\|v_1\|_1 + 2 \le 2\sqrt{2N} + 2$.

2. **Axial Flat Klein Bottles (`axial(p, q, k)`, $pq = N$, $k \in \{0, 1\}$, $\gamma(x, y) = (x + p, -y + k)$)**:
   Represent $V = \{0, \dots, p - 1\} \times \mathbb{Z}_q$ with seam $(p - 1, y) \sim (0, -y + k \bmod q)$.
   - **Cut 1 (along $x$)**: Take $U_1 := \{(x, y) : x < \lfloor p/2 \rfloor\}$ if $p$ is even (exact cut $2q$), or add $\{( \lfloor p/2 \rfloor, y) : 0 \le y < q/2\}$ if $p$ is odd (so $q$ is even; exact cut $2q + 2$). Hence $c_1 \le 2q + 2$.
   - **Cut 2 (reflection-symmetric along $y$)**:
     - If $q$ is even, take $U_2 := \{0, \dots, p - 1\} \times Y$, where $Y$ is a contiguous arc of $q/2$ residues in $\mathbb{Z}_q$ starting at $y_0 := \lfloor(k - q/2 + 1)/2\rfloor$. Under $y \mapsto -y + k \pmod q$, at most one element of $Y$ maps outside $Y$, so the glide seam contributes at most $2$ edges while the two horizontal arc boundaries contribute $2p$ edges, giving $c_2 \le 2p + 2$.
     - If $q$ is odd (so $p$ is even), let $y_{\mathrm{fix}} \in \mathbb{Z}_q$ be the unique fixed point of $y \mapsto -y + k \pmod q$, take a contiguous arc $Y$ of $(q - 1)/2$ residues centered at $y_{\mathrm{fix}}$ (starting at $y_0 := (y_{\mathrm{fix}} - \lfloor(q - 3)/4\rfloor) \bmod q$), and add the half-layer $\{(x, y_{\mathrm{mid}}) : 0 \le x < p/2\}$ on the adjacent layer $y_{\mathrm{mid}} := (y_0 + (q - 1)/2) \bmod q$. The horizontal boundaries contribute $2p$ edges and the split layer endpoints/seam contribute at most $4$ edges, giving $c_2 \le 2p + 4$.
   Since $N = pq \ge 18$, $\min(c_1, c_2) \le 2\min(p, q) + 4 \le 2\sqrt{N} + 4 < 2\sqrt{2N} + 2$ (as $2(\sqrt{2} - 1)\sqrt{N} > 3.5 > 2$ for all $N \ge 18$).

3. **Diagonal Flat Klein Bottles (`diagonal(p, q, 0)`, $pq = N$, $p$ even, $q \ge 3$)**:
   In parity-locked coordinates $u \in \{0, \dots, p - 1\}$, $v \in \mathbb{Z}_{2q}$, $u \equiv v \pmod 2$, with glide seam $(p - 1, v) \to (0, (-v + p) \bmod 2q)$ and neighbors $(u \pm 1, v \pm 1)$:
   - **Cut 1 (along $u$)**: $U_1 := \{(u, v) : u < p/2\}$ has exact size $N/2$ and exact cut $c_1 = 4q$ ($2q$ edges at $u = p/2 - 1 \to p/2$ and $2q$ edges at the seam $u = p - 1 \to 0$).
   - **Cut 2 (reflection-symmetric along $v$)**: Take $U_2 := \{(u, v) : v \in V_{\mathrm{arc}}\}$, where $V_{\mathrm{arc}}$ is the contiguous arc of $q$ consecutive residues in $\mathbb{Z}_{2q}$ starting at $(p/2 - \lfloor q/2 \rfloor) \bmod 2q$. Since each $v$-layer has $p/2$ vertices, $|U_2| = q(p/2) = N/2$. The two $v$-boundaries each contribute $2(p/2) = p$ edges ($2p$ total), and under $v \mapsto -v + p \pmod{2q}$, $V_{\mathrm{arc}}$ is strictly invariant when $q$ is odd ($0$ seam crossings) and has a single unmatched boundary layer when $q$ is even ($\le 2$ seam crossings), giving $c_2 \le 2p + 2$.
   By AM-GM, $\min(4q, 2p) \le \sqrt{4q \cdot 2p} = 2\sqrt{2N}$, so $\min(c_1, c_2) \le 2\sqrt{2N} + 2$.

Combining all three cases proves $b(G_N) \le 2\sqrt{2N} + 2$ for every connected simple bipartite flat 2-manifold of even order $N \ge 18$. $\square$

#### Proof of (b): Universal $\Omega(\sqrt{N})$ Diameter & Mean-Distance Lower Bounds
Every connected flat 2-manifold $G_N \cong \mathbb{Z}^2 / \Gamma$ admits a surjective $1$-Lipschitz graph covering map $\pi: \mathbb{Z}^2 \to G_N$. In $\mathbb{Z}^2$, the sphere of radius $r \ge 1$ around the origin has exact cardinality $4r$, and the closed ball of radius $r$ has exact cardinality $|B_{\mathbb{Z}^2}(r)| = 1 + \sum_{k=1}^r 4k = 1 + 2r(r + 1)$. Hence for every vertex $v \in V(G_N)$ and every $r \ge 0$, $|B_{G_N}(v, r)| \le 1 + 2r(r + 1)$.
- Setting $r = D := \mathrm{diam}(G_N)$ yields $1 + 2D(D + 1) \ge N$, i.e. $D \ge \lceil(\sqrt{2N - 1} - 1)/2\rceil$.
- For any fixed $v \in V(G_N)$, let $n_r := |\{w \in V(G_N) : d_{G_N}(v, w) = r\}|$. Then $n_0 = 1$, $\sum_{r \ge 1} n_r = N - 1$, and $\sum_{k=1}^r n_k \le 2r(r + 1)$ for all $r \ge 1$. By Abel summation, $\sum_{r \ge 1} r n_r$ is minimized by greedily saturating the smallest radii ($n_r = 4r$ for $1 \le r \le R$, and $n_{R+1} = N - 1 - 2R(R + 1)$), yielding
  $$\frac{1}{N - 1} \sum_{w \neq v} d_{G_N}(v, w) \ge \frac{1}{N - 1} \left[\sum_{r=1}^R 4r^2 + (R + 1)\big(N - 1 - 2R(R + 1)\big)\right].$$
  Averaging over all $v \in V(G_N)$ gives the exact lower bound on $\bar{d}(G_N)$. Since $R = \sqrt{N/2} - O(1)$ and $\sum_{r=1}^R 4r^2 = \frac{4}{3} R^3 + O(R^2) = \frac{\sqrt{2}}{3} N^{3/2} - O(N)$, we obtain $\bar{d}(G_N) \ge \frac{\sqrt{2}}{3}\sqrt{N} - O(1)$. $\square$

#### Proof of (c): Expander Lower Bounds & Separation
Let $R_N$ be any $4$-regular graph of even order $N$ with $h(R_N) \ge c > 0$ and combinatorial Laplacian $L$ (smallest nonzero eigenvalue $\lambda_2(R_N)$).
1. **Bisection lower bound**: Directly from the definition of $h(R_N)$, every bisection $|U| = N/2$ satisfies $|E(U, V \setminus U)| \ge h(R_N)(N/2) \ge \frac{c}{2} N$. Independently, for any bisection $U$ with indicator $x \in \{-1, +1\}^N$ ($x_i = +1$ on $U$, $-1$ on $V \setminus U$), $\sum_i x_i = 0$ and $\|x\|_2^2 = N$, so by the Courant–Fischer Rayleigh quotient,
   $$4 |E(U, V \setminus U)| = \sum_{\{u, v\} \in E} (x_u - x_v)^2 = x^T L x \ge \lambda_2(R_N) \|x\|_2^2 = \lambda_2(R_N) N \implies b(R_N) \ge \frac{\lambda_2(R_N)}{4} N.$$
2. **Diameter upper bound**: For any vertex $u$ and any radius $r \ge 0$ with $|B(u, r)| \le N/2$, the edge boundary satisfies $|E(B(u, r), V \setminus B(u, r))| \ge c |B(u, r)|$. Since $R_N$ is $4$-regular, each vertex outside $B(u, r)$ can receive at most $4$ edges from $B(u, r)$, so $|B(u, r + 1)| \ge (1 + c/4)|B(u, r)|$. Let $k := \lceil \frac{\ln(N/2)}{\ln(1 + c/4)} \rceil$; then $(1 + c/4)^k \ge N/2$, so for every $u, v \in V(R_N)$ we have $|B(u, k)| \ge N/2$ and $|B(v, k)| \ge N/2$. If $B(u, k) \cap B(v, k) \neq \emptyset$, then $d_{R_N}(u, v) \le 2k$. Otherwise $B(u, k)$ and $B(v, k)$ are disjoint subsets of exact cardinality $N/2$ partitioning $V(R_N)$, so edge expansion guarantees $|E(B(u, k), B(v, k))| \ge c(N/2) > 0$, giving an edge between them and hence $d_{R_N}(u, v) \le 2k + 1 = 2\lceil \frac{\ln(N/2)}{\ln(1 + c/4)} \rceil + 1 = O(\log N)$. Since $\bar{d}(R_N) \le \mathrm{diam}(R_N)$, dividing the bounds in (a)–(b) by those in (c) yields all three asymptotic separations. $\square$

---

### Proof of Part 4 (Non-Pinched 2D Goldilocks Window)

- On $C_{N/2}[2K_1]$ ($N = 4L$, $L \ge 3$), cutting the base cycle $C_{2L}$ into two contiguous arcs of length $L$ cuts $2$ base edges, each representing a $K_{2,2}$ ($4$ edges), giving $b(C_{2L}[2K_1]) \le 8$. For the matching lower bound across *every* bisection $U$ ($|U| = 2L$, including disconnected $U$), write $a_i := |U \cap F_i| \in \{0, 1, 2\}$ for each $2$-vertex fiber $F_i$ ($i \in \mathbb{Z}_{2L}$), with $\sum_i a_i = 2L$. Every base edge $\{i, i+1\}$ contributes $a_i(2 - a_{i+1}) + (2 - a_i)a_{i+1} \ge 2|a_i - a_{i+1}|$ crossing edges, and equals $2$ whenever $a_i = a_{i+1} = 1$:
  - If all $a_i = 1$, the cut is $2(2L) = 4L \ge 12 > 8$.
  - If some $a_i \in \{0, 2\}$ and no fiber has $a_j = 1$, then both $0$-fibers and $2$-fibers occur around the cycle $C_{2L}$, forcing at least two transitions $0 \leftrightarrow 2$, each contributing $4$ edges ($\ge 8$ total).
  - If some fiber has $a_i = 1$ and some has $a_j \neq 1$, every maximal run of $1$-fibers has length $r \ge 1$ (contributing $2(r - 1)$ interior edges plus $2 + 2 = 4$ boundary edges; if both endpoints are $0$ and $2$ there must be at least two distinct transitions around the cycle, giving $\ge 8$ total across all runs).
  Hence $b(C_{2L}[2K_1]) = 8$ identically for all $L \ge 3$.
- On $C_a \square C_b$ ($a, b \ge 6$ even, $a \le b$), the exact Bollobás–Leader discrete isoperimetric theorem on the discrete 2-torus gives $b(C_a \square C_b) = 2a$ (matching the explicit $a \times (b/2)$ cylinder cut). For compact aspect ratio $b/a \le c_0^2$, $a \ge \sqrt{N}/c_0$, hence $b(C_a \square C_b) = 2a = \Theta(\sqrt{N})$, strictly above $O(1)$ 1D tubes and strictly below $\Theta(N)$ random expanders. $\square$
