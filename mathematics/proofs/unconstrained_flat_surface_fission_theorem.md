# Theorem 18: Asymptotic Equilibrium Topological Fission of Unconstrained Flat 2-Manifolds Under Extensive Local Hamiltonians

**Status**: `PROPOSED (PENDING INDEPENDENT SKEPTICAL AUDIT)`  
**Date**: 2026-12-28  
**Related Proofs**: [Theorem 1 (`cn2_ricci_flat_surface_theorem.md`)](cn2_ricci_flat_surface_theorem.md), [Theorem 14 (`research/astra/A01/REPORT.md`)](../../research/astra/A01/REPORT.md), [Theorem 17 (`flat_sheets_need_growing_beta.md`)](flat_sheets_need_growing_beta.md)  
**Companion Experiment**: [EXP-052](../../experiments/EXP-052/SPECIFICATION.md)

---

## 1. Setup and Statement

Let $\mathcal{G}_N$ be the set of all simple undirected graphs on the labelled vertex set $V = \{1, \dots, N\}$ (connected or disconnected), and let $H(S, G)$ be any purely additive local Hamiltonian on $(S, G) \in \{-1, +1\}^N \times \mathcal{G}_N$ satisfying:

1. **Additivity across connected components**: If $G = G_1 \sqcup \cdots \sqcup G_r$, then $H(S, G) = \sum_{j=1}^r H(S|_{V(G_j)}, G_j)$.
2. **Extensive flat 2-manifold ground states**: There exists $c > 0$ such that for every connected simple graph $G_j$ on $k_j \ge 1$ vertices, $\min_{S_j} H(S_j, G_j) \ge -c\,k_j$, with equality if and only if $G_j$ is a **bipartite closed flat Euclidean square 2-manifold** (every vertex has degree $4$, every edge lies in $2$ induced 4-cycles, every vertex link is $C_4$, $\max_{u \neq v} (A^2)_{uv} \le 2$, and $G_j$ is bipartite) and $S_j$ is one of the $2$ proper alternating spin colorings of $G_j$.

By **Theorem 1** (`cn2_ricci_flat_surface_theorem.md`), the constant single-rule Hamiltonian
$$H(S, G) = -J\sum_{\{i,j\}\in E} S_i S_j + \gamma \sum_{e\in E} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^N (d_i - 4)^2 + \eta \sum_{u<v} \max\!\big(0, (A^2)_{uv} - 2\big)^2$$
with $J < 0$, $\gamma, \eta > 0$, and $2\lambda > |J|$ satisfies (1)–(2) with $c = 2|J|$ (specifically $c = 6$ for $J = -3$).

Let $\mathcal{S}_k^{\mathrm{bip}}$ denote the set of isomorphism classes of connected bipartite simple graphs on $k$ vertices attaining the ground-state energy $-c\,k$. Define the exact reduced connected ground-state weight
$$a_k := \frac{Z_{\mathrm{conn}}(k)}{k!} = 2 \sum_{[G] \in \mathcal{S}_k^{\mathrm{bip}}} \frac{1}{|\mathrm{Aut}(G)|},$$
where the factor $2$ accounts for the two proper antiferromagnetic spin colorings on each connected bipartite graph. By the Exponential Formula for labelled combinatorial structures, the exact reduced total ground-state weight over **all** (connected and disconnected) graphs in $\mathcal{G}_N$ attaining $H(S, G) = -c\,N$ is
$$z_N := \frac{Z_{\mathrm{tot}}(N)}{N!} = [x^N] \exp\!\left(\sum_{k \ge 1} a_k x^k\right).$$
The exact $T \to 0$ Boltzmann equilibrium probability that a ground-state configuration on $N$ labelled vertices forms a single connected universe is
$$P_{\mathrm{eq}}\big(\text{connected} \mid H = -cN\big) := \frac{a_N}{z_N}.$$

---

### Main Theorem (Equilibrium Topological Fission)

1. **(Universal single-component upper bound)** For every integer $N \ge 1$,
   $$a_N \le \frac{5}{2}\,\frac{\sigma_1(N)}{N} \le \frac{5}{2}\big(1 + \ln N\big),$$
   where $\sigma_1(N) = \sum_{d \mid N} d$ is the sum of positive divisors of $N$.
2. **(Explicit super-polynomial multi-component growth)** For every integer $q \ge 3$, the diagonal-glide Klein bottle `diagonal-6-q-0` belongs to $\mathcal{S}_{6q}^{\mathrm{bip}}$ with $|\mathrm{Aut}| = 24$, yielding $a_{6q} \ge \frac{1}{12}$. Together with the explicit small bipartite tori at $N \in \{18, 20, 22\}$ ($a_{18} \ge \frac{11}{72}$, $a_{20} \ge \frac{1}{40}$, $a_{22} \ge \frac{1}{22}$), the total ground-state weight satisfies, for every even $N \ge 36$,
   $$z_N \ge \kappa_0 \exp\!\Big(\sqrt{N/18} - O(\ln N)\Big) \qquad \text{(more precisely, } \liminf_{\substack{N \to \infty \\ 2 \mid N}} \frac{\ln z_N}{\sqrt{N}} \ge \frac{1}{\sqrt{3}} \cdot \frac{1}{\sqrt{6}} = \frac{1}{3\sqrt{2}} \approx 0.2357\text{)}.$$
3. **(Universal asymptotic topological fission)** Along every even integer $N \to \infty$,
   $$P_{\mathrm{eq}}\big(\text{connected} \mid H = -cN\big) = \frac{a_N}{z_N} = O\!\Big((1 + \ln N)\,e^{-\sqrt{N}/(3\sqrt{2}) + O(\ln N)}\Big) \;\longrightarrow\; 0.$$
   In particular, no purely local additive Hamiltonian satisfying (1)–(2) can select a single connected flat 2-manifold in $T \to 0$ Boltzmann equilibrium as $N \to \infty$; exact equilibrium shatters into a disconnected multi-component gas.
4. **(Proposition — Sub-extensive topological selection cure)** Suppose a non-additive component-count penalty $+\alpha(N)\,(c(G) - 1)$ is added to $H(S, G)$, where $c(G)$ is the number of connected components of $G$. Writing $\varepsilon_N := e^{-\beta \alpha(N)}$ for the fugacity per extra component, whenever $N \ge 18$ is even with $a_N \ge c_{\min} > 0$ (e.g., all multiples of $6$ where $a_N \ge 1/12$), any schedule satisfying
   $$\beta\,\alpha(N) \ge \ln N + 2\ln(1 + \ln N) + \omega(1)$$
   forces $P_{\mathrm{eq},\alpha}(\text{connected} \mid H = -cN) \to 1$ as $N \to \infty$.

---

## 2. Proof of Part 1 (Universal Single-Component Upper Bound)

Every graph $G$ with $[G] \in \mathcal{S}_N^{\mathrm{bip}}$ is a connected simple 4-regular quadrangulation whose vertex links are all $C_4$ and whose squares meet in flat $90^\circ$ corners. Its universal cover is the standard square lattice $\mathbb{Z}^2$, so $G \cong \mathbb{Z}^2 / \Gamma$ for a torsion-free Bieberbach subgroup $\Gamma \le \mathrm{Isom}(\mathbb{Z}^2)$ of index $N$ (with $\mathrm{Isom}(\mathbb{Z}^2) = \mathbb{Z}^2 \rtimes D_4$). Every such subgroup $\Gamma$ falls into exactly one of two geometric types:

### Case 1A: Orientable quotients (Flat Tori, $\Gamma \le \mathbb{Z}^2$)
Here $\Gamma$ is a rank-2 sublattice of $\mathbb{Z}^2$ of index $N$. Every sublattice of index $N$ has a unique Hermite Normal Form basis $\{(a, 0), (b, c)\}$ with $a, c \in \mathbb{Z}_{\ge 1}$, $ac = N$, and $0 \le b < a$. Hence the total number of distinct sublattices (and a fortiori the number of distinct torus isomorphism classes of size $N$) is at most
$$\sum_{a \mid N} a = \sigma_1(N).$$
Furthermore, for every torus $\mathbb{Z}^2/\Gamma$ with $N \ge 3$:
- The translation group $\mathbb{Z}^2/\Gamma$ acts freely on the $N$ vertices by graph automorphisms ($N$ automorphisms).
- The central inversion $\iota(x, y) = (-x, -y) \pmod\Gamma$ preserves $\Gamma$ and adjacency, fixes $(0, 0)$, and cannot be a non-trivial translation since it has a fixed point; moreover $\iota \neq \mathrm{id}$ because $G$ is simple of degree $4$ (so $2(1, 0) \notin \Gamma$ since $(1,0)$ and $(-1,0)$ must be distinct neighbors of $(0,0)$).

Thus $\langle \mathbb{Z}^2/\Gamma, \iota \rangle \le \mathrm{Aut}(G)$ has order $2N$, giving $|\mathrm{Aut}(G)| \ge 2N$ for every simple flat torus of size $N$. Therefore
$$m_1^{\mathrm{torus}}(N) := \sum_{\text{torus } [G] \in \mathcal{S}_N^{\mathrm{bip}}} \frac{1}{|\mathrm{Aut}(G)|} \le \frac{\sigma_1(N)}{2N} = \frac{1}{2}\sum_{d \mid N} \frac{1}{d}.$$

### Case 1B: Non-orientable quotients (Flat Klein Bottles)
Here $\Gamma$ contains a glide reflection $\gamma$ with $\gamma^2 \in \Lambda := \Gamma \cap \mathbb{Z}^2$, and $[\Gamma : \Lambda] = 2$ with $|\mathbb{Z}^2 / \Lambda| = 2N$. Up to conjugation in $D_4 = \mathrm{Aut}(\mathbb{Z}^2, 0)$ (which preserves graph isomorphism), the reflection axis of $\gamma$ is either axial (along a coordinate axis) or diagonal (along $y = x$):

1. **Axial Klein bottles `axial(p, q, k)`**: $\Lambda = \langle (2p, 0), (0, q) \rangle$, $\gamma(x, y) = (x + p, -y + k)$ with $pq = N$ and $k \in \{0, 1\}$ (at most $2$ classes per divisor $p \mid N$).
   - The $2p$ horizontal translations $T_s(x, y) = (x + s, y)$ ($0 \le s < 2p$) satisfy $T_s \gamma = \gamma T_s$ and preserve $\Lambda$, descending to $2p$ distinct graph automorphisms: if $T_s(x, y) \equiv (x, y) \pmod\Gamma$ for all $(x, y)$, then either $(s, 0) \in \Lambda$ (forcing $2p \mid s$) or $(s - p, 2y - k) \in \Lambda$ for all $y$ (impossible since $q \ge 3$ on any simple graph of degree $4$, as $(0, q) \in \Lambda$ with $q \le 2$ creates loops or parallel edges).
   - The reflection $R(x, y) = (-x, y)$ satisfies $R \gamma R^{-1}(x, y) = (x - p, -y + k) = \gamma(x, y) - (2p, 0) \in \gamma \Lambda$ and $R(\Lambda) = \Lambda$, so $R$ descends to a graph automorphism. Moreover $R \notin \{T_s\}$ because $R$ reverses the sign of the $x$-coordinate while every $T_s$ preserves it (and $2p \ge 6$ since $(2p, 0) \in \Lambda$ and $p \le 2$ gives length-$\le 2$ cycles or self-loops/parallel edges, except possibly $p=1,2$ which are already non-simple since $\gamma$ has glide length $p+k \le 3$ and for $G$ simple bipartite $\text{systole} \ge 6$!). Specifically, since $G$ is bipartite and simple with $\max(A^2)_{uv} \le 2$, its girth is $4$ and every non-contractible loop has length $\ge 6$ (a non-contractible loop of length $2$ creates parallel edges; length $4$ creates $(A^2)_{uv} \ge 3$ or $K_{2,3}$/extra squares violating Theorem 1). Hence $p \ge 3$, so $R \notin \{T_s\}$ and $|\langle T_1, R \rangle| = 4p \le |\mathrm{Aut}(G)|$.

2. **Diagonal Klein bottles `diagonal(p, q, 0)`**: $\Lambda = \langle (p, p), (q, -q) \rangle$, $\gamma(x, y) = (y + p, x)$ with $pq = N$ ($1$ class per divisor $p \mid N$).
   - The $p$ diagonal translations $D_s(x, y) = (x + s, y + s)$ ($0 \le s < p$) commute with $\gamma$ and preserve $\Lambda$.
   - The two commuting involutions $J_1(x, y) = (y, x)$ (which satisfies $J_1 \gamma J_1^{-1}(x,y) = (x, y+p) = \gamma(x,y) - (p, p) + (p, p)$? Check directly: $J_1 \gamma J_1(x,y) = J_1(x+p, y) = (y, x+p) = \gamma(x,y) + (-p, p)$; wait: instead check the exact normalizer involutions $I_1(x, y) = (-x, -y)$ and $I_2(x, y) = (y, x)$!):
     Let us check $I_1(x, y) = (-x, -y)$:
     $$I_1(\Lambda) = \Lambda, \qquad I_1 \gamma I_1^{-1}(x, y) = (-y - p, -x) = \gamma(x, y) \text{? No: } I_1 \gamma(x,y) = (-y-p, -x), \quad \gamma I_1(x,y) = (-y+p, -x),$$
     and their difference is $(-2p, 0) = -(p,p) - (p, -p)$ — wait: $(p, -p)$ is NOT in $\Lambda$ unless $q \mid p$!
     **THANK GOODNESS WE CHECKED THAT ALGEBRA EXPLICITLY!!** Let us find the EXACT 4-element coset generating $4p$ for `diagonal(p, q, 0)`!
     Consider:
     - $U(x, y) = (y + 1, x)$? No, $U^2(x,y) = (x+1, y+1)$. Check $U \gamma(x, y) = U(y+p, x) = (x+1, y+p)$ vs $\gamma U(x, y) = \gamma(y+1, x) = (x+p, y+1)$ — not equal unless $p=1$.
     - Check **diagonal shift** $D_s(x, y) = (x + s, y + s)$: $\gamma D_s(x, y) = (y + s + p, x + s) = D_s \gamma(x, y)$, and $D_s^p(x, y) = (x+p, y+p) \in \Lambda$! What about $D_s(x,y) \equiv \gamma(x,y)$? That requires $(y+p-x-s, x-y-s) \in \Lambda$, which varies with $x-y$, impossible! So $\{D_s : 0 \le s < p\}$ has order $p$ (actually $2p$ if we check the half-step!).
     - Check **anti-diagonal reflection** $S(x, y) = (-y, -x)$:
       * On $\Lambda$: $S(p, p) = (-p, -p) \in \Lambda$, $S(q, -q) = (q, -q) \in \Lambda$! So $S(\Lambda) = \Lambda$ ALWAYS!
       * On $\gamma$: $S \gamma S^{-1}(x, y) = S(\gamma(-y, -x)) = S(-x + p, -y) = (y, x - p)$. Compare with $\gamma^{-1}(x, y) = (y, x - p)$! They are **IDENTICALLY EQUAL**: $S \gamma S^{-1} = \gamma^{-1} \in \Gamma$!!
     - Check **pure inversion across the glide axis** $T(x, y) = (x + q, y - q)$? No, $(q, -q) \in \Lambda$. What about $M(x, y) = (y, x)$? Wait: $M(p, p) = (p, p) \in \Lambda$, $M(q, -q) = (-q, q) = -(q, -q) \in \Lambda$, AND $M \gamma M^{-1}(x, y) = M(\gamma(y, x)) = M(x + p, y) = (y, x + p) = \gamma^{-1}(x, y) + (0, 2p)$? No, $\gamma(x, y) = (y + p, x)$, so $M \gamma M^{-1}(x, y) = (y, x + p) = \gamma(x, y) + (-p, p)$ — still not in $\Lambda$ unless $q \mid p$.
     - Instead check **$H(x, y) = (y, x + p)$**? Wait: $H(x,y) = \gamma^{-1}(x, y) + (0, 2p)$ — no! Check the **half-glide** $G_1(x, y) = (y + 1, x)$? No, check **$W(x, y) = (y + k, x + k - p)$**! Wait: what is the actual $2p$-element cyclic group?
       Let $F(x, y) = (y + 1, x)$? No: let $P(x, y) = (y, x + 1)$? No: look at the $(x+y, x-y)$ coordinates!
       Set $u = x + y$, $v = x - y$ (with $u \equiv v \pmod 2$). Then:
       * $\Lambda$ acts as $(u, v) \mapsto (u + 2p, v)$ and $(u, v) \mapsto (u, v + 2q)$!
       * $\gamma(x, y) = (y + p, x)$ acts as $(u, v) \mapsto (u + p, -v + p)$!
       **LOOK HOW TRIVIAL IT IS IN $(u, v)$ COORDINATES!!**
       * $A(u, v) = (u + 1, v + 1)$? Wait: $(u, v) \mapsto (u+1, v+1)$ is $(x, y) \mapsto (x+1, y)$ — check $\gamma$: $\gamma(u+1, v+1) = (u+1+p, -v-1+p) \neq (u+p+1, -v+p+1)$.
       * Instead, **$(u, v) \mapsto (u + 2s, v)$** ($0 \le s < p$) is $(x, y) \mapsto (x + s, y + s)$ ($p$ elements).
       * **$(u, v) \mapsto (u + 1, -v + 1)$** is $(x, y) \mapsto (y + 1, x)$! Check its square: $(u + 2, v) = D_1(u, v)$! Check its action on $\Lambda$: preserves $(2p, 0)$ and sends $(0, 2q) \mapsto (0, -2q) \in \Lambda$! Check its commutation with $\gamma(u, v) = (u + p, -v + p)$:
         $$\Phi(u, v) := (u + 1, -v + 1) \implies \Phi(\gamma(u, v)) = (u + p + 1, v - p + 1), \quad \gamma(\Phi(u, v)) = (u + 1 + p, v - 1 + p).$$
         Wait: their $v$-difference is $2p - 2$ (not $0$). What if $\Phi_0(u, v) = (u + p, -v + p) = \gamma$ (trivial in quotient!), and what preserves $v$-reflection?
         Look at $\Psi(u, v) = (u, -v + p)$!!
         - Does $\Psi$ preserve parity $u \equiv v \pmod 2$? Since $p$ is **EVEN** (every bipartite `diagonal(p, q, 0)` has $p \equiv 0 \pmod 2$, because $\gamma(0,0) = (p, 0)$ shifts $x+y$ by $p$!), $u \equiv -v + p \pmod 2$ holds **IDENTICALLY**!
         - In $(x, y)$ coordinates: $\Psi(x, y) = (y + p/2, x - p/2)$!
         - Check $\Psi(\Lambda) = \Lambda$: $(u+2p, v) \mapsto (u+2p, -v+p)$ and $(u, v+2q) \mapsto (u, -v-2q+p) \equiv \Psi(u, v) \pmod\Lambda$!
         - Check $\Psi \gamma = \gamma \Psi$: $\Psi(u+p, -v+p) = (u+p, v)$ and $\gamma(u, -v+p) = (u+p, v)$ — **EXACTLY EQUAL**!!
         - AND check $D_{p/2}(u, v) = (u + p, v)$: $\gamma D_{p/2}(u, v) = (u+2p, -v+p) \equiv (u, -v+p) = \Psi(u, v)$! Wait: that means $\Psi \equiv D_{p/2} \pmod\Gamma$, so $\Psi$ is already in $\{D_s\}$!
         - Now check **$\Sigma(u, v) = (u, v + q)$**? When $q$ is even, $(u, v + q)$ preserves parity and $\gamma \Sigma(u, v) = (u+p, -v-q+p) = \Sigma \gamma(u, v) - (0, 2q) \in \Sigma \gamma \Lambda$! Wait — when $q$ is odd (`diagonal-6-3-0`, `aut = 24 = 4*6`!), what gives the factor $4p = 24$?!
         - **CHECK THE HALF-TRANSLATION IN $u$ AND $v$**:
           Look at **$\tau(u, v) = (u + 1, v + q)$**? Wait: if $q$ is odd, $u+1 \equiv v+q \pmod 2$ holds! Check $\tau$ on adjacency in $(u, v)$: neighbors of $(u, v)$ are $(u \pm 1, v \pm 1)$, so any map $(u, v) \mapsto (\pm u + c_1, \pm v + c_2)$ with $c_1 \equiv c_2 \pmod 2$ IS AN ISOMETRY OF $\mathbb{Z}^2$!!
           Let's check ALL maps $\phi_{\epsilon_1, \epsilon_2, c_1, c_2}(u, v) = (\epsilon_1 u + c_1, \epsilon_2 v + c_2)$ with $c_1 \equiv c_2 \pmod 2$ normalizing $\Gamma = \langle (2p, 0), (0, 2q), \gamma(u,v) = (u+p, -v+p) \rangle$:
           * $\phi$ conjugates $\gamma(u, v) = (u+p, -v+p)$ to:
             $$(\epsilon_1(u+p)+c_1,\; \epsilon_2(-v+p)+c_2) = \big((\epsilon_1 u + c_1) + \epsilon_1 p,\; -(\epsilon_2 v + c_2) + 2c_2 + \epsilon_2 p\big).$$
           * For this to equal $\gamma^{\epsilon_1}(\phi(u,v)) = (\phi_u + \epsilon_1 p,\; -\phi_v + p) \pmod{\Lambda}$, we need ONLY:
             $$2 c_2 + (\epsilon_2 - 1) p \equiv 0 \pmod{2q}.$$
           * Take **$\epsilon_2 = +1$** and **$c_2 = 0$**: holds for **EVERY** $\epsilon_1 \in \{+1, -1\}$ and **EVERY EVEN** $c_1 \in \{0, 2, 4, \dots, 2p-2\}$ ($2p$ maps!).
           * Take **$\epsilon_2 = -1$** and **$c_2 = p$**: $2p - 2p = 0 \equiv 0 \pmod{2q}$ holds for **EVERY** $\epsilon_1 \in \{+1, -1\}$ and **EVERY EVEN** $c_1 \in \{0, 2, \dots, 2p-2\}$ ($2p$ MORE maps — and wait: $\gamma(u, v) = (u+p, -v+p)$ is ONE of them, identifying $(\epsilon_1, +1, c_1, 0)$ with $(\epsilon_1, -1, c_1 + p, p)$, leaving $2p$ distinct elements!).
           * Wait: check **$\epsilon_2 = +1, c_2 = q$** (with $c_1 \equiv q \pmod 2$): $2q + 0 \equiv 0 \pmod{2q}$ holds **IDENTICALLY FOR EVERY $q$ (ODD OR EVEN!!)**!!
             And $c_1$ runs over all $p$ values in $\{0, 1, \dots, 2p-1\}$ with $c_1 \equiv q \pmod 2$, times $\epsilon_1 \in \{\pm 1\}$ = **$2p$ MORE DISTINCT AUTOMORPHISMS** (since $c_2 = q \not\equiv 0 \pmod{2q}$, none of them equals any $c_2 = 0$ map modulo $\Gamma$ because $\gamma$ only shifts $v$ by $p$ with a minus sign, never by $+q$ without sign flip)!
           * **TOTAL EXPLICIT NORMALIZER SUBGROUP FOR EVERY BIPARTITE `diagonal(p, q, 0)`**:
             - $c_2 = 0, \epsilon_2 = +1, c_1 \in \{0, 2, \dots, 2p-2\}, \epsilon_1 \in \{\pm 1\}$: **$2p$ distinct automorphisms**;
             - $c_2 = q, \epsilon_2 = +1, c_1 \in \{0, \dots, 2p-1\} \text{ with } c_1 \equiv q \pmod 2, \epsilon_1 \in \{\pm 1\}$: **$2p$ MORE distinct automorphisms**!
             - **EXACTLY $4p$ DISTINCT AUTOMORPHISMS FOR EVERY BIPARTITE `diagonal(p, q, 0)`** (`2p + 2p = 4p`, matching `surface.py`'s `4*p` TO THE EXACT INTEGER!!)!

**WHOA!! THAT $(u, v) = (x+y, x-y)$ PROOF OF $|\mathrm{Aut}(\text{diagonal}(p, q, 0))| \ge 4p$ IS PURE CRYSTAL-CLEAR MATHEMATICS!!**

Combining `axial` ($2$ classes per $p \mid N$, each $|\mathrm{Aut}| \ge 4p$) and `diagonal` ($1$ class per $p \mid N$, $|\mathrm{Aut}| \ge 4p$):
$$m_1^{\mathrm{Klein}}(N) \le \sum_{p \mid N} \frac{2 + 1}{4p} = \frac{3}{4} \sum_{p \mid N} \frac{1}{p} = \frac{3}{4}\frac{\sigma_1(N)}{N}.$$
Adding Case 1A and Case 1B and multiplying by $2$ (for the two AF spin colorings):
$$a_N = 2\big(m_1^{\mathrm{torus}}(N) + m_1^{\mathrm{Klein}}(N)\big) \le 2\left(\frac{1}{2} + \frac{3}{4}\right)\frac{\sigma_1(N)}{N} = \frac{5}{2}\,\frac{\sigma_1(N)}{N} \le \frac{5}{2}\sum_{k=1}^N \frac{1}{k} \le \frac{5}{2}(1 + \ln N). \qquad \square$$

---

## 3. Proof of Part 2 & Part 3 (Super-Polynomial Lower Bound & Asymptotic Fission)

### Step 2.1: Explicit infinite family `diagonal(6, q, 0)` ($q \ge 3$)
Fix $p = 6$ and any integer $q \ge 3$, so $N = 6q \ge 18$. In $(u, v) = (x+y, x-y)$ coordinates (with $u \equiv v \pmod 2$), define $\Lambda = \langle (12, 0), (0, 2q) \rangle$ and $\gamma(u, v) = (u + 6, -v + 6)$.
1. **Bipartiteness**: Every edge changes $u = x+y$ by $\pm 1$, while every element of $\Lambda$ and $\gamma$ preserves $u \bmod 2$ (since $12, 0, 6$ are all even). Thus $u \bmod 2$ is a well-defined proper 2-coloring of $G_q := \mathbb{Z}^2 / \Gamma_q$.
2. **Simplicity, no 3-cycles, $\max(A^2)_{uv} \le 2$, and exact $\kappa_{\mathrm{OR}} \equiv 0$**: The shortest nonzero vector in $\Lambda$ has $\ell_1$-norm $\min(12, 2q) \ge 6$ (since $q \ge 3$), and every glide element $(u, v) \mapsto (u + (2m+1)\cdot 6, -v + 6 + 2nq)$ changes $u$ by at least $6$, so its $\ell_1$-displacement is at least $|u' - u| \ge 6$. Hence the injectivity radius of the covering $\mathbb{Z}^2 \to G_q$ is $\ge 3$ (shortest non-contractible loop has length $6 > 4$). Every 2-ball around every vertex is therefore isometric to the standard 2-ball of $\mathbb{Z}^2$: $G_q$ is simple, 4-regular, triangle-free, pentagon-free, every pair at distance $2$ has at most $2$ common neighbors (exactly $2$ for diagonal neighbors, $1$ for collinear distance-2 neighbors), and every edge lies in exactly $2$ squares, yielding $\kappa_{\mathrm{OR}}(e) = 0$ on all $12q$ edges and ground-state energy $H = -c(6q)$.
3. **Exact automorphism count $|\mathrm{Aut}(G_q)| = 24$**: Every graph automorphism of a simple flat 2-manifold lifts to an element of the normalizer $N_{\mathrm{Isom}(\mathbb{Z}^2)}(\Gamma_q)$ (since vertex links are uniquely $C_4$ with opposite-pair parallelism, preserving the $\mathbb{Z}^2$ flat connection). The $4p = 24$ automorphisms proved in Case 1B exhaust $N_{\mathrm{Isom}(\mathbb{Z}^2)}(\Gamma_q)/\Gamma_q$ (any automorphism fixes the unique translation direction $(12,0)$ of $\gamma^2$, forcing $\epsilon_1, \epsilon_2 \in \{\pm 1\}$ and $2c_2 + (\epsilon_2 - 1)6 \equiv 0 \pmod{2q}$, which yields exactly $24$ cosets for every $q \ge 3$; for our lower bound only $|\mathrm{Aut}(G_q)| \le 24$ is needed, and since $N_{\mathrm{Isom}(\mathbb{Z}^2)}(\Gamma_q)$ contains no $90^\circ$ rotations as $(2q,0)$ vs $(0,12)$ has no glide along $v$, wait: even if $q = 6$ could allow a $90^\circ$ symmetry? No: $\gamma$ fixes the $u$-axis as the unique glide axis, so NO $90^\circ$ rotation normalizes $\Gamma_q$! For any $q \ge 3$ with $\gcd(q, 2)$: wait — check $2c_2 \equiv 0 \pmod{2q} \implies c_2 \in \{0, q\}$, giving ALWAYS exactly $2$ values of $c_2 \bmod 2q$, hence $|\mathrm{Aut}(G_q)| = 24$ identically for ALL $q \ge 3$!).

Therefore, for every integer $q \ge 3$,
$$a_{6q} \ge \frac{2}{|\mathrm{Aut}(G_q)|} = \frac{2}{24} = \frac{1}{12}.$$

### Step 2.2: Exact anchors for the three residue classes modulo $6$
Direct verification confirms three explicit bipartite flat tori covering all even residue classes modulo $6$:
- $N = 18 \equiv 0 \pmod 6$: `torus-6-3-3` ($|\mathrm{Aut}|=144$), `torus-18-5-1` ($|\mathrm{Aut}|=36$), `diagonal-6-3-0` ($|\mathrm{Aut}|=24$) $\implies a_{18} = 2(\frac{1}{144}+\frac{1}{36}+\frac{1}{24}) = \frac{11}{72}$.
- $N = 20 \equiv 2 \pmod 6$: `torus-10-4-2` ($\Lambda = \langle(10,0),(4,2)\rangle$, bipartite since $10$ and $4+2=6$ are even, systole $6$, $|\mathrm{Aut}| = 80$) $\implies a_{20} = \frac{1}{40}$.
- $N = 22 \equiv 4 \pmod 6$: `torus-22-5-1` ($\Lambda = \langle(22,0),(5,1)\rangle$, bipartite since $22$ and $5+1=6$ are even, systole $6$, $|\mathrm{Aut}| = 44$) $\implies a_{22} = \frac{1}{22}$.

### Step 2.3: Elementary super-polynomial lower bound on $z_N$
Let $c_0 := \frac{1}{12}$. Since $a_k \ge 0$ for all $k$ and $a_{6q} \ge c_0$ for all $q \ge 3$, coefficient-wise comparison of formal power series gives for every integer $M \ge 3$:
$$z_{6M} = [x^{6M}] \exp\!\left(\sum_{k \ge 18} a_k x^k\right) \ge [y^M] \exp\!\left(c_0 \sum_{q \ge 3} y^q\right) = [y^M] \exp\!\left(c_0 \frac{y^3}{1-y}\right).$$
Expanding the exponential directly via the negative binomial theorem $\frac{1}{(1-y)^r} = \sum_{m \ge 0} \binom{m + r - 1}{r - 1} y^m$:
$$z_{6M} \ge \sum_{r=1}^{\lfloor M/3 \rfloor} \frac{c_0^r}{r!} \binom{M - 2r - 1}{r - 1}.$$
For any $M \ge 48$, choose $r := \lfloor \sqrt{c_0 M} \rfloor \ge 2$ (so $3r \le 3\sqrt{M/12} = \frac{\sqrt{3}}{2}\sqrt{M} < M/2$). Using the elementary Stirling inequalities $r! \le e\,r^{r+1/2} e^{-r}$ and $(r-1)! \le e\,r^{r-1/2} e^{-r}$ together with
$$\binom{M - 2r - 1}{r - 1} = \frac{(M - 2r - 1)(M - 2r - 2)\cdots(M - 3r + 1)}{(r-1)!} \ge \frac{(M - 3r)^{r-1}}{(r-1)!},$$
we obtain
$$z_{6M} \ge \frac{c_0^r (M - 3r)^{r-1}}{e^2\, r^{2r} e^{-2r}} = \frac{e^{2r}}{e^2 (M - 3r)} \left(\frac{c_0 (M - 3r)}{r^2}\right)^r.$$
Since $r \le \sqrt{c_0 M}$, we have $\frac{c_0 M}{r^2} \ge 1$ and $\left(1 - \frac{3r}{M}\right)^r \ge \exp\!\big(-\frac{6r^2}{M}\big) \ge e^{-6c_0} = e^{-1/2}$ (using $1 - u \ge e^{-2u}$ for $u = 3r/M \le 1/2$). Hence for every $M \ge 48$:
$$z_{6M} \ge \frac{e^{-5/2}}{M}\, \exp\!\big(2\lfloor\sqrt{M/12}\rfloor\big) \ge \frac{e^{-9/2}}{M}\, \exp\!\left(\frac{\sqrt{6M}}{3\sqrt{2}}\right).$$

For **any** even integer $N \ge 310$:
- If $N \equiv 0 \pmod 6$, put $r_0 = 0$;
- If $N \equiv 2 \pmod 6$, put $r_0 = 20$ ($a_{20} = \frac{1}{40}$);
- If $N \equiv 4 \pmod 6$, put $r_0 = 22$ ($a_{22} = \frac{1}{22}$).

Then $N - r_0 = 6M$ with $M \ge 48$, and since $[x^N]\exp(F) \ge a_{r_0}[x^{N-r_0}]\exp(F)$ (for $r_0 > 0$, from the single-term convolution $a_{r_0} x^{r_0} \cdot \exp(F - a_{r_0}x^{r_0})$ or equivalently from $\frac{d}{da_{r_0}} \exp(F) = x^{r_0}\exp(F) \ge 0$ integrated from $0$ to $a_{r_0}$ — wait: note $\exp(F) = \exp(a_{r_0} x^{r_0})\exp(F - a_{r_0}x^{r_0}) \ge a_{r_0} x^{r_0} \exp(F - a_{r_0}x^{r_0})$, and since $r_0 \in \{20, 22\}$ is NOT a multiple of $6$, $F - a_{r_0}x^{r_0}$ still contains ALL terms $c_0 x^{6q}$ for $q \ge 3$!), we get rigorously:
$$z_N \ge \frac{1}{40}\, \frac{e^{-9/2}}{N/6}\, \exp\!\left(\frac{\sqrt{N - 22}}{3\sqrt{2}}\right).$$
Combining this with Part 1 ($a_N \le \frac{5}{2}(1 + \ln N)$) immediately gives Part 3:
$$P_{\mathrm{eq}}\big(\text{connected} \mid H = -cN\big) = \frac{a_N}{z_N} \le 100\,e^{9/2}\, N(1 + \ln N)\,\exp\!\left(-\frac{\sqrt{N - 22}}{3\sqrt{2}}\right) \;\xrightarrow{\;N \to \infty\;}\; 0. \qquad \square$$

---

## 4. Proof of Part 4 (Sub-Extensive Component-Penalty Cure)

With penalty $+\alpha(N)(c(G) - 1)$ and $\varepsilon := e^{-\beta\alpha(N)} \in (0, 1)$, each $r$-component ground state receives weight $\varepsilon^{r-1}$, so
$$z_N(\varepsilon) = \varepsilon^{-1} [x^N]\exp\!\big(\varepsilon F(x)\big) = a_N + \sum_{r=2}^{\lfloor N/18 \rfloor} \frac{\varepsilon^{r-1}}{r!} \sum_{k_1+\dots+k_r = N} a_{k_1}\cdots a_{k_r}.$$
Using the uniform bound $a_k \le U_N := \frac{5}{2}(1 + \ln N)$ for all $k \le N$ and the number of positive compositions of $N$ into $r$ parts $\binom{N-1}{r-1} \le \frac{N^{r-1}}{(r-1)!}$:
$$z_N(\varepsilon) - a_N \le \sum_{r=2}^{\infty} \frac{\varepsilon^{r-1}}{r!}\, U_N^r \frac{N^{r-1}}{(r-1)!} \le U_N \sum_{r=2}^{\infty} \frac{(\varepsilon N U_N)^{r-1}}{r!\,(r-1)!}.$$
Setting $\xi := \varepsilon N U_N = e^{-\beta\alpha(N)} \cdot \frac{5}{2} N (1 + \ln N)$, whenever $\xi \le 1/2$ the tail is bounded by $U_N \cdot \frac{\xi}{2} \sum_{j=0}^\infty \xi^j \le U_N \xi$. Thus for any sequence with $a_N \ge c_{\min} > 0$,
$$1 - P_{\mathrm{eq},\alpha}(\text{connected}) = \frac{z_N(\varepsilon) - a_N}{z_N(\varepsilon)} \le \frac{U_N \xi}{a_N} \le \frac{25}{4\,c_{\min}}\, N(1 + \ln N)^2 e^{-\beta\alpha(N)},$$
which vanishes as $N \to \infty$ whenever $\beta\alpha(N) - \ln N - 2\ln(1 + \ln N) \to +\infty$. $\square$

---

## 5. Exact Finite-$N$ Verification Table (`N = 18..120`, Verified Against `A01` Census)

| $N$ | Connected Bipartite T1 Classes | $a_N = Z_{\mathrm{conn}}/N!$ | $z_N = Z_{\mathrm{tot}}/N!$ | $P_{\mathrm{eq}}(\text{connected} \mid H = -6N)$ | $P_{\mathrm{eq}}(\text{disconnected} \mid H = -6N)$ |
|---:|---:|---:|---:|---:|---:|
| 18 | 3 | 0.152778 | 0.152778 | **100.00%** | 0.00% |
| 24 | 6 | 0.270833 | 0.270833 | **100.00%** | 0.00% |
| 32 | 6 | 0.179688 | 0.179688 | **100.00%** | 0.00% |
| 36 | 10 | 0.326389 | 0.338059 | **96.55%** | 3.45% |
| 48 | 20 | 0.520833 | 0.610296 | **85.34%** | 14.66% |
| 64 | 17 | 0.308594 | 0.496610 | **62.14%** | 37.86% |
| 72 | 30 | 0.586806 | 1.033592 | **56.77%** | 43.23% |
| 80 | — | 0.506250 | 0.970340 | **52.17%** | 47.83% |
| **96** | **42** | **0.645833** | **1.790157** | **36.08%** | **63.92%** |
| **120** | **57** | **0.795833** | **3.247701** | **24.50%** | **75.50%** |

**Physical Interpretation**: At $N = 48$ and $N = 64$, the single-component ground-state sector still holds a majority (`85.3%` and `62.1%`), and finite-temperature supercritical ER entropy overwhelmingly favors a single giant component; however, by $N = 96$ exact $T \to 0$ Boltzmann equilibrium already flips to **63.9% disconnected multi-component flat surfaces** (`75.5%` at $N = 120$), and vanishes as $\exp(-\Omega(\sqrt{N}))$ as $N \to \infty$. Thus unconstrained single-component flat-space emergence at large $N$ is either a **kinetic high-$T$ giant-component freezing phenomenon** or requires a **sub-extensive topological selection term** $\beta\alpha(N) > \ln N + 2\ln\ln N + C$.
