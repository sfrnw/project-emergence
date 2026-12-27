# Exact Odd-(3,5)-Free Curvature Quantization, Sublattice Magnetization Conservation, and Exact Ricci-Flat 1D Non-Manifolds ($C_m[2K_1]$)

**Status**: `[DERIVED]` (pending independent Role 6 audit in `EXP-034`)  
**Date**: 2026-12-27  
**Linked Experiments**: `EXP-032` (forensic discovery), `EXP-034` (proof verification & Parallel Tempering + Wolff test)

---

## Setup & Notation

Let $G = (V, E)$ be a finite simple undirected graph on $N = |V|$ vertices. For each $u \in V$ of degree $d_u \ge 1$, the $\alpha_{\mathrm{ORC}} = \frac{1}{2}$ lazy random-walk measure is
$$\mu_u(w) := \begin{cases} \frac{1}{2} & w = u, \\ \frac{1}{2 d_u} & \{u, w\} \in E, \\ 0 & \text{otherwise.} \end{cases}$$
For any edge $e = \{u, v\} \in E$, the exact Ollivier–Ricci curvature is $\kappa_{\mathrm{OR}}(u, v) := 1 - W_1(\mu_u, \mu_v)$, where $W_1$ is the $1$-Wasserstein distance with respect to shortest-path graph distance $d_G$.

---

## Proposition 1 (Exact Odd-(3,5)-Free 4-Regular Curvature Quantization)

**Statement.** Let $e = \{u, v\} \in E(G)$ be an edge with $d_u = d_v = 4$ that lies in **no $3$-cycle and no $5$-cycle** of $G$. Define the two $3$-vertex sets $A_u := N(u) \setminus \{v\}$ and $B_v := N(v) \setminus \{u\}$, let $H_e := (A_u, B_v; E_G(A_u, B_v))$ be the bipartite graph of edges of $G$ between $A_u$ and $B_v$, and let $M(e) \in \{0, 1, 2, 3\}$ be the cardinality of a **maximum matching** in $H_e$. Then:
$$\kappa_{\mathrm{OR}}(u, v) = \frac{M(e) - 2}{4} \in \left\{-\frac{1}{2},\; -\frac{1}{4},\; 0,\; +\frac{1}{4}\right\}.$$

**Corollary 1.1 (Necessity of Odd $(3,5)$-Cycles for Half-Quantum Curvatures).** A degree-$4$ edge $e = \{u, v\}$ can satisfy $|\kappa_{\mathrm{OR}}(u, v)| \in \{\frac{1}{8}, \frac{3}{8}\}$ (or any odd multiple of $\frac{1}{8}$) **only if** $e$ belongs to at least one $3$-cycle or $5$-cycle of $G$. Consequently, eliminating $3$- and $5$-cycles raises the minimum nonzero squared curvature on degree-$4$ edges by a factor of **$4$** (from $(1/8)^2 = 1/64$ to $(1/4)^2 = 1/16$).

**Proof.**
1. *Disjointness and exact cross-distances.* Because $e = \{u, v\}$ lies in no $3$-cycle, $A_u \cap B_v = \emptyset$, $d_G(x, v) = 2$ for every $x \in A_u$, and $d_G(u, y) = 2$ for every $y \in B_v$. For any $(x, y) \in A_u \times B_v$, the path $x - u - v - y$ implies $d_G(x, y) \le 3$. If $d_G(x, y) = 2$ via some common neighbor $z \in V$, then either $z \in \{u, v\}$ (producing a $3$-cycle through $e$) or $z \notin \{u, v\}$ (producing the $5$-cycle $u - x - z - y - v - u$ through $e$); both are forbidden. Thus $d_G(x, y) = 1$ if $\{x, y\} \in E(H_e)$, and $d_G(x, y) = 3$ otherwise.
2. *Signed measure.* Set $S := \{u, v\} \cup A_u \cup B_v$ ($|S| = 8$). The signed net measure $\nu := \mu_u - \mu_v$ is supported on $S$ with exact values $\nu(u) = +\frac{3}{8}$, $\nu(v) = -\frac{3}{8}$, $\nu(x) = +\frac{1}{8}$ for $x \in A_u$, and $\nu(y) = -\frac{1}{8}$ for $y \in B_v$.
3. *Primal upper bound.* Construct a feasible transport plan from $\nu_+$ to $\nu_-$: move mass $\frac{3}{8}$ from $u$ to $v$ at distance $1$; move mass $\frac{1}{8}$ along each of the $M(e)$ edges of a maximum matching in $H_e$ at distance $1$; and pair the remaining $3 - M(e)$ unmatched vertices of $A_u$ bijectively with the $3 - M(e)$ unmatched vertices of $B_v$, moving $\frac{1}{8}$ each at distance $3$. The resulting transport cost is
   $$W_1(\mu_u, \mu_v) \le \frac{3 \cdot 1 + M(e) \cdot 1 + (3 - M(e)) \cdot 3}{8} = \frac{12 - 2 M(e)}{8} = \frac{6 - M(e)}{4}.$$
4. *Dual lower bound via König's theorem and McShane–Whitney extension.* By König's theorem for bipartite graphs, $H_e$ admits a **minimum** vertex cover $C = C_A \cup C_B$ ($C_A \subseteq A_u$, $C_B \subseteq B_v$) with $|C_A| + |C_B| = M(e)$, such that no edge of $H_e$ connects $A_u \setminus C_A$ to $B_v \setminus C_B$. By minimality of $C$, every $x_1 \in C_A$ is incident to at least one edge $\{x_1, y_1\} \in E(H_e)$ (otherwise $C \setminus \{x_1\}$ would be a smaller cover). Therefore, no $x_1 \in C_A$ can be adjacent in $G$ to any $x_2 \in A_u \setminus \{x_1\}$, as $\{x_1, x_2\} \in E(G)$ would close the $5$-cycle $u - x_2 - x_1 - y_1 - v - u$ through $e$; hence $d_G(x_1, x_2) = 2$ for every $x_1 \in C_A$ and $x_2 \in A_u \setminus C_A$. Symmetrically, $d_G(y_1, y_2) = 2$ for every $y_1 \in C_B$ and $y_2 \in B_v \setminus C_B$.

   Define $\phi : S \to \mathbb{Z}$ by
   $$\phi(u) := 0, \qquad \phi(v) := -1, \qquad \phi(x) := \begin{cases} -1 & x \in C_A, \\ +1 & x \in A_u \setminus C_A, \end{cases} \qquad \phi(y) := \begin{cases} 0 & y \in C_B, \\ -2 & y \in B_v \setminus C_B. \end{cases}$$
   We verify $|\phi(a) - \phi(b)| \le d_G(a, b)$ for every pair $a, b \in S$:
   - $(u, v)$: $|0 - (-1)| = 1 = d_G(u, v)$.
   - $(u, x)$ for $x \in A_u$: $|0 - (\pm 1)| = 1 = d_G(u, x)$; $(v, y)$ for $y \in B_v$: $|-1 - 0| = |-1 - (-2)| = 1 = d_G(v, y)$.
   - $(u, y)$ for $y \in B_v$: $|0 - 0| = 0 \le 2$ and $|0 - (-2)| = 2 = d_G(u, y)$; $(v, x)$ for $x \in A_u$: $|-1 - (-1)| = 0 \le 2$ and $|-1 - 1| = 2 = d_G(v, x)$.
   - $(x_1, x_2) \in A_u \times A_u$: $0$ if both lie in $C_A$ or both in $A_u \setminus C_A$; otherwise $|\phi(x_1) - \phi(x_2)| = 2 = d_G(x_1, x_2)$ by the minimality argument above. Identically for $(y_1, y_2) \in B_v \times B_v$.
   - $(x, y) \in A_u \times B_v$: if $x \in C_A$ or $y \in C_B$, direct inspection gives $|\phi(x) - \phi(y)| = 1 \le d_G(x, y)$; if $x \in A_u \setminus C_A$ and $y \in B_v \setminus C_B$, then $\{x, y\} \notin E(H_e)$ because $C$ covers $H_e$, so $d_G(x, y) = 3 = |1 - (-2)| = |\phi(x) - \phi(y)|$.

   Thus $\phi$ is $1$-Lipschitz on $(S, d_G)$. Extending $\phi$ to all of $V$ via the McShane–Whitney extension $\tilde{\phi}(w) := \min_{s \in S} (\phi(s) + d_G(w, s))$ yields a global $1$-Lipschitz witness on $(V, d_G)$ matching $\phi$ on $S$. By Kantorovich–Rubinstein duality,
   $$W_1(\mu_u, \mu_v) \ge \sum_{w \in S} \phi(w)\,\nu(w) = \frac{3(0) - 3(-1) + (-1)|C_A| + (+1)(3 - |C_A|) - (0)|C_B| - (-2)(3 - |C_B|)}{8} = \frac{12 - 2(|C_A| + |C_B|)}{8} = \frac{6 - M(e)}{4}.$$
5. Combining the primal and dual bounds gives $W_1(\mu_u, \mu_v) = \frac{6 - M(e)}{4}$ and $\kappa_{\mathrm{OR}}(u, v) = 1 - \frac{6 - M(e)}{4} = \frac{M(e) - 2}{4}$. $\blacksquare$

---

## Proposition 2 (Exact Sublattice Magnetization Conservation Law on $d$-Regular Graphs)

**Statement.** Let $G = (V, E)$ be any $d$-regular simple graph on $N$ vertices equipped with a single Ising spin configuration $S \in \{-1, +1\}^N$ of total magnetization $M := \sum_{i=1}^N S_i$. Partition $E$ into antiferromagnetically satisfied edges $E_{+-} := \{\{u, v\} \in E : S_u S_v = -1\}$ and same-sign frustrated edges $E_{++} := \{\{u, v\} \in E : S_u = S_v = +1\}$, $E_{--} := \{\{u, v\} \in E : S_u = S_v = -1\}$. Then:
$$|E_{++}| - |E_{--}| = \frac{d}{2} M \qquad \text{and} \qquad |E_{\mathrm{frust}}| := |E_{++}| + |E_{--}| \ge \frac{d}{2}|M|.$$
In particular, for $d = 4$, $|E_{++}| - |E_{--}| = 2M$ and $|E_{\mathrm{frust}}| \ge 2|M|$. Moreover, **every degree-preserving $2$-edge switch** leaves $d_i$ and $S$ (hence $M$) invariant and therefore can never reduce $|E_{\mathrm{frust}}|$ below $2|M|$; whenever $|E_{++}| = 2M, |E_{--}| = 0$ (or vice versa), zero spin-improving $2$-edge switches exist regardless of graph topology.

**Proof.** Let $V_+ := \{i \in V : S_i = +1\}$ and $V_- := \{i \in V : S_i = -1\}$, so $|V_+| = \frac{N + M}{2}$ and $|V_-| = \frac{N - M}{2}$. Summing vertex degrees over $V_+$ and $V_-$ counts each internal edge twice and each cross edge once:
$$2|E_{++}| + |E_{+-}| = \sum_{i \in V_+} d_i = d|V_+| = \frac{d(N + M)}{2}, \qquad 2|E_{--}| + |E_{+-}| = \sum_{i \in V_-} d_i = d|V_-| = \frac{d(N - M)}{2}.$$
Subtracting the two identities yields $2(|E_{++}| - |E_{--}|) = dM$, hence $|E_{++}| - |E_{--}| = \frac{d}{2} M$ and $|E_{++}| + |E_{--}| \ge ||E_{++}| - |E_{--}|| = \frac{d}{2}|M|$. Since a $2$-edge switch preserves all degrees and leaves $S$ fixed, $M$ is unchanged; any switch reducing $|E_{\mathrm{frust}}|$ must convert at least one edge of $E_{++}$ and one edge of $E_{--}$ into two edges of $E_{+-}$ (preserving $|E_{++}| - |E_{--}|$), which is impossible when $\min(|E_{++}|, |E_{--}|) = 0$. $\blacksquare$

---

## Proposition 3 (Infinite Family of 4-Connected, Exact Ricci-Flat 1D Non-Manifolds $C_m[2K_1]$ and Labelled Entropy Separation)

**Statement.** For every integer $m \ge 6$, let $G_m := C_m[2K_1]$ be the $2$-vertex blow-up (lexicographic product) of the $m$-cycle $C_m$, with vertex set $V_m := \mathbb{Z}_m \times \{0, 1\}$ ($N = 2m \ge 12$) and edge set
$$E_m := \big\{\{(t, i), (t + 1 \bmod m, j)\} : t \in \mathbb{Z}_m,\; i, j \in \{0, 1\}\big\}.$$
Then for every $m \ge 6$:
1. $G_m$ is connected, $4$-regular, **$4$-vertex-connected**, bipartite iff $m$ is even ($N = 4L, L \ge 3$), and contains $K_{2,3}$ non-manifold branches at every vertex, with **every edge participating in exactly $5$ distinct $4$-cycles**.
2. **Exact Global Ricci Flatness**: Every edge $e \in E_m$ satisfies $\kappa_{\mathrm{OR}}(e) = 0$ identically ($\sum_{e \in E_m} \kappa_{\mathrm{OR}}(e)^2 = 0$). (The threshold $m \ge 6$ is sharp: $G_4 = K_{4,4}$ has $\kappa_{\mathrm{OR}} \equiv +\frac{1}{4}$, and $G_5 = C_5[2K_1]$ has $\kappa_{\mathrm{OR}} \equiv +\frac{1}{8}$.)
3. **Exact Ground-State Degeneracy With 2D Flat Tori**: For every even $m = 2L \ge 6$ ($N = 4L$), $G_{2L}$ equipped with alternating Néel spins $S(t, i) = (-1)^t$ attains the **exact same global minimum energy** $H(S, G) = -2|J|N$ as any $2$D flat square torus $C_a \square C_b$ ($ab = N, a, b \ge 6$) under the coupled spin-Ricci Hamiltonian
   $$H(S, G) = -J \sum_{\{i,j\} \in E} S_i S_j + \gamma \sum_{e \in E} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^N (d_i - 4)^2 \qquad (J < 0,\; \gamma > 0,\; \lambda \ge 0),$$
   despite being macroscopically **1-dimensional** ($\mathrm{diam}(G_{2L}) = L = N/4$, constant $\mathrm{bal\_cut} = 8$, constant Reeb 1-width $4$ for $L \ge 4$, and spectral dimension $d_s \to 1$).
4. **Exponential Labelled-Entropy Dominance of 2D Tori**: For every $m \ge 5$, $|\mathrm{Aut}(G_m)| = 2m \cdot 2^m = N \cdot 2^{N/2}$, so the number of labelled graphs isomorphic to $G_{2L}$ is $\frac{N!}{N \cdot 2^{N/2}}$. Consequently, whenever $N = ab = 4L$ admits a flat 2D torus $C_a \square C_b$ ($a, b \ge 6$, $|\mathrm{Aut}(C_a \square C_b)| \le 8N$), the labelled $T \to 0^+$ Boltzmann weight of $C_a \square C_b$ exceeds that of $G_{2L}$ by at least **$2^{N/2 - 3}$** (at least $2^{21} \approx 2.1 \times 10^6$ at $N = 48$).

**Proof.**
1. *Structure & 4-connectivity.* By construction, every vertex $(t, i)$ has degree $4$ (connected to both vertices in layers $t-1$ and $t+1$), and $G_m$ is bipartite iff $C_m$ is even ($t \mapsto (-1)^t$). Deleting any $3$ vertices removes at most one complete layer (requiring $2$ vertices) plus at most $1$ vertex from another layer; the remaining vertices still span every non-empty layer with full $K_{2,2}$ or $K_{1,2}$ links along the remaining path of $C_m$, leaving a single connected component. Hence $\kappa_v(G_m) = 4$.
2. *Exact $\kappa_{\mathrm{OR}} \equiv 0$ for $m \ge 6$.* By vertex/edge transitivity, fix $e = \{u, v\}$ with $u = (t, 0)$ and $v = (t+1, 0)$. Then $A_u = \{(t+1, 1), (t-1, 0), (t-1, 1)\}$ and $B_v = \{(t, 1), (t+2, 0), (t+2, 1)\}$. For $m \ge 6$, $d_{C_m}(t-1, t+2) = \min(3, m - 3) = 3$:
   - Every edge connects layers differing by $\pm 1 \pmod m$, so no $3$-cycle exists (for $m \ge 4$), and any $5$-cycle through $e$ would require a walk of length $3$ from $t-1$ to $t+2$ in $C_m$ not using $t, t+1$ — impossible for $m \ge 6$ since the complementary arc has length $m - 3 \ge 3$ (while $m = 5$ has arc length $2$, creating $5$-cycles and $\kappa = +1/8$).
   - Between $A_u$ and $B_v$: $(t+1, 1)$ is adjacent to all three vertices of $B_v$ ($3$ edges), while $(t-1, 0)$ and $(t-1, 1)$ are adjacent to $(t, 1)$ ($2$ edges) and non-adjacent to $(t+2, 0), (t+2, 1)$ (since $d_{C_m}(t-1, t+2) = 3 > 1$). Thus $H_e$ has exactly $5$ edges (so $e$ lies in $5$ distinct $4$-cycles), contains a $K_{2,3}$ induced by $\{(t, 0), (t, 1)\}$ and $\{(t+1, 0), (t+1, 1), (t-1, 0)\}$, and is covered by the $2$-vertex cover $\{(t+1, 1), (t, 1)\}$ while containing the $2$-edge matching $\{(t+1, 1)-(t+2, 0),\; (t-1, 0)-(t, 1)\}$. Hence $M(e) = 2$ exactly. By Proposition 1, $\kappa_{\mathrm{OR}}(e) = \frac{2 - 2}{4} = 0$ on every edge.
3. *Ground-state degeneracy & 1D diameter.* Setting $S(t, i) = (-1)^t$ on even $m = 2L$ satisfies all $|E| = 2N$ edges ($S_u S_v = -1$), giving $E_{\mathrm{spin}} = -2|J|N$, $E_{\mathrm{ricci}} = 0$, $E_{\mathrm{deg}} = 0$, identical to $C_a \square C_b$ ($a, b \ge 6$). Shortest-path distance between $(t_1, i)$ and $(t_2, j)$ is $d_{C_{2L}}(t_1, t_2)$ for $t_1 \neq t_2$ and $2$ for $(t, 0)$ vs $(t, 1)$, so $\mathrm{diam}(G_{2L}) = L = N/4$.
4. *Automorphism group for $m \ge 5$.* For $m \ge 5$, two distinct vertices $x, y$ share the exact same neighborhood $N(x) = N(y)$ of size $4$ if and only if they are twins $\{(t, 0), (t, 1)\}$ in the same layer (vertices in layers at cycle distance $2$ share only $2 < 4$ neighbors, and all other pairs share $0$). Therefore every automorphism preserves the partition into $m$ twin pairs, induces an automorphism of the quotient cycle $C_m$ ($|D_m| = 2m$), and independently permutes each of the $m$ twin pairs ($2^m$ choices), yielding $|\mathrm{Aut}(G_m)| = 2m \cdot 2^m = N \cdot 2^{N/2}$. Comparing the orbit sizes $N! / |\mathrm{Aut}|$ gives the ratio $\ge \frac{N \cdot 2^{N/2}}{8N} = 2^{N/2 - 3}$. $\blacksquare$
