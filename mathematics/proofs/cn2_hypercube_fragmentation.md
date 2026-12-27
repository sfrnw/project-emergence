# Bounded-Component Collapse of Local Common-Neighbor-Regulated Paramagnetic Spin-Graph Co-Evolution

**Status**: `[DERIVED]` (Independently audited and certified by Role 6 in `reports/negative_results/adversarial_review_exp026.md`, 2026-12-27)  
**Date**: 2026-12-27  
**Linked Experiment**: `EXP-026` (`H073a`–`H073c`, Stage 2 `SPACE`, Stage 3 `LOCALITY` & Stage 7 `REALITY`)  
**Relation to Prior Project Proofs**: Extends `mathematics/proofs/coevolving_spin_graph_fragmentation.md` (Propositions 1 & 2) and generalizes `mathematics/proofs/bits_count_squares.md` (`EXP-013`, Session 36, which assumed hard bipartition) and Mulder (1979) on $(0, 2)$-graphs by removing the bipartition assumption and proving that adding the local common-neighbor anti-biclique bound $\mathrm{cn}(i, j) \le 2$ still traps the high-temperature antiferromagnetic spin-graph weight in $O(1)$-size $(0, 2)$-graph components of at most $16$ vertices.

---

## 1. Setup

Let $\mathcal{G}_{N, 4}^{\mathrm{cn}\le 2}$ denote the set of all simple $4$-regular graphs $G = (V, E)$ on $N$ labelled vertices whose common-neighbor counts $\mathrm{cn}(u, v) := |N(u) \cap N(v)|$ satisfy $\mathrm{cn}(u, v) \le 2$ for every unordered pair of distinct vertices $u \ne v$. As in `coevolving_spin_graph_fragmentation.md`, marginalizing $q \ge 1$ independent antiferromagnetic Ising spin fields ($J < 0$) at inverse temperature $\beta > 0$ gives the induced graph weight
$$W^{(q)}(G; -\beta |J|) = \big(Z_{\mathrm{Ising}}(G; -\beta |J|)\big)^q = 2^{qN}(\cosh \beta |J|)^{2qN}\Big(1 - q N_\triangle(G)\,\tau^3 + q N_\square(G)\,\tau^4 + O(\tau^5)\Big),$$
where $\tau := \tanh(\beta |J|) > 0$, $N_\triangle(G)$ is the number of $3$-cycles (triangles), and $N_\square(G)$ is the number of simple $4$-cycles (squares).

A simple graph $C$ is a **$(0, 2)$-graph** if every pair of distinct vertices $u \ne v$ in $C$ has either $\mathrm{cn}(u, v) = 0$ or $\mathrm{cn}(u, v) = 2$.

---

## 2. Theorem 3 (Sharp 4-Cycle Bound and $|V(C)| \le 16$ Component Collapse Under $\mathrm{cn} \le 2$)

**Proposition 3.** *Let $G \in \mathcal{G}_{N, 4}^{\mathrm{cn}\le 2}$ be triangle-free ($N_\triangle(G) = 0$). Then:*
1. *(Sharp 4-cycle upper bound)*
   $$N_\square(G) \le \frac{3}{2} N,$$
   *with equality if and only if every connected component $C$ of $G$ is a triangle-free $4$-regular $(0, 2)$-graph.*
2. *(Universal $O(1)$ component-size ceiling)* *Every connected triangle-free $4$-regular $(0, 2)$-graph $C$ has at most $16$ vertices:*
   $$|V(C)| \le 16.$$
   *In particular, the sharp bound $N_\square(G) = \frac{3}{2} N$ is attained by disjoint copies of the $16$-vertex $4$-dimensional hypercube $Q_4 \cong C_4 \square C_4$ (when $16 \mid N$) and by the $14$-vertex bipartite complement of the Heawood (Fano incidence) graph (when $14 \mid N$), as well as any disjoint union of these components.*
3. *(Paramagnetic antiferromagnetic weight corollary)* *For every $N$ expressible as a non-negative integer combination $N = 14 a + 16 b$ (in particular all even $N \ge 84$, plus $N \in \{14, 16, 28, 30, 32, 42, 44, 46, 48, \dots\}$), the $O(\tau^4)$ asymptotic expansion of $W^{(q)}(G; -\beta |J|)$ over $\mathcal{G}_{N, 4}^{\mathrm{cn}\le 2}$ is maximized exclusively by graphs whose connected components are triangle-free $4$-regular $(0, 2)$-graphs of size $\le 16$, strictly dominating any macroscopic flat $2\text{D}$ square torus ($N_\square / N = 1.00 < 1.50$).*

---

## 3. Proof

### Part 1: Sharp 4-Cycle Upper Bound
Every simple $4$-cycle $u - a - v - b - u$ has exactly two unordered pairs of opposite vertices ($\{u, v\}$ and $\{a, b\}$), and for any fixed unordered pair $\{u, v\}$ with $\mathrm{cn}(u, v) = c$, choosing any two of its $c$ common neighbors yields a distinct simple $4$-cycle. Hence
$$N_\square(G) = \frac{1}{2} \sum_{\{u, v\} \in \binom{V}{2}} \binom{\mathrm{cn}(u, v)}{2}.$$
Because $\mathrm{cn}(u, v) \in \{0, 1, 2\}$ for all $u \ne v$, we have $\binom{c}{2} = 0$ when $c \in \{0, 1\}$ and $\binom{c}{2} = 1 = c/2$ when $c = 2$; thus $\binom{c}{2} \le c/2$ for every $c \in \{0, 1, 2\}$, with equality if and only if $c \in \{0, 2\}$. Summing over all unordered pairs gives
$$N_\square(G) \le \frac{1}{4} \sum_{\{u, v\} \in \binom{V}{2}} \mathrm{cn}(u, v) = \frac{1}{4} \sum_{w \in V} \binom{\deg(w)}{2} = \frac{1}{4} N \binom{4}{2} = \frac{3}{2} N,$$
where the first equality counts unordered $2$-edge wedges $\{u, w, v\}$ centered at $w$. Equality holds if and only if $\mathrm{cn}(u, v) \in \{0, 2\}$ for every pair $u \ne v$, i.e., every connected component of $G$ is a triangle-free $4$-regular $(0, 2)$-graph.

### Part 2: Elementary Distance-Layer Proof of $|V(C)| \le 16$
Let $C$ be any connected triangle-free $4$-regular $(0, 2)$-graph, fix an arbitrary root vertex $v \in V(C)$, and let $N_r := \{x \in V(C) : \operatorname{dist}_C(v, x) = r\}$ denote the $r$-th geodesic layer around $v$.

1. **Layers $0$ and $1$**: $|N_0| = 1$ and $|N_1| = 4$. Because $C$ is triangle-free, $N_1$ is an independent set, so all $4 \times 3 = 12$ edges leaving $N_1$ away from $v$ enter $N_2$.
2. **Layer $2$**: Every $u \in N_2$ shares at least one neighbor in $N_1$ with $v$, so $\mathrm{cn}(v, u) > 0$, which forces $\mathrm{cn}(v, u) = 2$ (exactly two edges from $u$ to $N_1$). Double-counting edges between $N_1$ and $N_2$ yields $2 |N_2| = 12$, hence $|N_2| = 6$.
3. **Lower bound on $\deg_{N_2}(x)$ for $x \in N_3$**: Take any $x \in N_3$ and choose one of its neighbors $u_0 \in N_2$. By step 2, $u_0$ has two distinct neighbors $w_1, w_2 \in N_1$. Since $w_1$ and $x$ share $u_0$, we have $\mathrm{cn}(w_1, x) = 2$; because $w_1 \in N_1$ has no neighbors in $N_3$ or beyond and $x \in N_3$ has no neighbors in $N_0 \cup N_1$, their second common neighbor $u_1 \ne u_0$ must lie in $N_2$. Symmetrically, $\mathrm{cn}(w_2, x) = 2$ yields a second common neighbor $u_2 \in N_2 \setminus \{u_0\}$ of $w_2$ and $x$. Moreover $u_1 \ne u_2$: if $u_1 = u_2$, then $u_0$ and $u_1$ would share all three distinct vertices $w_1, w_2, x$, violating $\mathrm{cn}(u_0, u_1) \le 2$. Thus $u_0, u_1, u_2 \in N_2$ are three distinct neighbors of $x$ in $N_2$, proving $\deg_{N_2}(x) \ge 3$ for every $x \in N_3$.
4. **Layer $3$ bound**: Every vertex in $N_2$ has degree $4$ and already uses $2$ edges to $N_1$, leaving at most $2$ edges per vertex for $N_3$. Hence the edge count $e(N_2, N_3)$ satisfies
   $$3 |N_3| \le e(N_2, N_3) \le 2 |N_2| = 12 \implies |N_3| \le 4.$$
5. **Layer $4$ bound and termination**: Every $x \in N_3$ uses at least $3$ edges to $N_2$, leaving at most $4 - 3 = 1$ edge toward $N_4$, so $e(N_3, N_4) \le |N_3| \le 4$. Suppose $N_4 \ne \emptyset$ and take any $y \in N_4$ with a neighbor $x_0 \in N_3$. By step 3, $x_0$ has three distinct neighbors $u_0, u_1, u_2 \in N_2$. For each $j \in \{0, 1, 2\}$, $u_j$ and $y$ share $x_0$, so $\mathrm{cn}(u_j, y) = 2$; because $u_j \in N_2$ has no neighbors in $N_4$ and $y \in N_4$ has no neighbors in $N_2$, their second common neighbor $x_j' \ne x_0$ must lie in $N_3$. No two of $x_0', x_1', x_2'$ can coincide: if $x_a' = x_b'$ for $a \ne b$, then $x_0$ and $x_a'$ would share all three distinct vertices $u_a, u_b, y$, contradicting $\mathrm{cn}(x_0, x_a') \le 2$. Hence $x_0, x_0', x_1', x_2' \in N_3$ are four distinct neighbors of $y$ in $N_3$, so $\deg_{N_3}(y) = 4$. Therefore:
   - Every $y \in N_4$ uses all $4$ of its edges into $N_3$, leaving $0$ edges to $N_5$, so $N_r = \emptyset$ for all $r \ge 5$.
   - $4 |N_4| = e(N_3, N_4) \le |N_3| \le 4 \implies |N_4| \le 1$.
6. **Total vertex count**: Summing the layers gives
   $$|V(C)| = |N_0| + |N_1| + |N_2| + |N_3| + |N_4| \le 1 + 4 + 6 + 4 + 1 = 16.$$

### Attainability and Part 3
- The $4$-cube $Q_4$ (`16` vertices, bipartite, $4$-regular, triangle-free) has $\mathrm{cn}(u, v) = 2$ for every Hamming-distance-$2$ pair and $0$ otherwise, achieving $N_\square(Q_4) = 24 = \frac{3}{2} \cdot 16$.
- The $14$-vertex bipartite complement of the Heawood graph ($K_{7,7} \setminus \text{Heawood}$, $4$-regular, triangle-free) has $\mathrm{cn}(u, v) = 2$ for every same-part pair and $0$ across parts, achieving $N_\square = 21 = \frac{3}{2} \cdot 14$.
- Substituting $N_\triangle = 0$ and $N_\square \le \frac{3}{2} N$ into the $O(\tau^4)$ Van der Waerden expansion of $W^{(q)}(G; -\beta |J|)$ yields Part 3 immediately; for any $2\text{D}$ flat square torus $C_a \square C_b$ with $a, b \ge 5$, every vertex belongs to $4$ squares, giving $N_\square / N = 1.00 < 1.50$.
- **Exact $O(\tau^6)$ Tie-Breaker & Uniqueness Classification (verified by Role 6 exhaustive backtracking)**: $Q_4$ (`16` vertices) and the Heawood complement (`14` vertices) are the **sole two** connected triangle-free $4$-regular $(0, 2)$-graphs. Because both are bipartite ($N_5 = 0$) and achieve $N_\square / N = 1.50$, they tie at $O(\tau^4)$ and $O(\tau^5)$, and split strictly at $O(\tau^6)$ via $6$-cycles: the Heawood complement has $N_6 / N = 12.00$ versus $N_6 / N = 8.00$ for $Q_4$, giving it a strictly higher per-vertex free energy at every $|J| > 0$ (at $|J| = 0.25, q = 384$: `3.1829` vs `2.9079` nats/vertex, `+0.2750` nats/vertex advantage). $\square$

---

## 4. Physical Meaning & Scope Boundary for Project Emergence

Combined with Propositions 1 & 2 (`coevolving_spin_graph_fragmentation.md`), Proposition 3 closes a clean three-tier no-go hierarchy for **individual labelled-graph weights** $W^{(q)}(G; \beta J)$ (MAP mode / canonical equilibrium for $q = \Omega(\ln N)$) of pure paramagnetic pairwise spin-graph co-evolution on $4$-regular graphs:
1. **Ferromagnetic ($J > 0, \kappa = 0$)**: Collapses to $K_5$ cliques (`5` vertices, $N_\triangle / N = 2.00$).
2. **Antiferromagnetic ($J < 0, \kappa = 0$)**: Eliminates odd cycles, yet collapses to $K_{4,4}$ bicliques (`8` vertices, $N_\square / N = 4.50$).
3. **Antiferromagnetic + local $\mathrm{cn} \le 2$ ($\kappa > 0$)**: Eliminates triangles and $K_{4,4}$ bicliques, yet STILL collapses in the $q = \Omega(\ln N)$ equilibrium limit to $\le 16$-vertex $(0, 2)$-graph islands (the $14$-vertex Heawood complement and $16$-vertex $Q_4$, $N_\square / N = 1.50$), strictly beating macroscopic $2\text{D}$ flat tori ($N_\square / N = 1.00$).
4. **Canonical Fixed-$q$ vs $q = \Omega(\ln N)$ Scope Boundary**: Just as in Propositions 1 & 2, realizing condensation in the canonical graph ensemble requires $q = \Omega(\ln N)$ to overcome the $\Theta(N \ln N)$ combinatorial graph entropy of connected expanders; below $q^*(N)$, the ensemble remains a connected fluid (empirically mapped across $N = 32$ vs $N = 48$ at $q = 384$ in `EXP-026`).
