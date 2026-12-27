# Universal Clique and Biclique Fragmentation of Pure Co-Evolving Spin-Graph Hamiltonians

**Status**: `[DERIVED]` (Independently audited and certified by Role 6 in `reports/negative_results/adversarial_review_exp024.md`, 2026-12-27)  
**Date**: 2026-12-27  
**Linked Experiment**: `EXP-024` (`H072a`–`H072c`, Stage 3 `LOCALITY` & Stage 7 `REALITY`)  
**Literature Context**: Extends the co-evolving spin-network statistical mechanics of Raducha, Wiliński & Gubiec (`arXiv:1707.09495v3`) and the Quantum Graphity degeneracy analysis of Spector & Schwartz (`arXiv:1808.05632v1`) with an exact asymptotic uniqueness theorem for both ferromagnetic and antiferromagnetic pairwise couplings.

---

## 1. Setup

Let $\mathcal{G}_{N, d_0}$ denote the set of all simple $d_0$-regular graphs on $N$ labelled vertices ($d_0 \ge 2$, $N d_0$ even, so every $G \in \mathcal{G}_{N, d_0}$ has $M = N d_0 / 2$ edges). Consider $q \ge 1$ independent Ising spin fields $S^{(1)}, \dots, S^{(q)} \in \{\pm 1\}^N$ co-evolving with $G \in \mathcal{G}_{N, d_0}$ under the pure pairwise spin-graph Hamiltonian
$$H^{(q)}(S, G) := -J \sum_{\alpha=1}^q \sum_{\{i, j\} \in E(G)} S_i^{(\alpha)} S_j^{(\alpha)}.$$
Marginalizing out the spin fields at inverse temperature $\beta > 0$ yields the exact induced equilibrium graph weight
$$W^{(q)}(G; \beta J) := \big(Z_{\mathrm{Ising}}(G; \beta J)\big)^q, \qquad Z_{\mathrm{Ising}}(G; \beta J) := \sum_{S \in \{\pm 1\}^N} \exp\!\Big(\beta J \sum_{\{i,j\} \in E(G)} S_i S_j\Big).$$
Let $c(G)$ be the number of connected components of $G$, $N_\triangle(G)$ the number of 3-cycles (triangles), and $N_\square(G)$ the number of 4-cycles (squares).

---

## 2. Theorem 1 (Ferromagnetic Clique Fragmentation, $J > 0$)

**Proposition 1.** *Let $d_0 \ge 2$, $q \ge 1$, and suppose $(d_0 + 1) \mid N$. For $J > 0$, both the high-temperature asymptotic expansion ($\beta J \to 0^+$) and the low-temperature limit ($\beta J \to \infty$) of $W^{(q)}(G; \beta J)$ over $\mathcal{G}_{N, d_0}$ are **uniquely maximized** (up to vertex relabeling) by the disjoint union of $N / (d_0 + 1)$ complete cliques $K_{d_0 + 1}$.*

**Proof.**
1. *Low-temperature limit ($\beta J \to \infty$)*: For each spin copy $\alpha$, every edge contributes $-J$ to $H^{(q)}$ if its endpoints agree and $+J$ if they disagree. Minimum energy $-J M$ is achieved if and only if $S^{(\alpha)}$ is constant on every connected component of $G$, yielding exact degeneracy $2^{c(G)}$ per copy and energy gap $\ge 2 J$ to all excited states. Therefore
   $$W^{(q)}(G; \beta J) = 2^{q c(G)} e^{q \beta J M}\big(1 + O(e^{-2\beta J})\big).$$
   In any simple $d_0$-regular graph, every connected component contains at least $d_0 + 1$ vertices (a vertex plus its $d_0$ distinct neighbors), with equality if and only if the component is isomorphic to $K_{d_0 + 1}$. Hence $c(G) \le N / (d_0 + 1)$, with unique equality iff $G \cong \frac{N}{d_0 + 1} K_{d_0 + 1}$. Thus for all sufficiently large $\beta J$, disjoint $K_{d_0 + 1}$ cliques uniquely maximize $W^{(q)}(G; \beta J)$.
2. *High-temperature expansion ($\beta J \to 0^+$)*: By the exact Van der Waerden identity ($\exp(\beta J S_i S_j) = \cosh(\beta J)(1 + t S_i S_j)$ with $t := \tanh(\beta J) > 0$), noting that the only non-empty simple even-degree subgraphs with $|F| \le 4$ edges are triangles ($|F| = 3$) and simple 4-cycles ($|F| = 4$),
   $$Z_{\mathrm{Ising}}(G; \beta J) = 2^N (\cosh \beta J)^M \sum_{\substack{F \subseteq E(G) \\ \deg_F(v)\text{ even }\forall v}} t^{|F|} = 2^N (\cosh \beta J)^M \big(1 + N_\triangle(G)\, t^3 + O(t^4)\big).$$
   Raising to the $q$-th power gives $W^{(q)}(G; \beta J) = 2^{qN}(\cosh \beta J)^{qM}\big(1 + q N_\triangle(G)\, t^3 + O(t^4)\big)$. For each vertex $v$, at most $\binom{d_0}{2}$ edges can connect pairs of its $d_0$ neighbors, and every triangle is counted at its 3 vertices, so
   $$N_\triangle(G) \le \frac{N}{3}\binom{d_0}{2}.$$
   Equality holds if and only if the open neighborhood $N(v)$ induces a $K_{d_0}$ clique for every $v$, i.e., every connected component is $K_{d_0 + 1}$. Thus for all sufficiently small $\beta J > 0$, disjoint $K_{d_0 + 1}$ cliques uniquely maximize $W^{(q)}(G; \beta J)$. $\square$

---

## 3. Theorem 2 (Antiferromagnetic Spontaneous Bipartition & Biclique Fragmentation, $J < 0$)

**Proposition 2.** *Let $d_0 \ge 2$, $q \ge 1$, and suppose $(2 d_0) \mid N$. For $J < 0$, antiferromagnetic coupling spontaneously eliminates odd cycles (selecting bipartite graphs at low temperature and triangle-free graphs at high temperature), YET both the high-temperature expansion ($\beta |J| \to 0^+$) and the low-temperature limit ($\beta |J| \to \infty$) of $W^{(q)}(G; \beta J)$ over $\mathcal{G}_{N, d_0}$ are **uniquely maximized** (up to vertex relabeling) by the disjoint union of $N / (2 d_0)$ complete bipartite cliques $K_{d_0, d_0}$.*

**Proof.**
1. *Low-temperature limit ($\beta |J| \to \infty$)*: A single spin copy achieves energy $-|J| M$ (zero frustrated edges) on $G$ if and only if every connected component of $G$ is bipartite, in which case each component has exactly $2$ staggered 2-colorings, giving degeneracy $2^{c(G)}$ per copy. Any non-bipartite graph has at least one frustrated edge per copy, incurring an exponential suppression $O(e^{-2 q \beta |J|})$. Every bipartite simple $d_0$-regular connected component has at least $d_0$ vertices in each bipartition class, hence at least $2 d_0$ vertices total, with equality iff the component is $K_{d_0, d_0}$. Therefore among all bipartite $G \in \mathcal{G}_{N, d_0}$, $c(G) \le N / (2 d_0)$ with unique equality iff $G \cong \frac{N}{2 d_0} K_{d_0, d_0}$.
2. *High-temperature expansion ($\beta |J| \to 0^+$)*: Substituting $t = -\tau$ with $\tau := \tanh(\beta |J|) > 0$ into the exact Van der Waerden identity gives
   $$W^{(q)}(G; -\beta |J|) = 2^{qN}(\cosh \beta |J|)^{qM}\big(1 - q N_\triangle(G)\, \tau^3 + q N_\square(G)\, \tau^4 + O(\tau^5)\big).$$
   The leading $O(\tau^3)$ term is non-positive and uniquely maximized (`= 0`) by triangle-free graphs ($N_\triangle(G) = 0$). Among triangle-free $d_0$-regular graphs, consider all $N \binom{d_0}{2}$ unordered 2-edge wedges $\{u, w, v\}$ centered at $w$. Because $G$ is simple, $u$ has $d_0 - 1$ neighbors other than $w$, so at most $d_0 - 1$ distinct 4-cycles can contain the wedge $\{u, w, v\}$. Since every 4-cycle contains exactly $4$ unordered wedges,
   $$N_\square(G) \le \frac{N \binom{d_0}{2} (d_0 - 1)}{4} = \frac{N}{2 d_0}\binom{d_0}{2}^2.$$
   Equality holds if and only if for every distance-2 pair $(u, v)$ sharing a neighbor $w$, all $d_0 - 1$ other neighbors of $u$ are also neighbors of $v$, i.e., $N(u) = N(v)$. Take any connected component $C$ of such a graph and pick an edge $\{a, b\} \in E(C)$: every $u \in N(b) \setminus \{a\}$ forms a wedge $\{a, b, u\}$ centered at $b$, so $N(u) = N(a)$ (which holds trivially for $u = a$ as well), and symmetrically $N(v) = N(b)$ for all $v \in N(a)$. Since $G$ is triangle-free, $N(a) \cap N(b) = \emptyset$, and every vertex in $N(b)$ is adjacent to every vertex in $N(a)$ and to no other vertices; hence $N(a) \sqcup N(b)$ is a closed $K_{d_0, d_0}$ component. Thus $G \cong \frac{N}{2 d_0} K_{d_0, d_0}$ uniquely maximizes $W^{(q)}(G; -\beta |J|)$ for all sufficiently small $\beta |J| > 0$. $\square$

---

## 4. Scope & Exact Boundary (Individual Labelled-Graph Weight vs Canonical Ensemble)

Propositions 1 and 2 establish exact fixed-$N$ asymptotic maxima for the **individual labelled-graph weight** $W^{(q)}(G; \beta J)$ (maximum a posteriori mode at fixed $N, d_0, q$) of pure co-evolving spin-graph Hamiltonians on simple $d_0$-regular graphs (allowing disconnected graphs):
- **Ferromagnetic coupling ($J > 0$)** uniquely maximizes $W^{(q)}(G; \beta J)$ on disjoint $K_{d_0 + 1}$ cliques in both the fixed-$N$ high-temperature ($\beta J \to 0^+$) and low-temperature ($\beta J \to \infty$) limits.
- **Antiferromagnetic coupling ($J < 0$)** spontaneously eliminates odd cycles at low temperature and triangles at high temperature, yet uniquely maximizes $W^{(q)}(G; \beta J)$ on disjoint $K_{d_0, d_0}$ bicliques in both fixed-$N$ temperature limits.
- **No Automatic Canonical-Ensemble Concentration for Arbitrary $q = \Theta(\ln N)$**: Raising individual graph weights to the $q$-th power preserves mode ordering even at $q = 1$, but does **not** imply canonical-ensemble concentration on cliques/bicliques for arbitrary $q = \Theta(\ln N)$ without checking the prefactor against combinatorial multiplicity. For example, at $d_0 = 2$ with $3 \mid N$, labelled $N$-cycles number $(N-1)!/2$ versus $N!/(6^{N/3}(N/3)!)$ disjoint triangle unions (log-count advantage $(N/3)\ln N + O(N)$), while at fixed $K = \beta J > 0$ the per-copy log-weight advantage of the triangle union is at most $(N/3)\ln(1 + \tanh(K)^3)$, so $q = \lceil c \ln N \rceil$ with $c \ln(1 + \tanh(K)^3) < 1$ leaves long cycles asymptotically outweighing triangle unions. Establishing canonical condensation requires an explicit $q(N, K)$ threshold exceeding the combinatorial entropy gap.
