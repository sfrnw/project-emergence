# Exact Equilibrium Clique Instability of the Coherence–Curvature Model and Exact Lazy-Walk Ollivier–Ricci Curvature Spectrum on 4-Regular Graphs

**Status**: `[REVISED — Pending Role 6 Re-Audit]` (Initial Role 6 audit in `reports/negative_results/adversarial_review_exp028.md` vetoed 4 scope/boundary errors on 2026-12-27; all 4 corrected below; `proved_theorems` held at `10` pending independent re-audit)  
**Date**: 2026-12-27  
**Linked Experiment**: `EXP-028` (`H074a`–`H074c`, Stage 2 `SPACE`, Stage 3 `LOCALITY` & Stage 7 `REALITY`)  
**Frontier Literature Anchor**: Live-verified arXiv paper Jorge Lamas (2026), *Emergent spectral geometry in the Coherence–Curvature Model*, `arXiv:2511.13423v3` (revised 2026-12-09).

---

## 1. Setup

Let $G = (V, E)$ be a simple connected undirected graph on $N = |V| \ge 4$ vertices with combinatorial Laplacian $L = D - A$, algebraic connectivity (Fiedler value) $\lambda_2(G) > 0$, and lazy random-walk probability measures with idleness $\alpha_{\mathrm{ORC}} = \frac{1}{2}$:
$$\mu_v(v) = \frac{1}{2}, \qquad \mu_v(u) = \frac{1}{2 \deg(v)} \ \ (u \sim v), \qquad \mu_v(w) = 0 \text{ otherwise.}$$
For each edge $e = \{u, v\} \in E$, the exact Ollivier–Ricci curvature is
$$\kappa_{\mathrm{OR}}(u, v) := 1 - W_1(\mu_u, \mu_v),$$
where $W_1$ is the exact $1$-Wasserstein distance with respect to graph geodesic distance $d_G$. Vertex curvature is $R_O(v) := \frac{1}{\deg(v)} \sum_{u \sim v} \kappa_{\mathrm{OR}}(u, v)$, and the Coherence–Curvature Model (CCM) Hamiltonian (`arXiv:2511.13423v3`, Eq. 4) is
$$H_{\mathrm{CCM}}(G) := -\alpha\,\lambda_2(G) + \beta\,|E| + \gamma \sum_{v \in V} R_O(v).$$

---

## 2. Proposition 1 (Exact Clique Dominance in CCM Equilibrium & Missing-Hastings Sparsity Bias)

**Proposition 1.**
1. *(Exact $K_N$ Energy)* For the complete graph $K_N$ ($N \ge 3$), $\lambda_2(K_N) = N$, $|E(K_N)| = \frac{N(N-1)}{2}$, and every edge has exact lazy-walk ($\alpha_{\mathrm{ORC}} = \frac{1}{2}$) Ollivier–Ricci curvature
   $$\kappa_{\mathrm{OR}}(K_N) = \frac{N}{2(N - 1)},$$
   yielding exact CCM energy
   $$H_{\mathrm{CCM}}(K_N) = -\alpha N + \beta \frac{N(N - 1)}{2} + \gamma \frac{N^2}{2(N - 1)}.$$
2. *(Clique Dominance at Published CCM Couplings)* At the main published parameters $(\alpha, \beta, \gamma) = (1.0, 0.0091, 0.15)$ of `arXiv:2511.13423v3`, any connected simple $4$-regular graph $G_4$ on $N \ge 6$ vertices satisfies $H_{\mathrm{CCM}}(G_4) \ge -4\alpha + (2\beta - \frac{1}{2}\gamma)N$, whereas $H_{\mathrm{CCM}}(K_N) < H_{\mathrm{CCM}}(G_4)$ strictly across all $N \in [10, 187]$ (with $H_{\mathrm{CCM}}(K_N) < -0.11 N$ across $N \in [10, 180]$); in particular, at $N = 32$, $H_{\mathrm{CCM}}(K_{32}) = -25.009 < -5.818 \le H_{\mathrm{CCM}}(G_4)$, and at $N = 48$, $H_{\mathrm{CCM}}(K_{48}) = -34.060 < -6.726 \le H_{\mathrm{CCM}}(G_4)$.
3. *(Omitted Hastings Factor Sparsity Bias)* In a connected proposal that chooses edge addition (uniform over $a(G) = \binom{N}{2} - |E|$ non-edges) or non-bridge edge deletion (uniform over $b(G) \le |E|$ non-bridges) with probability $1/2$ each, exact Metropolis–Hastings detailed balance for $\pi(G) \propto e^{-H(G)/T}$ multiplies the addition acceptance factor by the Hastings ratio $a(G) / b(G')$ (away from tree and $K_N$ boundaries). Since $G' = G \cup \{e\}$ has $|E| + 1$ edges, $b(G') \le |E| + 1$, so omitting this factor suppresses edge additions relative to deletions by $b(G') / a(G) \le 2(|E| + 1) / \big(N(N-1) - 2|E|\big)$, acting as an undeclared temperature- and size-dependent sparsity penalty $\Delta H_{\mathrm{bias}} = +T \ln\!\big(a(G)/b(G')\big)$ per added edge.

**Proof.**
1. On $K_N$, $L = N I - J$, whose non-zero eigenvalues all equal $N$, so $\lambda_2(K_N) = N$. For any edge $\{u, v\} \in E(K_N)$, $\mu_u(w) = \mu_v(w) = \frac{1}{2(N-1)}$ for all $w \notin \{u, v\}$, while $\mu_u(u) = \mu_v(v) = \frac{1}{2}$ and $\mu_u(v) = \mu_v(u) = \frac{1}{2(N-1)}$. Cancelling identical mass on $V \setminus \{u, v\}$ and $\frac{1}{2(N-1)}$ at both $u$ and $v$ leaves a single residual transport of mass $\frac{1}{2} - \frac{1}{2(N-1)} = \frac{N-2}{2(N-1)}$ from $u$ to $v$ across distance $d_{K_N}(u, v) = 1$. Hence $W_1(\mu_u, \mu_v) = \frac{N-2}{2(N-1)}$ and
   $$\kappa_{\mathrm{OR}}(K_N) = 1 - \frac{N - 2}{2(N - 1)} = \frac{N}{2(N - 1)}.$$
   Since every vertex has $R_O(v) = \frac{N}{2(N-1)}$, summing over $N$ vertices gives $\sum_v R_O(v) = \frac{N^2}{2(N-1)}$, proving the exact formula for $H_{\mathrm{CCM}}(K_N)$.
2. For any simple non-complete $4$-regular graph $G_4$ on $N \ge 6$ vertices, $|E| = 2N$, $\lambda_2(G_4) \le \kappa_v(G_4) \le \delta_{\min}(G_4) = 4$ (by Fiedler's vertex-connectivity inequality), and $\kappa_{\mathrm{OR}}(u, v) \ge -1/2$ for every edge (from Proposition 2: maximum distance between supports is $3$ with at least $1/4$ common mass and $3/8$ mass at distance $1$, giving $W_1 \le 3/2$). Thus $H_{\mathrm{CCM}}(G_4) \ge -4\alpha + (2\beta - \frac{1}{2}\gamma)N$. Direct substitution at $(\alpha, \beta, \gamma) = (1.0, 0.0091, 0.15)$ gives $H_{\mathrm{CCM}}(K_{32}) = -25.009 < -5.818 \le H_{\mathrm{CCM}}(G_4)$ and $H_{\mathrm{CCM}}(K_{48}) = -34.060 < -6.726 \le H_{\mathrm{CCM}}(G_4)$, with strict dominance $H_{\mathrm{CCM}}(K_N) < -4\alpha + (2\beta - 0.5\gamma)N$ across all $N \in [10, 187]$.
3. For an edge addition $G \to G'$ (assuming neither $G$ nor $G'$ is a tree or $K_N$, and ignoring the $100$-draw truncation), $q(G \to G') = \frac{1}{2 a(G)}$ while $q(G' \to G) = \frac{1}{2 b(G')}$. Detailed balance $\pi(G) q(G \to G') p_{\mathrm{acc}}(G \to G') = \pi(G') q(G' \to G) p_{\mathrm{acc}}(G' \to G)$ requires $p_{\mathrm{acc}}(G \to G') = \min\!\big(1, \frac{a(G)}{b(G')} e^{-\Delta H / T}\big)$. Setting the ratio to $1$ replaces $e^{-\Delta H / T}$ with $\frac{b(G')}{a(G)} e^{-\Delta H / T} \cdot \frac{a(G)}{b(G')} = e^{-(\Delta H + T \ln(a(G)/b(G')))/T}$ relative to the true detailed-balance acceptance rule. $\square$

---

## 3. Proposition 2 (Exact Lazy-Walk $\alpha_{\mathrm{ORC}} = \frac{1}{2}$ Ollivier–Ricci Spectrum on $4$-Regular Graphs)

**Proposition 2.** *Let $G$ be a simple $4$-regular graph and $\{u, v\} \in E(G)$. Under lazy random-walk idleness $\alpha_{\mathrm{ORC}} = \frac{1}{2}$:*
1. *(Locally tree-like edge, no $3$-, $4$-, or $5$-cycles containing $\{u, v\}$)*: $\kappa_{\mathrm{OR}}(u, v) = -\frac{1}{2}$.
2. *(Flat $2\text{D}$ square torus $C_a \square C_b$ with $a, b \ge 6$, every edge in $2$ independent squares and no $3$- or $5$-cycles)*: $\kappa_{\mathrm{OR}}(u, v) = 0$. (Note: on $C_5 \square C_5$, wrap-around distance $d_{C_5}(-1, 2) = 2 < 3$ yields exact $\kappa_{\mathrm{OR}} = +\frac{1}{8}$.)
3. *(Triangle-free $4$-regular $(0, 2)$-graphs $Q_4$ and the $14$-vertex Heawood complement, AND the $K_{4,4}$ biclique)*: $\kappa_{\mathrm{OR}}(u, v) = +\frac{1}{4}$.
4. *($K_5$ clique)*: $\kappa_{\mathrm{OR}}(u, v) = +\frac{5}{8}$.

*Consequently, the exact Ollivier–Ricci flatness action $E_{\mathrm{flat}}(G) := \sum_{e \in E} \kappa_{\mathrm{OR}}(e)^2$ vanishes identically ($= 0$) on every flat $2\text{D}$ square torus ($a, b \ge 6$) while strictly penalizing girth-$\ge 6$ locally tree-like expanders ($\kappa^2 = 1/4$) AND all three $O(1)$-island obstructions of Theorems 1–3 ($Q_4$, Heawood complement, and $K_{4,4}$: $\kappa^2 = 1/16$; $K_5$: $\kappa^2 = 25/64$).*

**Proof.**
For any edge $\{u, v\}$ in a simple $4$-regular graph, $\mu_u(u) = \mu_v(v) = \frac{1}{2}$, $\mu_u(v) = \mu_v(u) = \frac{1}{8}$, and $\mu_u$ (resp. $\mu_v$) places mass $\frac{1}{8}$ on each of the $3$ vertices in $A_u := N(u) \setminus \{v\}$ (resp. $B_v := N(v) \setminus \{u\}$). Cancelling the common mass $\frac{1}{8}$ at both $u$ and $v$ leaves excess mass $\frac{3}{8}$ at $u$ (and deficit $\frac{3}{8}$ at $v$).

- **Case 4 ($K_5$)**: From Proposition 1 at $N = 5$, $\kappa_{\mathrm{OR}}(K_5) = \frac{5}{2 \cdot 4} = \frac{5}{8}$.
- **Cases 1–3 (triangle-free edges, $A_u \cap B_v = \emptyset$)**: The residual signed measure $\nu := \mu_u - \mu_v$ has $+3/8$ at $u$, $+1/8$ on each $x \in A_u$, $-3/8$ at $v$, and $-1/8$ on each $y \in B_v$. By Kantorovich–Rubinstein duality,
  $$W_1(\mu_u, \mu_v) = \sup_{\phi\text{ }1\text{-Lipschitz}} \sum_{z \in V} \phi(z)\,\nu(z).$$
  - *Case 3 ($Q_4$, Heawood complement, and $K_{4,4}$)*: In every one of these triangle-free graphs, $d(u, B_v) = 2$, $d(A_u, v) = 2$, and the edges between $A_u$ and $B_v$ admit a perfect matching of $3$ edges (a unique bijection in $Q_4$ and the Heawood complement; the complete $K_{3,3}$ in $K_{4,4}$). Primal transport moves $\frac{3}{8}$ from $u$ to $v$ (cost $\frac{3}{8}$) and $\frac{1}{8}$ along each of the $3$ matching edges $A_u \to B_v$ (cost $\frac{3}{8}$), yielding $W_1 \le \frac{3}{4}$. Conversely, the dual function $\phi(u) = 1$, $\phi(A_u) = 0$, $\phi(v) = 0$, $\phi(B_v) = -1$ is $1$-Lipschitz on $A_u \cup B_v \cup \{u, v\}$ (since $|\phi(u) - \phi(B_v)| = 2 = d(u, B_v)$, $|\phi(A_u) - \phi(v)| = 0 \le 2$, and all adjacent pairs differ by at most $1$) and evaluates to $\frac{3}{8}(1) - 3\cdot\frac{1}{8}(-1) = \frac{3}{4}$. Hence $W_1 = \frac{3}{4}$ and $\kappa_{\mathrm{OR}} = 1 - \frac{3}{4} = +\frac{1}{4}$.
  - *Case 2 (Flat $2\text{D}$ square torus $C_a \square C_b$ with $a, b \ge 6$)*: Without loss of generality let $u = (0, 0), v = (1, 0)$, so $A_u = \{(0, 1), (0, -1), (-1, 0)\}$ and $B_v = \{(1, 1), (1, -1), (2, 0)\}$. Because $a \ge 6$, $d_{C_a}(-1, 2) = 3$. Primal transport: move $\frac{3}{8}$ from $u \to v$ (dist $1$), $\frac{1}{8}$ from $(0, \pm 1) \to (1, \pm 1)$ (dist $1$ each), and $\frac{1}{8}$ from $(-1, 0) \to (2, 0)$ (dist $3$): total cost $\frac{3}{8} + \frac{2}{8} + \frac{3}{8} = 1$, so $W_1 \le 1$. Dual witness on support $S := A_u \cup B_v \cup \{u, v\}$: $\phi(x, y) := -x$ (for $x \in \{-1, 0, 1, 2\}$) is $1$-Lipschitz in the induced torus metric on $S$ because $a \ge 6$ ensures $d_{C_a}(x_1, x_2) = |x_1 - x_2|$ for all $x_1, x_2 \in \{-1, 0, 1, 2\}$, and extends to a $1$-Lipschitz function on all of $V$ by the McShane–Whitney extension theorem; evaluating $\sum \phi \nu$ gives $\frac{1}{8}(1) - \frac{3}{8}(-1) - \frac{2}{8}(-1) - \frac{1}{8}(-2) = 1$. Hence $W_1 = 1$ and $\kappa_{\mathrm{OR}} = 0$.
  - *Case 1 (Locally tree-like edge, no $3$-, $4$-, or $5$-cycles containing $\{u, v\}$)*: Absence of $3$-, $4$-, and $5$-cycles through $\{u, v\}$ guarantees $A_u \cap B_v = \emptyset$, $d(u, B_v) = 2$, $d(A_u, v) = 2$, and $d(x, y) = 3$ for every $x \in A_u, y \in B_v$ (any $d(x, y) \le 2$ would close a $4$- or $5$-cycle containing $\{u, v\}$). Primal transport ($u \to v$ at dist $1$, $A_u \to B_v$ at dist $3$) gives $W_1 \le \frac{3}{8} + \frac{9}{8} = \frac{3}{2}$. Dual witness on $S$: $\phi(A_u) = +1$, $\phi(u) = 0$, $\phi(v) = -1$, $\phi(B_v) = -2$ is $1$-Lipschitz on $(S, d_G)$ (extending to $V$ by McShane–Whitney) and evaluates to $3\cdot\frac{1}{8}(1) - \frac{3}{8}(-1) - 3\cdot\frac{1}{8}(-2) = \frac{12}{8} = \frac{3}{2}$. Hence $W_1 = \frac{3}{2}$ and $\kappa_{\mathrm{OR}} = -\frac{1}{2}$. $\square$
