# Continuous-to-Discrete Hypercube Collapse and Exact Bisection–Diameter Separation Between Flat Surfaces and Expanders

**Abstract.** We analyze a coordinate-free, target-degree-free continuous energy functional $E_{\mathrm{phase1}}(S, W)$ on symmetric all-to-all weight matrices $W \in [0, 1]^{\binom{N}{2}}$ coupled to binary spins $S \in \{-1, +1\}^N$, and establish sharp geometric invariants separating closed flat two-dimensional manifolds $\mathbb{Z}^2 / \Gamma$ from both random $4$-regular expanders and one-dimensional cycle blow-up tubes. We prove exact $S_N$-equivariance, strict coordinate concavity forcing all interior local minima onto the binary hypercube $\{0, 1\}^{\binom{N}{2}}$ when $\tau > 2\eta D_{\max}$, and an exact ferromagnetic-vs-antiferromagnetic frustration asymmetry. Geometrically, we prove that every connected bipartite flat $2$-manifold $G_N$ of even order $N \ge 18$ satisfies the universal min-bisection bound $b(G_N) \le 2\sqrt{2N} + 2$ and $\ell_1$-volume bounds $\mathrm{diam}(G_N) \ge \lceil(\sqrt{2N - 1} - 1)/2\rceil$, $\bar{d}(G_N) \ge \frac{\sqrt{2}}{3}\sqrt{N} - O(1)$, yielding asymptotic ratios $b(G_N)/b(R_N) = O(N^{-1/2})$ and $\mathrm{diam}(G_N)/\mathrm{diam}(R_N) = \Omega(\sqrt{N}/\log N)$ against any $4$-regular expander family $\{R_N\}$, while strictly separating compact $2$D tori ($b = \Theta(\sqrt{N})$) from $1$D tubes $C_{N/2}[2K_1]$ ($b \equiv 8$). Core ball-volume, diameter-threshold, tube fiber-cut, and Rayleigh-quotient lemmas are formally verified in Lean 4.

## 1. Continuous all-to-all functional

Let $\mathcal{W}_N := \{W \in [0, 1]^{N \times N} : W = W^T,\; W_{ii} = 0\}$ with weighted degrees $d_i(W) := \sum_j W_{ij}$. Define
$$E_{\mathrm{phase1}}(S, W) := -J \sum_{i < j} W_{ij} S_i S_j + \frac{\alpha}{2}\sum_{i=1}^N\left(d_i(W)^2 - \sum_{j=1}^N W_{ij}^2\right) + \eta \sum_{u < v} \max\!\bigl(0,\; (W^2)_{uv} - 2\bigr)^2 + \tau \sum_{i < j} W_{ij}(1 - W_{ij}),$$
with $\alpha, \eta, \tau > 0$ and $J \neq 0$. For any simple graph $G$ of even order $N$, define its exact edge min-bisection width $b(G) := \min_{|U| = N/2} |E_G(U, V \setminus U)|$, edge expansion $h(G) := \min_{1 \le |U| \le N/2} |E_G(U, V \setminus U)| / |U|$, diameter $\mathrm{diam}(G)$, and mean distance $\bar{d}(G)$.

## 2. Main theorems

**Theorem 1 (Hypercube collapse and spin-sign asymmetry).**
1. *(Equivariance & boundary reduction.)* $E_{\mathrm{phase1}}$ is $S_N$-equivariant, and on binary matrices $A \in \{0, 1\}^{\binom{N}{2}} \cap \mathcal{W}_N$ it reduces identically to the discrete wedge-congestion functional with $E_{\mathrm{bin}}(A) = 0$.
2. *(Strict coordinate concavity.)* On $\{W \in \mathcal{W}_N : \max_i d_i(W) \le D_{\max}\}$, whenever $\tau > 2\eta D_{\max}$, every interior entry $W_{uv} \in (0, 1)$ has strictly negative upper second difference quotient; hence no interior point is a local minimum, and every local minimum lies strictly on $\{0, 1\}^{\binom{N}{2}}$.
3. *(Spin-sign asymmetry.)* For $J > 0$, $\min_S E_{\mathrm{phase1}}(S, W)$ is attained at constant spins $S \equiv \pm 1$ with zero odd-cycle penalty; for $J < 0$ on binary $G(A)$, $K$ edge-disjoint odd cycles incur irreducible frustration energy $\ge 2|J|K$.

**Theorem 2 (Universal expander-vs-2D locality separation).** *Let $G_N \cong \mathbb{Z}^2 / \Gamma$ be any connected simple bipartite closed flat Euclidean $2$-manifold (torus $T^2$ or axial/diagonal Klein bottle $K^2$) of even order $N \ge 18$, and let $R_N$ be any $4$-regular graph of even order $N$ with edge expansion $h(R_N) \ge c > 0$ and algebraic connectivity $\lambda_2(R_N)$.*
1. *(Flat $2$D bisection upper bound.)* $b(G_N) \le 2\sqrt{2N} + 2$.
2. *(Flat $2$D diameter and mean-distance lower bounds.)*
   $$\mathrm{diam}(G_N) \ge \left\lceil \frac{\sqrt{2N - 1} - 1}{2} \right\rceil, \qquad \bar{d}(G_N) \ge \frac{\sqrt{2}}{3}\sqrt{N} - O(1).$$
3. *(Expander bounds and asymptotic separation.)*
   $$b(R_N) \ge \max\!\left(\frac{c}{2},\; \frac{\lambda_2(R_N)}{4}\right) N, \qquad \mathrm{diam}(R_N) \le 2\left\lceil \frac{\ln(N/2)}{\ln(1 + c/4)} \right\rceil + 1,$$
   *giving $b(G_N)/b(R_N) = O(N^{-1/2}) \to 0$ and $\mathrm{diam}(G_N)/\mathrm{diam}(R_N) = \Omega(\sqrt{N}/\log N) \to \infty$.*
4. *(Non-pinched $2$D Goldilocks window.)* *Every $1$D cycle blow-up tube $C_{N/2}[2K_1]$ ($N = 4L \ge 12$) has exact constant min-bisection $b(C_{N/2}[2K_1]) = 8$, whereas every compact rectangular torus $C_a \square C_b$ ($a \le b$, $a \ge \sqrt{N}/c_0$) has exact min-bisection $b(C_a \square C_b) = 2a = \Theta(\sqrt{N})$.*

## 3. Proofs

**Proof of Theorem 1.** Along a single coordinate $w = W_{uv} \in (0, 1)$, the spin and multilinear wedge terms are affine in $w$, $\tau w(1 - w)$ has second derivative $-2\tau$, and the only entries of $W^2$ depending on $w$ are $(W^2)_{uk}$ and $(W^2)_{vk}$ ($k \notin \{u, v\}$), which are linear in $w$ with slopes $W_{vk}, W_{uk}$. Since $\max(0, sw + c)^2$ has upper second difference quotient $\le 2s^2$, the total upper second difference quotient is bounded above by $-2\tau + 2\eta \sum_{k \notin \{u, v\}} (W_{vk}^2 + W_{uk}^2) \le -2\tau + 4\eta D_{\max} < 0$. Hence no interior point can minimize $E_{\mathrm{phase1}}(S, \cdot)$. The odd-cycle frustration bound follows from $\prod_{e \in C} S_u S_v = +1$ around any odd cycle $C$. $\square$

**Proof of Theorem 2.**
- *(1) Bisection upper bound:* For flat tori $\mathbb{Z}^2 / \Lambda$ ($\det \Lambda = N$), Minkowski's Convex Body Theorem applied to the $\ell_1$-ball $B_1(\sqrt{2N})$ (area $4N = 4\det\Lambda$) yields a primitive lattice vector $v_1 = (p, q) \in \Lambda \setminus \{0\}$ with $\|v_1\|_1 \le \sqrt{2N}$. Writing $g = \gcd(|p|, |q|)$ and $M = N/g$, slicing the cyclic quotient $h(x, y) = (q/g)x - (p/g)y \pmod M$ into two equal halves yields cut size $\le 2\|v_1\|_1 + 2 \le 2\sqrt{2N} + 2$. For axial Klein bottles `axial(p, q, k)` ($pq = N$), taking the better of an $x$-slice ($\le 2q + 2$) and a reflection-symmetric $y$-slice ($\le 2p + 4$) gives $\le 2\sqrt{N} + 4 < 2\sqrt{2N} + 2$ for $N \ge 18$. For diagonal Klein bottles `diagonal(p, q, 0)` ($pq = N$), taking the better of a $u$-slice ($4q$) and a reflection-symmetric $v$-slice ($\le 2p + 2$) gives $\min(4q, 2p) + 2 \le 2\sqrt{2N} + 2$ by AM–GM.
- *(2) Diameter & mean distance:* Every flat $2$-manifold admits a surjective $1$-Lipschitz covering $\mathbb{Z}^2 \to G_N$. Since the closed $\ell_1$-ball in $\mathbb{Z}^2$ has exact cardinality $|B_{\mathbb{Z}^2}(r)| = 1 + \sum_{k=1}^r 4k = 1 + 2r(r + 1)$, covering $N$ vertices forces $1 + 2D(D + 1) \ge N$, and Abel summation against the greedy shell packing gives $\bar{d}(G_N) \ge \frac{\sqrt{2}}{3}\sqrt{N} - O(1)$.
- *(3) Expander bounds:* Every bisection $U$ with indicator $x \in \{-1, +1\}^N$ satisfies $4|E(U, V \setminus U)| = \sum_{\{u, v\} \in E} (x_u - x_v)^2 = x^T L x \ge \lambda_2(R_N) N$, alongside $|E(U, V \setminus U)| \ge (c/2)N$. Exponential ball growth $|B(u, r + 1)| \ge (1 + c/4)|B(u, r)|$ while $|B(u, r)| \le N/2$ forces every pair of balls of radius $k = \lceil \ln(N/2)/\ln(1 + c/4) \rceil$ either to intersect or to share a cut edge, yielding $\mathrm{diam}(R_N) \le 2k + 1$.
- *(4) Goldilocks window:* On $C_{2L}[2K_1]$, adjacent $2$-vertex fibers with cut occupancies $a, b \in \{0, 1, 2\}$ contribute $a(2 - b) + (2 - a)b \ge 2|a - b|$ crossing edges (equaling $2$ at $a = b = 1$ and $4$ at $\{a, b\} = \{0, 2\}$), forcing every bisection to cut at least $8$ edges (attained by cutting $C_{2L}$ into two arcs of length $L$). On $C_a \square C_b$, the Bollobás–Leader discrete isoperimetric theorem [1] gives $b(C_a \square C_b) = 2a$. $\square$

## 4. Formal verification in Lean 4

The exact $\mathbb{Z}^2$ ball-volume induction, concrete $2$D diameter lower-bound thresholds ($N \ge 26 \Rightarrow D \ge 4$, $N \ge 42 \Rightarrow D \ge 5$), the $1$D cycle blow-up fiber-cut inequality, and the expander Rayleigh edge-indicator identity are formally verified in Lean 4.37.1 in `EmergenceProofs/LocalityAndSquareBounds.lean` (`z2BallSize_closed_form`, `flat_2d_diam_lower_bound`, `flat_2d_diam_concrete_thresholds`, `cycle_blowup_fiber_cut_bound`, `expander_rayleigh_edge_indicator`).

## References

1. B. Bollobás and I. Leader, *Edge-isoperimetric inequalities in the grid*, Combinatorica **11** (1991), 299–314.
