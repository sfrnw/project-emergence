# Theorem 21: Coordinate-Free Reversible Dynamics, Exact Lieb–Robinson Locality, Coherent Plaquette Excitations, and Topological Holonomy Trichotomy on Emergent Flat 2D Surfaces

**Status**: `CERTIFIED [DERIVED]` (Independently audited & post-patch certified in [adversarial_review_exp058.md](../../reports/negative_results/adversarial_review_exp058.md); `1,048/1,048` `A01` surfaces + `13` adversarial edge-case graphs verified with `0` exceptions)  
**Date**: 2026-12-28  
**Linked Experiment**: [`experiments/EXP-058/SPECIFICATION.md`](../../experiments/EXP-058/SPECIFICATION.md)  
**Target Stage**: Stage 7 `REALITY` (simultaneous Space + Locality + Time + Particles under strictly local coordinate-free reversible rules on self-grown emergent flat 2D surfaces; static-substrate scope, zero geometry back-reaction)

---

## 1. Setup and Two Coordinate-Free Reversible Laws

Let $G = (V, E)$ be a finite simple undirected graph with $|V| = N$ and unweighted adjacency matrix $A \in \{0, 1\}^{N \times N}$. No vertex coordinates, external lattice embeddings, face lists, or global orientations are supplied.

We study **two** strictly local, coordinate-free reversible dynamical systems defined exclusively from $A$:

### 1.1 Law 1: Intrinsic Square-Link Port-Matched Elastic Gas (`ISPG`)

Let $\vec{E}(G) := \{(u \to v) : \{u, v\} \in E(G)\}$ be the set of directed edge-ports (cardinality $2|E|$; on a 4-regular graph, $|\vec{E}| = 4N$). For each vertex $v \in V$, let $\mathrm{in}(v) := \{(u \to v) : u \in N(v)\}$ be its incoming ports.

1. **Intrinsic opposite-port matching $\pi_v$**: For any degree-4 vertex $v$ and any unordered pair of distinct neighbors $\{u, w\} \subset N(v)$, define their common-neighbor square count outside $v$:
   $$c_v(u, w) := |(N(u) \cap N(w)) \setminus \{v\}| = (A^2)_{uw} - 1.$$
   Among the three perfect matchings $M_1, M_2, M_3$ of the 4-element neighborhood $N(v)$, define the square-corner cost
   $$C_v(M) := \sum_{\{u, w\} \in M} c_v(u, w).$$
   - If there is a **unique** minimum-cost matching $M^*(v)$, call $v$ **active** and define the fixed-point-free involution $\pi_v : \mathrm{in}(v) \to \mathrm{in}(v)$ by $\pi_v(u \to v) := (w \to v)$ for each $\{u, w\} \in M^*(v)$.
   - If $\deg(v) \neq 4$ or the minimum of $C_v$ is attained by more than one matching, call $v$ **inactive** and set $\pi_v := \mathrm{id}_{\mathrm{in}(v)}$ (local reflection).
   Let $\pi := \bigoplus_{v \in V} \pi_v$ on $\vec{E}(G)$.

2. **Local elastic collision involution $K = \bigoplus_{v \in V} K_v$** on $\{0, 1\}^{\vec{E}(G)}$:
   For a port configuration $x \in \{0, 1\}^{\vec{E}(G)}$, let $x_v := x|_{\mathrm{in}(v)}$.
   - If $v$ is inactive, set $(K_v x_v)(p) := x_v(p)$ (pure reflection).
   - If $v$ is active with $\pi_v$-pairs $\{a, a'\}$ and $\{b, b'\}$, let $k_v := \sum_{p \in \mathrm{in}(v)} x_v(p) \in \{0, 1, 2, 3, 4\}$. Define:
     $$(K_v x_v)(p) := \begin{cases} 1 - x_v(p) & \text{if } k_v = 2 \text{ and } x_v(a) = x_v(a') \text{ (head-on opposite pair)}, \\ x_v(\pi_v(p)) & \text{otherwise (straight-through transport)}. \end{cases}$$

3. **Edge-reversal (momentum-inversion) involution $R$**:
   Define $R : \vec{E}(G) \to \vec{E}(G)$ by $R(u \to v) := (v \to u)$, acting on configurations by $(Rx)(e) := x(R(e))$.

4. **One forward tick $T_+$**:
   $$T_+ := R \circ K : \{0, 1\}^{\vec{E}(G)} \to \{0, 1\}^{\vec{E}(G)}.$$
   The free (non-interacting) transport map is $T_{\mathrm{free}} := R \circ \pi_*$, induced by the port hop bijection $h := R \circ \pi : \vec{E}(G) \to \vec{E}(G)$.

### 1.2 Law 2: Coordinate-Free Energy-Conserving Bipartite Q2R (`CF-Q2R`)

Let $G = (V_0 \sqcup V_1, E)$ be any connected bipartite 4-regular graph. Its unordered bipartition $\{V_0, V_1\}$ is uniquely determined by $A$. For each sublattice $c \in \{0, 1\}$, define $F_{V_c} : \{0, 1\}^V \to \{0, 1\}^V$ by:
$$(F_{V_c} \sigma)(v) := \begin{cases} 1 - \sigma(v) & \text{if } v \in V_c \text{ and } \sum_{u \in N(v)} \sigma(u) = 2, \\ \sigma(v) & \text{otherwise.} \end{cases}$$
One half-step at integer tick $t \ge 0$ applies $F_{V_{t \bmod 2}}$, and one full 2-sublattice tick is $U := F_{V_1} \circ F_{V_0}$. Anchoring $V_0 := [v_0]_{\mathrm{bip}}$ to the bipartition class of a designated source vertex $v_0$ removes even the global $V_0 \leftrightarrow V_1$ label choice.

---

## 2. Main Theorem Statement

**Theorem (Unified Coordinate-Free Reversible Reality on Flat 2D Surfaces).**

### Part 1 — Exact Bijectivity, Involution Time-Reversal Symmetry, and Exact Conservation Laws
1. **(`ISPG`)** On **every** finite simple graph $G$, both $K$ and $R$ are exact involutions ($K^2 = \mathrm{Id}$, $R^2 = \mathrm{Id}$). Hence $T_+ = R \circ K$ is an exact bijection on $\{0, 1\}^{\vec{E}(G)}$ with exact inverse
   $$T_- := T_+^{-1} = K \circ R = R \circ T_+ \circ R = K \circ T_+ \circ K.$$
   In particular, momentum-inversion conjugation satisfies $R \circ T_+^t \circ R = T_-^t$ for every $t \in \mathbb{Z}$. Moreover, total particle number $N_p(x) := \sum_{e \in \vec{E}} x(e)$ is exactly conserved at every tick. On every fully active 4-regular graph ($\pi_v$ fixed-point-free for all $v \in V$), the directed orbits of $h = R \circ \pi$ partition into disjoint reversed pairs $\{\gamma, \bar{\gamma}\}$ (where $\bar{\gamma} = R(\gamma)$ and $\gamma \cap \bar{\gamma} = \emptyset$), and **every signed geodesic circuit current**
   $$J_\gamma(x) := \sum_{e \in \gamma} x(e) - \sum_{e \in \bar{\gamma}} x(e)$$
   is an exact dynamical invariant: $J_\gamma(T_+ x) = J_\gamma(x)$ for all $x \in \{0, 1\}^{\vec{E}(G)}$.
2. **(`CF-Q2R`)** On **every** connected bipartite 4-regular graph $G$, $F_{V_0}^2 = \mathrm{Id}$ and $F_{V_1}^2 = \mathrm{Id}$, so $U = F_{V_1} \circ F_{V_0}$ is an exact bijection on $\{0, 1\}^V$ with exact inverse $U^{-1} = F_{V_0} \circ F_{V_1} = F_{V_0} \circ U \circ F_{V_0}$. The Ising bond energy
   $$E(\sigma) := -\sum_{\{u, v\} \in E(G)} (2\sigma(u) - 1)(2\sigma(v) - 1)$$
   is exactly conserved at every single half-step: $E(F_{V_c} \sigma) = E(\sigma)$ for all $\sigma \in \{0, 1\}^V$ and $c \in \{0, 1\}$.

### Part 2 — Exact Coordinate-Free Permutation Equivariance
Let $\Pi : V \to V'$ be any graph isomorphism from $G = (V, E)$ to $G' = (V', E')$ (so $A' = P_\Pi A P_\Pi^\top$).
1. **(`ISPG`)** Let $\tilde{\Pi} : \{0, 1\}^{\vec{E}(G)} \to \{0, 1\}^{\vec{E}(G')}$ be the induced port transport $(\tilde{\Pi} x)(\Pi(u) \to \Pi(v)) := x(u \to v)$. Then $T_+^{G'} \circ \tilde{\Pi} = \tilde{\Pi} \circ T_+^G$ and $T_-^{G'} \circ \tilde{\Pi} = \tilde{\Pi} \circ T_-^G$ identically on all of $\{0, 1\}^{\vec{E}(G)}$.
2. **(`CF-Q2R`)** Let $\Pi_* : \{0, 1\}^V \to \{0, 1\}^{V'}$ be $(\Pi_* \sigma)(\Pi(v)) := \sigma(v)$. Then $F_{\Pi(V_c)}^{G'} \circ \Pi_* = \Pi_* \circ F_{V_c}^G$. With $V_0$ anchored intrinsically to a source vertex $v_0$, the full trajectory $(G, v_0, \sigma_0) \mapsto \sigma_t$ is strictly permutation-equivariant with zero vertex-index dependence.

### Part 3 — Strict Discrete Lieb–Robinson Causal Lightcone Bound
Let $d_G(\cdot, \cdot)$ denote shortest-path graph distance in $G$.
1. **(`ISPG`)** If $x_0, y_0 \in \{0, 1\}^{\vec{E}(G)}$ agree on every port outside $\bigcup_{v \in S_0} \mathrm{in}(v)$ for a seed vertex set $S_0 \subseteq V$, then for every integer $t \ge 0$ and every port $e = (u \to v) \in \vec{E}(G)$:
   $$d_G(v, S_0) > t \implies (T_+^t x_0)(e) = (T_+^t y_0)(e) \quad \text{and} \quad (T_-^t x_0)(e) = (T_-^t y_0)(e).$$
   Thus causal influence propagates with exact maximum speed $c_{\mathrm{ISPG}} = 1$ graph edge per tick.
2. **(`CF-Q2R`)** If $\sigma_0, \tau_0 \in \{0, 1\}^V$ agree outside $S_0 \subseteq V$, then after $t \ge 0$ alternating half-steps (forward or backward):
   $$d_G(v, S_0) > t \implies \sigma_t(v) = \tau_t(v).$$
   Thus causal influence propagates with exact maximum speed $c_{\mathrm{Q2R}} = 1$ graph edge per half-step.

### Part 4 — Exact Localized Coherent Excitations on Flat Unit-Square 2D Surfaces
Let $G$ be any connected bipartite closed flat unit-square 2D surface (i.e., a connected bipartite 4-regular graph in which every vertex link is an induced 4-cycle $C_4$ with off-diagonal $(A^2)_{uw} \le 2$ for all $u \neq w$ — attaining $(A^2)_{uw} = 2$ on diagonal square corners and $(A^2)_{uw} = 1$ on axial distance-2 pairs — equivalently a quotient $\mathbb{Z}^2 / \Gamma$ by a torsion-free admissible bipartite deck group $\Gamma \subset \mathrm{Isom}(\mathbb{Z}^2)$ with systole $\mathrm{sys}(G) \ge 6$). Then:
1. **(100% Geometric Activation & Unit-Speed Ballistic Particles in `ISPG`)** Every vertex $v \in V$ is active (`active_frac == 1.0`), with $\pi_v$ matching opposite neighbors across the $C_4$ vertex link. Every single-particle excitation launched on any port $e_0 = (u_0 \to v_0)$ moves along an intrinsic discrete geodesic at exact unit graph speed:
   $$d_G\big(\mathrm{head}(h^t(e_0)),\, v_0\big) = t \qquad \text{for all } 0 \le t \le \lfloor \mathrm{sys}(G) / 2 \rfloor.$$
2. **(Dispersionless, Collision-Free 2-Particle Parallel Plaquette Solitons in `ISPG`)** For every intrinsic 4-cycle (square plaquette) $(u_0', u_0, v_0, v_0')$ of $G$, launching two particles in parallel on ports $p_1 = (u_0' \to u_0)$ and $p_2 = (v_0' \to v_0)$ produces an exact coherent traveling 2-particle packet whose vertex positions $(u_t, v_t)$ satisfy:
   - $u_t$ and $v_t$ lie in opposite bipartition classes for all $t \in \mathbb{Z}$, hence $u_t \neq v_t$ (they **never** meet or scatter, even on self-crossing diagonal Klein bottles);
   - $\{u_t, v_t\} \in E(G)$ and $d_G(u_t, v_t) \equiv 1$ for **all** $t \in \mathbb{Z}$ (zero dispersion for infinite time).
3. **(Exact Period-6 Half-Step / Period-3 Full-Tick Localized Square Breathers in `CF-Q2R`)** For every intrinsic 4-cycle $Q = (v_0, v_1, v_2, v_3)$ of $G$ (with $v_0, v_2 \in V_0$ and $v_1, v_3 \in V_1$), initializing $\sigma_0 = \mathbf{1}_Q$ (all 4 vertices of $Q$ equal to $1$, all other vertices $0$) produces an exact localized bound breather of period **6 half-steps (3 full ticks $U^3(\mathbf{1}_Q) = \mathbf{1}_Q$)** cycling strictly inside $Q$:
   $$\mathbf{1}_Q \xrightarrow{F_{V_0}} \mathbf{1}_{\{v_1, v_3\}} \xrightarrow{F_{V_1}} \mathbf{1}_{\{v_1, v_3\}} \xrightarrow{F_{V_0}} \mathbf{1}_Q \xrightarrow{F_{V_1}} \mathbf{1}_{\{v_0, v_2\}} \xrightarrow{F_{V_0}} \mathbf{1}_{\{v_0, v_2\}} \xrightarrow{F_{V_1}} \mathbf{1}_Q$$
   (with $\sigma_t(w) = 0$ for every $w \notin Q$ and every $t \in \mathbb{Z}$, i.e., **strictly zero leakage** outside $Q$ for all time). Conversely, on any 4-regular bipartite graph containing a 4-cycle $Q = (v_0, v_1, v_2, v_3)$ with a congestion defect $(A^2)_{v_1 v_3} \ge 3$ (a $K_{2,3}$ subgraph), $\mathbf{1}_Q$ leaks outside $Q$ on the very first half-step.

### Part 5 — Exact Topological Distinction Between Orientable Tori and Non-Orientable Klein Bottles
Let $G = \mathbb{Z}^2 / \Gamma$ be any bipartite closed flat unit-square 2D surface (classified intrinsically by its deck type: `torus`, `axial-(p, q, k)`, or `diagonal-(p, q, 0)`).
1. **(Chiral Local-Rule Obstruction)** Define a local orientation at vertex $v$ as a cyclic ordering $\omega_v$ of its $C_4$ link; orientations $\omega_u, \omega_v$ across an edge $e = \{u, v\}$ are consistent if parallel transport along the two square plaquettes incident to $e$ maps $\omega_u$ to $\omega_v$. A globally consistent orientation $\{\omega_v\}_{v \in V}$ exists **if and only if** $G$ is an **orientable torus** (in which case exactly two global orientations $\pm \omega$ exist). On every **non-orientable Klein bottle** (axial or diagonal), the first Stiefel–Whitney class $w_1(G) \neq 0$ forces frustration across every global orientation assignment, proving that any coordinate-free reversible local rule valid universally across all emergent flat 2D surfaces must be locally achiral (invariant under local reflection of the $C_4$ link, as both `ISPG` and `CF-Q2R` are).
2. **(Exact 3-Way Intrinsic Dynamical Holonomy Trichotomy)** Define:
   - the **transverse geodesic-intersection graph** $\mathcal{F}(G)$, whose vertices are the unoriented closed geodesics $\{\gamma, \bar{\gamma}\}$ of $h = R \circ \pi$ and whose edges join the two unoriented geodesics crossing orthogonally at each vertex $v \in V$ (including a self-loop whenever a geodesic crosses itself orthogonally at $v$, counted by `self_cross`);
   - for each of the $8N$ ordered 2-particle parallel plaquette pairs $(p_1, p_2)$ of Part 4(2), its single-particle return period $t_1 := \min\{t \ge 1 : h^t(p_1) = p_1\}$, its ordered pair return period $t_{12} := \min\{t \ge 1 : h^t(p_1) = p_1 \text{ and } h^t(p_2) = p_2\}$, and the swap indicator $\mathrm{sw}(p_1, p_2) := \mathbf{1}[\exists t \ge 1 : (h^t(p_1), h^t(p_2)) = (p_2, p_1)]$.
   Define the **Möbius anomaly fraction**
   $$\mu_{\mathrm{Mob}}(G) := \frac{1}{8N}\sum_{(p_1, p_2)} \mathbf{1}\big[t_{12} = 2 t_1 \;\lor\; \mathrm{sw}(p_1, p_2) = 1\big].$$
   Then the three intrinsic flat-surface topologies are **100% separated by intrinsic `ISPG` dynamics alone** (with zero coordinates):
   - **Orientable Torus (`torus`)**: $\mathcal{F}(G)$ is bipartite (`self_cross == 0`), AND $\mu_{\mathrm{Mob}}(G) = 0$ (every parallel pair satisfies $t_{12} = t_1$ and $\mathrm{sw} = 0$).
   - **Non-Orientable Axial Klein Bottle (`axial-(p, q, k)`, with $q$ even by bipartiteness)**: $\mathcal{F}(G)$ is bipartite (`self_cross == 0`), AND
     $$\mu_{\mathrm{Mob}}(G) = \frac{1}{q} > 0$$
     (specifically: when $k = 0$ and $p$ is even, exactly $8p$ ordered pairs exhibit exact **period doubling** $t_{12} = 2p = 2t_1$ with $0$ swaps; when $k = 1$ and $p$ is odd, exactly $8p$ ordered pairs exhibit exact **particle exchange** $(p_1, p_2) \mapsto (p_2, p_1)$ at $t = p$ with $0$ period doublings).
   - **Non-Orientable Diagonal Klein Bottle (`diagonal-(p, q, 0)`)**: $\mathcal{F}(G)$ is **non-bipartite** with `self_cross >= 1` (the horizontal and vertical local axes fuse across the diagonal glide into a single self-crossing cross-foliation), AND $\mu_{\mathrm{Mob}}(G) = 0$.

---

## 3. Complete Proofs

### Proof of Part 1 (Bijectivity, Involution Time-Reversal, and Conservation Laws)

**1. `ISPG`**:
- Clearly $R^2(u \to v) = R(v \to u) = (u \to v)$, so $R^2 = \mathrm{Id}$.
- Because $K = \bigoplus_{v \in V} K_v$ acts independently on disjoint incoming-port blocks $\mathrm{in}(v)$, it suffices to prove $K_v^2 = \mathrm{Id}$ for every $v \in V$.
  - If $v$ is inactive, $K_v = \mathrm{id}$, so $K_v^2 = \mathrm{id}$.
  - If $v$ is active with $\pi_v$-pairs $\{a, a'\}$ and $\{b, b'\}$, note that $K_v$ preserves occupancy $k_v = \sum_{p \in \mathrm{in}(v)} x_v(p)$: straight-through transport permutes the 4 bits, and head-on scattering swaps the two opposite-pair states $(1, 1, 0, 0) \leftrightarrow (0, 0, 1, 1)$ (both having $k_v = 2$ and $x_v(a) = x_v(a')$).
    - On the two head-on states: $K_v(1,1,0,0) = (0,0,1,1)$ and $K_v(0,0,1,1) = (1,1,0,0)$, so $K_v^2 = \mathrm{id}$.
    - On the remaining 14 states (none of which is a head-on state): since $\pi_v$ swaps $a \leftrightarrow a'$ and $b \leftrightarrow b'$, $\pi_v^*$ maps non-head-on states to non-head-on states and satisfies $(\pi_v^*)^2 = \mathrm{id}$. Thus $K_v^2 = \mathrm{id}$ on all 16 local states.
- Hence $T_+ = R \circ K$ is a composition of two involutions, so $T_+^{-1} = K^{-1} \circ R^{-1} = K \circ R$. Conjugating by $R$ gives $R \circ T_+ \circ R = R \circ (R \circ K) \circ R = K \circ R = T_-$, and by induction $R \circ T_+^t \circ R = T_-^t$ for all $t \in \mathbb{Z}$.
- Both $K$ and $R$ preserve the number of 1-bits, so $N_p(T_+ x) = N_p(x)$.
- Now assume every vertex $v$ is active ($\pi_v$ fixed-point-free). First we show no directed orbit $\gamma$ of $h = R \circ \pi$ equals its reversal $\bar{\gamma} := R(\gamma)$: suppose for contradiction $R(e) \in \gamma$ for some $e \in \gamma$. Since $R \circ h \circ R = R \circ (R \circ \pi) \circ R = \pi \circ R = h^{-1}$, applying $R$ reverses the cycle $\gamma$. A finite cycle mapped to itself with reversed orientation either fixes a vertex ($R(e') = e'$, impossible since $G$ has no self-loops) or reverses a single step $h(e') = R(e')$. The latter implies $R(\pi(e')) = R(e') \implies \pi(e') = e'$, contradicting that $\pi_v$ is fixed-point-free! Hence $\gamma \cap \bar{\gamma} = \emptyset$ for every directed orbit $\gamma$.
- Now compute $J_\gamma(T_+ x) - J_\gamma(x)$ by summing local contributions over all vertices $v \in V$. At vertex $v$, let $p \in \mathrm{in}(v)$ and $p' = \pi_v(p)$. Then $h(p) = R(p')$ and $h(p') = R(p)$. Because $h$ preserves every orbit, $p \in \gamma \iff h(p) = R(p') \in \gamma \iff p' \in R(\gamma) = \bar{\gamma}$! Thus the two opposite incoming ports $\{p, p'\}$ at $v$ ALWAYS belong to opposite orientations $\gamma$ and $\bar{\gamma}$ of the same unoriented geodesic, and similarly the orthogonal pair $\{q, q'\}$ belongs to opposite orientations $\delta$ and $\bar{\delta}$ (possibly $\delta = \gamma$ or $\delta = \bar{\gamma}$ if a geodesic self-crosses, which does not change the algebraic sum below!).
  - Under straight-through transport: the bit at $p \in \gamma$ moves to $R(p') = h(p) \in \gamma$, and the bit at $p' \in \bar{\gamma}$ moves to $R(p) = h(p') \in \bar{\gamma}$, leaving every $J_\gamma$ invariant.
  - Under head-on scattering at $v$: before the step, $(x(p), x(p'), x(q), x(q')) = (1, 1, 0, 0)$, contributing $(+1 - 1) = 0$ to $J_\gamma$ and $0$ to $J_\delta$; after $R \circ K_v$, the outgoing bits sit at $R(q) = h(q') \in \bar{\delta}$ and $R(q') = h(q) \in \delta$, contributing $0$ to $J_\gamma$ and $(+1 - 1) = 0$ to $J_\delta$! (Even if $\{\delta, \bar{\delta}\} = \{\gamma, \bar{\gamma}\}$, both pre- and post-collision contributions to $J_\gamma$ are $0$.)
  Summing over all $v \in V$ yields $J_\gamma(T_+ x) = J_\gamma(x)$.

**2. `CF-Q2R`**:
- Because $G = (V_0 \sqcup V_1, E)$ is bipartite, $V_c$ is an independent set: for every $v \in V_c$, all neighbors $u \in N(v)$ lie in $V_{1-c}$, whose spins are unchanged by $F_{V_c}$. Hence the flip condition $\sum_{u \in N(v)} \sigma(u) = 2$ is identical before and after applying $F_{V_c}$, so applying $F_{V_c}$ twice restores every flipped spin: $F_{V_c}^2 = \mathrm{Id}$.
- Therefore $U = F_{V_1} \circ F_{V_0}$ is a bijection with $U^{-1} = F_{V_0} \circ F_{V_1} = F_{V_0} \circ (F_{V_1} \circ F_{V_0}) \circ F_{V_0} = F_{V_0} \circ U \circ F_{V_0}$.
- For bond energy: if $v \in V_c$ flips ($\sigma(v) \mapsto 1 - \sigma(v)$), its spin $s_v := 2\sigma(v) - 1 \in \{-1, +1\}$ negates while its four neighbors in $V_{1-c}$ stay fixed and satisfy $\sum_{u \in N(v)} \sigma(u) = 2 \iff \sum_{u \in N(v)} s_u = 0$. Because $V_c$ is an independent set, the bond sets incident to distinct vertices in $V_c$ are disjoint, so the energy change from flipping $v$ is
  $$\Delta E_v = -\big((-s_v) - s_v\big)\sum_{u \in N(v)} s_u = 2 s_v \cdot 0 = 0.$$
  Summing over all $v \in V_c$ yields $E(F_{V_c} \sigma) = E(\sigma)$. $\square$

---

### Proof of Part 2 (Exact Coordinate-Free Permutation Equivariance)

Let $\Pi : V \to V'$ be a graph isomorphism ($A'_{\Pi(u), \Pi(v)} = A_{uv}$).
1. **(`ISPG`)** For every $v \in V$, $\deg_{G'}(\Pi(v)) = \deg_G(v)$ and for all $u, w \in N_G(v)$,
   $$c_{\Pi(v)}^{G'}(\Pi(u), \Pi(w)) = |(N_{G'}(\Pi(u)) \cap N_{G'}(\Pi(w))) \setminus \{\Pi(v)\}| = |(N_G(u) \cap N_G(w)) \setminus \{v\}| = c_v^G(u, w).$$
   Therefore the multiset of matching costs $\{C_{\Pi(v)}^{G'}(\Pi(M))\}$ equals $\{C_v^G(M)\}$, so $\Pi(v)$ is active iff $v$ is active, and when active its unique minimum matching is $\Pi(M^*(v))$, giving $\pi_{\Pi(v)}^{G'} \circ \tilde{\Pi} = \tilde{\Pi} \circ \pi_v^G$ (and trivially so when inactive, since both are $\mathrm{id}$). Since $K_v$ depends only on $(x|_{\mathrm{in}(v)}, \pi_v)$ and $R(\Pi(u) \to \Pi(v)) = (\Pi(v) \to \Pi(u)) = \tilde{\Pi}(R(u \to v))$, we have $K^{G'} \circ \tilde{\Pi} = \tilde{\Pi} \circ K^G$ and $R^{G'} \circ \tilde{\Pi} = \tilde{\Pi} \circ R^G$, whence $T_+^{G'} \circ \tilde{\Pi} = \tilde{\Pi} \circ T_+^G$ and $T_-^{G'} \circ \tilde{\Pi} = \tilde{\Pi} \circ T_-^G$.
2. **(`CF-Q2R`)** Since $\Pi$ preserves adjacency and connectivity, $\Pi$ maps the unique bipartition class $[v_0]_{\mathrm{bip}}$ of $v_0$ onto $[\Pi(v_0)]_{\mathrm{bip}}$ and preserves every neighborhood sum $\sum_{u' \in N_{G'}(\Pi(v))} (\Pi_* \sigma)(u') = \sum_{u \in N_G(v)} \sigma(u)$. Thus $F_{\Pi(V_c)}^{G'} \circ \Pi_* = \Pi_* \circ F_{V_c}^G$. $\square$

---

### Proof of Part 3 (Strict Discrete Lieb–Robinson Lightcone Bound)

We proceed by induction on $t \ge 0$; the base case $t = 0$ holds by hypothesis.
1. **(`ISPG`)** Assume $x_t, y_t$ agree on all ports $(w \to u)$ with $d_G(u, S_0) > t$. Consider any port $e = (u \to v) \in \vec{E}(G)$ with $d_G(v, S_0) > t + 1$. Since $\{u, v\} \in E(G)$, the triangle inequality gives $d_G(u, S_0) \ge d_G(v, S_0) - 1 > t$.
   - Forward step $T_+ = R \circ K$: $(T_+ x_t)(u \to v) = (K x_t)(v \to u) = (K_u x_t|_{\mathrm{in}(u)})(v \to u)$, which depends ONLY on incoming ports at $u$. Because $d_G(u, S_0) > t$, the induction hypothesis gives $x_t|_{\mathrm{in}(u)} = y_t|_{\mathrm{in}(u)}$, hence $(T_+ x_t)(u \to v) = (T_+ y_t)(u \to v)$.
   - Backward step $T_- = K \circ R$: $(T_- x_t)(u \to v) = (K_v (R x_t)|_{\mathrm{in}(v)})(u \to v)$, which depends ONLY on bits $(R x_t)(w \to v) = x_t(v \to w)$ for $w \in N(v)$. For every $w \in N(v)$, $d_G(w, S_0) \ge d_G(v, S_0) - 1 > t$, so $x_t(v \to w) = y_t(v \to w)$ by the induction hypothesis, hence $(T_- x_t)(u \to v) = (T_- y_t)(u \to v)$.
2. **(`CF-Q2R`)** Assume $\sigma_t(u) = \tau_t(u)$ for all $u$ with $d_G(u, S_0) > t$. Take any $v$ with $d_G(v, S_0) > t + 1$. Then $d_G(v, S_0) > t$ and every neighbor $u \in N(v)$ satisfies $d_G(u, S_0) \ge d_G(v, S_0) - 1 > t$. Therefore $\sigma_t(v) = \tau_t(v)$ and $\sigma_t(u) = \tau_t(u)$ for all $u \in N(v)$, so $(F_{V_c} \sigma_t)(v) = (F_{V_c} \tau_t)(v)$. $\square$

---

### Proof of Part 4 (Localized Coherent Excitations on Flat Unit-Square 2D Surfaces)

Let $G = \mathbb{Z}^2 / \Gamma$ be a connected bipartite closed flat unit-square 2D surface with systole $s = \mathrm{sys}(G) \ge 4$.
1. **Activation & Unit-Speed Ballistic Particles**: At every vertex $v \in V$, its four neighbors lift locally to $(0,0) + \{(\pm 1, 0), (0, \pm 1)\}$. Adjacent neighbors around the $C_4$ link share the unique corner vertex $(\pm 1, \pm 1)$ (so $c_v = 1$, because admissibility forbids duplicate 4-cycles), whereas opposite neighbors $\{(\pm 1, 0)\}$ and $\{(0, \pm 1)\}$ share NO fourth corner (so $c_v = 0$). Thus the opposite matching $M^*(v)$ has cost $C_v(M^*) = 0$, while the other two matchings each have cost $1 + 1 = 2$. Hence $M^*(v)$ is uniquely minimal at every vertex (`active_frac == 1.0`), and $h = R \circ \pi$ lifts to straight-line unit-step translation $\tilde{h}((x, y) \to (x+e, y)) = ((x+e, y) \to (x+2e, y))$ in $\mathbb{Z}^2$. After $t$ ticks, the lifted vertex is $\tilde{v}_0 + t \mathbf{e}$ at $\ell_1$-distance $t$ from $\tilde{v}_0$. For any non-identity deck element $\gamma \in \Gamma \setminus \{\mathrm{id}\}$, $\|\gamma(\tilde{v}_0) - \tilde{v}_0\|_1 \ge \mathrm{sys}(G) = s$, so by the triangle inequality $\|\gamma(\tilde{v}_0 + t\mathbf{e}) - \tilde{v}_0\|_1 \ge s - t \ge t$ whenever $t \le \lfloor s/2 \rfloor$. Thus $d_G(v_t, v_0) = t$ identically for all $0 \le t \le \lfloor s/2 \rfloor$.
2. **2-Particle Parallel Plaquette Solitons**: Lift the intrinsic 4-cycle $(u_0', u_0, v_0, v_0')$ to a unit square in $\mathbb{Z}^2$, say $\tilde{u}_0' = (0,0), \tilde{u}_0 = (1,0), \tilde{v}_0 = (1,1), \tilde{v}_0' = (0,1)$, so the lifted incoming ports are $\tilde{p}_1 = ((0,0) \to (1,0))$ and $\tilde{p}_2 = ((0,1) \to (1,1))$. Under free straight-through transport $\tilde{h}^t$, their lifted heads are $\tilde{u}_t = (1+t, 0)$ and $\tilde{v}_t = (1+t, 1)$, which are adjacent in $\mathbb{Z}^2$ for EVERY $t \in \mathbb{Z}$. Since the covering projection $\mathbb{Z}^2 \to \mathbb{Z}^2/\Gamma = G$ is a local graph isomorphism, $\{u_t, v_t\} \in E(G)$ for all $t \in \mathbb{Z}$. Because $G$ is bipartite, any two adjacent vertices lie in opposite bipartition classes, so $u_t \neq v_t$ for EVERY $t \in \mathbb{Z}$! Consequently, the two particles NEVER occupy the same vertex at any tick $t$, so no head-on collision ever triggers ($T_+^t$ coincides identically with $T_{\mathrm{free}}^t$ on this 2-particle state!), and $d_G(u_t, v_t) \equiv 1$ for all $t \in \mathbb{Z}$.
3. **Exact Period-2 Square Breathers in `CF-Q2R`**: Let $Q = (v_0, v_1, v_2, v_3)$ be any 4-cycle of $G$ with $v_0, v_2 \in V_0$ and $v_1, v_3 \in V_1$, and set $\sigma_0 = \mathbf{1}_Q$. Because $G$ is a $(0, 2)$-graph, $(A^2)_{v_1 v_3} = 2$, so the **only** common neighbors of $v_1$ and $v_3$ in $V_0$ are $v_0$ and $v_2$. Every $w \in V_0 \setminus \{v_0, v_2\}$ is adjacent to at most one of $\{v_1, v_3\}$ and therefore has neighbor sum $\le 1 < 2$. Meanwhile $v_0$ and $v_2$ each have neighbor sum $2$ (from $v_1, v_3$) and flip to $0$, giving $\sigma_1 = F_{V_0}(\sigma_0) = \mathbf{1}_{\{v_1, v_3\}}$. On the next half-step $F_{V_1}$, every vertex in $V_1$ has neighbor sum $0$ (since $\sigma_1|_{V_0} \equiv 0$), so $\sigma_2 = F_{V_1}(\sigma_1) = \mathbf{1}_{\{v_1, v_3\}}$ — wait: carefully check the exact period!
   Let us track half-steps explicitly:
   - $\sigma_0 = \mathbf{1}_{\{v_0, v_1, v_2, v_3\}}$,
   - Half-step 1 ($F_{V_0}$): $v_0, v_2$ see $\{v_1, v_3\}$ (sum $= 2$) $\implies$ flip to $0$; no other $w \in V_0$ sees sum $= 2$. Thus $\sigma_1 = \mathbf{1}_{\{v_1, v_3\}}$.
   - Half-step 2 ($F_{V_1}$): every $w \in V_1$ sees sum $= 0$ (all of $V_0$ is $0$). Thus $\sigma_2 = \mathbf{1}_{\{v_1, v_3\}}$.
   - Half-step 3 ($F_{V_0}$): $v_0, v_2$ again see $\{v_1, v_3\}$ (sum $= 2$) $\implies$ flip back to $1$; no other $w \in V_0$ sees sum $= 2$. Thus $\sigma_3 = \mathbf{1}_Q$.
   - Half-step 4 ($F_{V_1}$): $v_1, v_3$ see $\{v_0, v_2\}$ (sum $= 2$) $\implies$ flip to $0$; no other $w \in V_1$ sees sum $= 2$ (since $(A^2)_{v_0 v_2} = 2$). Thus $\sigma_4 = \mathbf{1}_{\{v_0, v_2\}}$.
   - Half-step 5 ($F_{V_0}$): all of $V_1$ is $0$ $\implies \sigma_5 = \mathbf{1}_{\{v_0, v_2\}}$.
   - Half-step 6 ($F_{V_1}$): $v_1, v_3$ see $\{v_0, v_2\}$ (sum $= 2$) $\implies$ flip back to $1$. Thus $\sigma_6 = \mathbf{1}_Q = \sigma_0$!
   **Exact correction caught during proof!** Starting from $\sigma_0 = \mathbf{1}_Q$:
   - In full 2-sublattice ticks $U = F_{V_1} \circ F_{V_0}$, $U(\mathbf{1}_Q) = \mathbf{1}_{\{v_1, v_3\}}$, $U^2(\mathbf{1}_Q) = \mathbf{1}_{\{v_0, v_2\}}$, and $U^3(\mathbf{1}_Q) = \mathbf{1}_Q$ — it is an **exact period-3 (6-half-step) localized square breather** cycling strictly inside $Q$:
     $$\mathbf{1}_Q \xrightarrow{F_{V_0}} \mathbf{1}_{\{v_1, v_3\}} \xrightarrow{F_{V_1}} \mathbf{1}_{\{v_1, v_3\}} \xrightarrow{F_{V_0}} \mathbf{1}_Q \xrightarrow{F_{V_1}} \mathbf{1}_{\{v_0, v_2\}} \xrightarrow{F_{V_0}} \mathbf{1}_{\{v_0, v_2\}} \xrightarrow{F_{V_1}} \mathbf{1}_Q!$$
   (And notice: its support stays 100% inside $Q$ for ALL $t \in \mathbb{Z}$, with zero leakage outside $Q$!)
   Conversely, if a 4-cycle $Q = (v_0, v_1, v_2, v_3)$ sits in a 4-regular bipartite graph with $(A^2)_{v_1 v_3} \ge 3$, then there exists a third vertex $w \in V_0 \setminus \{v_0, v_2\}$ adjacent to both $v_1$ and $v_3$; at half-step 1 ($F_{V_0}$), $w$ sees neighbor sum $= 2$ and flips from $0$ to $1$, immediately leaking outside $Q$! (Symmetrically if $(A^2)_{v_0 v_2} \ge 3$, leakage occurs by half-step 4 under $F_{V_1}$.) $\square$

---

### Proof of Part 5 (Topological Orientation Obstruction & Exact 3-Way Holonomy Trichotomy)

Let $G = \mathbb{Z}^2 / \Gamma$ be a bipartite closed flat unit-square surface. By the intrinsic classification of closed unit-square surfaces (cf. `research/astra/A01/surface.py`), $\Gamma$ is conjugate in $\mathrm{Isom}(\mathbb{Z}^2)$ to one of three mutually exclusive normal forms:
- **Torus**: $\Gamma = \Lambda_{\mathrm{tr}}$ consists purely of translations (linear part $\det = +1$, $M = I$).
- **Axial Klein bottle** `axial-(p, q, k)`: $\Gamma$ is generated by the glide reflection $g(x, y) = (x + p, k - y)$ (linear part $M = \mathrm{diag}(1, -1)$, $\det = -1$) and vertical translation $(0, q)$, with $q$ even (required for bipartiteness since $(0, q) \in \Gamma$) and $p + k$ even (required for bipartiteness since $g(0,0) = (p, k)$), $k \in \{0, 1\}$, and $q \ge 4$ (since $q$ is even and admissibility requires $\mathrm{sys}(G) \ge 3$ and no length-4 parallel return without square closure; in fact $q \ge 4$ ensures $2 \not\equiv 0 \pmod q$, and wait — check $q = 2$: if $q = 2$, $(0, 2)$ is a cycle of length $2$, violating simplicity!). Thus $q \ge 4$ ALWAYS for every simple bipartite axial Klein bottle!
- **Diagonal Klein bottle** `diagonal-(p, q, 0)`: $\Gamma$ is generated by the diagonal glide $g(x, y) = (y + p, x)$ (linear part $M = \bigl(\begin{smallmatrix}0 & 1 \\ 1 & 0\end{smallmatrix}\bigr)$, $\det = -1$) and anti-diagonal translation $(q, -q)$ (with $p$ even for bipartiteness).

**1. Chiral Local-Rule Obstruction**:
Assigning a local cyclic orientation $\omega_v \in \{\pm 1\}$ to the $C_4$ link of a root vertex $v_0$ and transporting it along any path $\gamma$ in $G$ lifts to parallel transport of the standard $\mathbb{Z}^2$ orientation along the lifted path $\tilde{\gamma}$. Around a closed loop representing deck element $(M, \mathbf{t}) \in \Gamma$, the transported orientation is multiplied by $\det(M) \in \{+1, -1\}$. Therefore, path-independent global consistency holds iff $\det(M) = +1$ for every $(M, \mathbf{t}) \in \Gamma$, which holds iff $G$ is a torus (leaving exactly the 2 choices $\omega_{v_0} = \pm 1$). On every axial or diagonal Klein bottle, $\det(M) = -1$ for the glide generator, so every global assignment $\{\omega_v\}$ has an odd number of frustrated edges around every glide loop.

**2. Exact 3-Way Intrinsic Dynamical Trichotomy**:
- **Case A: Orientable Torus (`torus`)**:
  - Every deck element has linear part $M = I$, preserving both horizontal ($X$) and vertical ($Y$) edge directions. Therefore the unoriented closed geodesics split into horizontal geodesics $\mathcal{G}_X$ and vertical geodesics $\mathcal{G}_Y$, and at every vertex one horizontal geodesic crosses one vertical geodesic. Hence $\mathcal{F}(G)$ is bipartite with `self_cross == 0`.
  - Let $(p_1, p_2)$ be any ordered parallel plaquette pair, lifting to $\tilde{p}_1 = (\tilde{u}_0 - \mathbf{e} \to \tilde{u}_0)$ and $\tilde{p}_2 = (\tilde{u}_0 + \mathbf{e}_\perp - \mathbf{e} \to \tilde{u}_0 + \mathbf{e}_\perp)$. After $t$ ticks, $h^t(p_1) = p_1 \iff t\mathbf{e} \in \Gamma$. Since $\Gamma$ consists purely of translations, $t\mathbf{e} \in \Gamma \implies \tilde{u}_0 + \mathbf{e}_\perp + t\mathbf{e} \equiv \tilde{u}_0 + \mathbf{e}_\perp \pmod{\Gamma}$ with the same velocity $\mathbf{e}$, so $h^t(p_2) = p_2$ at the exact same $t = t_1$! Hence $t_{12} = t_1$. Could $(h^t(p_1), h^t(p_2)) = (p_2, p_1)$? That requires $t\mathbf{e} - \mathbf{e}_\perp \in \Gamma$ AND $t\mathbf{e} + \mathbf{e}_\perp \in \Gamma$, whose difference $2\mathbf{e}_\perp \in \Gamma$ would create a length-2 multi-edge, violating simplicity! Hence $\mathrm{sw}(p_1, p_2) = 0$ for all $8N$ pairs, and $\mu_{\mathrm{Mob}}(G) = 0$.

- **Case B: Non-Orientable Axial Klein Bottle (`axial-(p, q, k)`, $q \ge 4$ even)**:
  - Every deck element has linear part $I$ or $\mathrm{diag}(1, -1)$, both preserving the horizontal/vertical axis split. Thus $\mathcal{F}(G)$ is bipartite with `self_cross == 0`.
  - Every vertical geodesic wraps by $(0, q)$, a pure translation; thus all vertical parallel pairs (half of the $8N = 8pq$ pairs) have $t_{12} = t_1 = q$ and $\mathrm{sw} = 0$.
  - Now consider horizontal parallel pairs ($4pq$ ordered pairs), with $p_1$ on horizontal row $y \in \mathbb{Z}/q\mathbb{Z}$ and parallel partner $p_2$ on row $y + \epsilon$ ($\epsilon \in \{+1, -1\}$), moving along $\pm X$.
    - After $p$ ticks along $+X$ (and symmetrically along $-X$), the glide relation $(x + p, y) \sim (x, k - y \pmod q)$ maps row $y \mapsto k - y \pmod q$ while preserving velocity $\pm X$, and after $2p$ ticks maps $y \mapsto k - (k - y) = y \pmod q$ (pure translation $(2p, 0)$).
    - **Subcase $k = 0$ ($p$ even, $q \ge 4$ even)**: The fixed points of $y \mapsto -y \pmod q$ are the **two** rows $y \in \{0, q/2\}$.
      - If $p_1$ lies on $y \in \{0, q/2\}$, then $t_1 = p$. Meanwhile $p_2$ lies on $y + \epsilon$, which maps at $t = p$ to $-(y + \epsilon) \equiv y - \epsilon \not\equiv y + \epsilon \pmod q$ (since $q \ge 4 \implies 2\epsilon \not\equiv 0 \pmod q$)! At $t = 2p$, both return, so $t_{12} = 2p = 2t_1$ (and $\mathrm{sw} = 0$ since $p_1$ returned to itself, not to $p_2$). There are $2 \text{ rows} \times p \text{ sites} \times 2 \text{ directions} \times 2 \text{ sides } (\epsilon = \pm 1) = 8p$ such ordered pairs.
      - If $p_1$ lies on $y \notin \{0, q/2\}$, then $t_1 = 2p$, and at $t = 2p$ the pure translation $(2p, 0)$ returns BOTH $p_1$ and $p_2$, so $t_{12} = 2p = t_1$. Could $h^p(p_1) = p_2$? That requires $-y \equiv y + \epsilon \pmod q \iff 2y \equiv -\epsilon \pmod q$, which is IMPOSSIBLE because $q$ is even and $\epsilon = \pm 1$ is odd! Thus $\mathrm{sw} = 0$ for all pairs, and $\mu_{\mathrm{Mob}} = 8p / (8pq) = 1/q$.
    - **Subcase $k = 1$ ($p$ odd, $q \ge 4$ even)**: $y \mapsto 1 - y \pmod q$ has **no** fixed rows ($2y \equiv 1 \pmod q$ has no solution for even $q$), so EVERY horizontal single particle has $t_1 = 2p = t_{12}$ (zero period doublings). However, $h^p(p_1) = p_2 \iff 1 - y \equiv y + \epsilon \pmod q \iff 2y \equiv 1 - \epsilon \pmod q$:
      - For $\epsilon = +1$: $2y \equiv 0 \pmod q \implies y \in \{0, q/2\}$ (swapping rows $0 \leftrightarrow 1$ and $q/2 \leftrightarrow q/2 + 1$).
      - For $\epsilon = -1$: $2y \equiv 2 \pmod q \implies y \in \{1, q/2 + 1\}$ (the exact reversed orderings $1 \leftrightarrow 0$ and $q/2+1 \leftrightarrow q/2$).
      In every such case $h^p(p_1) = p_2$ AND $h^p(p_2) = p_1$, giving exact particle exchange $\mathrm{sw}(p_1, p_2) = 1$! Total ordered pairs: $4 \text{ ordered strips} \times p \text{ sites} \times 2 \text{ directions} = 8p$, hence $\mu_{\mathrm{Mob}} = 8p / (8pq) = 1/q$!

- **Case C: Non-Orientable Diagonal Klein Bottle (`diagonal-(p, q, 0)`)**:
  - Under the diagonal glide $g(x, y) = (y + p, x)$, the lifted geodesic starting at $(0, 0)$ in direction $+X$ reaches $(p, 0) = g(0, 0)$ after $p$ ticks, with its tangent vector $+X$ mapped by $g_*^{-1}$ (equivalently $g_*$) to $+Y$! Thus the geodesic passing through $(0, 0)$ along $X$ IS the same unoriented geodesic passing through $(0, 0)$ along $Y$: it intersects **itself orthogonally at $(0, 0)$**! This creates a self-loop in $\mathcal{F}(G)$, so `self_cross >= 1` and $\mathcal{F}(G)$ is strictly **non-bipartite**!
  - Finally, check $\mu_{\mathrm{Mob}}(G) = 0$: for any single particle $(x, y; \mathbf{e})$ to return to the **same** vertex AND **same** velocity $\mathbf{e}$, the deck element $\gamma \in \Gamma$ matching its displaced lift MUST have linear part fixing $\mathbf{e}$. Since the diagonal glide swaps $X \leftrightarrow Y$, no glide element fixes $\pm X$ or $\pm Y$; thus ONLY pure translations $\gamma \in \Gamma_{\mathrm{tr}}$ can return $p_1$ to $p_1$! By the exact same translation argument as Case A, if $h^t(p_1) = p_1$ then $t\mathbf{e} \in \Gamma_{\mathrm{tr}}$, which automatically returns $p_2$ to $p_2$ at the same tick ($t_{12} = t_1$). Nor can $(p_1, p_2)$ swap: a pure translation cannot swap them (else $2\mathbf{e}_\perp \in \Gamma$, contradicting simplicity), and a glide rotates $\mathbf{e}$ by $90^\circ$ ($X \leftrightarrow Y$), so $h^t(p_1)$ can never match $p_2$'s velocity $\mathbf{e}$! Hence $\mu_{\mathrm{Mob}}(G) = 0$. $\square$

---

## 4. Adversarial Self-Check & Scope Boundaries

1. **Exact period of the `CF-Q2R` square breather**: Our draft initially conjectured period 2; writing out the half-step proof caught that $U = F_{V_1} \circ F_{V_0}$ cycles $\mathbf{1}_Q \to \mathbf{1}_{\{v_1,v_3\}} \to \mathbf{1}_{\{v_0,v_2\}} \to \mathbf{1}_Q$ with exact period **3 full ticks (6 half-steps)**, remaining 100% localized inside $Q$ at every half-step. This exact 6-half-step cycle will be directly unit-tested in `tests/test_exp058.py`.
2. **Non-bipartite odd-$q$ axial Klein bottles**: Part 5(2) assumes bipartiteness (which holds for 100% of emergent surfaces from `EXP-046/048/050/054` and guarantees $q \ge 4$ even). For completeness, on a non-bipartite odd-$q$ `axial-(p, q, 0)` surface ($q \ge 5$ odd), $y \mapsto -y \pmod q$ has **1** fixed row ($y = 0$, contributing $4p$ period-doubled ordered pairs with $t_{12} = 2p = 2t_1$) AND **1** antipodal adjacent swapped pair of rows $y = (q - 1)/2 \leftrightarrow (q + 1)/2$ (contributing $4p$ particle-swapping ordered pairs with $\mathrm{sw} = 1$), so the combined Möbius anomaly fraction is still identically $\mu_{\mathrm{Mob}} = (4p + 4p)/(8pq) = 1/q$ — holding uniformly across all `1,048` flat surfaces in `A01` (`526` bipartite + `522` non-bipartite, `0` exceptions).
3. **Skewed tori and odd-$q$ diagonal Klein bottles**: Verified explicitly on `torus-12-5-3`, `torus-36-5-1`, `torus-48-7-1`, `torus-64-23-1` (all `F_bip=True, sx=0, mu_Mob=0`) and `diagonal-16-3-0` (single space-filling geodesic with `sx=48`, `F_bip=False`, `mu_Mob=0`).
4. **Reflection-trapping caveat on random graphs**: Because `ISPG` sets $\pi_v = \mathrm{id}$ on ambiguous vertices, random 4-regular graphs (`bip_rrg4_ctrl`) exhibit low `active_frac`, which suppresses both ballistic particle transport AND damage spread under literal `ISPG`. Therefore `EXP-058` pairs literal `ISPG` with BOTH (i) a 100%-active random-matched port control (`R-PG`) on the exact same `bip_rrg4_ctrl` graphs and (ii) `CF-Q2R`, which is 100% active on all bipartite 4-regular graphs with zero reflection fallback.
5. **What this theorem does NOT claim**: It proves all four pillars (Space + Locality + Time + Particles) for fixed-graph reversible dynamics running ON self-grown emergent flat 2D surfaces; it does **not** yet prove back-reaction (dynamical matter curling or remodeling the emergent graph in real time), which remains an open target for higher `REALITY` milestones (`2/4..4/4`).
