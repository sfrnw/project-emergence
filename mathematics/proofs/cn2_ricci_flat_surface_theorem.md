# Exact Topological Characterization of Zero-Energy Ground States Under Coupled Spins, Ollivier–Ricci Flatness, and 2-Hop Local Congestion

**Status**: `[DERIVED]` (Role 6 certified in `reports/negative_results/adversarial_review_exp036.md`)  
**Date**: 2026-12-27  
**Linked Experiments**: `EXP-034` (discovery of $K_{2,3}$ branching traps & $C_m[2K_1]$), `EXP-036` (crystallization test & formal Role 6 certification)  
**Prerequisite**: `mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md` (Proposition 1)

---

## Setup & Single Coordinate-Free Hamiltonian

*Earlier sources.* [Kelly, Trugenberger and Biancalana 2019](https://arxiv.org/abs/1901.09870) use the same limit on shared squares as a hard condition and treat flat graphs as locally a grid. The square tilings of the torus and the Klein bottle were classified by C. Thomassen (Trans. AMS, 1991), as described in [Wang, Cong and Xu](https://arxiv.org/abs/2610.03770). The Hamiltonian below counts no squares directly. On these graphs its curvature term is a function of the number of squares on each link.

Let $G = (V, E)$ be a finite connected simple graph on $N = |V|$ vertices with adjacency matrix $A \in \{0, 1\}^{N \times N}$, vertex degrees $d_i := \sum_j A_{ij}$, common-neighbor counts $\mathrm{cn}(u, v) := (A^2)_{uv}$ for $u \neq v$, and exact $\alpha_{\mathrm{ORC}} = \frac{1}{2}$ lazy-walk Ollivier–Ricci edge curvature $\kappa_{\mathrm{OR}}(e) := 1 - W_1(\mu_u, \mu_v)$. Let $S \in \{-1, +1\}^N$ be a single Ising spin field. Consider the single coordinate-free, zero-square-counting Hamiltonian
$$H(S, G) := -J \sum_{\{i,j\} \in E(G)} S_i S_j + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^{N} (d_i - 4)^2 + \eta \sum_{1 \le u < v \le N} \max\!\big(0,\; (A^2)_{uv} - 2\big)^2$$
with parameters $J < 0$, $\gamma > 0$, $\eta > 0$, and $\lambda > \frac{|J|}{2}$.

---

## Theorem 1 (Exact Equivalence of Zero-Defect Ground States to Closed Flat Euclidean 2-Manifolds)

**Statement.** Assume $J < 0$, $\gamma > 0$, $\eta > 0$, and $2\lambda > |J|$. Then:
1. **Strict Global Lower Bound**: Every connected simple graph $G$ on $N$ vertices and every spin configuration $S \in \{-1, +1\}^N$ satisfies
   $$H(S, G) \ge -2|J|N.$$
2. **Exact Ground-State Conditions**: Equality $H(S, G) = -2|J|N$ holds if and only if ALL four conditions hold simultaneously:
   - (i) $G$ is $4$-regular ($d_i = 4$ for all $i \in V$);
   - (ii) $G$ is bipartite with exact Néel spin $S_u S_v = -1$ on every edge $\{u, v\} \in E(G)$;
   - (iii) $(A^2)_{uv} \le 2$ for every pair of distinct vertices $u \neq v$;
   - (iv) $\kappa_{\mathrm{OR}}(e) = 0$ for every edge $e \in E(G)$.
3. **Exact Local 2-Square Equivalence (Zero Square Counting)**: A connected bipartite $4$-regular graph $G$ satisfies (iii) and (iv) **if and only if** $(A^2)_{uv} \le 2$ for all $u \neq v$ and **every edge $e \in E(G)$ lies in exactly two $4$-cycles**.
4. **Closed Flat 2-Manifold Classification ($T^2$ or $K^2$)**: Whenever $H(S, G) = -2|J|N$, let $\mathcal{K}(G)$ be the $2$-cell complex formed by attaching a closed topological $2$-disk (unit Euclidean square $[0, 1]^2$) to every $4$-cycle of $G$. Then $\mathcal{K}(G)$ is a **compact, connected, boundaryless, flat Euclidean $2$-manifold** (zero discrete Gauss curvature at every vertex, angle sum $2\pi$) with Euler characteristic $\chi(\mathcal{K}(G)) = 0$ — hence homeomorphic to either the **$2$-torus $T^2$** or the **Klein bottle $K^2$**. In particular, every $K_{2,3}$-branched non-manifold is strictly excluded, and every $1$D cycle blow-up $C_{2L}[2K_1]$ ($L \ge 3$, $N = 4L$) incurs exact positive excess congestion energy $E_{\mathrm{cong}}(C_{2L}[2K_1]) = 2\eta N > 0$.
5. **Non-Emptiness**: For every even-side pair $a, b \ge 6$ with $ab = N$, the bipartite flat $2$-torus $C_a \square C_b$ equipped with Néel spins $S(x, y) = (-1)^{x+y}$ attains the exact global minimum $H(S, G) = -2|J|N$.

---

## Proof

1. *Proof of (1) and (2).* Since $J = -|J| < 0$ and $S_u S_v \ge -1$ for every edge $\{u, v\} \in E$,
   $$-J \sum_{\{u,v\} \in E} S_u S_v = |J| \sum_{\{u,v\} \in E} S_u S_v \ge -|J|\,|E| = -\frac{|J|}{2} \sum_{i=1}^{N} d_i,$$
   with equality iff $S_u S_v = -1$ on every edge (which holds iff $G$ is bipartite and $S$ is a Néel coloring). Combining this with the degree penalty and setting $k_i := d_i - 4 \in \mathbb{Z}$,
   $$-\frac{|J|}{2} \sum_{i=1}^{N} d_i + \lambda \sum_{i=1}^{N} (d_i - 4)^2 = -2|J|N + \sum_{i=1}^{N} \left(\lambda k_i^2 - \frac{|J|}{2} k_i\right).$$
   For any integer $k \in \mathbb{Z}$: if $k = 0$ then $\lambda k^2 - \frac{|J|}{2} k = 0$; if $k \le -1$ then $\lambda k^2 - \frac{|J|}{2} k > 0$; and if $k \ge 1$ then $\lambda k^2 - \frac{|J|}{2} k = k(\lambda k - \frac{|J|}{2}) \ge \lambda - \frac{|J|}{2} > 0$ because $2\lambda > |J|$. Since $\gamma \sum_e \kappa_{\mathrm{OR}}(e)^2 \ge 0$ and $\eta \sum_{u<v} \max(0, (A^2)_{uv} - 2)^2 \ge 0$, we obtain $H(S, G) \ge -2|J|N$, with equality iff (i)–(iv) hold simultaneously.

2. *Proof of (3).* Let $G$ be connected, bipartite, and $4$-regular with $(A^2)_{uv} \le 2$ for all $u \neq v$. Because $G$ is bipartite, no edge lies in any $3$-cycle or $5$-cycle. Fix any edge $e = \{u, v\} \in E(G)$ and form $A_u := N(u) \setminus \{v\}$ ($|A_u| = 3$), $B_v := N(v) \setminus \{u\}$ ($|B_v| = 3$), and the induced bipartite graph $H_e := (A_u, B_v; E_G(A_u, B_v))$. Notice that $|E(H_e)|$ equals the exact number of $4$-cycles in $G$ containing $e$.
   - For every $x \in A_u$, vertex $u$ is already a common neighbor of $x$ and $v$. Since $(A^2)_{xv} \le 2$, $x$ can share at most one other common neighbor with $v$, i.e., $\deg_{H_e}(x) \le 1$.
   - Symmetrically, for every $y \in B_v$, vertex $v$ is already a common neighbor of $u$ and $y$, so $(A^2)_{uy} \le 2$ implies $\deg_{H_e}(y) \le 1$.
   - Therefore $\Delta(H_e) \le 1$: every connected component of $H_e$ is an isolated vertex or a single edge, so $E(H_e)$ is a **matching** and its maximum matching cardinality satisfies $M(e) = |E(H_e)|$ identically.
   - By Proposition 1 of `ricci_flat_quantization_and_k23_nonmanifolds.md`, $\kappa_{\mathrm{OR}}(e) = \frac{M(e) - 2}{4} = \frac{|E(H_e)| - 2}{4}$. Thus $\kappa_{\mathrm{OR}}(e) = 0$ holds for every $e \in E(G)$ **if and only if** $|E(H_e)| = 2$ (every edge lies in exactly two $4$-cycles).

3. *Proof of (4).* Suppose $H(S, G) = -2|J|N$, so (i)–(iv) and hence (3) hold. Let $\mathcal{F}$ be the set of all $4$-cycles of $G$, and form the $2$-cell complex $\mathcal{K}(G)$ by attaching a unit Euclidean square $[0, 1]^2$ to the boundary of each $F \in \mathcal{F}$.
   - *Face count*: Every edge $e \in E$ belongs to exactly $2$ distinct $4$-cycles in $\mathcal{F}$, and each $4$-cycle has $4$ edges, so $4|\mathcal{F}| = 2|E| = 4N \implies |\mathcal{F}| = N$.
   - *Vertex link $L(v) \cong C_4$*: Fix any vertex $v \in V$ with neighborhood $N(v) = \{x_1, x_2, x_3, x_4\}$. Every $4$-cycle $F \in \mathcal{F}$ containing $v$ has the form $(v, x_i, w_F, x_j)$ with distinct $x_i, x_j \in N(v)$ and $w_F \neq v$ adjacent to both $x_i$ and $x_j$ (and $w_F \notin N(v)$ by bipartiteness). For any unordered pair $\{x_i, x_j\} \subset N(v)$, vertex $v$ is already a common neighbor of $x_i$ and $x_j$, so $(A^2)_{x_i x_j} \le 2$ permits **at most one** fourth vertex $w \neq v$ adjacent to both $x_i$ and $x_j$. Thus the incident faces at $v$ map injectively to edges of a **simple** graph $L(v)$ on the $4$-vertex set $N(v)$. Because each edge $\{v, x_i\}$ lies in exactly $2$ faces of $\mathcal{F}$, every $x_i \in N(v)$ has exact degree $2$ in $L(v)$. The unique simple $2$-regular graph on $4$ vertices is the $4$-cycle $C_4$.
   - *Distinctness of opposite corners*: Cyclically order $N(v) = (x_0, x_1, x_2, x_3)$ along $L(v) \cong C_4$, with incident faces $F_r = (v, x_r, w_r, x_{r+1})$ ($r \in \mathbb{Z}_4$). If $w_r = w_s$ for some $r \neq s$, then $w_r$ is adjacent to all vertices of $\{x_r, x_{r+1}\} \cup \{x_s, x_{s+1}\}$, which has size $3$ (adjacent $r, s$) or $4$ (opposite $r, s$), forcing $(A^2)_{v, w_r} \ge 3 > 2$, a contradiction. Thus $w_0, w_1, w_2, w_3$ are four pairwise distinct vertices disjoint from $\{v, x_0, x_1, x_2, x_3\}$, so the closed star of $v$ in $\mathcal{K}(G)$ is an embedded $2 \times 2$ flat Euclidean square patch $[-1, 1]^2$ (with $4$ right angles summing to $2\pi$).
   - *Manifold & Euler characteristic*: Every interior face point has an $\mathbb{R}^2$ neighborhood; every interior edge point lies on the shared boundary of exactly $2$ distinct squares and has an $\mathbb{R}^2$ neighborhood; and every vertex $v$ has an embedded open disk neighborhood $\mathbb{R}^2$. Since $G$ is connected, $\mathcal{K}(G)$ is a compact, connected, boundaryless, flat Euclidean $2$-manifold with Euler characteristic
     $$\chi(\mathcal{K}(G)) = |V| - |E| + |\mathcal{F}| = N - 2N + N = 0.$$
     By the classification of closed surfaces, $\mathcal{K}(G)$ is homeomorphic to either the $2$-torus $T^2$ or the Klein bottle $K^2$.
   - *Strict exclusion of $C_{2L}[2K_1]$ ($L \ge 3$)*: In $G_{2L} = C_{2L}[2K_1]$, the $2L$ twin pairs $\{(t, 0), (t, 1)\}$ each share all $4$ neighbors in layers $t \pm 1$, giving $(A^2)_{uv} = 4$, while all non-twin pairs have $(A^2)_{uv} \in \{0, 2\}$ (distance-$2$ layers share the $2$ vertices of the intermediate layer). Hence $E_{\mathrm{cong}}(G_{2L}) = \eta \cdot 2L \cdot (4 - 2)^2 = 8\eta L = 2\eta N > 0$.

4. *Proof of (5).* Let $G = C_a \square C_b$ with $a, b \ge 6$ both even ($N = ab$). Then $G$ is connected, $4$-regular, bipartite with Néel spin $S(x, y) = (-1)^{x+y}$, and satisfies $\kappa_{\mathrm{OR}} \equiv 0$ (by `ccm_hastings_and_flat_ricci.md`, Proposition 2). Two distinct vertices $(x_1, y_1)$ and $(x_2, y_2)$ share common neighbors iff their graph distance is $2$: if $(x_2, y_2) = (x_1 \pm 2, y_1)$ or $(x_1, y_1 \pm 2)$, since $a, b \ge 6 > 4$, there is a unique common neighbor ($(A^2)_{uv} = 1$); if $(x_2, y_2) = (x_1 \pm 1, y_1 \pm 1)$, there are exactly two common neighbors $(x_1 \pm 1, y_1)$ and $(x_1, y_1 \pm 1)$ ($(A^2)_{uv} = 2$). Thus $(A^2)_{uv} \le 2$ for all $u \neq v$, yielding $H(S, G) = -2|J|N$. $\blacksquare$
