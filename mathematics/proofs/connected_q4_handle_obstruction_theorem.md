# Connected-Sector $Q_4$-Handle Obstruction, Tighter Stabilization Window, and 2×2 Factorial Separation

**Author**: Aleksandr Safronov, in collaboration with AI  
**Status**: `[FORMALLY VERIFIED]` (10 exact rational theorems in Lean 4.37.1 [`ConnectedQ4Handle.lean`](../lean/EmergenceProofs/ConnectedQ4Handle.lean) against frozen challenge [`ConnectedQ4HandleChallenge.lean.in`](../lean/challenges/ConnectedQ4HandleChallenge.lean.in); exact primal-dual Kantorovich graph realization verified for $N \in \{36, 48, 64\}$ by [`check_connected_q4_graphs.py`](../../reports/verification/check_connected_q4_graphs.py))  
**Date**: 2027-01-02

---

## 1. Setting & Motivation

In [Paper XIII](../papers/paper_13_positive_curvature_stabilization_emergent_gravity.pdf) and its [independent mathematical review](../../reports/verification/q4_review.md), the pure quadratic curvature obstruction at $\alpha_+ = 0$ relied on the **disconnected** union $C_{\mathrm{disconn}} = Q_4 \sqcup T_{N-16}$. As the review emphasized, a disconnected competitor does not establish an obstruction inside the **connected** sector of 4-regular bipartite zero-congestion graphs, and cannot be reached from connected states by component-preserving moves. Moreover, the review identified an alternative archived connected adjacent dimer $D^*$ (`coupled_2p_N36_s4`) with strictly lower energy than $D$ at $(5, 3, 16, 2/3)$ and smaller positive-curvature total $P(D^*) = 9/4 < P(A) = 5/2$.

We evaluate the same strictly local stabilized discrete Einstein–Hilbert energy relative to a 4-regular bipartite Ricci-flat torus (all admissible graphs share identical spin energy $-2JN$, zero degree defect, and zero non-edge congestion):
$$
E(G, \phi; \gamma, \alpha_+, B, t) = \gamma K(G) + \alpha_+ P(G) - B\big((1-t) X(G, \phi) + t Y(G, \phi)\big),
$$
where $K = \sum_e \kappa(e)^2$, $P = \sum_e \max(0, \kappa(e))$, $X = \sum_v \phi_v R_v$, $Y = \sum_v \phi_v \bar{R}_v^{\mathrm{nb}}$, $\kappa(e) = \kappa_{\mathrm{OR}}^{(1/2)}(e)$, $R_v = \sum_{u \sim v} \kappa(u,v)$, and $\bar{R}_v^{\mathrm{nb}} = \frac{1}{4}\sum_{w \sim v} R_w$.

---

## 2. Explicit Connected $Q_4$-Handle Construction ($C_{\mathrm{conn}}(N)$)

**Construction.** Let $Q_4$ be the 4-dimensional hypercube on $16$ vertices and let $T_{N-16}$ be any 4-regular bipartite Ricci-flat torus quotient on $N - 16$ vertices of girth $\ge 4$ in which every edge lies in exactly two 4-cycles (explicitly verified for $N = 36$ with periods $(4,2),(-2,4)$; $N = 48$ with $(4,4),(-4,4)$; and $N = 64$ with $(6,0),(0,8)$). Choose one edge $(u_0, v_0) \in E(Q_4)$ and one edge $(a_0, b_0) \in E(T_{N-16})$ with bipartition colors $c(u_0) = c(a_0) = 0$ and $c(v_0) = c(b_0) = 1$. Delete $(u_0, v_0)$ and $(a_0, b_0)$ and insert the two bipartition-preserving bridge edges $(u_0, b_0)$ and $(v_0, a_0)$. Place the two particles on the unique antipodal edge $(u^*, v^*) \in E(Q_4)$ at Hamming distance $3$ from $\{u_0, v_0\}$.

**Proposition 1 (Exact Primal-Dual Curvature Profile of $C_{\mathrm{conn}}(N)$).** For each $N \in \{36, 48, 64\}$ (and every admissible flat torus $T_{N-16}$ as above), $C_{\mathrm{conn}}(N)$ is **connected**, **bipartite**, **4-regular**, and **zero-congestion** ($c_4(u,v) \le 2$ for every non-edge). Its exact $\alpha = 1/2$ Ollivier–Ricci edge-curvature multiset consists of:
- $2$ bridge edges with $\kappa = -1/2$ ($0$ squares),
- $6$ edges with $\kappa = -1/4$ ($1$ square: the $6$ edges solely in $T_{N-16}$ that lost a single 4-cycle at the bridge; the $9$ affected edges in $Q_4$ drop from $3$ to $2$ squares, giving $\kappa = 0$),
- $2(N-16) + 2$ edges with $\kappa = 0$ ($2$ squares),
- $22$ edges inside $Q_4$ with $\kappa = +1/4$ ($3$ squares).

Because all $22$ edges incident to the 1-ball of the antipodal edge $(u^*, v^*)$ lie inside the undisturbed $+1/4$ core of $Q_4$, the exact rational invariants of $C_{\mathrm{conn}}(N)$ are independent of $N$:
$$
(K, P, X, Y, d_{12})\big(C_{\mathrm{conn}}(N)\big) = \left(\frac{9}{4},\; \frac{11}{2},\; 2,\; 2,\; 1\right).
$$

*Verification.* Verified with zero floating-point LP solver by exact integer primal-dual Kantorovich optimality certificates in [`reports/verification/check_connected_q4_graphs.py`](../../reports/verification/check_connected_q4_graphs.py).

| Configuration | Connected | $d_{12}$ | $K$ | $P$ | $X$ | $Y$ |
|---|---:|---:|---:|---:|---:|---:|
| $A$ (separated saddle, `coupled_2p_N36_s3`) | Yes | 4 | $1$ | $5/2$ | $2$ | $1/4$ |
| $D$ (adjacent dimer, `coupled_2p_N36_s0`) | Yes | 1 | $5/4$ | $5/2$ | $2$ | $1/2$ |
| $D^*$ (compact dimer, `coupled_2p_N36_s4`) | Yes | 1 | $13/8$ | $9/4$ | $2$ | $5/8$ |
| $C_{\mathrm{conn}}(N)$ (connected $Q_4$-handle) | **Yes** | 1 | $9/4$ | $11/2$ | $2$ | $2$ |
| $C_{\mathrm{disconn}}(N) = Q_4 \sqcup T_{N-16}$ | No | 1–4 | $2$ | $8$ | $2$ | $2$ |

---

## 3. Main Theorems (Machine-Verified in Lean 4.37.1)

**Theorem 1 (Connected-Sector Pure-Quadratic Obstruction).** At $\alpha_+ = 0$, for every $(\gamma, B, t) \in \mathbb{Q}^3$:
$$
\frac{6}{7} E(A) + \frac{1}{7} E(C_{\mathrm{conn}}) = E(D) - \frac{1}{14}\gamma,
\qquad
\frac{11}{14} E(A) + \frac{3}{14} E(C_{\mathrm{conn}}) = E(D^*) - \frac{5}{14}\gamma.
$$
Consequently, whenever $\gamma > 0$, no choice of $(B, t)$ can simultaneously make $D$ (respectively $D^*$) strictly lower in energy than both connected competitors $A$ and $C_{\mathrm{conn}}$:
$$
E(A) < E(D) \;\lor\; E(C_{\mathrm{conn}}) < E(D),
\qquad
E(A) < E(D^*) \;\lor\; E(C_{\mathrm{conn}}) < E(D^*).
$$

**Theorem 2 (Connected Handle Strictly Beats Disconnected $Q_4$ Above $\alpha_+ = \gamma/10$).** For all $(\gamma, \alpha_+, B, t) \in \mathbb{Q}^4$:
$$
E(C_{\mathrm{conn}}) - E(C_{\mathrm{disconn}}) = \frac{1}{4}\gamma - \frac{5}{2}\alpha_+.
$$
In particular, whenever $\alpha_+ > \gamma/10$, connecting $Q_4$ to the flat torus via two bipartite bridge edges **strictly lowers** its energy relative to $Q_4 \sqcup T_{N-16}$ because the bridge annihilates positive curvature on $10$ hypercube edges ($\Delta P = -5/2$) while costing only $\Delta K = +1/4$ and preserving $(X, Y) = (2, 2)$ intact.

**Theorem 3 (Strictly Tighter Connected-Sector Stabilization Window & Refutation of Paper XIII's Witness Inside the Connected Sector).** For all $(\gamma, \alpha_+, B, t) \in \mathbb{Q}^4$:
$$
E(C_{\mathrm{conn}}) - E(D) = \gamma + 3\alpha_+ - \frac{3}{2}Bt.
$$
Therefore, $D$ strictly beats both $A$ and $C_{\mathrm{conn}}$ if and only if
$$
\gamma < Bt < \frac{2}{3}\gamma + 2\alpha_+.
$$
This window is nonempty if and only if $\alpha_+ > \frac{1}{6}\gamma$ (strictly stronger than the disconnected threshold $\alpha_+ > \frac{3}{22}\gamma$). Moreover, at Paper XIII's parameter point $(\gamma, \alpha_+, B, t) = (5, 3, 16, 2/3)$ ($Bt = 32/3 > 28/3$):
$$
E(C_{\mathrm{conn}}) = -\frac{17}{4} < E(D) = -\frac{9}{4} < E(A) = -\frac{5}{6} < 0 < E(C_{\mathrm{disconn}}) = 2,
$$
so the connected $Q_4$-handle strictly beats $D$ (and $D^*$, whose energy is $-59/24$) at Paper XIII's operating point.

**Theorem 4 (Certified Connected-Sector Interior Witness).** At $(\gamma, \alpha_+, B, t) = (5, 3, 16, 1/2)$ ($Bt = 8 \in (5, 28/3)$), $D$ strictly beats all four explicit competitors and the flat Ricci-zero vacuum simultaneously:
$$
E(D) = -\frac{25}{4} < E(D^*) = -\frac{49}{8} < E(A) = -\frac{11}{2} < E(C_{\mathrm{conn}}) = -\frac{17}{4} < E(\text{flat}) = 0 < E(C_{\mathrm{disconn}}) = 2.
$$

**Theorem 5 (Exact 2×2 Factorial Separation of $\alpha_+$ and $t$).** Comparing $A$ against $D^*$ yields the exact additive decomposition
$$
E(A) - E(D^*) = -\frac{5}{8}\gamma + \frac{1}{4}\alpha_+ + \frac{3}{8}Bt,
$$
with zero cross-term between $\alpha_+$ and $Bt$:
1. Positive-curvature stiffness $\alpha_+ > 0$ creates a pure curvature-sharing dimer preference $+\frac{1}{4}\alpha_+$ even at $t = 0$ (where $P(D^*) < P(A)$), while simultaneously stabilizing against $C_{\mathrm{conn}}$ via $+3\alpha_+$.
2. Neighbor-averaging $t > 0$ adds an independent binding margin $+\frac{3}{8}Bt$ (against $D^*$) and $+\frac{1}{4}Bt$ (against $D$, where $\Delta P = 0$ so $\alpha_+$ contributes zero to $E(A)-E(D)$), while pushing $C_{\mathrm{conn}}$ downward via $-\frac{3}{2}Bt$.

---

## 4. Scope Boundaries & Non-Claims

1. **Finite-competitor comparison only**: Theorems 1–5 compare five explicit admissible graph configurations ($A, D, D^*, C_{\mathrm{conn}}, C_{\mathrm{disconn}}$) and the flat torus. They do **not** claim that $D$ is the global energy minimizer over all connected 4-regular bipartite graphs (or over non-bipartite graphs containing triangles).
2. **Energy vs. finite-temperature ensembles**: Strict energy inequalities at $T = 0$ do not determine finite-temperature Boltzmann probabilities or kinetic escape/nucleation barriers (as illustrated empirically by $C_{\mathrm{conn}}$ remaining rare at $(5,3,16,2/3)$ despite $E(C_{\mathrm{conn}}) < E(D)$).
3. **Formalization boundary**: Lean 4 certifies all 10 rational algebraic identities, strict inequalities, window equivalences, and exact witness evaluations on the invariant tuples. Graph admissibility and exact Ollivier–Ricci curvatures are certified separately by exact integer primal-dual transport in [`check_connected_q4_graphs.py`](../../reports/verification/check_connected_q4_graphs.py).
