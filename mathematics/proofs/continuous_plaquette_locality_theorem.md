# Theorem 26: Continuous Plaquette-Flatness Self-Wiring, Exact Hypercube Collapse, 2D Plaquette Energy Gap, and Strictly-Local Edge Retention

**Status**: `CERTIFIED [DERIVED]` (Independently audited and certified in [`adversarial_review_exp066.md`](../../reports/negative_results/adversarial_review_exp066.md) after all 4 Role 6 mathematical & expositional patches were verified; core algebraic, curvature-sandwich, plaquette-gap, and step-retention bounds machine-verified in Lean 4.37.1 at [`mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean`](../lean/EmergenceProofs/ContinuousPlaquetteLocality.lean) with zero `sorry` and zero custom axioms)  
**Date**: 2026-12-29  
**Related Proofs**: [Theorem 19 (`dimension_free_wedge_ricci_quantization_theorem.md`)](dimension_free_wedge_ricci_quantization_theorem.md), [Theorem 20 (`strictly_local_topological_conservation_theorem.md`)](strictly_local_topological_conservation_theorem.md), [Theorem 22 (`all_to_all_emergent_locality_theorem.md`)](all_to_all_emergent_locality_theorem.md)  
**Companion Experiment**: [EXP-066](../../experiments/EXP-066/SPECIFICATION.md)

---

## 1. Setup and Unified Continuous Plaquette-Flatness Functional

Let $V = \{1, \dots, N\}$ with $N \ge 18$ even, let $\mathcal{W}_N := \{W \in [0, 1]^{N \times N} : W = W^T,\; W_{ii} = 0\}$ denote the continuous symmetric all-to-all weight hypercube $[0, 1]^{\binom{N}{2}}$, and let $S \in \{-1, +1\}^N$ be a binary spin field. For $W \in \mathcal{W}_N$, write $d_i(W) := \sum_{j=1}^N W_{ij}$ and $s_i(W) := \sum_{j=1}^N W_{ij}^2$.

Define the **continuous simple 3-path matrix** $P_3(W) \in \mathbb{R}_{\ge 0}^{N \times N}$ by
$$P_3(W)_{uv} := (W^3)_{uv} - W_{uv}\big(s_u(W) + s_v(W) - W_{uv}^2\big) \quad (u \neq v), \qquad P_3(W)_{uu} := 0,$$
and the **bounded $C^\infty$ 2-sheet plaquette-flatness penalty**
$$\Phi(z) := \frac{(z - 2)^2}{1 + (z - 2)^2} \in [0, 1).$$
Define the **coordinate-free, target-degree-free, connectivity-free, $S_N$-equivariant continuous Phase-1 functional** on $\{-1, +1\}^N \times \mathcal{W}_N$:
$$E_{\mathrm{phase1}}(S, W; \tau) := -J \sum_{1 \le i < j \le N} W_{ij} S_i S_j + \frac{\alpha}{2} \sum_{i=1}^N \left(d_i(W)^2 - \sum_{j=1}^N W_{ij}^2\right) + \eta \sum_{1 \le u < v \le N} \max\!\big(0,\; (W^2)_{uv} - 2\big)^2 + \beta \sum_{1 \le u < v \le N} W_{uv}\,\Phi\!\big(P_3(W)_{uv}\big) + \tau \sum_{1 \le i < j \le N} W_{ij}(1 - W_{ij}),$$
with $\alpha > 0$, $\eta > 0$, $\beta \ge 0$, $\tau > 0$, and $J \neq 0$.

---

## 2. Main Statement (Proposed Theorem)

1. **(Part 1 — Exact Simple 3-Path Identity, $C^1$ Smoothness, $S_N$-Equivariance, Exact Discrete Reduction, and Strict Coordinate Concavity / Hypercube Collapse)**
   - **(a) Exact simple 3-path identity**: For every $W \in \mathcal{W}_N$ and every $u \neq v$,
     $$P_3(W)_{uv} = \sum_{\substack{a, b \in V \setminus \{u, v\} \\ a \neq b}} W_{ua} W_{ab} W_{bv} \ge 0.$$
     In particular, $P_3(W)_{uv}$ is strictly independent of $W_{uv}$, and on any binary adjacency matrix $W = A \in \{0, 1\}^{N \times N} \cap \mathcal{W}_N$, for every edge $e = \{u, v\} \in E(A)$, $P_3(A)_{uv} = c_4(e)$ equals the **exact number of simple $4$-cycles containing edge $e$** (even when $G(A)$ contains triangles).
   - **(b) Exact $S_N$-equivariance & $C^1$ smoothness**: $E_{\mathrm{phase1}}(S, W; \tau)$ is continuously differentiable ($C^1$) on all of $\mathcal{W}_N$, and for every permutation $\pi \in S_N$ with matrix $P_\pi$,
     $$E_{\mathrm{phase1}}(P_\pi S,\, P_\pi W P_\pi^T; \tau) = E_{\mathrm{phase1}}(S, W; \tau), \qquad \nabla_W E_{\mathrm{phase1}}(P_\pi S,\, P_\pi W P_\pi^T; \tau) = P_\pi \nabla_W E_{\mathrm{phase1}}(S, W; \tau) P_\pi^T.$$
   - **(c) Exact discrete boundary reduction**: On every binary hypercube vertex $W = A \in \{0, 1\}^{\binom{N}{2}} \cap \mathcal{W}_N$, the binarization term vanishes identically and
     $$E_{\mathrm{phase1}}(S, A; \tau) = -J \sum_{\{u, v\} \in E(A)} S_u S_v + \alpha \sum_{i=1}^N \binom{d_i}{2} + \eta \sum_{u < v} \max\!\big(0, (A^2)_{uv} - 2\big)^2 + \beta \sum_{e \in E(A)} \frac{(c_4(e) - 2)^2}{1 + (c_4(e) - 2)^2},$$
     independently of $\tau$ and without any target-degree integer `4`.
   - **(d) Strict coordinate concavity & hypercube collapse**: Fix $S \in \{-1, +1\}^N$ and $W \in \mathcal{W}_N$ with $\max_i d_i(W) \le D_{\max}$. Along any interior coordinate $w = W_{uv} \in (0, 1)$ ($u < v$), every $P_3(W^{(uv \leftarrow w)})_{xy}$ is affine linear in $w$ ($P_3(W^{(uv \leftarrow w)})_{xy} = A_{xy}^{(uv)} w + B_{xy}^{(uv)}$ with $A_{uv}^{(uv)} = 0$ and $A_{xy}^{(uv)} \ge 0$), and $\Phi$ satisfies the exact universal curvature bound $\Phi''(z) \le 2$ for all $z \in \mathbb{R}$ (with equality iff $z = 2$; polynomial numerator inequality verified over `Int` in Lean 4 as `phi_second_deriv_le_two`, and the same sum-of-squares identity holds identically over $\mathbb{R}$). Furthermore,
     $$\sum_{\{x, y\} \neq \{u, v\}} W_{xy} \big(A_{xy}^{(uv)}\big)^2 \le 2 D_{\max}^2 (D_{\max} + 1).$$
     Consequently, whenever
     $$\tau > 2\eta D_{\max} + 2\beta D_{\max}^2 (D_{\max} + 1),$$
     every interior point $W_{uv} \in (0, 1)$ in $\{W \in \mathcal{W}_N : \max_i d_i(W) \le D_{\max}\}$ has strictly negative upper second difference quotient and **cannot be a local minimum** of $E_{\mathrm{phase1}}(S, \cdot; \tau)$. Every local minimum in that region lies strictly on the binary hypercube $\{0, 1\}^{\binom{N}{2}}$, where $E_{\mathrm{bin}}(W) = 0$. *(Empirical regime note: `EXP-066`'s finite schedule uses $\tau_{\mathrm{hi}} = 350$, which lies below this conservative worst-case global sufficient bound $2\eta D_{\max} + 2\beta D_{\max}^2(D_{\max}+1) = 7232$ at $D_{\max}=4$; empirical binary collapse still holds on `48/48` runs because $\Phi''(z) < 0$ everywhere outside $|z - 2| \le 1/\sqrt{3}$.)*

2. **(Part 2 — Exact Ollivier–Ricci Equivalence and Extensive $\Omega(\beta N)$ Plaquette Energy Gap Separating Flat 2D Manifolds From Both Random Expanders and 4D Hypercubes $Q_4$)**
   Let $G = (V, E)$ be any simple $4$-regular bipartite $(0, 2)$-graph of order $N$ (i.e. $d_v = 4$ for all $v$, zero odd cycles, and $\max_{u \neq v}(A^2)_{uv} \le 2$) with alternating spin assignment $S \in \{-1, +1\}^N$ and $N_\square(G)$ four-cycles. Then:
   - **(a) Exact 4-cycle matching cap & exact Ollivier–Ricci identity**: For every edge $e = \{u, v\} \in E(G)$, the edges between $N(u) \setminus \{v\}$ and $N(v) \setminus \{u\}$ form a matching of size $c_4(e) \in \{0, 1, 2, 3\}$ with zero $2$-paths between them, yielding the **exact** lazy ($\alpha_{\mathrm{lazy}} = 1/2$) Ollivier–Ricci curvature identity
     $$\kappa_{\mathrm{OR}}^{(1/2)}(e) = \frac{c_4(e) - 2}{4} = \frac{P_3(A)_e - 2}{4}, \qquad \frac{16}{5}\,\kappa_{\mathrm{OR}}^{(1/2)}(e)^2 \le \Phi\!\big(P_3(A)_e\big) \le 8\,\kappa_{\mathrm{OR}}^{(1/2)}(e)^2.$$
     Summing over all $|E| = 2N$ edges gives $4 N_\square(G) = \sum_{e \in E} c_4(e) \le 6N$, i.e. $N_\square(G) \le \frac{3}{2} N$.
   - **(b) Extensive $\Omega(\beta N)$ energy gap (machine-verified in Lean 4)**: With $f(4) := -2|J| + 6\alpha$ ($J < 0$) and any $\beta > 0$,
     $$E_{\mathrm{phase1}}(S, A) - N f(4) = \beta \sum_{e \in E(G)} \Phi(c_4(e)) \ge \frac{8\beta}{5}\big|N_\square(G) - N\big|,$$
     with equality $E_{\mathrm{phase1}}(S, A) = N f(4)$ **if and only if** $c_4(e) = 2$ for every edge $e \in E(G)$ (equivalently $\kappa_{\mathrm{OR}}^{(1/2)}(e) = 0$ for every edge, i.e. every component is a closed flat 2D Euclidean manifold $\mathbb{Z}^2 / \Gamma$). In particular:
     - Every random $4$-regular bipartite $(0, 2)$-expander $R_N$ with $N_\square(R_N) = o(N)$ incurs an extensive penalty $\ge \frac{8\beta}{5}(N - N_\square(R_N)) = \Omega(\beta N)$ (in sharp contrast to `EXP-060`'s $\beta = 0$, where the gap vanishes identically);
     - Every 4D hypercube disjoint union $k \cdot Q_4$ ($N = 16k$, $c_4(e) \equiv 3$, $N_\square = \frac{3}{2}N$) incurs the exact extensive penalty $+\beta N > 0$.
   - **(c) Global flat-manifold optimality band and exact neighborhood-aware binary toggle bounds**:
     1. *Global optimality band*: For **every** $6\alpha < |J| < 8\alpha$ ($J < 0$), $\eta > 0$, and $\beta > 0$, every binary configuration $(S, A) \in \{-1, +1\}^N \times (\{0, 1\}^{\binom{N}{2}} \cap \mathcal{W}_N)$ satisfies
        $$E_{\mathrm{phase1}}(S, A) \ge E_{\mathrm{phase1}}\big|_{\beta = 0}(S, A) \ge N f(4) = N(-2|J| + 6\alpha),$$
        with equality $E_{\mathrm{phase1}}(S, A) = N f(4)$ **if and only if** every connected component of $G(A)$ is a bipartite closed flat Euclidean 2-manifold $\mathbb{Z}^2 / \Gamma$ ($T^2$ or $K^2$) and $S$ is properly alternating on each component.
     2. *Exact local binary toggle bounds*: On a binary graph $A$ with zero congestion before and after toggling a non-edge $A_{uv}: 0 \to 1$ ($S_u S_v = -1$, $J < 0$) that closes $M := c_4(u, v) \ge 0$ new simple 4-cycles, the induced plaquette change across both $\{u, v\}$ and all affected existing edges satisfies the exact two-sided bound
        $$\Phi(M) - \frac{3M}{2} \le \Delta\!\left(\sum_{e \in E} \Phi(c_4(e))\right) \le \Phi(M) + \frac{3M}{2},$$
        and hence
        $$-|J| + \alpha(d_u + d_v) + \beta\left(\Phi(M) - \frac{3M}{2}\right) \le \Delta E_{\mathrm{phase1}} \le -|J| + \alpha(d_u + d_v) + \beta\left(\Phi(M) + \frac{3M}{2}\right).$$
        *(In particular, as established in the Role 6 audit, single-edge toggle signs cannot be bounded solely by $0 \le \Phi(M) < 1$ when $M \ge 1$, because up to $3M$ existing edges in the newly closed 4-cycles also shift their $\Phi$ values.)*

3. **(Part 3 — Strictly-Local Radius-3 Phase-2 Component Conservation and Exact Edge-Retention Lower Bound)**
   Let Phase 2 start from $(S^{(1)}, A^{(1)})$ and execute only strictly local radius-$\le 3$ moves (`L2` 2-hop toggle, `L3` 3-hop toggle, `LS` local $z$-switch) plus radius-1 single-spin heat-bath (`wolff_every = 0`, zero global moves, zero Tarjan/BFS). Then:
   - **(a) Exact component conservation**: By Theorem 20 (Lean-4 verified in `StrictlyLocalConservation.lean`), the connected components of $G(A)$ are **strictly conserved** at every step; in particular, if $G(A^{(1)})$ is connected, $G(A)$ remains connected with probability $1$.
   - **(b) Exact step-by-step edge-retention bound (machine-verified in Lean 4)**: If the strictly-local trajectory executes $K_{\mathrm{del}}$ accepted `L2`/`L3` edge deletions and $K_{\mathrm{sw}}$ accepted `LS` local 2-switches, then the retained edge intersection with Phase 1 satisfies
     $$|E(A^{(1)}) \cap E(A)| \ge |E(A^{(1)})| - K_{\mathrm{del}} - 2 K_{\mathrm{sw}}.$$
     By contrast, two independent random balanced $4$-regular bipartite graphs on $(N/2, N/2)$ have expected edge overlap fraction $\frac{2N}{(N/2)^2} = \frac{8}{N}$ ($16.67\%$ at $N = 48$, $12.50\%$ at $N = 64$).

---

## 3. Proofs

### Proof of Part 1 (Simple 3-Path Identity, Smoothness, Equivariance & Hypercube Collapse)

**(a)** Fix $u \neq v$ and expand $(W^3)_{uv} = \sum_{a=1}^N \sum_{b=1}^N W_{ua} W_{ab} W_{bv}$. Because $W_{ii} = 0$ for all $i$, every term with $a = u$, $b = v$, or $a = b$ vanishes identically. Partition the remaining index pairs $(a, b)$ into four disjoint cases:
1. $a = v, b = u$: contributes $W_{uv} W_{vu} W_{uv} = W_{uv}^3$.
2. $a = v, b \notin \{u, v\}$: contributes $W_{uv} \sum_{b \notin \{u, v\}} W_{vb}^2 = W_{uv}(s_v(W) - W_{uv}^2)$.
3. $b = u, a \notin \{u, v\}$: contributes $W_{uv} \sum_{a \notin \{u, v\}} W_{ua}^2 = W_{uv}(s_u(W) - W_{uv}^2)$.
4. $a, b \in V \setminus \{u, v\}$ with $a \neq b$: contributes $\sum_{a, b \notin \{u, v\}, a \neq b} W_{ua} W_{ab} W_{bv}$.

Summing cases 1–3 gives $W_{uv}(s_u(W) + s_v(W) - W_{uv}^2)$, leaving precisely case 4 as $P_3(W)_{uv}$. None of the factors $W_{ua}, W_{ab}, W_{bv}$ in case 4 can equal $W_{uv}$ (since $a, b \notin \{u, v\}$), so $P_3(W)_{uv}$ is independent of $W_{uv}$. When $W = A \in \{0, 1\}^{N \times N}$ with $A_{uv} = 1$, each ordered pair $(a, b)$ with $a, b \notin \{u, v\}$, $a \neq b$, and $A_{ua} A_{ab} A_{bv} = 1$ corresponds bijectively to a simple 4-cycle $(u, a, b, v, u)$ containing edge $\{u, v\}$ (counting the two orientations $(u, a, b, v)$ vs $(u, b, a, v)$ separately only if $(u, b, a, v)$ is ALSO a distinct 4-cycle — wait: each unordered 4-cycle $\{u, v, a, b\}$ with edges $\{u, a\}, \{a, b\}, \{b, v\}, \{v, u\}$ has $a$ uniquely identified as the neighbor of $u$ and $b$ uniquely identified as the neighbor of $v$ on that 4-cycle! Thus $(a, b)$ is in **exact 1-to-1 bijection** with the set of simple 4-cycles containing edge $\{u, v\}$, giving $P_3(A)_{uv} = c_4(u, v)$ identically, even in graphs containing triangles!).

**(b)** Every sum in $E_{\mathrm{phase1}}(S, W; \tau)$ is invariant under simultaneous relabeling of vertices, and $(P_\pi W P_\pi^T)^k = P_\pi W^k P_\pi^T$ ($k = 2, 3$), $s_{\pi(i)}(P_\pi W P_\pi^T) = s_i(W)$, hence $P_3(P_\pi W P_\pi^T) = P_\pi P_3(W) P_\pi^T$. Since $z \mapsto \max(0, z - 2)^2$ is $C^1$ everywhere and all other terms (including $\Phi(z) = (z - 2)^2 / (1 + (z - 2)^2)$) are $C^\infty$, $E_{\mathrm{phase1}}$ is $C^1$ on $\mathcal{W}_N$ and its gradient transforms equivariantly. Explicitly, setting $C_{uv} = \max(0, (W^2)_{uv} - 2)$ ($u \neq v$, $C_{uu} = 0$), $\Phi_{uv} = \Phi(P_3(W)_{uv})$, $Q_{uv} = W_{uv} \Phi'(P_3(W)_{uv})$ ($Q_{uu} = 0$), and $r_u = \sum_v Q_{uv} W_{uv}$, the exact analytical gradient with respect to unordered pair variables $W_{uv}$ ($u < v$) is
$$\frac{\partial E_{\mathrm{phase1}}}{\partial W_{uv}} = -J S_u S_v + \alpha(d_u + d_v - 2 W_{uv}) + 2\eta\big(CW + (CW)^T\big)_{uv} + \tau(1 - 2 W_{uv}) + \beta\Big[\Phi_{uv} + \big(QW^2 + (QW^2)^T + WQW\big)_{uv} - Q_{uv}(s_u + s_v - 3 W_{uv}^2) - 2 W_{uv}(r_u + r_v)\Big].$$

**(c)** Immediate from $A_{ij}(1 - A_{ij}) = 0$, $\frac{1}{2}(d_i^2 - \sum_j A_{ij}^2) = \binom{d_i}{2}$, and Part 1(a).

**(d)** Fix $u < v$ with $W_{uv} \in (0, 1)$, and set $g(w) := E_{\mathrm{phase1}}(S, W^{(uv \leftarrow w)}; \tau)$. By Theorem 22 Part 1(c), the spin and multilinear wedge terms are affine in $w$, the binarization term contributes $-2\tau$ to the second difference quotient, and the 2-hop congestion term contributes at most $2\eta \sum_{k \notin \{u, v\}} (W_{vk}^2 \mathbf{1}[(W^2)_{uk} \ge 2] + W_{uk}^2 \mathbf{1}[(W^2)_{vk} \ge 2]) \le 4\eta D_{\max}$.

For the plaquette term $E_{\mathrm{flat}}(w) := \beta \sum_{x < y} W^{(uv \leftarrow w)}_{xy}\,\Phi(P_3(W^{(uv \leftarrow w)})_{xy})$:
- For $\{x, y\} = \{u, v\}$, $P_3(W)_{uv}$ is independent of $w$ by Part 1(a), so $w \mapsto w\,\Phi(P_3(W)_{uv})$ is linear in $w$ (second derivative $0$).
- For every $\{x, y\} \neq \{u, v\}$, any simple 3-path $x - a - b - y$ contains the undirected pair $\{u, v\}$ at most once (since $x, a, b, y$ are pairwise distinct). Thus $P_3(W^{(uv \leftarrow w)})_{xy} = A_{xy}^{(uv)} w + B_{xy}^{(uv)}$ is affine linear in $w$ with nonnegative slope $A_{xy}^{(uv)} \ge 0$, and $W^{(uv \leftarrow w)}_{xy} = W_{xy}$ is constant in $w$.
- Differentiating $\Phi(z) = 1 - (1 + t^2)^{-1}$ ($t := z - 2$) twice yields
  $$\Phi'(z) = \frac{2t}{(1 + t^2)^2}, \qquad \Phi''(z) = \frac{2(1 - 3t^2)}{(1 + t^2)^3}.$$
  Since $(1 + t^2)^3 - (1 - 3t^2) = t^2(t^4 + 3t^2 + 6) \ge 0$ for all $t \in \mathbb{R}$ (with equality iff $t = 0$; verified over `Int` in Lean 4 as `phi_second_deriv_le_two`, and identical as a sum-of-squares polynomial over $\mathbb{R}$), we have $\Phi''(z) \le 2$ globally on $\mathbb{R}$.
- Therefore,
  $$E_{\mathrm{flat}}''(w) = \beta \sum_{\{x, y\} \neq \{u, v\}} W_{xy}\,\Phi''\!\big(P_3(W)_{xy}\big)\,\big(A_{xy}^{(uv)}\big)^2 \le 2\beta \sum_{\{x, y\} \neq \{u, v\}} W_{xy}\,\big(A_{xy}^{(uv)}\big)^2.$$
- Partition all unordered pairs $\{x, y\} \neq \{u, v\}$ into three disjoint classes:
  1. $x, y \notin \{u, v\}$: $\{u, v\}$ can only appear as the middle edge of a simple 3-path $x - u - v - y$ or $x - v - u - y$, so $A_{xy}^{(uv)} = W_{xu} W_{vy} + W_{xv} W_{uy}$. Since $W_{xu} W_{vy}, W_{xv} W_{uy} \in [0, 1]$, $(a + b)^2 \le 2(a^2 + b^2) \le 2(a + b)$, hence
     $$\sum_{\substack{x < y \\ x, y \notin \{u, v\}}} W_{xy}\big(A_{xy}^{(uv)}\big)^2 \le \frac{1}{2} \sum_{x, y \notin \{u, v\}} W_{xy} \cdot 2(W_{xu} W_{vy} + W_{xv} W_{uy}) = 2 \sum_{x, y} W_{xu} W_{xy} W_{vy} \le 2 \sum_x W_{xu} \sum_y W_{xy} \le 2 D_{\max}^2.$$
  2. $x = u, y \notin \{u, v\}$: $\{u, v\}$ appears as the first edge $u - v - b - y$, so $A_{uy}^{(uv)} = \sum_{b \notin \{u, v, y\}} W_{vb} W_{by} \le \sum_b W_{vb} \le D_{\max}$ (as $W_{by} \le 1$). Moreover, $\sum_{y \notin \{u, v\}} W_{uy} A_{uy}^{(uv)} \le \sum_b W_{vb} \sum_y W_{by} \le D_{\max}^2$ (as $W_{uy} \le 1$). Thus $\sum_{y \notin \{u, v\}} W_{uy} (A_{uy}^{(uv)})^2 \le D_{\max} \cdot D_{\max}^2 = D_{\max}^3$.
  3. $x = v, y \notin \{u, v\}$: symmetrically, $\sum_{y \notin \{u, v\}} W_{vy} (A_{vy}^{(uv)})^2 \le D_{\max}^3$.

  Summing all three classes yields $\sum_{\{x, y\} \neq \{u, v\}} W_{xy}(A_{xy}^{(uv)})^2 \le 2 D_{\max}^2 + 2 D_{\max}^3 = 2 D_{\max}^2(D_{\max} + 1)$. Combining with the binarization ($-2\tau$) and congestion ($\le 4\eta D_{\max}$) terms gives
  $$\limsup_{\varepsilon \to 0^+} \frac{g(W_{uv} + \varepsilon) + g(W_{uv} - \varepsilon) - 2g(W_{uv})}{\varepsilon^2} \le -2\tau + 4\eta D_{\max} + 4\beta D_{\max}^2(D_{\max} + 1) < 0$$
  whenever $\tau > 2\eta D_{\max} + 2\beta D_{\max}^2(D_{\max} + 1)$. Hence no such interior point can be a local minimum. $\square$

---

### Proof of Part 2 (Exact Ollivier–Ricci Equivalence & Extensive Plaquette Gap)

**(a)** Let $G = (V_+ \sqcup V_-, E)$ be a simple $4$-regular bipartite $(0, 2)$-graph, and let $e = \{u, v\} \in E$ with $u \in V_+, v \in V_-$. Write $X := N(u) \setminus \{v\} \subset V_-$ and $Y := N(v) \setminus \{u\} \subset V_+$; both have size $3$ and are disjoint.
- Suppose some $x \in X$ had two neighbors $y_1, y_2 \in Y$. Then $x$ and $v$ would share three distinct common neighbors $\{u, y_1, y_2\}$, contradicting $(A^2)_{xv} \le 2$. Symmetrically, no $y \in Y$ has two neighbors in $X$. Hence the bipartite subgraph between $X$ and $Y$ is a **matching** of cardinality $M \in \{0, 1, 2, 3\}$, and every matching edge $\{x, y\}$ corresponds uniquely to a simple $4$-cycle $(u, x, y, v, u)$, so $c_4(e) = M \in \{0, 1, 2, 3\}$.
- Because $X \subset V_-$ and $Y \subset V_+$ lie in opposite bipartition classes, **no pair $(x, y) \in X \times Y$ can have a $2$-path between them** (every path between opposite classes has odd length), so $(A^2)_{xy} = 0$ identically for all $(x, y) \in X \times Y$. Thus the exact hypothesis of Theorem 19 Part 1 holds on **every edge** $e \in E(G)$, giving
  $$\kappa_{\mathrm{OR}}^{(1/2)}(e) = \frac{1}{4} + \frac{1 + c_4(e)}{4} - 1 = \frac{c_4(e) - 2}{4} = \frac{P_3(A)_e - 2}{4}.$$
- Evaluating $\Phi(k) = \frac{(k - 2)^2}{1 + (k - 2)^2}$ and $\kappa^2 = \frac{(k - 2)^2}{16}$ on all four possible values $k \in \{0, 1, 2, 3\}$:
  - $k = 2$: $\Phi(2) = 0$, $\kappa^2 = 0$;
  - $k \in \{1, 3\}$: $\Phi(k) = \frac{1}{2} = 8\kappa^2 \ge \frac{16}{5}\kappa^2$;
  - $k = 0$: $\Phi(0) = \frac{4}{5} = \frac{16}{5}\kappa^2 \le 8\kappa^2$.
  Hence $\frac{16}{5}\kappa_{\mathrm{OR}}^{(1/2)}(e)^2 \le \Phi(P_3(A)_e) \le 8\kappa_{\mathrm{OR}}^{(1/2)}(e)^2$ holds on every edge (Lean-4 verified in `phi_exact_sandwich_orc`). Double-counting edge–$4$-cycle incidences yields $4 N_\square(G) = \sum_{e \in E} c_4(e) \le 3|E| = 6N$.

**(b)** Directly checking $k \in \{0, 1, 2, 3\}$ shows $\Phi(k) \ge \frac{2}{5}|k - 2|$ (exact at $k = 0, 2$; $1/2 > 2/5$ at $k = 1, 3$). Since $G$ is $4$-regular bipartite with alternating spins $S$ and $\max_{a \neq b}(A^2)_{ab} \le 2$, the spin, wedge, and congestion terms sum to $N(-2|J| + 6\alpha) = N f(4)$, leaving
$$E_{\mathrm{phase1}}(S, A) - N f(4) = \beta \sum_{e \in E} \Phi(c_4(e)) \ge \frac{2\beta}{5} \sum_{e \in E} |c_4(e) - 2| \ge \frac{2\beta}{5}\left|\sum_{e \in E} (c_4(e) - 2)\right| = \frac{2\beta}{5}\big|4 N_\square(G) - 4N\big| = \frac{8\beta}{5}\big|N_\square(G) - N\big|$$
(Lean-4 verified in `plaquette_gap_list_lower_bound`, `plaquette_zero_iff_all_two`, and `plaquette_gap_hypercube_q4`). Equality holds iff $\Phi(c_4(e)) = 0$ for every $e \in E$, i.e. $c_4(e) = 2$ and $\kappa_{\mathrm{OR}}^{(1/2)}(e) = 0$ everywhere, which by Theorem 1 characterizes bipartite closed flat Euclidean 2-manifolds $\mathbb{Z}^2 / \Gamma$. For $k \cdot Q_4$ ($N = 16k$), $c_4(e) = 3$ on all $2N$ edges, giving exact gap $\beta \cdot 2N \cdot \frac{1}{2} = \beta N$.

**(c)**
1. *Global flat-manifold optimality band*: Since $\Phi(z) \ge 0$ for all $z \in \mathbb{R}$ and $\beta > 0$, dropping the nonnegative plaquette term gives $E_{\mathrm{phase1}}(S, A) \ge E_{\mathrm{phase1}}|_{\beta = 0}(S, A)$ for every $(S, A)$. By Theorem 19 Part 3, for all $6\alpha < |J| < 8\alpha$ ($J < 0$) and $\eta > 0$, $E_{\mathrm{phase1}}|_{\beta = 0}(S, A) \ge N f(4)$, with equality if and only if $G(A)$ is a $4$-regular bipartite $(0, 2)$-graph and $S$ is properly alternating on every component. Combining with Part 2(b), $E_{\mathrm{phase1}}(S, A) = N f(4)$ holds if and only if in addition $\Phi(c_4(e)) = 0$ (i.e. $c_4(e) = 2$ and $\kappa_{\mathrm{OR}}^{(1/2)}(e) = 0$) on every edge, which by Theorem 1 holds if and only if every connected component of $G(A)$ is a bipartite closed flat Euclidean 2-manifold $\mathbb{Z}^2 / \Gamma$.
2. *Exact local binary toggle bounds*: First observe that $|\Phi(k + 1) - \Phi(k)| \le 1/2$ for every integer $k \ge 0$: direct evaluation gives $|\Phi(1) - \Phi(0)| = |1/2 - 4/5| = 3/10 \le 1/2$, $|\Phi(2) - \Phi(1)| = 1/2$, $|\Phi(3) - \Phi(2)| = 1/2$, and for all $k \ge 3$ we have $1/2 = \Phi(3) \le \Phi(k) < \Phi(k + 1) < 1$, hence $0 < \Phi(k + 1) - \Phi(k) < 1/2$. When toggling a non-edge $A_{uv}: 0 \to 1$ ($S_u S_v = -1$, zero congestion before and after) closes $M = c_4(u, v) \ge 0$ new simple 4-cycles, the new edge $\{u, v\}$ contributes $+\Phi(M)$ while each existing edge $e' \in E(A)$ has its 4-cycle count incremented by $m_{e'} \ge 0$ (the number of newly closed 4-cycles containing $e'$), where $\sum_{e' \in E(A)} m_{e'} = 3M$ because every 4-cycle contains exactly $3$ edges besides $\{u, v\}$. By the triangle inequality, $|\Phi(c_4(e') + m_{e'}) - \Phi(c_4(e'))| \le \sum_{j=0}^{m_{e'}-1} |\Phi(c_4(e') + j + 1) - \Phi(c_4(e') + j)| \le \frac{1}{2} m_{e'}$. Summing over all $e' \in E(A)$ yields $|\sum_{e' \in E(A)} (\Phi(c_4'(e')) - \Phi(c_4(e')))| \le \frac{3M}{2}$, establishing both inequalities for $\Delta E_{\mathrm{phase1}} = -|J| + \alpha(d_u + d_v) + \beta \Delta\sum_e \Phi(c_4(e))$. $\square$

---

### Proof of Part 3 (Strictly-Local Conservation & Step-by-Step Edge Retention)

**(a)** Follows directly from Theorem 20 (`StrictlyLocalConservation.lean`: `l2_preserves_reachable`, `l3_preserves_reachable`, `ls_preserves_reachable`).

**(b)** Track the intersection count $I_t := |E(A^{(1)}) \cap E(A_t)|$ along the sequence of accepted Phase-2 moves ($I_0 = |E(A^{(1)})|$):
- An accepted `L2`/`L3` edge addition leaves $I_t$ non-decreasing ($\Delta I \ge 0$).
- An accepted `L2`/`L3` edge deletion removes at most $1$ edge of $E(A^{(1)})$ ($\Delta I \ge -1$).
- An accepted `LS` local 2-switch removes $2$ edges and adds $2$ edges, reducing $I_t$ by at most $2$ ($\Delta I \ge -2$).
Summing across the trajectory yields $I_T \ge I_0 - K_{\mathrm{del}} - 2 K_{\mathrm{sw}}$ (Lean-4 verified in `edge_retention_step_bound`). For two independent random $4$-regular bipartite graphs on $(N/2, N/2)$, each of the $(N/2)^2$ cross-pairs is present independently with marginal probability $p = \frac{2N}{(N/2)^2} = \frac{8}{N}$, giving $\mathbb{E}[|E(A^{(1)}) \cap E(A)| / |E(A)|] = \frac{8}{N}$. $\square$
