# Mixed-Degree Ollivier–Ricci Quantization and the Wedge-Cost Dimensional Staircase

**Aleksandr Safronov** · *in collaboration with AI*

**Abstract.** For bipartite graphs of codegree at most two we compute Ollivier–Ricci curvature at idleness $1/2$. An edge joining unequal degrees is flat precisely when the degrees are two and four and the edge belongs to one square. Odd-regular graphs cannot be flat throughout. For a Hamiltonian with antiferromagnetic coupling $J$, wedge cost $\alpha$ and nonnegative curvature and congestion penalties, the ratio $r=|J|/\alpha$ selects degree $2D$ in the equality cases of a lower bound when $4D-2<r<4D$. For $11/2<r<6$ we derive the sharp uniform curvature threshold $\gamma>72(6\alpha-|J|)$ for degree-four selection in the bipartite class of codegree at most two. We also evaluate the change in the spin and wedge terms under frustrated-edge deletion.

## 1. Setup and wedge-local Hamiltonian

Let $G = (V, E)$ be a finite simple graph with vertex degrees $d_v := \deg_G(v)$, binary spins $S \in \{-1, +1\}^N$, and lazy ($\alpha_{\mathrm{lazy}} = 1/2$) Ollivier–Ricci curvature [1] $\kappa(e) := 1 - W_1(\mu_u, \mu_v)$ on each edge $e = \{u, v\} \in E$, where $\mu_u(u) = 1/2$ and $\mu_u(w) = 1/(2 d_u)$ for $w \in N(u)$. For curvature-based graph models see [2]. Trugenberger [3] combined the spin and wedge terms before and obtained the same interval $4D-2<r<4D$ for degree $2D$. We add exact curvature for mixed degrees, the classification of the equality cases and the curvature threshold of Proposition 3. Define the wedge-Ricci Hamiltonian
$$H(G, S) := -J \sum_{\{u, v\} \in E} S_u S_v + \alpha \sum_{v \in V} \binom{d_v}{2} + \gamma \sum_{e \in E} \kappa(e)^2 + \eta \sum_{u < v} \max\!\bigl(0,\; (A^2)_{uv} - 2\bigr)^2,$$
with $J < 0$ (antiferromagnetic), $\alpha > 0$, $\gamma > 0$, and $\eta > 0$. Set $r := |J|/\alpha$ and define the per-vertex energy $f(d) := -\frac{|J|}{2} d + \alpha \binom{d}{2} = \frac{\alpha}{2} d(d - 1 - r)$.

## 2. Main theorems

**Theorem 1 (Mixed-degree Ollivier–Ricci flatness quantization).** *Let $G$ be a simple bipartite graph of codegree at most two (any distinct vertices have at most two common neighbors), and let $e = \{u, v\} \in E$ have endpoints of degrees $1 \le d_u \le d_v$. Let $M := c_4(e)$ be the number of $4$-cycles containing $e$. Then:*
1. *The edges between $N(u) \setminus \{v\}$ and $N(v) \setminus \{u\}$ form a matching of size $M \le d_u - 1$, and there are zero $2$-paths between these sets.*
2. *The exact lazy ($\alpha_{\mathrm{lazy}} = 1/2$) Ollivier–Ricci curvature is*
   $$\kappa(e) = \frac{1}{d_u} + \frac{1 + M}{d_v} - 1 = \frac{d_v + (1 + M)d_u - d_u d_v}{d_u d_v}.$$
   *In particular:*
   - *For equal degrees $d_u = d_v = d \ge 1$, $\kappa(e) = \frac{M + 2 - d}{d}$, so $\kappa(e) = 0$ if and only if $M + 2 = d$.*
   - *For strictly unequal degrees $1 \le d_u < d_v$, exact flatness $\kappa(e) = 0$ holds if and only if*
     $$(d_u, d_v, M) = (2, 4, 1).$$
3. *(Odd-regular exclusion.) No nonempty odd-regular bipartite graph of codegree at most two is flat on every edge.*

**Theorem 2 (Selection of even degrees).** *For every integer $D \ge 1$ and every $r = |J|/\alpha \in (4D - 2, 4D)$:*
1. *The integer function $f(d) = -\frac{|J|}{2}d + \alpha\binom{d}{2}$ attains its strict unique global minimum over $d \in \mathbb{Z}_{\ge 0}$ at the even integer $d^* = 2D$.*
2. *Every configuration $(G, S)$ satisfies $H(G, S) \ge N f(2D)$, with equality if and only if $G$ is a $2D$-regular bipartite graph of codegree at most two with $\kappa(e) = 0$ on every edge ($c_4(e) = 2D - 2$) and alternating spins $S$. This characterizes minimizers whenever equality is attainable at the chosen order. For $D=1$ the equality graphs are unions of even cycles of length at least six. For $D=2$ their square complexes are closed flat tori or Klein bottles componentwise. For $D=3$ examples include $C_a\square C_b\square C_c$ with all sides even and at least six.*

**Proposition 3 (Curvature threshold and frustrated-edge deletion).**
1. *Suppose $G$ is bipartite with codegree at most two, and $11/2<r<6$. If $\gamma>72(6\alpha-|J|)$, then $H(G,S)\ge Nf(4)$ with equality precisely for four-regular flat graphs with alternating spins. The constant $72$ is sharp uniformly over graph orders.*
2. *Under wedge cost with $r \in (6, 8)$, deleting any frustrated edge ($S_u S_v = +1$) between vertices of degrees $d_u, d_v \ge 1$ strictly reduces $H_{\mathrm{wedge+spin}}$ by $|J| + \alpha(d_u + d_v - 2) > 0$. This assertion concerns only the spin and wedge terms.*

## 3. Proofs

**Proof of Theorem 1.** Let $X := N(u) \setminus \{v\}$ ($|X| = d_u - 1$) and $Y := N(v) \setminus \{u\}$ ($|Y| = d_v - 1$). Bipartiteness implies $X \cap Y = \emptyset$ and forbids $2$-paths between $X$ and $Y$; the codegree bound forbids any vertex of $X$ from having two neighbors in $Y$ (and vice versa), so the edges between $X$ and $Y$ form a matching of size $M = c_4(e) \le d_u - 1$.

For optimal transport $W_1(\mu_u, \mu_v)$ with $d_u \le d_v$: mass $1/(2d_v)$ remains stationary at $u$ and $1/(2d_u)$ at $v$ (cost $0$); mass $1/2 - 1/(2d_u)$ moves $u \to v$ (distance $1$); excess $1/(2d_u) - 1/(2d_v)$ moves from $u$ to unmatched $Y$ (distance $2$); mass $M/(2d_v)$ crosses the $M$ matching edges $X \to Y$ (distance $1$); and the remaining mass $(d_u - 1)/(2d_u) - M/(2d_v)$ moves from $X$ to $Y$ at distance $3$. Summing these five contributions (and verifying matching dual optimality via the $1$-Lipschitz potential $\phi(u) = 0, \phi(v) = 1, \phi(x) = -1$ on $X$, $\phi(y) = 0$ on matched $Y$, $\phi(y) = 2$ on unmatched $Y$) yields
$$W_1(\mu_u, \mu_v) = 2 - \frac{1}{d_u} - \frac{1 + M}{d_v}, \qquad \kappa(e) = 1 - W_1(\mu_u, \mu_v) = \frac{1}{d_u} + \frac{1 + M}{d_v} - 1.$$
Setting $\kappa(e) = 0$ gives $d_v + (1 + M) d_u = d_u d_v$, or equivalently $(d_u - 1) d_v = (1 + M) d_u$. When $d_u = d_v = d$, this simplifies immediately to $M + 2 = d$. When $1 \le d_u < d_v$, $d_u = 1$ is impossible since $0 = 1 + M \ge 1$. For $d_u = 2$, $M \in \{0, 1\}$ gives $d_v = 2(1 + M)$, and $d_v > 2$ forces $M = 1, d_v = 4$. For $d_u \ge 3$, $M \le d_u - 1$ implies $(d_u - 1)d_v = (1 + M)d_u \le d_u^2$, whereas $d_v \ge d_u + 1$ implies $(d_u - 1)d_v \ge (d_u - 1)(d_u + 1) = d_u^2 - 1$. Because $(d_u - 1)d_v$ is a multiple of $d_u$, it cannot equal $d_u^2 - 1$, forcing $(d_u - 1)d_v = d_u^2$; yet $\gcd(d_u - 1, d_u) = 1$ forbids $d_u - 1 \mid d_u^2$ for $d_u \ge 3$, a contradiction. Thus $(d_u, d_v, M) = (2, 4, 1)$ is the only feasible mixed case. At a vertex of odd degree $d$ in a regular graph, the sum of the incident square counts is even since each square through the vertex contributes twice. Flatness would give $d(d-2)$, an odd number. $\square$

**Proof of Theorem 2.** The forward difference is $f(d + 1) - f(d) = \alpha(d - r/2)$. For $r \in (4D - 2, 4D)$, $r/2 \in (2D - 1, 2D)$, so $f$ strictly decreases for $d < 2D$ and strictly increases for $d \ge 2D$, making $d^* = 2D$ the unique global integer minimizer. Summing over all $N$ vertices and noting nonnegativity of frustration, curvature, and congestion terms yields Theorem 2. In degree two, the condition $M=0$ excludes four-cycles. In degree four, filling every square gives each vertex a simple two-regular link on four vertices, hence a four-cycle. The unit squares therefore give a closed Euclidean surface in each component. In the cubic torus example each pair of perpendicular steps determines one square, while opposite steps determine none. Each edge belongs to four squares and no pair has more than two common neighbors. $\square$

**Proof of Proposition 3.** Put $s=(6\alpha-|J|)/2$. The sole negative value of $f(d)-f(4)$ is $-s$ at degree three. Indeed $f(2)-f(4)=\alpha(r-5)>0$ and $f(5)-f(4)=\alpha(8-r)/2>5s$, with larger costs farther from the minimum. Allocate one fifth of each degree-five surplus to each neighbor of degree three. This covers the deficit of any such neighbor strictly, leaving unused shares at the donor.

Consider a degree-three vertex without a degree-five neighbor. If a neighbor has degree $1,2,4$ or at least $6$, the formula of Theorem 1 gives respective lower bounds $1/3,1/6,1/12,1/6$ on $|\kappa|$ using $M\le \min(d_u,d_v)-1$. Allocate the entire curvature cost of this edge to its unique degree-three endpoint. This contributes at least $\gamma/144>s$. If all neighbors have degree three, parity of the incident square counts gives an edge with $M\ne1$, hence $|\kappa|\ge1/3$. Splitting each degree-three pair's curvature cost equally gives at least $\gamma/18>s$ at that vertex. No cost is spent twice. Thus equality requires degree four throughout, zero curvature and alternating spins, which also suffice.

To see sharpness take the Cartesian product $C_m\square P_k$, with $m\ge6$ even and $P_k$ a path on $k\ge3$ vertices. It is bipartite with codegree at most two. Boundary edges parallel to the cycle have $M=1$ and degrees $(3,3)$. Interior edges have $M=2$ and degrees $(4,4)$. Only the $2m$ edges joining boundary to interior have nonzero curvature, namely $1/12$ since $M=2$. With alternating spins,
$$H-Nf(4)=2m(\gamma/144-s).$$
The strip ties at the threshold and has lower energy below it.

Finally, deleting a frustrated edge ($S_u S_v = +1$) reduces spin energy by $|J|$ and wedge energy by $\alpha((d_u - 1) + (d_v - 1))$, giving net decrease $|J| + \alpha(d_u + d_v - 2) > 0$. $\square$

## 4. Formal verification in Lean 4

Lean checks the equal- and mixed-degree arithmetic under the matching bound, the integer-parameter minimizer, the scalar inequality $\gamma/144>s$, and the spin and wedge deletion inequality for endpoint degrees at least two. The transport plan, discharging argument, strip construction and degree-one extension are proved above. The declarations are recorded in `EmergenceProofs/WedgeRicciQuantization.lean` (`flat_equal_degree_iff`, `flat_mixed_degree_unique_2_4`, `dimensional_staircase_unique_minimizer`, `curvature_forced_3_to_4_energy_advantage`, `wedge_frustrated_edge_deletion_barrier_free`).

## References

1. Y. Ollivier, *Ricci curvature of Markov chains on metric spaces*, J. Funct. Anal. **256** (2009), 810–864.
2. C. A. Trugenberger, *Combinatorial quantum gravity: geometry from random bits*, arXiv:1610.05934 (2016).
3. C. A. Trugenberger, *Quantum gravity as a network self-organization of a discrete 4D universe*, arXiv:1501.01408 (2015).
