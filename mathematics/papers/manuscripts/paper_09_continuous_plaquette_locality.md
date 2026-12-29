# Continuous Simple-3-Path Plaquette Potentials, Ollivier–Ricci Energy Gaps, and Strictly-Local Edge Retention

**Abstract.** We introduce a smooth, $S_N$-equivariant, coordinate-free continuous plaquette potential $\beta \sum_{u < v} W_{uv}\,\Phi(P_3(W)_{uv})$ on symmetric all-to-all weight matrices $W \in [0, 1]^{\binom{N}{2}}$, where $P_3(W)_{uv} := (W^3)_{uv} - W_{uv}(s_u(W) + s_v(W) - W_{uv}^2)$ counts simple weighted $3$-paths and $\Phi(z) := (z - 2)^2 / (1 + (z - 2)^2)$. We prove that $P_3(A)_{uv} = c_4(u, v)$ identically on every binary graph (even with triangles), that every local minimum in the bounded-degree region $\max_i d_i(W) \le D_{\max}$ collapses onto the binary hypercube $\{0, 1\}^{\binom{N}{2}}$ whenever $\tau > 2\eta D_{\max} + 2\beta D_{\max}^2(D_{\max} + 1)$, and that on $4$-regular bipartite $(0, 2)$-graphs $\Phi(P_3(A)_e)$ sandwiches lazy Ollivier–Ricci curvature squared ($\frac{16}{5}\kappa^2 \le \Phi \le 8\kappa^2$) and opens an extensive $\frac{8\beta}{5}|N_\square(G) - N|$ energy gap separating closed flat $2$D manifolds from both random expanders and $4$D hypercubes $Q_4$. We further establish the global flat-manifold optimality band $6\alpha < |J| < 8\alpha$, exact neighborhood-aware binary toggle bounds $\Phi(M) \pm \frac{3M}{2}$, and a step-by-step edge-retention lower bound under strictly local radius-$\le 3$ dynamics. Six core theorems are formally verified in Lean 4.

## 1. The continuous plaquette-flatness functional

Let $\mathcal{W}_N := \{W \in [0, 1]^{N \times N} : W = W^T,\; W_{ii} = 0\}$, write $d_i(W) := \sum_j W_{ij}$ and $s_i(W) := \sum_j W_{ij}^2$, and define
$$P_3(W)_{uv} := (W^3)_{uv} - W_{uv}\bigl(s_u(W) + s_v(W) - W_{uv}^2\bigr) \quad (u \neq v), \qquad \Phi(z) := \frac{(z - 2)^2}{1 + (z - 2)^2} \in [0, 1).$$
For $\alpha, \eta, \tau > 0$, $\beta \ge 0$, and $J \neq 0$, define the coordinate-free, target-degree-free functional
$$E_{\mathrm{phase1}}(S, W; \tau) := -J \sum_{i < j} W_{ij} S_i S_j + \frac{\alpha}{2}\sum_{i=1}^N \left(d_i^2 - \sum_{j=1}^N W_{ij}^2\right) + \eta \sum_{u < v} \max\!\bigl(0,\; (W^2)_{uv} - 2\bigr)^2 + \beta \sum_{u < v} W_{uv}\,\Phi\bigl(P_3(W)_{uv}\bigr) + \tau \sum_{i < j} W_{ij}(1 - W_{ij}).$$

## 2. Main theorems

**Theorem 1 (Simple $3$-path identity, smoothness, and hypercube collapse).**
1. *For every $W \in \mathcal{W}_N$ and $u \neq v$,*
   $$P_3(W)_{uv} = \sum_{\substack{a, b \in V \setminus \{u, v\} \\ a \neq b}} W_{ua} W_{ab} W_{bv} \ge 0.$$
   *In particular, $P_3(W)_{uv}$ is independent of $W_{uv}$, and on any binary graph $W = A \in \{0, 1\}^{\binom{N}{2}} \cap \mathcal{W}_N$, $P_3(A)_{uv} = c_4(u, v)$ equals the exact number of simple $4$-cycles containing $\{u, v\}$ (even when triangles are present).*
2. *$E_{\mathrm{phase1}}$ is $C^1$ and $S_N$-equivariant, and reduces on binary matrices $A$ (with $E_{\mathrm{bin}}(A) = 0$) to the exact discrete plaquette-flatness Hamiltonian.*
3. *(Strict coordinate concavity.) Along any interior coordinate $w = W_{uv} \in (0, 1)$ in $\{W \in \mathcal{W}_N : \max_i d_i(W) \le D_{\max}\}$, every $P_3(W^{(uv \leftarrow w)})_{xy}$ is affine linear in $w$ with slope $A_{xy}^{(uv)} \ge 0$ ($A_{uv}^{(uv)} = 0$), $\Phi''(z) \le 2$ for all $z \in \mathbb{R}$, and $\sum_{\{x, y\} \neq \{u, v\}} W_{xy}(A_{xy}^{(uv)})^2 \le 2 D_{\max}^2(D_{\max} + 1)$. Consequently, whenever*
   $$\tau > 2\eta D_{\max} + 2\beta D_{\max}^2(D_{\max} + 1),$$
   *no interior point in $\{W : \max_i d_i(W) \le D_{\max}\}$ can be a local minimum of $E_{\mathrm{phase1}}(S, \cdot; \tau)$; every local minimum lies on $\{0, 1\}^{\binom{N}{2}}$.*

**Theorem 2 (Ollivier–Ricci sandwich, extensive plaquette gap, and global optimality).** *Let $G$ be any simple $4$-regular bipartite $(0, 2)$-graph of order $N$ with alternating spins $S$ ($J < 0$) and $N_\square(G)$ squares.*
1. *For every edge $e \in E(G)$, $c_4(e) \in \{0, 1, 2, 3\}$, $\kappa_{\mathrm{OR}}^{(1/2)}(e) = \frac{c_4(e) - 2}{4}$, and*
   $$\frac{16}{5}\,\kappa_{\mathrm{OR}}^{(1/2)}(e)^2 \le \Phi\bigl(P_3(A)_e\bigr) \le 8\,\kappa_{\mathrm{OR}}^{(1/2)}(e)^2.$$
2. *With $f(4) := -2|J| + 6\alpha$ and any $\beta > 0$,*
   $$E_{\mathrm{phase1}}(S, A) - N f(4) = \beta \sum_{e \in E(G)} \Phi(c_4(e)) \ge \frac{8\beta}{5}\bigl|N_\square(G) - N\bigr|,$$
   *with equality if and only if $c_4(e) = 2$ on every edge (i.e. every component is a closed flat Euclidean $2$-manifold $\mathbb{Z}^2 / \Gamma$). In particular, random $4$-regular bipartite $(0, 2)$-expanders with $N_\square = o(N)$ incur penalty $\Omega(\beta N)$, and disjoint unions of $4$-cubes $k \cdot Q_4$ ($c_4 \equiv 3$) incur exact penalty $+\beta N$.*
3. *(Global optimality band & local toggle bounds.) For every $6\alpha < |J| < 8\alpha$, $\eta > 0$, and $\beta > 0$, all binary states satisfy $E_{\mathrm{phase1}}(S, A) \ge N f(4)$ with equality iff every component is a bipartite closed flat $2$-manifold with alternating spins. Moreover, toggling a binary non-edge $A_{uv}: 0 \to 1$ ($S_u S_v = -1$, zero congestion before and after) that closes $M = c_4(u, v) \ge 0$ new simple $4$-cycles satisfies the exact two-sided neighborhood-aware bound*
   $$\Phi(M) - \frac{3M}{2} \le \Delta\!\left(\sum_{e \in E} \Phi(c_4(e))\right) \le \Phi(M) + \frac{3M}{2}.$$

**Proposition 3 (Strictly-local edge-retention bound).** *If a strictly local radius-$\le 3$ trajectory starting from $A^{(1)}$ executes $K_{\mathrm{del}}$ accepted `L2`/`L3` edge deletions and $K_{\mathrm{sw}}$ accepted `LS` local $2$-switches, then*
$$|E(A^{(1)}) \cap E(A)| \ge |E(A^{(1)})| - K_{\mathrm{del}} - 2 K_{\mathrm{sw}},$$
*whereas two independent random balanced $4$-regular bipartite graphs on $(N/2, N/2)$ have expected overlap fraction $8/N$.*

## 3. Proofs

**Proof of Theorem 1.** Expanding $(W^3)_{uv} = \sum_{a, b} W_{ua} W_{ab} W_{bv}$ with $W_{ii} = 0$, the degenerate terms ($a = v$ or $b = u$) sum to $W_{uv}(s_u(W) + s_v(W) - W_{uv}^2)$, leaving precisely the simple $3$-path sum over distinct $a, b \notin \{u, v\}$. For any $\{x, y\} \neq \{u, v\}$, every simple $3$-path $x - a - b - y$ contains $\{u, v\}$ at most once, so $P_3(W^{(uv \leftarrow w)})_{xy} = A_{xy}^{(uv)} w + B_{xy}^{(uv)}$ is affine in $w$. Differentiating $\Phi(z) = 1 - (1 + t^2)^{-1}$ ($t := z - 2$) gives $\Phi''(z) = 2(1 - 3t^2)/(1 + t^2)^3 \le 2$, since $(1 + t^2)^3 - (1 - 3t^2) = t^2(t^4 + 3t^2 + 6) \ge 0$ for all $t \in \mathbb{R}$. Partitioning pairs $\{x, y\} \neq \{u, v\}$ into $x, y \notin \{u, v\}$ (bound $\le 2 D_{\max}^2$) and $x \in \{u, v\}, y \notin \{u, v\}$ (bound $\le 2 D_{\max}^3$) yields $\sum W_{xy}(A_{xy}^{(uv)})^2 \le 2 D_{\max}^2(D_{\max} + 1)$, so the upper second difference quotient is $\le -2\tau + 4\eta D_{\max} + 4\beta D_{\max}^2(D_{\max} + 1) < 0$. $\square$

**Proof of Theorem 2.** On a $4$-regular bipartite $(0, 2)$-graph, $c_4(e) \in \{0, 1, 2, 3\}$ and $\kappa_{\mathrm{OR}}^{(1/2)}(e) = (c_4(e) - 2)/4$; direct evaluation on $k \in \{0, 1, 2, 3\}$ verifies both $\frac{16}{5}\kappa^2 \le \Phi(k) \le 8\kappa^2$ and $\Phi(k) \ge \frac{2}{5}|k - 2|$. Summing over all $2N$ edges and using $\sum_e c_4(e) = 4 N_\square(G)$ yields $\sum_e \Phi(c_4(e)) \ge \frac{2}{5}|4N_\square - 4N| = \frac{8}{5}|N_\square - N|$. For (3), nonnegativity of $\Phi$ gives $E_{\mathrm{phase1}}(S, A) \ge E_{\mathrm{phase1}}|_{\beta = 0}(S, A) \ge N f(4)$ across $6\alpha < |J| < 8\alpha$. For the binary toggle bound, direct verification shows $|\Phi(k + 1) - \Phi(k)| \le 1/2$ for all $k \in \mathbb{Z}_{\ge 0}$ ($3/10, 1/2, 1/2$, and $< 1/2$ for $k \ge 3$). Each existing edge $e'$ appears in $m_{e'} \ge 0$ of the $M$ newly closed $4$-cycles with $\sum_{e'} m_{e'} = 3M$; telescoping via the triangle inequality gives $|\Phi(c_4(e') + m_{e'}) - \Phi(c_4(e'))| \le \frac{1}{2} m_{e'}$, summing to $\le \frac{3M}{2}$. $\square$

**Proof of Proposition 3.** Each accepted deletion removes at most $1$ edge of $E(A^{(1)})$, each accepted `LS` $2$-switch removes at most $2$, and additions do not decrease the intersection; summing along the trajectory yields the bound. $\square$

**Remark 1 (Scope of $\tau$ in practice).** The sufficient bound $\tau > 2\eta D_{\max} + 2\beta D_{\max}^2(D_{\max} + 1)$ is conservative because $\Phi''(z) < 0$ everywhere outside $|z - 2| \le 1/\sqrt{3}$; numerically, substantially smaller $\tau$ already achieves exact binary collapse. Similarly, the local toggle bound $\Phi(M) \pm \frac{3M}{2}$ is tight because newly closed $4$-cycles shift $c_4$ on up to $3M$ existing edges simultaneously.

## 4. Formal verification in Lean 4

Six core inequalities—the global numerator bound for $\Phi'' \le 2$ (verified as an integer sum-of-squares polynomial), the two-sided Ollivier–Ricci sandwich, the extensive plaquette energy gap, exact zero-gap characterization, the $+\beta N$ hypercube $Q_4$ gap, and the step-by-step edge-retention bound—are formally verified in Lean 4.37.1 in `EmergenceProofs/ContinuousPlaquetteLocality.lean` (`phi_second_deriv_le_two`, `phi_exact_sandwich_orc`, `plaquette_gap_list_lower_bound`, `plaquette_zero_iff_all_two`, `plaquette_gap_hypercube_q4`, `edge_retention_step_bound`).
