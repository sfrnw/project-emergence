# Coordinate-Free Reversible Block Dynamics, Exact Lieb–Robinson Cones, and Period-Three Breathers on Flat Surfaces

**Abstract.** We construct two strictly coordinate-free, bit-reversible dynamical rules operating directly on arbitrary bipartite $4$-regular $(0, 2)$-graphs (such as flat tori and Klein bottles) without background coordinates or global edge orientations: an Intrinsic Square-Plaquette Gas (`ISPG`) defined via intrinsic opposite-port pairing from local $4$-cycles, and a Coordinate-Free Q2R cellular automaton (`CF-Q2R`) defined by alternating sublattice updates. We prove exact bijectivity, exact involution time-reversal symmetry $R T_+^t R = T_-^t$, exact particle conservation (`ISPG`), strict radius-$1$ Lieb–Robinson causal cones, and the existence of an exact zero-leakage period-$3$ full-tick ($6$-half-step) localized square breather in `CF-Q2R` on every congestion-free flat surface. Five core theorems are formally verified in Lean 4.

## 1. Coordinate-free reversible rules on flat surfaces

Let $G = (V_0 \sqcup V_1, E)$ be a simple $4$-regular bipartite $(0, 2)$-graph in which every edge lies in exactly $2$ squares (a closed flat Euclidean $2$-manifold $\mathbb{Z}^2 / \Gamma$). At every vertex $v \in V$, its four incident edges form a cyclic link $C_4$ determined purely by graph adjacency (two incident edges share a square iff they are adjacent in the link), uniquely pairing the four half-edges at $v$ into two opposite pairs $\{a, a'\}$ and $\{b, b'\}$ without introducing coordinates or global orientations.

1. **Intrinsic Square-Plaquette Gas (`ISPG`).** Place one binary occupation bit on each directed half-edge $(v, e)$ ($4N$ bits total). Define two global involutions:
   - *Local collision $K$*: independently at each vertex $v$ with port state $s = (a, a', b, b') \in \{0, 1\}^4$ and mass $m(s) = a + a' + b + b'$, map head-on opposite pairs $(1, 1, 0, 0) \leftrightarrow (0, 0, 1, 1)$ by $90^\circ$ scattering $(\neg a, \neg a', \neg b, \neg b')$, and map all other $14$ states straight through to $(a', a, b', b)$.
   - *Edge swap $R$*: swap the two half-edge bits across every undirected edge $e = \{u, v\} \in E$.
   Define the forward step $T_+ := R \circ K$ and reverse step $T_- := K \circ R$.
2. **Coordinate-Free Q2R (`CF-Q2R`).** Place one spin bit $\sigma_v \in \{0, 1\}$ on each vertex $v \in V$. For each bipartition class $c \in \{0, 1\}$, define the sublattice map $F_{V_c}$ that flips $\sigma_v \mapsto 1 - \sigma_v$ for $v \in V_c$ if and only if $\sum_{u \in N(v)} \sigma_u = 2$, leaving all $v \notin V_c$ fixed. Set the full tick $U := F_{V_1} \circ F_{V_0}$.

## 2. Main theorems

**Theorem 1 (Exact bijectivity, time reversal, and conservation).**
1. *For `ISPG`, both $K$ and $R$ are exact involutions ($K^2 = R^2 = \mathrm{id}$), and $K$ conserves particle mass at every vertex. Consequently $T_+ = R \circ K$ is bijective with exact two-sided inverse $T_- = K \circ R$, conserves total particle count identically, and obeys the exact time-reversal conjugation*
   $$R \circ T_+^t \circ R = T_-^t \qquad \forall t \in \mathbb{N}.$$
2. *For `CF-Q2R`, each sublattice update satisfies $F_{V_c}^2 = \mathrm{id}$ on every bipartite graph; hence $U = F_{V_1} \circ F_{V_0}$ is bijective with exact inverse $U^{-1} = F_{V_0} \circ F_{V_1}$ and obeys $F_{V_0} \circ U^t \circ F_{V_0} = (U^{-1})^t$.*
3. *Under both `ISPG` and `CF-Q2R`, any single-site perturbation at $v_0$ can influence only sites at graph distance $\le t$ after $t$ steps (`ISPG`) or $\le 2t$ after $t$ full ticks (`CF-Q2R`) (exact discrete Lieb–Robinson light cone).*

**Theorem 2 (Exact period-3 localized square breather in `CF-Q2R`).** *Let $Q = \{v_0, v_1, v_2, v_3\}$ be any $4$-cycle in a $4$-regular bipartite $(0, 2)$-graph $G$ (with $v_0, v_2 \in V_0$ and $v_1, v_3 \in V_1$), and initialize $\sigma^{(0)} = \mathbf{1}_Q$ (all four vertices of $Q$ set to $1$, all bulk vertices $V \setminus Q$ set to $0$). Then:*
1. *(Zero leakage.) Every bulk vertex $w \in V \setminus Q$ has at most $1$ neighbor in $Q$; hence no bulk vertex ever reaches neighbor sum $2$, and $\sigma^{(t)}_w = 0$ for all $w \in V \setminus Q$ and all $t \in \mathbb{Z}$.*
2. *(Exact minimal period $3$.) On $Q$, the alternating half-steps execute the exact $6$-half-step cycle*
   $$\mathbf{1}_Q \xrightarrow{F_{V_0}} \{v_1, v_3\} \xrightarrow{F_{V_1}} \{v_1, v_3\} \xrightarrow{F_{V_0}} \mathbf{1}_Q \xrightarrow{F_{V_1}} \{v_0, v_2\} \xrightarrow{F_{V_0}} \{v_0, v_2\} \xrightarrow{F_{V_1}} \mathbf{1}_Q,$$
   *so $U^3(\mathbf{1}_Q) = \mathbf{1}_Q$ while $U(\mathbf{1}_Q) \neq \mathbf{1}_Q$ and $U^2(\mathbf{1}_Q) \neq \mathbf{1}_Q$.*

## 3. Proofs

**Proof of Theorem 1.** Direct enumeration over all $16$ states of `Port4` verifies $K_v(K_v(s)) = s$ and $m(K_v(s)) = m(s)$; since $R$ swaps disjoint half-edge pairs, $R^2 = \mathrm{id}$ and $R$ preserves total mass. For any two involutions $R, K$, $T_- T_+ = K R R K = \mathrm{id}$, $T_+ T_- = R K K R = \mathrm{id}$, and by induction on $t$, $R (R K)^t R = (K R)^t$. For `CF-Q2R`, bipartiteness guarantees that every neighbor of $v \in V_c$ lies in $V_{1-c}$, which $F_{V_c}$ leaves untouched; hence $\sum_{u \in N(v)} (F_{V_c}\sigma)_u = \sum_{u \in N(v)} \sigma_u$, so applying $F_{V_c}$ twice flips the exact same subset of vertices twice, yielding $F_{V_c}^2 = \mathrm{id}$. The light-cone bounds follow immediately because each half-step reads only radius-$1$ neighbors. $\square$

**Proof of Theorem 2.** Suppose a bulk vertex $w \in V \setminus Q$ had two neighbors in $Q$. By bipartiteness they must lie in the same class, say $\{v_0, v_2\} \subset V_0$; then $v_0$ and $v_2$ would share three distinct common neighbors $\{v_1, v_3, w\}$, contradicting $(A^2)_{v_0 v_2} \le 2$. Hence every bulk vertex has at most $1$ neighbor in $Q$, so while the bulk is $0$, every bulk vertex has neighbor sum $\le 1 \neq 2$ and never flips. Inside $Q$, each vertex has exactly $2$ neighbors in $Q$ (of the opposite class): starting from $(1, 1, 1, 1)$, $F_{V_0}$ flips $v_0, v_2$ to $(0, 1, 0, 1)$; $F_{V_1}$ sees neighbor sums $0$ at $v_1, v_3$ and leaves $(0, 1, 0, 1)$ unchanged; $F_{V_0}$ sees neighbor sums $2$ at $v_0, v_2$ and restores $(1, 1, 1, 1)$; $F_{V_1}$ flips $v_1, v_3$ to $(1, 0, 1, 0)$; $F_{V_0}$ leaves $(1, 0, 1, 0)$ unchanged; and $F_{V_1}$ restores $(1, 1, 1, 1)$. Thus $U^3(\mathbf{1}_Q) = \mathbf{1}_Q$ with minimal period $3$. $\square$

## 4. Formal verification in Lean 4

Local `ISPG` involutivity and mass conservation, general involution time-reversal symmetry $R T_+^t R = T_-^t$, `CF-Q2R` sublattice involutivity, and the exact $6$-half-step / minimal period-$3$ square breather cycle are formally verified in Lean 4.37.1 in `EmergenceProofs/CoordinateFreeReversibility.lean` (`ispgLocalK_involutive`, `ispgLocalK_conserves_mass`, `involution_pair_time_reversal`, `cf_q2r_sublattice_involutive`, `cf_q2r_square_breather_exact_period6`).

## References

1. G. Y. Vichniac, *Simulating physics with cellular automata*, Physica D **10** (1984), 96–116.
2. E. H. Lieb and D. W. Robinson, *The finite group velocity of quantum spin systems*, Comm. Math. Phys. **28** (1972), 251–257.
