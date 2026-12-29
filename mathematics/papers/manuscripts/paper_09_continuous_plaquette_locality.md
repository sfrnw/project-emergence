# Continuous Simple-3-Path Plaquette Potentials, Ollivier–Ricci Energy Gaps, and Strictly-Local Edge Retention

**Aleksandr Safronov** · *in collaboration with AI*

**Abstract.** A weighted count of simple paths of length three defines a continuous penalty for deviations from two squares per edge. We prove that every local minimum on the full weight cube with weighted degrees at most $D_{\max}$ is binary if $\tau>2\eta D_{\max}+2\beta D_{\max}^2(D_{\max}+1)$. On four-regular bipartite graphs of codegree at most two, the penalty is comparable to the squared lazy Ollivier–Ricci curvature. Its total is at least $(8\beta/5)|N_\square-N|$, where $N_\square$ counts squares. We distinguish equality in this bound from vanishing penalty, characterize binary minimizers when the energy lower bound is attained, and bound the effect of edge insertions, deletions and local switches.

## 1. The continuous plaquette-flatness functional

Let $\mathcal{W}_N := \{W \in [0, 1]^{N \times N} : W = W^T,\; W_{ii} = 0\}$, write $d_i(W) := \sum_j W_{ij}$ and $s_i(W) := \sum_j W_{ij}^2$, and define
$$P_3(W)_{uv} := (W^3)_{uv} - W_{uv}\bigl(s_u(W) + s_v(W) - W_{uv}^2\bigr) \quad (u \neq v), \qquad \Phi(z) := \frac{(z - 2)^2}{1 + (z - 2)^2} \in [0, 1).$$
For $\alpha, \eta, \tau > 0$, $\beta \ge 0$, and $J \neq 0$, fix spins $S_i\in\{-1,1\}$ and define the coordinate-free, target-degree-free functional
$$\begin{aligned} E_{\mathrm{phase1}}(S, W; \tau) &:= -J \sum_{i < j} W_{ij} S_i S_j + \frac{\alpha}{2}\sum_i (d_i^2 - s_i) \\ &\quad + \eta \sum_{u < v} \max\!\bigl(0,\; (W^2)_{uv} - 2\bigr)^2 \\ &\quad + \beta \sum_{u < v} W_{uv}\,\Phi\bigl(P_3(W)_{uv}\bigr) + \tau \sum_{i < j} W_{ij}(1 - W_{ij}). \end{aligned}$$

## 2. Main theorems

**Theorem 1 (Simple $3$-path identity, smoothness, and hypercube collapse).**
1. *For every $W \in \mathcal{W}_N$ and $u \neq v$,*
   $$P_3(W)_{uv} = \sum_{\substack{a, b \in V \setminus \{u, v\} \\ a \neq b}} W_{ua} W_{ab} W_{bv} \ge 0.$$
   *In particular, $P_3(W)_{uv}$ is independent of $W_{uv}$, and on a binary graph with adjacency matrix $A$, $P_3(A)_{uv}$ counts squares through $\{u,v\}$ if that edge is present. If it is absent, it counts the squares that its insertion would create.*
2. *$E_{\mathrm{phase1}}$ is $C^1$ and invariant under simultaneous relabeling of spins and vertices, and reduces on binary matrices $A$ to the exact discrete plaquette-flatness Hamiltonian.*
3. *(Strict coordinate concavity.) Along any interior coordinate $w = W_{uv} \in (0, 1)$ in $\{W \in \mathcal{W}_N : \max_i d_i(W) \le D_{\max}\}$, every $P_3(W^{(uv \leftarrow w)})_{xy}$ is affine linear in $w$ with slope $A_{xy}^{(uv)} \ge 0$ ($A_{uv}^{(uv)} = 0$), $\Phi''(z) \le 2$ for all $z \in \mathbb{R}$, and $\sum_{\{x, y\} \neq \{u, v\}} W_{xy}(A_{xy}^{(uv)})^2 \le 2 D_{\max}^2(D_{\max} + 1)$. Consequently, whenever*
   $$\tau > 2\eta D_{\max} + 2\beta D_{\max}^2(D_{\max} + 1),$$
   *every local minimum relative to the full cube $\mathcal W_N$ satisfying $\max_i d_i(W)\le D_{\max}$ is binary. The degree bound is a hypothesis at the point, not an additional constraint. Taking $D_{\max}=N-1$ covers the whole cube.*

**Theorem 2 (Ollivier–Ricci sandwich, extensive plaquette gap, and global optimality).** *Let $G$ be any simple $4$-regular bipartite graph of codegree at most two of order $N$ with alternating spins $S$ ($J < 0$) and $N_\square(G)$ squares.*
1. *For every edge $e \in E(G)$, $c_4(e) \in \{0, 1, 2, 3\}$, $\kappa_{\mathrm{OR}}^{(1/2)}(e) = \frac{c_4(e) - 2}{4}$, and*
   $$\frac{16}{5}\,\kappa_{\mathrm{OR}}^{(1/2)}(e)^2 \le \Phi\bigl(P_3(A)_e\bigr) \le 8\,\kappa_{\mathrm{OR}}^{(1/2)}(e)^2.$$
2. *With $f(4) := -2|J| + 6\alpha$ and any $\beta > 0$,*
   $$E_{\mathrm{phase1}}(S, A) - N f(4) = \beta \sum_{e \in E(G)} \Phi(c_4(e)) \ge \frac{8\beta}{5}\bigl|N_\square(G) - N\bigr|,$$
   *where equality in the inequality holds precisely when every count is zero or two. The penalty itself vanishes precisely when all counts are two. In particular, $4$-regular bipartite graph families of codegree at most two with $N_\square = o(N)$ incur penalty $\Omega(\beta N)$, and disjoint unions of $4$-cubes $k \cdot Q_4$ ($c_4 \equiv 3$) incur exact penalty $+\beta N$.*
3. *(Binary lower bound and insertion estimate.) For $J<0$, every $6\alpha < |J| < 8\alpha$, $\eta > 0$, and $\beta > 0$, all binary states satisfy $E_{\mathrm{phase1}}(S, A) \ge N f(4)$ with equality precisely for four-regular bipartite graphs of codegree at most two with alternating spins and two squares on every edge. Filling the squares then gives closed flat surfaces. Moreover, toggling a binary non-edge $A_{uv}: 0 \to 1$ ($S_u S_v = -1$, zero congestion before and after) that closes $M = P_3(A)_{uv} \ge 0$ new simple $4$-cycles satisfies the two-sided estimate*
   $$\Phi(M) - \frac{3M}{2} \le \Delta\!\left(\sum_{e \in E} \Phi(c_4(e))\right) \le \Phi(M) + \frac{3M}{2}.$$

**Proposition 3 (Strictly-local edge-retention bound).** *If a strictly local radius-$\le 3$ trajectory starting from $A^{(1)}$ executes $K_{\mathrm{del}}$ accepted `L2`/`L3` edge deletions and $K_{\mathrm{sw}}$ accepted `LS` local $2$-switches, then*
$$|E(A^{(1)}) \cap E(A)| \ge |E(A^{(1)})| - K_{\mathrm{del}} - 2 K_{\mathrm{sw}},$$
*whereas two independent uniformly sampled simple balanced $4$-regular bipartite graphs on the same fixed bipartition $(N/2, N/2)$ have expected overlap fraction $8/N$.*

## 3. Proofs

**Proof of Theorem 1.** Expanding $(W^3)_{uv} = \sum_{a, b} W_{ua} W_{ab} W_{bv}$ with $W_{ii} = 0$, the degenerate terms ($a = v$ or $b = u$) sum to $W_{uv}(s_u(W) + s_v(W) - W_{uv}^2)$, leaving precisely the simple $3$-path sum over distinct $a, b \notin \{u, v\}$. For any $\{x, y\} \neq \{u, v\}$, every simple $3$-path $x - a - b - y$ contains $\{u, v\}$ at most once, so $P_3(W^{(uv \leftarrow w)})_{xy} = A_{xy}^{(uv)} w + B_{xy}^{(uv)}$ is affine in $w$. Differentiating $\Phi(z) = 1 - (1 + t^2)^{-1}$ ($t := z - 2$) gives $\Phi''(z) = 2(1 - 3t^2)/(1 + t^2)^3 \le 2$, since $(1 + t^2)^3 - (1 - 3t^2) = t^2(t^4 + 3t^2 + 6) \ge 0$ for all $t \in \mathbb{R}$. For $x,y$ outside $\{u,v\}$, the slope is $W_{xu}W_{vy}+W_{xv}W_{uy}$. Squaring with $(a+b)^2\le2(a^2+b^2)$ and summing over unordered pairs gives at most $2D_{\max}^2$, even with the factors $W_{xy}\le1$. For $x=u$ and $y\ne u,v$, the slope is at most $\sum_b W_{vb}W_{by}\le D_{\max}$. Summing with weights $W_{uy}$ gives at most $D_{\max}^3$, with the same bound at $v$. The term on the varied edge is affine. Thus the plaquette contribution to the upper symmetric second difference quotient is at most $4\beta D_{\max}^2(D_{\max}+1)$.

The squared positive part is continuously differentiable, and its upper second difference quotient along a line of slope $a$ is at most $2a^2$. The changing off-diagonal entries of $W^2$ in the congestion sum have slopes $W_{uk}$ or $W_{vk}$ for $k\ne u,v$. Their squared sum is at most $2D_{\max}$. The spin and wedge terms are affine in this coordinate. The resulting upper bound is
$$-2\tau + 4\eta D_{\max} + 4\beta D_{\max}^2(D_{\max} + 1) < 0.$$
A fractional coordinate admits both signs of perturbation in the cube, contradicting local minimality. Relabeling permutes the sums, and on binary inputs the final term vanishes. $\square$

**Proof of Theorem 2.** Use the graph distance and the measures placing mass $1/2$ at the base vertex and $1/8$ at each neighbor [1]. For an edge $uv$, set $X=N(u)\setminus\{v\}$ and $Y=N(v)\setminus\{u\}$. The edges from $X$ to $Y$ form a matching of size $k=c_4(uv)\le3$ by the codegree bound. Keep mass $1/8$ at each endpoint and move $3/8$ from $u$ to $v$. Pair the three outer neighbors using all $k$ matching edges at distance one and the other $3-k$ pairs at distance three. The transport cost is $(3+k+3(3-k))/8$. It is optimal since the function with values $0,1,-1,0,2$ on $u,v,X$, matched $Y$ and unmatched $Y$, respectively, is 1-Lipschitz on the support and increases by the distance along every transport pair. Thus $\kappa=1-W_1=(k-2)/4$. Now direct evaluation on $k \in \{0, 1, 2, 3\}$ verifies both $\frac{16}{5}\kappa^2 \le \Phi(k) \le 8\kappa^2$ and $\Phi(k) \ge \frac{2}{5}|k - 2|$. Summing over all $2N$ edges and using $\sum_e c_4(e) = 4 N_\square(G)$ yields $\sum_e \Phi(c_4(e)) \ge \frac{2}{5}|4N_\square - 4N| = \frac{8}{5}|N_\square - N|$. The estimate $\Phi(k)\ge(2/5)|k-2|$ is strict for $k=1,3$ and exact for $k=0,2$. When all counts are zero or two the deviations have one sign, so equality also holds after summation. Only $k=2$ gives zero penalty. In $Q_4$ each edge lies in three squares, giving $2N\Phi(3)=N$.

For (3), write $f(d)=\alpha\binom d2-|J|d/2$. The spin and wedge terms sum to $\sum_i f(d_i)$ plus $2|J|$ per frustrated edge. Since $f(d+1)-f(d)=\alpha d-|J|/2$, the unique minimizing integer degree is four. Thus nonnegativity of $\Phi$ gives $E_{\mathrm{phase1}}(S, A) \ge E_{\mathrm{phase1}}|_{\beta = 0}(S, A) \ge N f(4)$ across $6\alpha < |J| < 8\alpha$. Equality forces alternating spins, degree four and vanishing congestion and plaquette terms. Conversely those conditions suffice. At each vertex the graph linking incident edges that share a square is then simple and two-regular on four vertices. Its cyclic link gives a closed flat surface with unit square faces. For the binary toggle bound, direct verification shows $|\Phi(k + 1) - \Phi(k)| \le 1/2$ for all $k \in \mathbb{Z}_{\ge 0}$ ($3/10, 1/2, 1/2$, and $< 1/2$ for $k \ge 3$). Each existing edge $e'$ appears in $m_{e'} \ge 0$ of the $M$ newly closed $4$-cycles with $\sum_{e'} m_{e'} = 3M$; telescoping via the triangle inequality gives $|\Phi(c_4(e') + m_{e'}) - \Phi(c_4(e'))| \le \frac{1}{2} m_{e'}$, summing to $\le \frac{3M}{2}$. $\square$

**Proof of Proposition 3.** Each accepted deletion removes at most $1$ edge of $E(A^{(1)})$, each accepted `LS` $2$-switch removes at most $2$, and additions do not decrease the intersection; summing along the trajectory yields the bound. By symmetry each possible cross edge has inclusion probability $4/(N/2)=8/N$ in the second graph. Conditioning on the first gives the stated expected fraction. $\square$

## 4. Formal verification in Lean 4

Lean checks the polynomial inequality for integer arguments, the scaled curvature comparison, bounds and zero characterization for lists of counts, the constant-three case and the recurrence for edge retention. Real-variable differentiation, optimal transport and the passage from graph moves to the recurrence are justified above. The corresponding lemmas are recorded in `EmergenceProofs/ContinuousPlaquetteLocality.lean` (`phi_second_deriv_le_two`, `phi_exact_sandwich_orc`, `plaquette_gap_list_lower_bound`, `plaquette_zero_iff_all_two`, `plaquette_gap_hypercube_q4`, `edge_retention_step_bound`).

## References

1. Y. Ollivier, *Ricci curvature of Markov chains on metric spaces*, J. Funct. Anal. **256** (2009), 810–864.
