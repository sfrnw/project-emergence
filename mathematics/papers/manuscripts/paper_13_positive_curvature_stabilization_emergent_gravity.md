# Positive-Curvature Stabilization of Emergent Gravitational Binding on Discrete Graphs

**Aleksandr Safronov** · *in collaboration with AI*

**Abstract.** We analyze two-particle gravitational attraction mediated by half-lazy Ollivier–Ricci curvature on finite four-regular bipartite graphs with no direct particle–particle interaction. Under pure point-scalar curvature coupling, a thirteen-vertex bipartite shared-saddle at graph distance four strictly beats the localized adjacent dimer by a quarter of the quadratic curvature stiffness for every coupling strength. Replacing point curvature by any linear combination of vertex curvature and its one-ball neighbor mean encounters a second exact obstruction: at sizes thirty-six and forty-eight, the disjoint union of a four-dimensional hypercube and a Ricci-flat bipartite torus combines convexly with the shared-saddle to undercut the localized dimer by three twenty-eighths of the quadratic stiffness for all linear coupling weights. We prove that adding a strictly local positive-curvature stiffness preserves the Ricci-flat vacuum as the unique zero-particle minimizer, leaves the dimer-to-saddle gap invariant, and opens a sharp open parameter window in which the localized dimer simultaneously beats the flat vacuum, the separated shared-saddle, and the four-dimensional hypercube pinch-off. All seven algebraic and order-theoretic claims are machine-checked in Lean 4.37.1 against a frozen challenge specification using only standard axioms.

## 1. Discrete gravitational action and one-ball coupling

Let $G = (V, E)$ be a finite simple graph on $N$ vertices with degrees $d_v$, half-lazy Ollivier–Ricci edge curvatures $\kappa(e) := \kappa_{\mathrm{OR}}^{(1/2)}(e)$, and vertex scalar curvatures $R_v(G) := \sum_{w \in N_G(v)} \kappa(v, w)$. For a mixing fraction $t \in [0, 1]$, define the normalized one-ball curvature field
$$\bar{R}_v^{(t)}(G) := (1 - t) R_v(G) + t \cdot \frac{1}{d_v} \sum_{w \in N_G(v)} R_w(G),$$
with the neighbor average taken to be zero if $d_v = 0$. Let $\phi \in \{0, 1\}^V$ be a two-particle occupation vector ($\sum_v \phi_v = 2$) and $S \in \{-1, +1\}^V$ a bipartite spin configuration with zero frustrated edges. On four-regular bipartite graphs free of non-edge congestion ($c(u, v) \le 2$ for every $\{u, v\} \notin E$), the energy relative to a Ricci-flat bipartite four-regular torus vacuum ($\kappa \equiv 0$, $E_{\mathrm{vac}} = 0$) is
$$E(G, \phi; \gamma, \alpha_+, B, t) = \gamma K_2(G) + \alpha_+ S_+(G) - B \bigl((1 - t)\Phi_R(G, \phi) + t\,\Phi_{R_{\mathrm{nbr}}}(G, \phi)\bigr),$$
where $\gamma > 0$ is the quadratic curvature stiffness, $\alpha_+ \ge 0$ is the positive-curvature stiffness, $B \in \mathbb{R}$ is the total matter–curvature coupling weight, and
$$K_2(G) := \sum_{e \in E} \kappa(e)^2, \qquad S_+(G) := \sum_{e \in E} \max\!\bigl(0, \kappa(e)\bigr), \qquad \Phi_R := \sum_{v \in V} \phi_v R_v, \qquad \Phi_{R_{\mathrm{nbr}}} := \sum_{v \in V} \phi_v \frac{1}{d_v}\sum_{w \in N_G(v)} R_w.$$
Because the matter term is additive in $\phi_v$, any two-particle attraction arises purely through geometric back-reaction of $G$.

## 2. Explicit finite witnesses at $N = 36$ and $N = 48$

Three explicit four-regular, bipartite, congestion-free graph-particle states govern the ground-state competition:

1. **Separated shared-saddle ($A$).** A connected bipartite four-regular graph on $N = 36$ vertices with two occupied vertices at graph distance $d_{12} = 4$, ten edges of curvature $+1/4$, and six edges of curvature $-1/4$, yielding exact invariants
   $$(K_2, S_+, \Phi_R, \Phi_{R_{\mathrm{nbr}}})_A = \left(1,\; \frac{5}{2},\; 2,\; \frac{1}{4}\right).$$
2. **Localized adjacent dimer ($B$).** A connected bipartite four-regular graph on $N = 36$ vertices with two adjacent occupied vertices ($d_{12} = 1$), ten edges of curvature $+1/4$, and ten edges of curvature $-1/4$ (zero total curvature $\sum_e \kappa(e) = 0$), yielding exact invariants
   $$(K_2, S_+, \Phi_R, \Phi_{R_{\mathrm{nbr}}})_B = \left(\frac{5}{4},\; \frac{5}{2},\; 2,\; \frac{1}{2}\right).$$
3. **Hypercube pinch-off ($C$).** The disjoint union $Q_4 \sqcup T_{N-16}$, where $Q_4$ is the 16-vertex four-dimensional hypercube and $T_{N-16}$ is an exact Ricci-flat bipartite square-lattice torus—specifically $T_{20} = \mathbb{Z}^2 / \langle(4, 2), (-2, 4)\rangle$ at $N = 36$ and $T_{32} = \mathbb{Z}^2 / \langle(4, 4), (-4, 4)\rangle$ at $N = 48$. Every edge of $Q_4$ has $\kappa = +1/4$, so every vertex of $Q_4$ satisfies $R_v = 1$ and $\bar{R}_v^{\mathrm{nbr}} = 1$, while every edge of $T_{N-16}$ has $\kappa = 0$. Placing both particles anywhere in $Q_4$ (at any distance $d_{12} \in \{1, 2, 3, 4\}$) gives
   $$(K_2, S_+, \Phi_R, \Phi_{R_{\mathrm{nbr}}})_C = \bigl(2,\; 8,\; 2,\; 2\bigr).$$

## 3. Three-point convexity obstruction under pure quadratic curvature

**Theorem 1 (Convexity Obstruction).** *When $\alpha_+ = 0$, for every $\gamma > 0$ and every $(B, t) \in \mathbb{R}^2$,*
$$\frac{6}{7} E(A; \gamma, 0, B, t) + \frac{1}{7} E(C; \gamma, 0, B, t) = E(B; \gamma, 0, B, t) - \frac{3}{28}\gamma < E(B; \gamma, 0, B, t).$$
*In particular, $\min\bigl(E(A; \gamma, 0, B, t),\, E(C; \gamma, 0, B, t)\bigr) < E(B; \gamma, 0, B, t)$ unconditionally. No linear combination of $R_v$ and $\bar{R}_v^{\mathrm{nbr}}$ makes the localized adjacent dimer $B$ strictly lower in energy than both the separated shared-saddle $A$ and the four-dimensional hypercube pinch-off $C$.*

**Proof.** Evaluating the convex combination with weights $6/7$ and $1/7$ on the witness invariants gives
$$\frac{6}{7}(1) + \frac{1}{7}(2) = \frac{8}{7} = \frac{5}{4} - \frac{3}{28}, \qquad \frac{6}{7}(2) + \frac{1}{7}(2) = 2, \qquad \frac{6}{7}\!\left(\frac{1}{4}\right) + \frac{1}{7}(2) = \frac{6 + 8}{28} = \frac{1}{2}.$$
Because $E(\cdot; \gamma, 0, B, t)$ is affine in $(K_2, \Phi_R, \Phi_{R_{\mathrm{nbr}}})$, the matter-coupling terms cancel identically for all $B$ and $t$, leaving $-\frac{3}{28}\gamma < 0$. A strict convex combination of two real numbers cannot be strictly smaller than a third unless at least one of the two is strictly smaller. $\square$

**Remark.** Geometrically, the obstruction reflects the sharp mismatch between localized two-dimensional curvature dimples (whose positive and negative curvature shells balance to near-zero net curvature) and the positively curved four-dimensional hypercube $Q_4$ (whose 32 edges are uniformly positive, generating four times the neighbor-averaged curvature of $B$ at only $8/5$ the quadratic cost).

## 4. Positive-curvature stabilization

We now restore the strictly local radius-at-most-three positive-curvature stiffness $\alpha_+ S_+(G) = \alpha_+ \sum_{e \in E} \max(0, \kappa(e))$.

**Proposition 2 (Vacuum Stability).** *For all $\gamma > 0$, $\alpha_+ \ge 0$, and $\kappa \in \mathbb{R}$, the per-edge gravitational energy $f(\kappa) := \gamma \kappa^2 + \alpha_+ \max(0, \kappa)$ satisfies $f(\kappa) \ge 0$, with $f(\kappa) = 0$ if and only if $\kappa = 0$.*

**Proof.** Both summands are nonnegative because $\gamma > 0$, $\kappa^2 \ge 0$, $\alpha_+ \ge 0$, and $\max(0, \kappa) \ge 0$. If $\kappa \ne 0$, then $\gamma \kappa^2 > 0$ and hence $f(\kappa) > 0$; conversely $f(0) = 0$. $\square$

**Theorem 3 (Stabilization Window).** *For all $\gamma > 0$, $\alpha_+ \ge 0$, and $(B, t) \in \mathbb{R}^2$:*
1. *The dimer-to-saddle gap is independent of $\alpha_+$:*
   $$E(A) - E(B) = \frac{1}{4}(B t - \gamma).$$
2. *The hypercube-to-dimer gap increases linearly with $\alpha_+$:*
   $$E(C) - E(B) = \frac{3}{4}\gamma + \frac{11}{2}\alpha_+ - \frac{3}{2} B t.$$
3. *Whenever $\alpha_+ > \frac{3}{22}\gamma$ and $\gamma < B t < \frac{1}{2}\gamma + \frac{11}{3}\alpha_+$, the localized adjacent dimer strictly beats both competing states: $E(B) < E(A)$ and $E(B) < E(C)$.*
4. *At the explicit rational point $(\gamma, \alpha_+, B, t) = (5, 3, 16, 2/3)$,*
   $$E(B) = -\frac{9}{4} < E(A) = -\frac{5}{6} < 0 = E_{\mathrm{vac}} < +2 = E(C),$$
   *so the localized adjacent dimer lies strictly below both the flat vacuum and the separated shared-saddle while the four-dimensional hypercube pinch-off lies strictly above the flat vacuum.*

**Proof.** Parts 1 and 2 follow by subtracting the affine energy expressions using $S_+(A) = S_+(B) = 5/2$ and $S_+(C) - S_+(B) = 8 - 5/2 = 11/2$. Part 3 follows immediately from positivity of the two right-hand sides; the interval is nonempty precisely when $\gamma < \frac{1}{2}\gamma + \frac{11}{3}\alpha_+$, i.e. $\alpha_+ > \frac{3}{22}\gamma$. Part 4 is direct rational evaluation: $E(B) = 25/4 + 15/2 - 16 = -9/4$, $E(A) = 5 + 15/2 - 40/3 = -5/6$, and $E(C) = 10 + 24 - 32 = 2$. $\square$

**Scope.** Theorem 1 and Theorem 3 are exact finite-witness ground-state statements on four-regular bipartite congestion-free graphs. Proposition 2 guarantees exact zero-particle vacuum stability across all finite simple graphs. Finite-temperature equilibrium dominance, connectivity, bulk flatness, and dynamic back-reaction over the full state space are evaluated separately by strictly local constant-temperature replica-exchange Monte Carlo with exact $O(N)$ bulk cancellation.

## 5. Formal verification

All seven core rational identities and inequalities—the convexity identity, the unconditional no-go disjunction, per-edge vacuum stability, both exact gap formulas, the open stabilization window, and the exact rational witness at $(5, 3, 16, 2/3)$—are machine-verified in Lean 4.37.1 in the self-contained module **Q4PinchOffNoGo** (sharing definitions via **Q4PinchOffDefs** and matched against the frozen challenge specification **Q4PinchOffChallenge**). Independent axiom auditing confirms zero unproven obligations and dependence solely on the standard axioms `[propext, Classical.choice, Quot.sound]`.

## References

[1] Y. Ollivier. *Ricci curvature of Markov chains on metric spaces*. Journal of Functional Analysis, 256(3):810–864, 2009.

[2] A. Safronov. *Discrete Einstein–Hilbert Back-Reaction and Local Curvature Bounds on Finite Graphs*, Paper X, 2026.

[3] A. Safronov. *Magnetization Bias in Replica Exchange on Finite Graphs*, Paper XII, 2026.
