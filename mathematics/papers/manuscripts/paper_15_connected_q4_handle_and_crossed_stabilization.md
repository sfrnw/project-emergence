# Connected Hypercube Handles, Tighter Stabilization Windows, and Additive Decomposition of Curvature Stiffness and Averaging

**Aleksandr Safronov** · *in collaboration with AI*

**Abstract.** An earlier comparison of two-particle placements on four-regular bipartite graphs established a pure-quadratic energy obstruction using a disconnected hypercube component, leaving the connected state space open. We construct an explicit connected, four-regular, bipartite, zero-congestion graph $C_{\mathrm{conn}}(N)$ by attaching the four-dimensional hypercube $Q_4$ to a flat bipartite torus $T_{N-16}$ through two bipartition-preserving bridge edges, realized explicitly for $N \in \{36, 48, 64\}$. With the two particles on the antipodal edge of $Q_4$, exact primal-dual transport gives $(K, P, X, Y) = (9/4, 11/2, 2, 2)$ independently of $N$. Inside the connected sector at $\alpha = 0$, weighted averages of $A$ and $C_{\mathrm{conn}}$ strictly beat both previously tabulated adjacent dimers $D$ and $D^*$ for every $(\gamma, B, t)$ with $\gamma > 0$. Moreover, for $\alpha > \gamma/10$, connecting $Q_4$ strictly lowers its energy relative to the disconnected union $Q_4 \sqcup T_{N-16}$ by $5\alpha/2 - \gamma/4$, tightening the exact stabilization window of $D$ from $\gamma < Bt < \gamma/2 + 11\alpha/3$ to $\gamma < Bt < 2\gamma/3 + 2\alpha$ (nonempty precisely when $\alpha > \gamma/6$). In particular, the earlier operating point $(5, 3, 16, 2/3)$ falls outside the connected-handle window, whereas $(5, 3, 16, 1/2)$ lies strictly inside and orders $E(D) < E(D^*) < E(A) < E(C_{\mathrm{conn}}) < 0 < E(C_{\mathrm{disconn}})$. Finally, $E(A) - E(D^*)$ separates additively into a pure positive-curvature-sharing term $+\alpha/4$ and an independent neighbor-averaging term $+3Bt/8$ with zero interaction term.

## 1. Energy functional and connected-sector state space

Let $G = (V, E)$ be a finite simple **connected** four-regular bipartite graph on $N$ vertices such that every pair of non-adjacent vertices has at most two common neighbors (zero congestion). Equip $G$ with unit edge lengths and half-lazy random-walk measures $\mu_u = \frac{1}{2}\delta_u + \frac{1}{8}\sum_{v \sim u}\delta_v$. The Ollivier–Ricci curvature of an edge $uv \in E$ is $\kappa_{uv} = 1 - W_1(\mu_u, \mu_v)$ [1]. By the primal-dual matching lemma for zero-congestion four-regular bipartite graphs [2], an edge belonging to $m \in \{0, 1, 2, 3\}$ four-cycles satisfies
$$\kappa_{uv} = \frac{m - 2}{4}.$$

Write $R_u = \sum_{v \sim u}\kappa_{uv}$, $\bar R_u = \frac{1}{4}\sum_{v \sim u} R_v$, $K = \sum_{e \in E}\kappa_e^2$, and $P = \sum_{e \in E}\max(0, \kappa_e)$. For two distinct occupied vertices $U = \{p_1, p_2\}$, set $X = R_{p_1} + R_{p_2}$ and $Y = \bar R_{p_1} + \bar R_{p_2}$. For parameters $\gamma > 0$, $\alpha \ge 0$, $B \ge 0$, and $t \in [0, 1]$, the energy relative to any four-regular bipartite Ricci-flat graph (all common spin, degree, and congestion terms canceling) is
$$E(G, U; \gamma, \alpha, B, t) = \gamma K + \alpha P - B\big((1 - t)X + tY\big).$$

## 2. The connected $Q_4$-handle construction

**Construction.** Let $Q_4$ be the four-dimensional hypercube on $16$ vertices, and let $T_{N-16}$ be a four-regular bipartite quotient of $\mathbb{Z}^2$ on $N - 16$ vertices with shortest nonzero lattice vector of Manhattan length at least $6$, so that every edge of $T_{N-16}$ lies in exactly two four-cycles and no non-edge shares more than two common neighbors. Explicit period pairs are $(4,2),(-2,4)$ for $N = 36$, $(4,4),(-4,4)$ for $N = 48$, and $(6,0),(0,8)$ for $N = 64$. Choose an edge $u_0 v_0 \in E(Q_4)$ and an edge $a_0 b_0 \in E(T_{N-16})$ oriented so that $u_0, a_0$ have bipartition color $0$ and $v_0, b_0$ have color $1$. Delete $u_0 v_0$ and $a_0 b_0$ and insert the two bridge edges $u_0 b_0$ and $v_0 a_0$, forming $C_{\mathrm{conn}}(N)$. Let $U = \{u^*, v^*\}$ be the unique edge of $Q_4$ antipodal to $\{u_0, v_0\}$ (Hamming distance $3$ from $\{u_0, v_0\}$).

**Proposition 1.** For every $N \in \{36, 48, 64\}$ (and every admissible flat torus $T_{N-16}$ as above), $C_{\mathrm{conn}}(N)$ is connected, bipartite, four-regular, and zero-congestion. Its edge-curvature multiset consists of $2$ edges of curvature $-1/2$, $6$ edges of curvature $-1/4$, $2(N-16) + 2$ edges of curvature $0$, and $22$ edges of curvature $+1/4$. With $U = \{u^*, v^*\}$,
$$(K, P, X, Y, d_{12})\big(C_{\mathrm{conn}}(N)\big) = \left(\frac{9}{4},\; \frac{11}{2},\; 2,\; 2,\; 1\right).$$

**Proof.** Deleting one edge from each connected component and reconnecting across the cut merges $Q_4$ and $T_{N-16}$ into a single connected graph while preserving every vertex degree ($4$) and both bipartition classes. Any four-cycle using a bridge edge would require a path of length $2$ between $Q_4$ and $T_{N-16}$ disjoint from the bridge, which is impossible because the cut has size $2$; hence both bridge edges lie in $m = 0$ squares ($\kappa = -1/2$). Moreover, every cross-cut non-adjacent pair has at most one common neighbor (and no same-side pair gains a common neighbor), preserving zero congestion ($c_4 \le 2$). Inside $Q_4$, the deleted edge $u_0 v_0$ belonged to $3$ squares whose remaining edges are pairwise disjoint ($3$ edges per square, giving $9$ edges in total). Deleting $u_0 v_0$ reduces the square count of each of those $9$ edges from $3$ to $2$ ($\kappa = 0$), leaving $31 - 9 = 22$ edges of $Q_4$ with $m = 3$ ($\kappa = +1/4$). Inside $T_{N-16}$, the deleted edge $a_0 b_0$ belonged to $2$ edge-disjoint squares, so exactly $6$ remaining edges of $T_{N-16}$ lose $1$ square each (becoming $m = 1$, $\kappa = -1/4$), leaving $2(N-16) - 7$ torus edges at $m = 2$ ($\kappa = 0$). Summing the zero-curvature edges gives $9 + 2(N-16) - 7 = 2(N-16) + 2$. Therefore
$$K = 2\left(-\frac{1}{2}\right)^2 + 6\left(-\frac{1}{4}\right)^2 + 22\left(\frac{1}{4}\right)^2 = \frac{1}{2} + \frac{3}{8} + \frac{11}{8} = \frac{9}{4}, \qquad P = 22 \cdot \frac{1}{4} = \frac{11}{2}.$$
Every vertex in the $1$-ball of $\{u^*, v^*\}$ has Hamming distance at least $2$ from $\{u_0, v_0\}$, so every edge incident to $u^*, v^*$, or any of their neighbors lies among the $22$ undisturbed edges of curvature $+1/4$. Hence $R_{u^*} = R_{v^*} = 1$ and $\bar R_{u^*} = \bar R_{v^*} = 1$, yielding $X = 2$ and $Y = 2$. Independent integer primal-dual transport verification confirms all entries at $N = 36, 48, 64$ [3]. $\square$

The five explicit configurations compared in the remainder of this paper are tabulated below ($A$, $D$, and $D^*$ are the connected 36-vertex placements certified in [2, 3]; $C_{\mathrm{disconn}} = Q_4 \sqcup T_{20}$ is the disconnected reference of [2]).

$$\begin{array}{l|c|c|rrrr}
\text{Configuration} & \text{Connected} & d_{12} & K & P & X & Y \\\hline
A \text{ (separated)} & \text{Yes} & 4 & 1 & 5/2 & 2 & 1/4 \\
D \text{ (adjacent)} & \text{Yes} & 1 & 5/4 & 5/2 & 2 & 1/2 \\
D^* \text{ (compact adjacent)} & \text{Yes} & 1 & 13/8 & 9/4 & 2 & 5/8 \\
C_{\mathrm{conn}}(N) & \text{Yes} & 1 & 9/4 & 11/2 & 2 & 2 \\
C_{\mathrm{disconn}}(N) & \text{No} & 1\text{--}4 & 2 & 8 & 2 & 2
\end{array}$$

## 3. Connected-sector obstruction and tighter stabilization window

**Theorem 2 (Connected-sector pure-quadratic obstruction).** At $\alpha = 0$ and for every $(\gamma, B, t) \in \mathbb{R}^3$,
$$\frac{6}{7}E(A) + \frac{1}{7}E(C_{\mathrm{conn}}) = E(D) - \frac{1}{14}\gamma, \qquad \frac{11}{14}E(A) + \frac{3}{14}E(C_{\mathrm{conn}}) = E(D^*) - \frac{5}{14}\gamma.$$
Hence, whenever $\gamma > 0$,
$$\min\big(E(A), E(C_{\mathrm{conn}})\big) < E(D) \qquad\text{and}\qquad \min\big(E(A), E(C_{\mathrm{conn}})\big) < E(D^*).$$

**Proof.** The convex weights $(6/7, 1/7)$ match $(X, Y)$ of $D$: $\frac{6}{7}\cdot\frac{1}{4} + \frac{1}{7}\cdot 2 = \frac{1}{2} = Y(D)$, while $\frac{6}{7}\cdot 1 + \frac{1}{7}\cdot\frac{9}{4} = \frac{33}{28} = \frac{5}{4} - \frac{1}{14}$. Similarly, $(11/14, 3/14)$ match $(X, Y)$ of $D^*$: $\frac{11}{14}\cdot\frac{1}{4} + \frac{3}{14}\cdot 2 = \frac{5}{8} = Y(D^*)$, while $\frac{11}{14}\cdot 1 + \frac{3}{14}\cdot\frac{9}{4} = \frac{71}{56} = \frac{13}{8} - \frac{5}{14}$. Because both convex averages lie strictly below the target energy for $\gamma > 0$, at least one connected competitor is strictly lower. $\square$

**Theorem 3 (Connected handle beats disconnected $Q_4$).** For all $(\gamma, \alpha, B, t) \in \mathbb{R}^4$,
$$E(C_{\mathrm{conn}}) - E(C_{\mathrm{disconn}}) = \frac{1}{4}\gamma - \frac{5}{2}\alpha.$$
In particular, $E(C_{\mathrm{conn}}) < E(C_{\mathrm{disconn}})$ if and only if $\alpha > \gamma/10$.

**Proof.** Both configurations share $(X, Y) = (2, 2)$, so the field terms cancel identically; subtracting $(K, P)$ gives $(9/4 - 2)\gamma + (11/2 - 8)\alpha = \gamma/4 - 5\alpha/2$. $\square$

**Theorem 4 (Exact connected-sector stabilization window and witness ordering).** For all $(\gamma, \alpha, B, t) \in \mathbb{R}^4$,
$$E(C_{\mathrm{conn}}) - E(D) = \gamma + 3\alpha - \frac{3}{2}Bt.$$
Consequently, $E(D) < \min\big(E(A), E(C_{\mathrm{conn}})\big)$ holds if and only if
$$\gamma < Bt < \frac{2}{3}\gamma + 2\alpha,$$
which is nonempty if and only if $\alpha > \gamma/6$. At $(\gamma, \alpha, B, t) = (5, 3, 16, 2/3)$, the upper bound $28/3$ is violated ($Bt = 32/3$) and $E(C_{\mathrm{conn}}) = -17/4 < E(D) = -9/4$. At the interior point $(\gamma, \alpha, B, t) = (5, 3, 16, 1/2)$ ($Bt = 8 \in (5, 28/3)$),
$$E(D) = -\frac{25}{4} < E(D^*) = -\frac{49}{8} < E(A) = -\frac{11}{2} < E(C_{\mathrm{conn}}) = -\frac{17}{4} < 0 < E(C_{\mathrm{disconn}}) = 2.$$

**Proof.** Combining $E(A) - E(D) = (Bt - \gamma)/4$ with $E(C_{\mathrm{conn}}) - E(D) = \gamma + 3\alpha - 3Bt/2$ yields the stated necessary and sufficient inequalities. Direct rational substitution evaluates both parameter points. $\square$

## 4. Additive separation of positive-curvature stiffness and neighbor averaging

**Theorem 5 (Exact additive separation on $A$ vs. $D^*$).** For all $(\gamma, \alpha, B, t) \in \mathbb{R}^4$,
$$E(A) - E(D^*) = -\frac{5}{8}\gamma + \frac{1}{4}\alpha + \frac{3}{8}Bt.$$

**Proof.** Subtracting the invariants of $D^*$ from those of $A$ gives $\Delta K = -5/8$, $\Delta P = +1/4$, $\Delta X = 0$, and $\Delta Y = -3/8$. $\square$

Theorem 5 reveals a structural distinction between the two stabilization mechanisms that is invisible in $E(A) - E(D)$ (where $P(A) = P(D) = 5/2$ cancels $\alpha$): whenever a compact adjacent dimer reduces total positive curvature relative to separated wells ($P(D^*) < P(A)$), the stiffness penalty $+\alpha P$ generates an attractive energy shift $+\alpha \Delta P$ (favoring $D^*$ over $A$ at $t = 0$ once $\alpha > 5\gamma/2$), while simultaneously raising the connected $Q_4$-handle by $+3\alpha$. By contrast, neighbor averaging $t > 0$ drives attraction via $+\frac{3}{8}Bt$ (or $+\frac{1}{4}Bt$ for $D$) independently of $\alpha$, while pulling $C_{\mathrm{conn}}$ downward via $-\frac{3}{2}Bt$. Separating these two effects empirically therefore requires a crossed factorial comparison over $(\alpha, t)$ at matched $B$.

## 5. Scope and formal verification

Theorems 2 through 5 compare five explicit admissible configurations and the flat Ricci-zero reference; they do not establish global energy minimization over all connected graphs, nor do they determine finite-temperature Boltzmann weights or kinetic nucleation rates. In particular, non-bipartite graphs containing triangles fall outside the zero-congestion bipartite class analyzed here.

All ten rational identities, strict inequalities, window equivalences, and exact witness evaluations in Theorems 2 through 5 are machine-verified in pure Lean 4.37.1 in the module **ConnectedQ4Handle** against its frozen specification template with zero unproven assumptions and only the standard kernel axioms (`propext`, `Classical.choice`, `Quot.sound`). Exact integer primal-dual transport verification of $C_{\mathrm{conn}}(N)$ for $N \in \{36, 48, 64\}$ and of the archived graphs $A, D, D^*$ is recorded separately in [3].

## References

[1] Y. Ollivier. Ricci curvature of Markov chains on metric spaces. *Journal of Functional Analysis* **256** (2009), 810–864.

[2] A. Safronov. *Curvature Averaging and the Energy of Three Finite Graph Configurations*, Paper XIII, Project Emergence, 2026.

[3] A. Safronov. [Primal-dual graph verification for connected hypercube handles](https://github.com/sfrnw/project-emergence/blob/main/reports/verification/check_connected_q4_graphs.py). Project Emergence, 2027.
