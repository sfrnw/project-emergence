# Ising Square-Counting Limits, Extremal Square Counts, and Discrete Gauss–Bonnet Topology on Degree-Four Graphs

**Aleksandr Safronov** · *in collaboration with AI*

**Abstract.** We study simple bipartite graphs of degree four and codegree at most two. At fixed order $N$, the weak-coupling limit of $M$ independent Ising copies with $M\tanh^4 J\to\beta>0$ assigns relative weights proportional to $e^{\beta Q}$, where $Q$ counts squares. Equality in the bound $Q\le3N/2$ occurs precisely for unions of the incidence graph of the complementary Fano design and the four-dimensional cube. Signed edge variables introduce a penalty $c$ per edge incident to an odd number of squares. Above $c=\beta/4$, graphs with exactly two squares on every edge maximize the weight whenever they exist. At zero edge field the remaining surface components satisfy $4\chi=C$, where $C$ counts vertices incident to three squares.

## 1. Square-counting limit and extremal 14-vs-16 classification

Let $G = (V, E)$ be a simple $4$-regular bipartite graph on $N$ vertices in which any two distinct vertices share at most two common neighbors (equivalently, every path of length $2$ lies in at most one $4$-cycle). Let $Q(G)$ denote the number of $4$-cycles (squares) in $G$, and let $s(e) \in \{0, 1, 2, 3\}$ be the number of squares containing edge $e \in E$. We use the term $(0,2)$-graph [1] only when the codegree of every distinct pair is zero or two. This stronger condition arises at saturation. For related graph ensembles with cycle interactions, see [2].

Place $M$ independent zero-field Ising models of coupling $J$ on $G$ with partition function $Z_J(G)$ and $t := \tanh J$.

**Proposition 1 (High-temperature square-counting limit).** *Fix $N$ and $\beta \ge 0$. As $J \to 0$ with $M t^4 \to \beta$, for any two $4$-regular bipartite graphs $G, G'$ of codegree at most two on $N$ vertices,*
$$\left(\frac{Z_J(G)}{Z_J(G')}\right)^M \longrightarrow \exp\!\Bigl(\beta\bigl(Q(G) - Q(G')\bigr)\Bigr).$$

**Proof.** By the high-temperature expansion, $Z_J(G) = 2^N (\cosh J)^{2N} \sum_{H \in \mathcal{E}(G)} t^{|E(H)|}$, where $\mathcal{E}(G)$ is the set of even-degree spanning subgraphs of $G$. The prefactor $2^N (\cosh J)^{2N}$ depends only on $N$ and $4$-regularity. Because $G$ is bipartite, the only even subgraphs with four edges are $4$-cycles (counted by $Q(G)$), and every other nonempty even subgraph has at least $6$ edges. Hence $Z_J(G) = 2^N (\cosh J)^{2N}\bigl(1 + Q(G) t^4 + O(t^6)\bigr)$, and taking $M \ln(Z_J(G)/Z_J(G'))$ yields $\beta(Q(G) - Q(G'))$ as $t \to 0$. $\square$

**Theorem 2 (Extremal 14- and 16-vertex shells).** *Every $4$-regular bipartite graph of codegree at most two satisfies $Q(G) \le \frac{3}{2} N$. Equality holds if and only if every connected component of $G$ is isomorphic either to the $14$-vertex incidence graph of the complement of the Fano plane or to the $16$-vertex $4$-dimensional hypercube $Q_4$. In particular, every flat $2$D quadrangulation ($Q = N$) falls strictly below this upper bound by $N/2$ squares.*

**Proof.** Each vertex has $\binom{4}{2} = 6$ pairs of incident edges; each pair lies in at most one square and each square uses $4$ such pairs, giving $4 Q(G) \le 6N$, i.e. $2Q \le 3N$. Equality forces every $2$-path to lie in a unique square, so every pair of vertices at distance $2$ has exactly $2$ common neighbors.

Fix a connected component and a root vertex $v$, and let $S_i := \{u : d(v, u) = i\}$. Then $|S_0| = 1$ and $|S_1| = 4$. Each of the $\binom{4}{2} = 6$ pairs in $S_1$ has $v$ and one additional common neighbor in $S_2$, and each vertex of $S_2$ has exactly $2$ neighbors in $S_1$ (no two pairs can share the same $S_2$ vertex without creating $3$ common neighbors). Thus $|S_2| = 6$, leaving $6 \times 2 = 12$ edges from $S_2$ to $S_3$.

Take $u \in S_3$ with a neighbor $w \in S_2$ whose neighbors in $S_1$ are $\{x_1, x_2\}$. For each $i \in \{1, 2\}$, $u$ and $x_i$ lie at distance $2$ and hence share a second common neighbor $w_i \in S_2 \setminus \{w\}$; if $w_1 = w_2$, then $x_1$ and $x_2$ would share three common neighbors $\{v, w, w_1\}$. Thus $u$ has at least $3$ neighbors in $S_2$, and consequently $3$ or $4$ neighbors in $S_2$. If $z\in S_4$ is adjacent to $u$, the three neighbors of $u$ in $S_2$ must each have a second common neighbor with $z$ in $S_3$. Those three witnesses are distinct, since a repeated witness would share $z$ and two vertices of $S_2$ with $u$. This exhausts the degree of $z$, so $S_5$ is empty. Letting $a$ and $b$ denote the numbers of vertices in $S_3$ with $3$ and $4$ neighbors in $S_2$, counting edges between $S_2$ and $S_3$ gives $3a + 4b = 12$, while counting edges between $S_3$ and $S_4$ gives $a = 4|S_4|$. The only nonnegative integer solutions to $3a + 4b = 12$ with $4 \mid a$ are:
- $(a, b, |S_4|) = (0, 3, 0)$, giving component order $1 + 4 + 6 + 3 = 14$ (the unique $4$-regular incidence graph of the Fano-plane complement), and
- $(a, b, |S_4|) = (4, 0, 1)$, giving component order $1 + 4 + 6 + 4 + 1 = 16$ (the $4$-cube $Q_4$).

To see uniqueness, label $S_2$ by the six edges of the complete graph on $S_1$. For each vertex in $S_3$, its labels form a simple graph in which every nonisolated vertex has degree two, by the common-neighbor condition with vertices of $S_1$. Thus each label set is a triangle or a four-cycle. No label set occurs twice, by the codegree bound. The two cases exhaust the three four-cycles or the four triangles, respectively. All remaining adjacencies are forced. Both candidates attain the bound. Two distinct complementary Fano blocks intersect in two points, and each point pair occurs in two blocks. In the cube, two vertices at distance two have exactly two common neighbors. $\square$

## 2. Signed edge bits and sharp selection of closed flat surfaces

To penalize the third square on an edge without introducing coordinates or curvature, augment the $M$ vertex Ising copies with one edge bit $\tau(e) \in \{-1, +1\}$ per edge and define the total weight
$$W(G) := Z_J(G)^M \sum_{\tau \in \{\pm 1\}^E} \left(\prod_{e \in E} e^{h \tau(e)}\right) \left(\prod_{q \in \mathcal{Q}(G)} \prod_{e \in q} \tau(e)\right),$$
where $\mathcal{Q}(G)$ is the set of squares of $G$.

**Proposition 3 (Plaquette parity and sharp flat-surface threshold).** *Let $k(G) := |\{e \in E : s(e) \text{ is odd}\}|$. Then the signed edge-bit sum factorizes identically as $(2\cosh h)^{2N} (\tanh h)^{k(G)} \ge 0$. In the limit $J \to 0$, $M t^4 \to \beta > 0$ with $\tanh h = e^{-c}$ ($c > 0$),*
$$\frac{W(G)}{W(G')} \longrightarrow \exp\!\Bigl(\beta\bigl(Q(G) - Q(G')\bigr) - c\bigl(k(G) - k(G')\bigr)\Bigr).$$
*Relative to $s = 2$, the per-edge energy in units of $1/4$ is $E_4(0) = 2\beta$, $E_4(1) = \beta + 4c$, $E_4(2) = 0$, and $E_4(3) = 4c - \beta$. Consequently:*
1. *For $c > \beta / 4$, $E_4(s) \ge 0$ for all $s \in \{0, 1, 2, 3\}$ with equality if and only if $s = 2$; hence graphs in which every edge lies in exactly two squares (closed flat tori and Klein bottles of systole $\ge 6$) are precisely the maximizers whenever such graphs exist at order $N$.*
2. *For $c < \beta / 4$, $E_4(3) < E_4(2)$, so $s = 3$ edges strictly lower energy and the graphs of Theorem 2 maximize the weight whenever $N=14a+16b$ for nonnegative integers $a,b$. At $c=\beta/4$, both $s=2$ and $s=3$ minimize the per-edge cost.*

**Proof.** Each edge variable $\tau(e)$ enters the product over squares exactly $s(e)$ times, so the sum over $\tau$ factorizes over edges as $\prod_{e \in E} \sum_{\tau = \pm 1} e^{h\tau}\tau^{s(e)} = (2\cosh h)^{2N - k(G)}(2\sinh h)^{k(G)} = (2\cosh h)^{2N}(\tanh h)^{k(G)}$. Combining with Proposition 1 and $\sum_{e \in E} s(e) = 4Q(G)$ assigns each edge log-weight $\frac{\beta}{4}s(e) - c\,\mathbf{1}_{s(e)\text{ odd}}$. Subtracting the $s = 2$ value $\beta/2$ and multiplying by $-4$ gives $E_4(s)$, from which both threshold regimes follow directly. With $s=2$ everywhere, the link at each vertex is a simple two-regular graph on four vertices and hence a cycle. Filling every square by a unit cell gives a closed flat surface in each component, as in Theorem 4. Every simple four-cycle bounds a cell, so bipartiteness excludes a noncontractible edge loop of length less than six. $\square$

## 3. Discrete Gauss–Bonnet topological energy of even states

At $h = 0$, only **even states** with $s(e) \in \{0, 2\}$ for every edge survive. Call an edge with $s(e) = 0$ a **long link**, let $L$ be the number of long links, and let $X$ be the $2$-dimensional cell complex formed by all $N$ vertices, the $2N - L$ surface edges ($s(e) = 2$), and all $Q$ squares, with Euler characteristic $\chi(X) := N - (2N - L) + Q$.

**Theorem 4 (Discrete Gauss–Bonnet classification).** *In every even state of a $4$-regular bipartite graph of codegree at most two:*
1. *$2Q = 2N - L$, $L = 2\chi(X)$, and $Q = N - \chi(X)$; hence the limiting weight is proportional to $\exp(-\beta\chi(X))$.*
2. *Every connected component of $X$ is either an isolated vertex (incident to $4$ long links) or a closed quadrangulated surface $S$. If $S$ has $n$ vertices, $c$ corners (vertices incident to $3$ squares and $1$ long link), $f$ squares, and $e = 2f$ surface edges, then*
   $$4\chi(S) = 4(n - e + f) = c \ge 0.$$
   *In particular, negative-Euler-characteristic handles cannot occur, and every closed surface component satisfies $(\chi(S), c) \in \{(0, 0), (1, 4), (2, 8)\}$, corresponding strictly to flat tori or Klein bottles ($c = 0$), projective planes ($c = 4$), and spheres ($c = 8$).*

**Proof.** Double-counting edge–square incidences yields $4Q = 2(2N - L)$, so $2Q = 2N - L$ and $\chi(X) = N - (2N - L) + Q = L/2$, hence $L = 2\chi(X)$ and $Q = N - \chi(X)$. At any vertex $v$, each incident surface edge lies in exactly $2$ squares and any two incident edges lie in at most $1$ square, so the link of $v$ in $X$ is a simple $2$-regular graph on at most $4$ vertices: either empty ($4$ long links, isolated vertex), a triangle ($3$ squares and $1$ long link, a corner), or a $4$-cycle ($4$ squares and $0$ long links, a flat interior vertex). Summing vertex–square incidences on any closed surface component $S$ gives $4f = 4(n - c) + 3c = 4n - c$, and since each square has $4$ edges each shared by $2$ squares, $e = 2f$. Thus $4\chi(S) = 4(n - 2f + f) = 4n - 4f = c \ge 0$. Combining $4\chi(S) = c \ge 0$ with the closed-surface upper bound $\chi(S) \le 2$ restricts $(\chi(S), c)$ to $\{(0, 0), (1, 4), (2, 8)\}$. $\square$

## 4. Formal verification in Lean 4

Lean checks the arithmetic implications of the packing, layer, threshold and Euler identities. The graph classification, Ising limit and topological arguments are given above. The corresponding lemmas are recorded in `EmergenceProofs/LocalityAndSquareBounds.lean` (`square_count_upper_bound_4reg`, `square_extremal_diophantine_14_or_16`, `square_count_gap_over_flat_sheet`) and `EmergenceProofs/ClosedSurfaceGaussBonnet.lean` (`two_bits_edge_energy_unique_min_at_two`, `two_bits_edge_energy_third_square_wins_below_threshold`, `even_state_long_links_and_euler`, `closed_surface_discrete_gauss_bonnet`, `closed_surface_topological_classification`).

## References

1. H. M. Mulder, *$(0, \lambda)$-graphs and $n$-cubes*, Discrete Math. **28** (1979), 179–188.
2. A. Gorsky and O. Valba, *Interacting Thermofield Doubles and Critical Behavior in Random Regular Graphs*, arXiv:2101.04072 (2021).
