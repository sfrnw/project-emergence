# Theorem 27 — Three-Point Convexity Obstruction to Linear 1-Ball Curvature Coupling and Positive-Curvature Einstein–Hilbert Stabilization

**Author**: Aleksandr Safronov, in collaboration with AI  
**Date**: 2026-12-29  
**Machine-Checked Lean 4 Companion**: [`mathematics/lean/EmergenceProofs/Q4PinchOffNoGo.lean`](../lean/EmergenceProofs/Q4PinchOffNoGo.lean) (judged by `lake comparator --config comparator_q4.json` against frozen [`Q4PinchOffChallenge.lean`](../lean/EmergenceProofs/Q4PinchOffChallenge.lean); `0` `sorry`, permitted axioms `[propext, Quot.sound, Classical.choice]` only)

---

## 1. Setup & Definitions

Let $G = (V, E)$ be a finite simple graph with vertex degrees $d_v$, half-lazy Ollivier–Ricci edge curvature $\kappa(e) := \kappa_{\mathrm{OR}}^{(1/2)}(e)$, vertex scalar curvature $R_v(G) := \sum_{w \in N_G(v)} \kappa(v, w)$, and normalized 1-ball curvature field
$$\bar{R}_v^{(t)}(G) := (1 - t) R_v(G) + t \cdot \frac{1}{d_v} \sum_{w \in N_G(v)} R_w(G), \qquad t \in [0, 1],$$
(with the neighbor average set to $0$ if $d_v = 0$). For a two-particle configuration $\phi \in \{0, 1\}^V$ with $\sum_v \phi_v = 2$ and bipartite spin configuration $S \in \{-1, +1\}^V$ on a 4-regular bipartite zero-frustration zero-congestion graph, the energy relative to the Ricci-flat bipartite 4-regular torus vacuum ($\kappa \equiv 0$, $E_{\mathrm{vac}} = 0$) under the stabilized discrete Einstein–Hilbert Hamiltonian with positive-curvature stiffness $\alpha_+ \ge 0$ is
$$E(G, \phi; \gamma, \alpha_+, B, t) = \gamma K_2(G) + \alpha_+ S_+(G) - B \bigl((1 - t)\Phi_R(G, \phi) + t\,\Phi_{R_{\mathrm{nbr}}}(G, \phi)\bigr),$$
where
$$K_2(G) := \sum_{e \in E} \kappa(e)^2, \qquad S_+(G) := \sum_{e \in E} \max\bigl(0, \kappa(e)\bigr), \qquad \Phi_R := \sum_v \phi_v R_v, \qquad \Phi_{R_{\mathrm{nbr}}} := \sum_v \phi_v \frac{1}{d_v}\sum_{w \in N_G(v)} R_w.$$

---

## 2. Explicit Exact Rational Witnesses ($N = 36$ and $N = 48$)

We exhibit three explicit 4-regular, bipartite, zero-frustration, zero-congestion ($c(u, v) \le 2$ for every non-edge) graph-particle states at $N = 36$ (and identically with $Q_4 \sqcup T_{32}$ at $N = 48$):

| Witness | Description | $N$ | $d_{12}$ | $K_2$ | $\sum_e \kappa(e)$ | $S_+ = \sum_e \kappa_+$ | $\Phi_R$ | $\Phi_{R_{\mathrm{nbr}}}$ |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **$A$** (`c/3`) | Connected bipartite shared-saddle (`EXP-062c`, `N=36`, seed 3) | 36 | 4 | $1$ | $+1$ | $5/2$ | $2$ | $1/4$ |
| **$B$** (`b/0`) | Connected bipartite localized dimer (`EXP-062b`, `N=36`, seed 0) | 36 | 1 | $5/4$ | $0$ | $5/2$ | $2$ | $1/2$ |
| **$C$** ($Q_4 \sqcup T_{N-16}$) | 4D hypercube $Q_4$ disjoint union Ricci-flat torus $T_{20}$ ($N=36$) or $T_{32}$ ($N=48$), both particles in $Q_4$ | 36, 48 | any $\in \{1,2,3,4\}$ | $2$ | $+8$ | $8$ | $2$ | $2$ |

Here $T_{20} := \mathbb{Z}^2 / \langle (4, 2), (-2, 4)\rangle$ and $T_{32} := \mathbb{Z}^2 / \langle (4, 4), (-4, 4)\rangle$ are exact 4-regular bipartite Ricci-flat square-lattice tori ($K_2 = 0$, zero congestion, all shortest non-contractible cycles of even length $\ge 6$), while the 4-cube $Q_4$ has 16 vertices, 32 edges, zero congestion, and exact half-lazy curvature $\kappa(e) = +1/4$ on every edge, yielding $R_v = +1$ and $\bar{R}_v^{\mathrm{nbr}} = +1$ identically at every vertex of $Q_4$.

---

## 3. Theorem 27 (Exact Statement & Proof)

### Part 1 — Three-Point Convexity Obstruction ($\alpha_+ = 0$)
**Statement.** Under pure quadratic curvature ($\alpha_+ = 0$), for every $\gamma > 0$ and every $(B, t) \in \mathbb{R}^2$:
$$\frac{6}{7} E(A; \gamma, 0, B, t) + \frac{1}{7} E(C; \gamma, 0, B, t) = E(B; \gamma, 0, B, t) - \frac{3}{28}\gamma < E(B; \gamma, 0, B, t).$$
Consequently,
$$\min\!\bigl(E(A; \gamma, 0, B, t),\; E(C; \gamma, 0, B, t)\bigr) < E(B; \gamma, 0, B, t).$$
No linear combination of point scalar curvature $R_v$ and 1-ball neighbor-averaged curvature $\bar{R}_v^{\mathrm{nbr}}$ can make the localized bipartite dimer $B$ strictly lower in energy than both the $d_{12} = 4$ shared-saddle $A$ and the disconnected 4D hypercube pinch-off $C$.

**Proof.** Direct substitution of the witness invariants gives
$$\frac{6}{7}(1) + \frac{1}{7}(2) = \frac{8}{7} = \frac{5}{4} - \frac{3}{28}, \qquad \frac{6}{7}(2) + \frac{1}{7}(2) = 2, \qquad \frac{6}{7}\!\left(\frac{1}{4}\right) + \frac{1}{7}(2) = \frac{6 + 8}{28} = \frac{1}{2}.$$
Because $E$ is affine in $(K_2, \Phi_R, \Phi_{R_{\mathrm{nbr}}})$, the $\Phi_R$ and $\Phi_{R_{\mathrm{nbr}}}$ contributions cancel identically for all $(B, t) \in \mathbb{R}^2$, leaving $\frac{6}{7}E(A) + \frac{1}{7}E(C) - E(B) = -\frac{3}{28}\gamma < 0$. Since a convex combination of $E(A)$ and $E(C)$ is strictly less than $E(B)$, at least one of $E(A), E(C)$ is strictly less than $E(B)$. $\square$

### Part 2 — Positive-Curvature Stabilization ($\alpha_+ > 0$)
**Statement.** Add the strictly local radius-$\le 3$ positive-curvature stiffness $+\alpha_+ \sum_{e \in E} \max(0, \kappa(e))$.
1. **Unconditional Flat-Vacuum Stability ($M = 0$):** For all $\gamma > 0$ and $\alpha_+ \ge 0$, every edge satisfies $\gamma \kappa(e)^2 + \alpha_+ \max(0, \kappa(e)) \ge 0$ with equality if and only if $\kappa(e) = 0$. Thus Ricci-flat surfaces remain exact unique $M = 0$ ground states.
2. **$\alpha_+$-Invariant Dimer-vs.-Saddle Gap:** Because $S_+(A) = S_+(B) = \frac{5}{2}$,
   $$E(A) - E(B) = \frac{1}{4}(B t - \gamma),$$
   so $E(B) < E(A)$ if and only if $B t > \gamma$.
3. **Linear Suppression of Hypercube Pinch-Off:** Because $S_+(C) - S_+(B) = 8 - \frac{5}{2} = \frac{11}{2}$,
   $$E(C) - E(B) = \frac{3}{4}\gamma + \frac{11}{2}\alpha_+ - \frac{3}{2} B t,$$
   so $E(B) < E(C)$ if and only if $B t < \frac{1}{2}\gamma + \frac{11}{3}\alpha_+$.
4. **Exact Open Stabilization Window:** Whenever $\alpha_+ > \frac{3}{22}\gamma$, the open interval
   $$\gamma < B t < \frac{1}{2}\gamma + \frac{11}{3}\alpha_+$$
   is nonempty, and every $(B, t)$ inside it satisfies $E(B) < \min(E(A), E(C))$. In particular, at the frozen `EXP-062d` parameters $(\gamma, \alpha_+, B, t) = (5, 3, 16, 2/3)$:
   $$E(B) = -\frac{9}{4} = -2.25 < E(A) = -\frac{5}{6} \approx -0.833 < 0 = E_{\mathrm{vac}} < +2 = E(C),$$
   simultaneously binding the localized bipartite dimer strictly below both the flat vacuum and the $d_{12} = 4$ shared-saddle while pushing the $Q_4$ hypercube pinch-off strictly above the flat vacuum. $\square$

### Scope & Limitations
This theorem is a sharp finite-witness ground-state theorem on 4-regular bipartite congestion-free graphs. Part 1 proves a global ground-state obstruction at $\alpha_+ = 0$ over all 4-regular bipartite graphs of size $N \in \{36, 48\}$ (and every $N = 16 + N_T$ admitting a Ricci-flat bipartite torus $T_{N_T}$). Part 2 proves that $\alpha_+ > \frac{3}{22}\gamma$ eliminates both the $A$ and $C$ obstructions simultaneously while preserving exact flat-vacuum stability; it does not by itself rule out all other finite-temperature or non-bipartite configurations, which are tested dynamically in `EXP-062d`.
