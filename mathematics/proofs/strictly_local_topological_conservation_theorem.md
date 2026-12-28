# Theorem 20: Exact Proposal Symmetry, Connected-Component Conservation, and Single-Universe Ergodicity of Strictly Local Radius-3 Graph Dynamics

**Status**: `PROPOSED (PENDING INDEPENDENT SKEPTICAL AUDIT)`  
**Date**: 2026-12-28  
**Related Proofs**: [Theorem 1 (`cn2_ricci_flat_surface_theorem.md`)](cn2_ricci_flat_surface_theorem.md), [Theorem 18 (`unconstrained_flat_surface_fission_theorem.md`)](unconstrained_flat_surface_fission_theorem.md), [Theorem 19 (`dimension_free_wedge_ricci_quantization_theorem.md`)](dimension_free_wedge_ricci_quantization_theorem.md)  
**Companion Experiment**: [EXP-056](../../experiments/EXP-056/SPECIFICATION.md)

---

## 1. Setup and Statement

Let $\mathcal{G}_N$ denote the set of all simple undirected graphs on $V = \{1, \dots, N\}$ ($N \ge 3$), let $\mathcal{C}_N \subset \mathcal{G}_N$ denote the subset of all **connected** simple graphs on $V$, and let $H(S, G)$ be any real-valued Hamiltonian on $(S, G) \in \{-1, +1\}^N \times \mathcal{G}_N$.

Earlier unconstrained-topology dynamics (`EXP-050`, `EXP-052`) relied on three non-local Markov moves: global uniform pair add/delete (picking arbitrary pairs across $V$ and evaluating the global edge count $|E(G)|$ in a Hastings factor), global 2-edge switches, and global Wolff spin-cluster flips. Moreover, **Theorem 18** proved that under any purely additive extensive flat-surface Hamiltonian, unconstrained equilibrium over all of $\mathcal{G}_N$ undergoes asymptotic topological fission ($P_{\mathrm{eq}}(\text{connected}) \to 0$ exponentially in $\sqrt{N}$).

Here we define the **strictly local radius-$\le 3$ Markov kernel** $\mathcal{K}_{\mathrm{loc}}(p_2, p_3, p_s)$ with mixture weights $p_2, p_3, p_s \ge 0$, $p_2 + p_3 + p_s = 1$, where every graph move samples a single vertex $z \in V$ uniformly and inspects only its radius-$\le 2$ / $\le 3$ graph neighborhood (using zero global $|E|$ counters, zero Tarjan/BFS connectivity checks, zero global pair picks, and zero global spin clusters):

1. **Local 2-hop triadic toggle (`L2`, weight $p_2$)**: Choose $z \in V$ uniformly ($1/N$). If $d_z < 2$, stay at $G$. Otherwise choose an ordered pair of distinct neighbors $(u, v)$ of $z$ uniformly ($1/(d_z(d_z - 1))$) and propose toggling edge $\{u, v\}$: $G' = G \oplus \{u, v\}$.
2. **Local 3-hop cycle toggle (`L3`, weight $p_3$)**: Choose $z_1 \in V$ uniformly ($1/N$). If $d_{z_1} < 2$, stay at $G$. Choose an ordered pair of distinct neighbors $(u, z_2)$ of $z_1$ uniformly ($1/(d_{z_1}(d_{z_1} - 1))$). If $d_{z_2} < 2$, stay at $G$. Choose $v \in N_G(z_2)\setminus\{z_1\}$ uniformly ($1/(d_{z_2} - 1)$). If $v = u$, stay at $G$; otherwise propose toggling edge $\{u, v\}$: $G' = G \oplus \{u, v\}$.
3. **Local $z$-bridged 2-edge switch (`LS`, weight $p_s$)**: Choose $z \in V$ uniformly ($1/N$). If $d_z < 2$, stay at $G$. Choose an ordered pair of distinct neighbors $(a, b)$ of $z$ uniformly. If $d_a < 2$ or $d_b < 2$, stay at $G$. Choose $c \in N_G(a)\setminus\{z\}$ and $d \in N_G(b)\setminus\{z\}$ uniformly. If $|\{z, a, b, c, d\}| < 5$ or $\{a, d\} \in E(G)$ or $\{b, c\} \in E(G)$, stay at $G$; otherwise propose replacing $\{a, c\}, \{b, d\}$ with $\{a, d\}, \{b, c\}$.

Each proposed graph transition $G \to G'$ is accepted with standard symmetric Metropolis probability $\min\!\big(1, e^{-\beta(H(S, G') - H(S, G))}\big)$ (Hastings ratio identically $1$), interleaved with strictly local single-spin heat-bath updates at uniformly random vertices $v \in V$ (inspecting only $N_G(v)$).

---

### Main Theorem (Strictly Local Topological Conservation & Single-Universe Ergodicity)

1. **(Part 1 — Exact Proposal Symmetry, Zero Global Hastings Factor)** For every pair of distinct graphs $G, G' \in \mathcal{G}_N$ and every choice of $p_2, p_3, p_s \ge 0$, all three local proposal kernels satisfy exact symmetry:
   $$Q_{\mathrm{L2}}(G \to G') = Q_{\mathrm{L2}}(G' \to G), \quad Q_{\mathrm{L3}}(G \to G') = Q_{\mathrm{L3}}(G' \to G), \quad Q_{\mathrm{LS}}(G \to G') = Q_{\mathrm{LS}}(G' \to G).$$
   Consequently, the symmetric Metropolis acceptance rule $\min(1, e^{-\beta \Delta H})$ with zero global edge-count Hastings ratio satisfies **exact detailed balance** with respect to the Boltzmann measure $\mu_\beta(S, G) \propto e^{-\beta H(S, G)}$ on every communicating class.

2. **(Part 2 — Exact Connected-Component Partition Conservation)** For every $G \in \mathcal{G}_N$ and every single transition $G \to G'$ reachable under `L2`, `L3`, or `LS`, the partition $\Pi(G)$ of $V$ into vertex sets of connected components is **strictly conserved**:
   $$\Pi(G') = \Pi(G).$$
   In particular, no strictly local move can ever break a bridge, disconnect a connected graph, or fuse two disconnected components — eliminating the need for any global Tarjan/BFS connectivity check.

3. **(Part 3 — Global Ergodicity on $\mathcal{C}_N$ & Dynamical Resolution of Equilibrium Fission)** Whenever $N \ge 3$, $T = 1/\beta > 0$, and $p_2 > 0$, the strictly local spin-graph Markov chain $\mathcal{K}_{\mathrm{loc}}$ is **irreducible, aperiodic, and reversible** on the entire single-component state space $\{-1, +1\}^N \times \mathcal{C}_N$, with unique stationary distribution
   $$\pi_\beta(S, G) = \frac{e^{-\beta H(S, G)}}{\sum_{(S', G') \in \{-1, +1\}^N \times \mathcal{C}_N} e^{-\beta H(S', G')}}.$$
   Thus, starting from any connected initial state, strictly local dynamics automatically confines exact Boltzmann equilibrium to the single-universe sector $\mathcal{C}_N$ for **all** $N \to \infty$ — bypassing Theorem 18's multi-universe equilibrium fission without any non-local component penalty or global connectivity guard.

4. **(Part 4 — Necessity of `L2` for Irreducibility)** If $p_2 = 0$ (retaining only `L3` and `LS`), then for every $N \ge 3$ the star graph $K_{1, N-1} \in \mathcal{C}_N$ is an **isolated fixed point** (zero valid `L3` or `LS` moves exist on $K_{1, N-1}$, while $K_N \neq K_{1, N-1}$ lies in $\mathcal{C}_N$), so $\mathcal{K}_{\mathrm{loc}}(0, p_3, p_s)$ is **reducible** on $\mathcal{C}_N$. Thus $p_2 > 0$ is both **necessary and sufficient** for irreducibility on $\mathcal{C}_N$.

---

## 2. Proof of Part 1 (Exact Proposal Symmetry)

Let $G \neq G'$ be two graphs in $\mathcal{G}_N$.

- **Case `L2`**: $Q_{\mathrm{L2}}(G \to G') > 0$ only if $G' = G \oplus \{u, v\}$ for a unique unordered pair $\{u, v\}$. Every choice of center $z$ generating $\{u, v\}$ satisfies $z \in N_G(u) \cap N_G(v)$, and contributes two ordered pairs $(u, v)$ and $(v, u)$, giving
  $$Q_{\mathrm{L2}}(G \to G') = \frac{1}{N}\sum_{z \in N_G(u) \cap N_G(v)} \frac{2}{d_z(G)\,(d_z(G) - 1)}.$$
  Because $z \notin \{u, v\}$, toggling the single edge $\{u, v\}$ changes neither the membership of $z$ in $N(u) \cap N(v)$ nor the degree $d_z$. Hence $N_{G'}(u) \cap N_{G'}(v) = N_G(u) \cap N_G(v)$ and $d_z(G') = d_z(G)$ for every summand, proving $Q_{\mathrm{L2}}(G \to G') = Q_{\mathrm{L2}}(G' \to G)$.

- **Case `L3`**: $Q_{\mathrm{L3}}(G \to G') > 0$ only if $G' = G \oplus \{u, v\}$. Fix an arbitrary ordering $(u, v)$ of this unique toggled unordered pair. In the sampling algorithm, $u$ and $z_2$ are distinct neighbors of $z_1$ (so $z_1 \notin \{u, z_2\}$ and $u \neq z_2$), and $v \in N_G(z_2)\setminus\{z_1\}$ with $v \neq u$ (so $z_2 \notin \{v, z_1\}$ and $v \neq z_1$). Thus $\{z_1, z_2, u, v\}$ are **four pairwise distinct vertices** forming a 3-path $u - z_1 - z_2 - v$ in $G$ that never traverses $\{u, v\}$ (any chord edges $\{z_1, v\}$ or $\{z_2, u\}$ are permitted and unaffected). Accounting for both traversal directions along each distinct 3-path (starting at $z_1$ with ordered neighbors $(u, z_2)$ then $v$, or starting at $z_2$ with ordered neighbors $(v, z_1)$ then $u$),
  $$Q_{\mathrm{L3}}(G \to G') = \frac{1}{N}\sum_{\substack{z_1 \in N_G(u)\setminus\{v\},\; z_2 \in N_G(v)\setminus\{u\} \\ \{z_1, z_2\} \in E(G),\; z_1 \neq z_2}} \left(\frac{1}{d_{z_1}(d_{z_1} - 1)(d_{z_2} - 1)} + \frac{1}{d_{z_2}(d_{z_2} - 1)(d_{z_1} - 1)}\right).$$
  Because $\{z_1, z_2\} \cap \{u, v\} = \emptyset$, toggling $\{u, v\}$ leaves the index set $\{z_1 \in N(u)\setminus\{v\}, z_2 \in N(v)\setminus\{u\}, \{z_1, z_2\} \in E, z_1 \neq z_2\}$ and both degrees $d_{z_1}, d_{z_2}$ strictly invariant. Hence $Q_{\mathrm{L3}}(G \to G') = Q_{\mathrm{L3}}(G' \to G)$.

- **Case `LS`**: $Q_{\mathrm{LS}}(G \to G') > 0$ only if $G' = (G \setminus \{\{a, c\}, \{b, d\}\}) \cup \{\{a, d\}, \{b, c\}\}$ for four pairwise distinct vertices $\{a, b, c, d\}$ with $\{a, c\}, \{b, d\} \in E(G)$ and $\{a, d\}, \{b, c\} \notin E(G)$. This symmetric difference uniquely identifies the two untouched opposite pairs $\{a, b\}$ and $\{c, d\}$ of the alternating 4-cycle $a - c - b - d - a$. A valid center $z \notin \{a, b, c, d\}$ generating $G \to G'$ must bridge either $\{a, b\}$ (choosing $(a, b)$ or $(b, a)$ as neighbors of $z$, then $c, d$; note that bridging $\{a, d\}$ or $\{b, c\}$ would yield a third graph adding $\{a, b\}$ and $\{c, d\}$ instead of $G'$) or $\{c, d\}$ (choosing $(c, d)$ or $(d, c)$ as neighbors of $z$, then $a, b$), yielding
  $$Q_{\mathrm{LS}}(G \to G') = \frac{1}{N}\sum_{z \in (N_G(a) \cap N_G(b))\setminus\{c, d\}} \frac{2}{d_z(d_z - 1)(d_a - 1)(d_b - 1)} + \frac{1}{N}\sum_{z \in (N_G(c) \cap N_G(d))\setminus\{a, b\}} \frac{2}{d_z(d_z - 1)(d_c - 1)(d_d - 1)}.$$
  The 2-switch preserves every vertex degree in $V$ ($d_v(G') = d_v(G)$ for all $v \in V$) and modifies only edges with both endpoints inside $\{a, b, c, d\}$, so no edge incident to any $z \notin \{a, b, c, d\}$ is added or removed, and the same two untouched opposite pairs $\{a, b\}$ and $\{c, d\}$ govern the reverse transition $G' \to G$ (swapping $\{a, d\}, \{b, c\} \mapsto \{a, c\}, \{b, d\}$). Thus both index sets and all degree factors are identical in $G$ and $G'$, giving $Q_{\mathrm{LS}}(G \to G') = Q_{\mathrm{LS}}(G' \to G)$.

Since the composite graph proposal $Q = p_2 Q_{\mathrm{L2}} + p_3 Q_{\mathrm{L3}} + p_s Q_{\mathrm{LS}}$ is symmetric, standard Metropolis acceptance $\min(1, e^{-\beta(H(S, G') - H(S, G))})$ satisfies $\mu_\beta(S, G) P((S, G) \to (S, G')) = \mu_\beta(S, G') P((S, G') \to (S, G))$, and single-spin heat-bath updates satisfy exact detailed balance on spins. $\square$

---

## 3. Proof of Part 2 (Connected-Component Partition Conservation)

Let $G \to G'$ be any transition with positive proposal probability under `L2`, `L3`, or `LS`:
- **Under `L2`** ($G' = G \oplus \{u, v\}$ via $z \in N_G(u) \cap N_G(v)$): The path $u - z - v$ uses neither $\{u, v\}$ nor any modified edge, so $u$ and $v$ lie in the same connected component in both $G$ and $G'$. Adding $\{u, v\}$ cannot merge distinct components, and deleting $\{u, v\}$ cannot split any component because every path traversing $\{u, v\}$ in $G$ can be rerouted through $u - z - v$ in $G'$. Hence $\Pi(G') = \Pi(G)$.
- **Under `L3`** ($G' = G \oplus \{u, v\}$ via $u - z_1 - z_2 - v$): Since $\{z_1, z_2\} \cap \{u, v\} = \emptyset$, the 3-path $u - z_1 - z_2 - v$ exists in both $G$ and $G'$. By the same rerouting argument, $\Pi(G') = \Pi(G)$.
- **Under `LS`** (replacing $\{a, c\}, \{b, d\}$ with $\{a, d\}, \{b, c\}$ via $z \in N_G(a) \cap N_G(b)\setminus\{c, d\}$): The edges $\{z, a\}$ and $\{z, b\}$ belong to both $G$ and $G'$. Hence in $G$, the five vertices $\{z, a, b, c, d\}$ all lie in a single connected subgraph via $c - a - z - b - d$; in $G'$, they still lie in a single connected subgraph via $d - a - z - b - c$. Any walk between $x, y \in V$ in $G$ remains valid in $G'$ upon replacing each traversal of $\{a, c\}$ by $a - z - b - c$ and each traversal of $\{b, d\}$ by $b - z - a - d$ (and symmetrically from $G'$ to $G$). Hence $x$ and $y$ are connected in $G$ if and only if they are connected in $G'$, proving $\Pi(G') = \Pi(G)$. $\square$

---

## 4. Proof of Parts 3 and 4 (Irreducibility on $\mathcal{C}_N$ & Necessity of `L2`)

**Part 3 (Irreducibility and Aperiodicity).** Fix $N \ge 3$, $T > 0$, and $p_2 > 0$. By Part 2, $\{-1, +1\}^N \times \mathcal{C}_N$ is invariant under $\mathcal{K}_{\mathrm{loc}}$. Take any $G \in \mathcal{C}_N$ with $G \neq K_N$. Since $G$ is connected and non-complete, there exist non-adjacent vertices $x, y \in V$ with finite distance $d_G(x, y) \ge 2$. Taking the first three vertices $u - z - v$ along a shortest path from $x$ to $y$ yields $z \in N_G(u) \cap N_G(v)$ with $\{u, v\} \notin E(G)$. Because $p_2 > 0$ and $T > 0$, the `L2` transition adding $\{u, v\}$ has strictly positive probability $p_2 Q_{\mathrm{L2}}(G \to G \cup \{u, v\}) \min(1, e^{-\beta\Delta H}) > 0$, strictly decreasing $\binom{N}{2} - |E(G)|$ by $1$. By induction, every $G \in \mathcal{C}_N$ reaches $K_N$ in at most $\binom{N}{2} - (N - 1)$ steps with strictly positive probability. By Part 1 and $T > 0$, every reverse step along the same path also has strictly positive probability, so $K_N$ reaches every $G' \in \mathcal{C}_N$. At $K_N$, single-spin heat-bath updates have strictly positive probability of reaching any $S' \in \{-1, +1\}^N$ in $N$ picks. For aperiodicity, note that $K_{1, N-1} \in \mathcal{C}_N$ has $N - 1 \ge 2$ leaves of degree $1$; picking any leaf as center $z$ causes `L2`, `L3`, and `LS` to stay at $K_{1, N-1}$ with probability at least $(N - 1)/N > 0$, while single-spin heat-bath leaves every spin fixed with positive probability at $T > 0$. Thus every state $(S, K_{1, N-1})$ has a strictly positive self-loop probability under both random mixtures and deterministic sweeps of graph and spin updates (even when $H \equiv 0$ and $p_2 = 1$). Because the chain is irreducible and has a state with a positive self-loop, it is aperiodic; by standard finite-state Markov-chain theory, $\mathcal{K}_{\mathrm{loc}}$ has the unique stationary Boltzmann distribution $\pi_\beta$ on $\{-1, +1\}^N \times \mathcal{C}_N$.

*(Note: By the same induction applied independently to each connected component $C \in \Pi(G)$, for any fixed component partition $\Pi$, $\mathcal{K}_{\mathrm{loc}}$ is irreducible on the product of connected-graph spaces $\prod_{C \in \Pi} \mathcal{C}_{|C|}$ — since $|C| \le 2$ has a unique connected graph $K_{|C|}$ and every $|C| \ge 3$ connects to $K_{|C|}$ via `L2`.)*

**Part 4 (Necessity of $p_2 > 0$).** Let $G = K_{1, N-1} \in \mathcal{C}_N$ ($N \ge 3$) with center vertex $0$ (degree $N - 1$) and leaves $1, \dots, N - 1$ (degree $1$). For $N = 3$, `L3` requires four distinct vertices and `LS` requires five, so both move sets are empty on $K_{1, 2} = P_3 \neq K_3$. For all $N \ge 4$:
- In `L3`, every choice of $z_1$ with $d_{z_1} \ge 2$ forces $z_1 = 0$, whence its neighbor $z_2$ is a leaf with $d_{z_2} = 1 < 2$, rejecting 100% of proposals.
- In `LS`, every choice of $z$ with $d_z \ge 2$ forces $z = 0$, whence its neighbors $a, b$ are leaves with $d_a = d_b = 1 < 2$, rejecting 100% of proposals.
Therefore $K_{1, N-1}$ has zero outgoing transitions under `L3` and `LS`, proving $\mathcal{K}_{\mathrm{loc}}(0, p_3, p_s)$ is reducible on $\mathcal{C}_N$ whenever $N \ge 3$. $\square$
