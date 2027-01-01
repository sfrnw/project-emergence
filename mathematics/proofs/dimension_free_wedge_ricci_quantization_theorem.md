# Theorem 19: Exact Mixed-Degree Ollivier–Ricci Quantization, Dimensional Staircase, and Curvature-Forced 2D Valence Jump Without a Target-4 Prior

**Status**: `DERIVED (CERTIFIED — Role 6 Audited 2026-12-28)`  
**Date**: 2026-12-28  
**Audit**: [adversarial_review_exp054.md](../../reports/negative_results/adversarial_review_exp054.md)  
**Related Proofs**: [Theorem 1 (`cn2_ricci_flat_surface_theorem.md`)](cn2_ricci_flat_surface_theorem.md), [Theorem 13 (`ricci_flat_quantization_and_k23_nonmanifolds.md`)](ricci_flat_quantization_and_k23_nonmanifolds.md), [Theorem 18 (`unconstrained_flat_surface_fission_theorem.md`)](unconstrained_flat_surface_fission_theorem.md)  
**Companion Experiment**: [EXP-054](../../experiments/EXP-054/SPECIFICATION.md)

---

## 1. Setup and Statement

Let $\mathcal{G}_N$ be the set of all simple undirected graphs on $V = \{1, \dots, N\}$ (connected or disconnected), and consider the **target-degree-free, coordinate-free, connectivity-free** local Hamiltonian on $(S, G) \in \{-1, +1\}^N \times \mathcal{G}_N$:
$$H(S, G) = -J\sum_{\{i,j\}\in E(G)} S_i S_j + \alpha \sum_{i=1}^N \binom{d_i}{2} + \gamma \sum_{e\in E(G)} \kappa_{\mathrm{OR}}^{(1/2)}(e)^2 + \eta \sum_{u<v} \max\!\big(0, (A^2)_{uv} - 2\big)^2$$
with antiferromagnetic spin coupling $J < 0$, 1-hop vertex wedge-congestion cost $\alpha > 0$ (counting pairs of incident edges centered at vertex $i$), lazy ($\alpha_{\mathrm{lazy}} = 1/2$) Ollivier–Ricci flatness weight $\gamma > 0$, 2-hop pair-congestion weight $\eta > 0$, and continuous dimensionless coupling ratio
$$r := \frac{|J|}{\alpha} > 0.$$

**Transparency Remark (Completing the Square).** No target degree integer (`2`, `4`, `6`, ...) appears anywhere in $H(S, G)$. Defining the single-vertex effective degree potential for unfrustrated antiferromagnetic edges
$$f(d) := -\frac{|J|}{2}\,d + \alpha\binom{d}{2} = \frac{\alpha}{2}\,d(d - 1 - r) = \frac{\alpha}{2}\left(d - \frac{r+1}{2}\right)^2 - \frac{\alpha(r+1)^2}{8},$$
we note transparently that varying the continuous ratio $r = |J|/\alpha$ smoothly shifts the continuous vertex parabola center $d^*(r) = (r + 1)/2$ across all positive real numbers. The nontrivial mathematical content of Theorem 19 is that exact lazy Ollivier–Ricci flatness + 2-hop congestion:
1. obeys an **exact closed-form mixed-degree curvature law** across all bipartite $(0, 2)$-graphs;
2. **strictly forbids all odd-degree regular flat phases ($d = 1, 3, 5, \dots$)** by link-graph perfect-matching parity;
3. **completely classifies all flat bipartite $(0, 2)$-graphs** into even-regular cross-polytopal manifolds ($d = 2D$) and $\{2, 4\}$-mixed diagonal-boundary flat 2D strips/necklaces (whose energy per vertex is strictly a convex combination of $D=1$ and $D=2$);
4. **quantizes ground states into an exact even-degree dimensional staircase** $d = 2D$ ($D = 1, 2, 3, \dots$) across $r \in (4D - 2, 4D)$ for every $\gamma, \eta > 0$; and
5. even inside the **odd-degree window $r \in (5.5, 6)$** where $f(d)$ strictly prefers **$d = 3$** ($d^*(r) \in (3.25, 3.5)$), **forces a curvature-induced valence jump $d = 3 \to d = 4$** onto closed flat Euclidean 2-manifolds above the sharp boundary-strip threshold $\gamma > 72(6 - r)\alpha$.

---

### Main Theorem (Mixed-Degree Curvature Quantization & Zero-Target-Degree Dimensional Staircase)

1. **(Part 1 — Exact Universal Mixed-Degree Curvature Law)** Let $G$ be any simple bipartite graph satisfying $\max_{u \neq v} (A^2)_{uv} \le 2$ (a bipartite $(0, 2)$-graph), and let $e = (u, v) \in E(G)$ have endpoint degrees $1 \le d_u \le d_v$. Let $M(e)$ denote the number of $4$-cycles in $G$ containing $e$. Then $0 \le M(e) \le d_u - 1$, the edges between $N(u)\setminus\{v\}$ and $N(v)\setminus\{u\}$ form a matching of size $M(e)$, and the exact lazy ($\alpha_{\mathrm{lazy}} = 1/2$) Ollivier–Ricci curvature of $e$ is
   $$\kappa_{\mathrm{OR}}^{(1/2)}(u, v) = \frac{1}{d_u} + \frac{1 + M(e)}{d_v} - 1.$$

2. **(Part 2 — Complete Classification of Connected Flat Bipartite $(0, 2)$-Graphs & Odd-Degree Exclusion)** A nontrivial ($|V| \ge 2$) connected simple bipartite $(0, 2)$-graph $G$ satisfies $\kappa_{\mathrm{OR}}^{(1/2)}(e) = 0$ on every edge **if and only if** $G$ belongs to exactly one of two disjoint families:
   - **(a) Even-degree regular cross-polytopal manifolds ($d = 2D$, $D \in \mathbb{Z}_{\ge 1}$)**: $G$ is $2D$-regular, every edge lies in $M(e) = 2D - 2$ four-cycles, and every vertex link $L(v)$ is isomorphic to the $D$-dimensional cross-polytope 1-skeleton $K_{2,2,\dots,2}$ (the complement of a perfect matching on $2D$ vertices). In particular:
     - $D = 1$ ($d = 2$): even cycles $C_{2m}$ ($2m \ge 6$);
     - $D = 2$ ($d = 4$): closed flat Euclidean square 2-manifolds $\mathbb{Z}^2 / \Gamma$ (tori and Klein bottles, by Theorem 1);
     - $D = 3$ ($d = 6$): bipartite $6$-regular octahedral-link $(0, 2)$-graphs (including closed flat Euclidean cubical 3-manifolds $\mathbb{Z}^3/\Gamma$, existing already at $N = 38, 42, 46, 48, \dots$);
     - **No odd-degree regular flat graph ($d = 1, 3, 5, \dots$) exists.**
   - **(b) $\{2, 4\}$-mixed diagonal-boundary flat 2D complexes**: Every vertex has degree in $\{2, 4\}$ (with both degrees present), no $(2, 2)$-edge occurs, every $(2, 4)$-edge has $M(e) = 1$, every $(4, 4)$-edge has $M(e) = 2$, and every degree-$4$ vertex $v$ has an even number $k_2(v) \in \{0, 2, 4\}$ of degree-$2$ neighbors with link $L(v) \in \{C_4, P_4, 2K_2\}$ respectively. Both extremes are realized explicitly: $k_2 \equiv 4$ gives $(2, 4)$-biregular $m$-square necklaces ($m \ge 3, N = 3m$), while $k_2 \in \{0, 2\}$ realizes **flat 2D Euclidean strips with diagonal zig-zag degree-$2$ boundaries** ($u = x + y \in \{0, 1, \dots, W\}$, $v = x - y \in \mathbb{Z}_{2L}$, $u \equiv v \pmod 2$, $W \ge 3, L \ge 3$). Every graph in family (b) has strictly mixed fraction $p_2 \in (0, 1)$ of degree-$2$ vertices and energy per vertex $p_2 f(2) + (1 - p_2) f(4)$ strictly between $D = 1$ and $D = 2$ for every $r \neq 5$.

3. **(Part 3 — Exact Zero-Target-Degree Dimensional Staircase)** For every integer $D \ge 1$, every coupling ratio $r = |J|/\alpha \in (4D - 2, 4D)$, and **every** $\gamma > 0, \eta > 0$, all configurations $(S, G) \in \{-1, +1\}^N \times \mathcal{G}_N$ satisfy
   $$H(S, G) \ge N \cdot \big(-D|J| + D(2D - 1)\alpha\big),$$
   with equality **if and only if** every connected component of $G$ is a bipartite $2D$-regular flat $(0, 2)$-graph with cross-polytopal vertex links $K_{2,\dots,2}$ (1D circles for $r \in (2, 4)$; closed flat 2D tori and Klein bottles for $r \in (6, 8)$; 3D octahedral-link flat $(0, 2)$-graphs for $r \in (10, 12)$) and $S$ is a proper alternating spin coloring on each component.

4. **(Part 4 — Odd-Degree Curvature Floor & Sharp Curvature-Forced Valence Jump $d = 3 \to d = 4$)**
   - **(a) Universal odd-degree regular floor**: Every $(2D + 1)$-regular bipartite $(0, 2)$-graph on $N$ vertices contains at least $N/2$ edges with $|\kappa_{\mathrm{OR}}^{(1/2)}(e)| \ge \frac{1}{2D + 1}$, incurring curvature energy at least $\frac{\gamma}{2(2D+1)^2} N$. At the odd-window midpoint $r = 4D + 1$, every $(2D+1)$-regular bipartite $(0, 2)$-graph is strictly beaten by both even dimensions $D$ and $D+1$ whenever $\gamma > (2D + 1)^2 \alpha$.
   - **(b) Sharp curvature-forced jump $d = 3 \to d = 4$ across ALL mixed-degree bipartite $(0, 2)$-graphs**: Fix any $r \in (5.5, 6)$ (where the vertex potential $f(d)$ has its **strict unique global minimum at $d = 3$**, beating $d = 4$ by $s_3 := f(4) - f(3) = \frac{\alpha}{2}(6 - r) > 0$). Across **all** bipartite $(0, 2)$-graphs $G$ of arbitrary (possibly mixed) degree sequence and all spin colorings $S$:
     - If $\gamma > 72(6 - r)\alpha$, then $H(S, G) \ge N f(4)$, with equality **if and only if** every connected component of $G$ is a closed flat Euclidean 2-manifold ($d = 4$, torus or Klein bottle) and $S$ is properly alternating.
     - This threshold is **sharp**: for every $\gamma < 72(6 - r)\alpha$, the flat strip with axial boundary $C_m \square P_k$ ($m \ge 6$ even, $k \ge 3$; interior degree $4$, boundary degree $3$) strictly beats every closed flat 2-manifold:
       $$H(S_{\mathrm{alt}}, C_m \square P_k) = N f(4) + 2m\left(\frac{\gamma}{144} - \frac{\alpha(6 - r)}{2}\right) < N f(4).$$

---

## 2. Proof of Part 1 (Exact Mixed-Degree Curvature Law)

Let $e = (u, v) \in E(G)$ in a simple bipartite $(0, 2)$-graph with $1 \le d_u \le d_v$. Set $A := N(u)\setminus\{v\}$ ($|A| = d_u - 1$) and $B := N(v)\setminus\{u\}$ ($|B| = d_v - 1$). Because $G$ is bipartite, $N(u) \cap N(v) = \emptyset$, so $\{u\}, \{v\}, A, B$ are pairwise disjoint. Any 4-cycle through $(u, v)$ has the form $(u, v, y, x)$ with $x \in A$, $y \in B$, and $(x, y) \in E(G)$. Let $H_e$ be the bipartite subgraph of edges between $A$ and $B$. For any $x \in A$, $(A^2)_{x, v} = 1 + |N(x) \cap B| \le 2$ (the $1$ coming from $x - u - v$), so $\deg_{H_e}(x) \le 1$; symmetrically $\deg_{H_e}(y) \le 1$ for every $y \in B$. Thus $H_e$ is a matching of size $M(e) \le \min(|A|, |B|) = d_u - 1$.

Write $B = B_{\mathrm{m}} \sqcup B_{\mathrm{u}}$ for the $M(e)$ matched and $d_v - 1 - M(e)$ unmatched vertices of $B$, and similarly $A = A_{\mathrm{m}} \sqcup A_{\mathrm{u}}$. Shortest-path distances in $G$ satisfy:
- $d_G(u, v) = 1$;
- $d_G(u, y) = 2$ for all $y \in B$ (via $v$; impossible to be $1$ by bipartiteness);
- $d_G(x, v) = 2$ for all $x \in A$ (via $u$);
- $d_G(x, y) = 1$ if $(x, y) \in H_e$, and $d_G(x, y) = 3$ if $(x, y) \notin H_e$ (odd distance $\ge 3$ by bipartiteness, attained by $x - u - v - y$).

Under the lazy ($\alpha_{\mathrm{lazy}} = 1/2$) transition measures $\mu_u = \frac{1}{2}\delta_u + \frac{1}{2d_u}\sum_{w \in N(u)}\delta_w$ and $\mu_v = \frac{1}{2}\delta_v + \frac{1}{2d_v}\sum_{w \in N(v)}\delta_w$, cancelling the shared point masses $\min(\frac{1}{2}, \frac{1}{2d_v}) = \frac{1}{2d_v}$ at $u$ and $\min(\frac{1}{2d_u}, \frac{1}{2}) = \frac{1}{2d_u}$ at $v$ leaves positive excess $\mu_u^+$ on $\{u\} \cup A$ and positive deficit $\mu_v^-$ on $\{v\} \cup B$:
$$\mu_u^+(u) = \frac{d_v - 1}{2 d_v},\quad \mu_u^+(x) = \frac{1}{2 d_u}\ (x \in A),\qquad \mu_v^-(v) = \frac{d_u - 1}{2 d_u},\quad \mu_v^-(y) = \frac{1}{2 d_v}\ (y \in B).$$

**Primal Upper Bound.** Since $d_u \le d_v$ and $M(e) \le d_u - 1$, we have $\frac{1}{2d_v} \le \frac{1}{2d_u}$ and $\frac{M(e)}{2d_v} \le \frac{d_u - 1}{2d_u} \le \frac{d_v - 1}{2d_v}$. Define the valid transport plan $\pi$ from $\mu_u^+$ to $\mu_v^-$:
1. Across each of the $M(e)$ matched edges $(x, y) \in H_e$, send mass $\frac{1}{2d_v}$ at distance $1$.
2. From each matched $x \in A_{\mathrm{m}}$, send the remaining excess $\frac{1}{2d_u} - \frac{1}{2d_v} \ge 0$ to $v$ at distance $2$; from each unmatched $x \in A_{\mathrm{u}}$, send all $\frac{1}{2d_u}$ to $v$ at distance $2$. Total mass sent from $A$ to $v$ is $\frac{d_u - 1}{2d_u} - \frac{M(e)}{2d_v} \ge 0$.
3. From $u$ to each unmatched $y \in B_{\mathrm{u}}$, send mass $\frac{1}{2d_v}$ at distance $2$ (total $\frac{d_v - 1 - M(e)}{2d_v}$).
4. Send the remaining excess $\frac{M(e)}{2d_v}$ at $u$ directly to the remaining deficit $\frac{M(e)}{2d_v}$ at $v$ at distance $1$.

Summing the transport costs gives
$$W_1(\mu_u, \mu_v) \le \frac{M(e)}{2 d_v}\cdot 1 + \left(\frac{d_u - 1}{2 d_u} - \frac{M(e)}{2 d_v}\right)\cdot 2 + \frac{d_v - 1 - M(e)}{2 d_v}\cdot 2 + \frac{M(e)}{2 d_v}\cdot 1 = 2 - \frac{1}{d_u} - \frac{1 + M(e)}{d_v}.$$

**Kantorovich Dual Lower Bound.** On $S_e := \{u, v\} \cup A \cup B$, define $\phi: S_e \to \mathbb{Z}$ by
$$\phi(u) = 1,\qquad \phi(v) = 0,\qquad \phi(x) = 2\ (\forall x \in A),\qquad \phi(y) = 1\ (\forall y \in B_{\mathrm{m}}),\qquad \phi(y) = -1\ (\forall y \in B_{\mathrm{u}}).$$
We verify $|\phi(p) - \phi(q)| \le d_G(p, q)$ for every distinct pair $p, q \in S_e$:
- Same bipartition class ($d_G(p, q) \ge 2$): on $\{v\} \cup A$, $\phi \in \{0, 2\}$ has spread $2 \le d_G$; on $\{u\} \cup B$, $\phi \in \{-1, 1\}$ has spread $2 \le d_G$.
- Opposite bipartition classes ($p \in \{v\} \cup A$, $q \in \{u\} \cup B$):
  - $(v, u)$: $|0 - 1| = 1 = d_G(v, u)$;
  - $(v, y)$: $|0 - (\pm 1)| = 1 = d_G(v, y)$;
  - $(x, u)$: $|2 - 1| = 1 = d_G(x, u)$;
  - $(x, y)$ with $y \in B_{\mathrm{m}}$: $|2 - 1| = 1 \le d_G(x, y)$;
  - $(x, y)$ with $y \in B_{\mathrm{u}}$: $(x, y) \notin E(G)$ by definition of $B_{\mathrm{u}}$, so by bipartiteness $d_G(x, y) \ge 3 = |2 - (-1)|$.

By McShane–Whitney extension $\tilde{\phi}(w) := \min_{p \in S_e}(\phi(p) + d_G(w, p))$ on the connected component of $e$ (and setting $\tilde{\phi} \equiv 0$ on any other connected component, where $\mu_u - \mu_v$ vanishes identically), $\phi$ extends to a global $1$-Lipschitz potential on $V(G)$. By Kantorovich–Rubinstein duality,
$$W_1(\mu_u, \mu_v) \ge \sum_{w \in S_e} \phi(w)\big(\mu_u^+(w) - \mu_v^-(w)\big) = 1\cdot\frac{d_v - 1}{2 d_v} + 2\cdot\frac{d_u - 1}{2 d_u} - 1\cdot\frac{M(e)}{2 d_v} - (-1)\cdot\frac{d_v - 1 - M(e)}{2 d_v} = 2 - \frac{1}{d_u} - \frac{1 + M(e)}{d_v}.$$
Matching the primal and dual bounds yields $\kappa_{\mathrm{OR}}^{(1/2)}(u, v) = 1 - W_1(\mu_u, \mu_v) = \frac{1}{d_u} + \frac{1 + M(e)}{d_v} - 1$. $\square$

---

## 3. Proof of Part 2 (Classification & Odd-Degree Exclusion)

Suppose $G$ is a nontrivial connected simple bipartite $(0, 2)$-graph with $\kappa_{\mathrm{OR}}^{(1/2)}(e) = 0$ on every edge $e = (u, v)$ ($1 \le d_u \le d_v$). By Part 1,
$$\frac{1}{d_u} + \frac{1 + M(e)}{d_v} = 1, \qquad 0 \le M(e) \le d_u - 1.$$
- **Equal degrees ($d_u = d_v = d$)**: We obtain $M(e) = d - 2$ (forcing $d \ge 2$).
- **Unequal degrees ($d_u < d_v$)**: Rearranging gives $M(e) + 1 = \frac{d_v(d_u - 1)}{d_u} \le d_u$. Clearly $d_u \neq 1$ (which would force $M(e) = -1$). Since $\gcd(d_u, d_u - 1) = 1$, integrality of $M(e) + 1$ forces $d_u \mid d_v$; because $d_v > d_u$, we have $d_v \ge 2 d_u$, whence
  $$2(d_u - 1) \le \frac{d_v(d_u - 1)}{d_u} \le d_u \implies d_u \le 2.$$
  Therefore $d_u = 2$, $d_v = 4$, and $M(e) = 1$ is the **unique** unequal-degree solution.

Since $G$ is connected, every vertex has degree in either a singleton $\{d\}$ ($d \ge 2$) or $\{2, 4\}$:

- **Case 2A (Regular, $d_v \equiv d \ge 2$)**: At any vertex $v$, define its link graph $L(v)$ on vertex set $N(v)$ ($d$ vertices) with an edge $\{x, y\}$ whenever $x, y$ share a common neighbor $w \neq v$ (unique since $(A^2)_{xy} \le 2$). The degree of $x$ in $L(v)$ is precisely $M(v, x) = d - 2$. Hence $L(v)$ is a $(d - 2)$-regular simple graph on $d$ vertices, so its complement $\overline{L(v)}$ is a $1$-regular simple graph (a perfect matching) on $d$ vertices. A perfect matching on $d$ vertices exists **if and only if $d = 2D$ is even**, in which case $L(v) \cong K_{2, 2, \dots, 2}$ ($D$-dimensional cross-polytope 1-skeleton). In particular, all odd degrees $d = 1, 3, 5, \dots$ are impossible; $D = 1$ yields even cycles $C_{2m}$ ($2m \ge 6$, since $M(e) = 0$ forbids $C_4$); $D = 2$ yields closed flat Euclidean 2-manifolds $\mathbb{Z}^2/\Gamma$ by Theorem 1.

- **Case 2B ($\{2, 4\}$-mixed)**: Suppose $G$ contains at least one $(2, 4)$-edge $(u, v_1)$ with $d_u = 2, d_{v_1} = 4, M(u, v_1) = 1$. Let $v_2$ be the other neighbor of $u$. Since $M(u, v_1) = 1$, there exists a 4-cycle $(u, v_1, w, v_2)$ using both edges incident to $u$, so $M(u, v_2) \ge 1$, excluding $d_{v_2} = 2$ (which requires $M = 0$). Hence any degree-$2$ vertex adjacent to a degree-$4$ vertex has both neighbors of degree $4$, and by connectedness of $G$ no $(2, 2)$-edge can appear anywhere in the component (otherwise the degree-$2$ vertices reachable via $(2, 2)$-edges would form an isolated 2-regular cycle component, contradicting connectedness to $v_1$). At every degree-$4$ vertex $v$, let $k_2(v) \in \{0, 1, 2, 3, 4\}$ be its number of degree-$2$ neighbors and $4 - k_2(v)$ its number of degree-$4$ neighbors. In the 4-vertex link graph $L(v)$, each degree-$2$ neighbor has link-degree $M = 1$ and each degree-$4$ neighbor has link-degree $M = 2$, so
  $$\sum_{x \in N(v)} \deg_{L(v)}(x) = k_2(v)\cdot 1 + (4 - k_2(v))\cdot 2 = 8 - k_2(v).$$
  By the handshaking lemma on $L(v)$, $8 - k_2(v)$ must be even, forcing $k_2(v) \in \{0, 2, 4\}$:
  - $k_2(v) = 0$: degree sequence $(2, 2, 2, 2)$ in $L(v) \implies L(v) \cong C_4$;
  - $k_2(v) = 2$: degree sequence $(1, 1, 2, 2)$ in $L(v) \implies L(v) \cong P_4$;
  - $k_2(v) = 4$: degree sequence $(1, 1, 1, 1)$ in $L(v) \implies L(v) \cong 2K_2$.
  Explicit realizations of both $k_2 \equiv 4$ ($m$-square necklaces, $m \ge 3$) and $k_2 \in \{0, 2\}$ (diagonal-boundary strips $u \in \{0, \dots, W\}$, $v \in \mathbb{Z}_{2L}$, $u \equiv v \pmod 2$, $W \ge 3, L \ge 3$) satisfy bipartiteness, $\max(A^2) \le 2$, and $\kappa_{\mathrm{OR}}^{(1/2)} \equiv 0$ directly by Part 1. Conversely, every graph in Cases 2A and 2B has $\kappa_{\mathrm{OR}}^{(1/2)} \equiv 0$ by Part 1. $\square$

---

## 4. Proof of Part 3 (Exact Dimensional Staircase)

*Earlier source.* [Trugenberger 2015](https://arxiv.org/abs/1501.01408) (equations 2 to 4) combines the spin and wedge terms and finds the same interval 4D − 2 < r < 4D for degree 2D. The flatness classification, the exclusion of odd degrees and the curvature threshold are added here.

For any $(S, G) \in \{-1, +1\}^N \times \mathcal{G}_N$, write $-J\sum_{\{i,j\}\in E} S_i S_j = \sum_{\{i,j\}\in E} |J|(1 + S_i S_j) - \frac{|J|}{2}\sum_{i=1}^N d_i$ (using $J < 0$ and $\sum_{i=1}^N d_i = 2|E|$). Substituting into $H(S, G)$ yields the exact decomposition
$$H(S, G) = \underbrace{\sum_{\{i,j\}\in E} |J|(1 + S_i S_j)}_{\ge 0} + \sum_{i=1}^N f(d_i) + \underbrace{\gamma\sum_{e\in E}\kappa_{\mathrm{OR}}^{(1/2)}(e)^2}_{\ge 0} + \underbrace{\eta\sum_{u<v}\max\!\big(0, (A^2)_{uv} - 2\big)^2}_{\ge 0},$$
where $f(d) = -\frac{|J|}{2} d + \alpha\binom{d}{2} = \frac{\alpha}{2} d(d - 1 - r)$. The discrete first difference is
$$f(d + 1) - f(d) = \frac{\alpha}{2}(2d - r).$$
Fix $D \in \mathbb{Z}_{\ge 1}$ and $r \in (4D - 2, 4D)$. Then $2d - r < 0$ for all $d \le 2D - 1$ (since $2(2D - 1) = 4D - 2 < r$) and $2d - r > 0$ for all $d \ge 2D$ (since $2(2D) = 4D > r$). Hence $f(d) \ge f(2D) = -D|J| + D(2D - 1)\alpha$ for every integer $d \ge 0$, with **strict inequality whenever $d \neq 2D$**.

Consequently, for any $\gamma > 0$ and $\eta > 0$, $H(S, G) \ge N f(2D)$, with equality **if and only if**:
1. $S_i S_j = -1$ on every edge (so $G$ is bipartite and $S$ is properly alternating on each component),
2. $d_i = 2D$ for every vertex $i \in \{1, \dots, N\}$ (excluding isolated vertices, all odd degrees, and all $\{2, 4\}$-mixed graphs),
3. $\max_{u \neq v}(A^2)_{uv} \le 2$, and
4. $\kappa_{\mathrm{OR}}^{(1/2)}(e) = 0$ on every edge.

By Part 2, conditions (1)–(4) hold if and only if every connected component of $G$ is a bipartite $2D$-regular flat $(0, 2)$-graph with cross-polytopal vertex links $K_{2,\dots,2}$ and $S$ is properly alternating on each component. $\square$

---

## 5. Proof of Part 4 (Odd-Degree Curvature Floor & Sharp Curvature-Forced Valence Jump)

### Part 4(a): Odd-Degree Regular Floor
Let $G$ be any $(2D + 1)$-regular bipartite $(0, 2)$-graph on $N$ vertices. At every vertex $v$, the link graph $L(v)$ has $2D + 1$ vertices with degrees $\deg_{L(v)}(x) = M(v, x)$. By the handshaking lemma, $\sum_{x \in N(v)} M(v, x)$ is even, whereas $(2D + 1)(2D - 1)$ is odd. Hence at least one incident edge $e \ni v$ has $M(e) \neq 2D - 1$, giving by Part 1
$$|\kappa_{\mathrm{OR}}^{(1/2)}(e)| = \frac{|M(e) - (2D - 1)|}{2D + 1} \ge \frac{1}{2D + 1}.$$
Because each edge has two endpoints, $G$ contains at least $N/2$ such edges, so
$$\gamma\sum_{e\in E}\kappa_{\mathrm{OR}}^{(1/2)}(e)^2 \ge \gamma\cdot\frac{N}{2}\cdot\frac{1}{(2D + 1)^2} = \frac{\gamma}{2(2D + 1)^2}\,N.$$
At $r = 4D + 1$, $f(2D) = f(2D + 2) = f(2D + 1) + \frac{\alpha}{2}$, so whenever $\frac{\gamma}{2(2D+1)^2} > \frac{\alpha}{2} \iff \gamma > (2D + 1)^2\alpha$, every $(2D + 1)$-regular bipartite $(0, 2)$-graph has strictly higher energy than both even-dimensional flat phases $D$ and $D + 1$.

### Part 4(b): Sharp Curvature-Forced Jump $d = 3 \to d = 4$ Across All Mixed-Degree Bipartite $(0, 2)$-Graphs
Fix $r \in (5.5, 6)$ and let $G$ be any bipartite $(0, 2)$-graph on $N$ vertices with arbitrary degree sequence and any spin configuration $S$. First check $f(d) - f(4)$ across all integers $d \ge 0$:
- $d = 3$: $f(3) - f(4) = -\frac{\alpha}{2}(6 - r) =: -s_3 < 0$ (unique degree with $f(d) < f(4)$, since $s_3 < 0.25\alpha$);
- $d = 4$: $f(4) - f(4) = 0$;
- $d = 2$: $f(2) - f(4) = (r - 5)\alpha > 0.5\alpha > 0$ (and $f(0), f(1) > f(2) > f(4)$);
- $d = 5$: $f(5) - f(4) = \frac{\alpha}{2}(8 - r) > 5 s_3$, because $8 - r > 5(6 - r) \iff 4r > 22 \iff r > 5.5$;
- $d \ge 6$: $f(d) - f(4) > f(5) - f(4) > 0$.

Now apply an exact vertex-and-edge **discharging argument** to the excess energy $\Delta := H(S, G) - N f(4) \ge \sum_{v \in V} (f(d_v) - f(4)) + \gamma\sum_{e \in E} \kappa(e)^2$:
1. Every vertex $w$ of degree $d_w = 5$ distributes $\frac{1}{5}(f(5) - f(4)) > s_3$ to each of its $5$ neighbors. Every vertex $u$ of degree $d_u = 3$ adjacent to at least one degree-$5$ vertex therefore receives strictly more than $s_3$, achieving strictly positive net balance $> 0$.
2. Let $V_3^*$ be the remaining degree-$3$ vertices (those with **no** degree-$5$ neighbor). Partition $V_3^* = V_3^{\mathrm{het}} \sqcup V_3^{\mathrm{hom}}$:
   - If $u \in V_3^{\mathrm{het}}$, then $u$ has at least one neighbor $v$ with $d_v \in \{1, 2, 4\} \cup [6, \infty)$. By Part 1, every such heterogeneous edge $e = (u, v)$ has $|\kappa_{\mathrm{OR}}^{(1/2)}(e)| \ge \frac{1}{12}$:
     - $d_v = 1$: $M = 0 \implies \kappa = 1 + \frac{1}{3} - 1 = +\frac{1}{3}$;
     - $d_v = 2$: $M \in \{0, 1\} \implies \kappa = \frac{2M - 1}{6} \in \{-\frac{1}{6}, +\frac{1}{6}\}$;
     - $d_v = 4$: $M \in \{0, 1, 2\} \implies \kappa = \frac{3M - 5}{12} \in \{-\frac{5}{12}, -\frac{1}{6}, +\frac{1}{12}\}$;
     - $d_v \ge 6$: $M \le 2 \implies \kappa = \frac{1}{3} + \frac{1 + M}{d_v} - 1 \le \frac{3}{6} - \frac{2}{3} = -\frac{1}{6}$.
     Since its other endpoint $v$ does not belong to $V_3$ ($d_v \neq 3$), we assign **100%** of $\gamma \kappa(e)^2 \ge \frac{\gamma}{144}$ to $u$, giving $u$ net balance $\ge \frac{\gamma}{144} - s_3 > 0$ whenever $\gamma > 144 s_3 = 72(6 - r)\alpha$.
   - If $u \in V_3^{\mathrm{hom}}$, all three neighbors of $u$ have degree $3$. By link-graph handshaking at $u$, $\sum_{x \in N(u)} M(u, x)$ is even while $3 \cdot 1 = 3$ is odd, so at least one incident $(3, 3)$-edge $e$ has $|M(e) - 1| \ge 1$, hence $|\kappa(e)| \ge \frac{1}{3}$. Assigning **50%** of $\gamma \kappa(e)^2 \ge \frac{\gamma}{9}$ to each endpoint of every $(3, 3)$-edge gives $u$ net balance $\ge \frac{\gamma}{18} - s_3 > \frac{\gamma}{144} - s_3 > 0$.

No edge curvature is double-counted (heterogeneous $(3, d_v \neq 3)$ edges charge only their unique degree-$3$ endpoint; homogeneous $(3, 3)$ edges split $50/50$ between their two degree-$3$ endpoints). Moreover, every degree-$5$ vertex $w \in V_5$ contributes strictly positive excess to every neighbor (either $\frac{1}{5}(f(5) - f(4)) - s_3 > 0$ at a degree-$3$ neighbor or unused surplus $\frac{1}{5}(f(5) - f(4)) > 0$ at any non-degree-$3$ neighbor), so $V_5 \neq \emptyset \implies \Delta > 0$. Summing over all vertices yields $\Delta \ge 0$, with $\Delta = 0$ if and only if $V_5 = V_3 = \emptyset$, $d_v = 4$ for all $v$, $\kappa_{\mathrm{OR}}^{(1/2)} \equiv 0$, and $S$ is properly alternating — i.e., every connected component is a closed flat Euclidean 2-manifold (Theorem 1).

**Sharpness.** On the axial-boundary flat strip $C_m \square P_k$ ($m \ge 6$ even, $k \ge 3$, $N = mk$), the $m(k - 2)$ interior vertices have degree $4$, the $2m$ boundary vertices have degree $3$, all $(3, 3)$-boundary edges have $M = 1$ ($\kappa = 0$), all $(4, 4)$-interior edges have $M = 2$ ($\kappa = 0$), and the $2m$ perpendicular $(3, 4)$-edges each have $M = 2$ ($\kappa = +\frac{1}{12}$ by Part 1). Hence $H(S_{\mathrm{alt}}, C_m \square P_k) = N f(4) + 2m(\frac{\gamma}{144} - \frac{\alpha(6 - r)}{2})$, which is strictly below $N f(4)$ for every $\gamma < 72(6 - r)\alpha$. $\square$
