# Diagonal Line-Momentum Conservation and Exact Cartesian-Envelope Invariance in the Margolus Elastic Block Gas

**Aleksandr Safronov** · *in collaboration with AI*

**Abstract.** We prove two exact dynamical conservation laws for the reversible Margolus-partitioned elastic block gas on the two-dimensional torus $(\mathbb{Z}/L\mathbb{Z})^2$ ($L \ge 4$ even). First, the rule conserves $L$ nontrivial directed diagonal line momenta ($L/2$ main diagonals and $L/2$ anti-diagonals) at every integer step $t \in \mathbb{Z}$, alongside total particle number. Second, for every rectangular support $B_0 = I \times J \subseteq (\mathbb{Z}/L\mathbb{Z})^2$, the ballistically translated four-channel Cartesian envelope $S(t)$ is an exact bijective invariant of the dynamics for all $t \in \mathbb{Z}$, so the support returns to its initial bounding rectangle at multiples of $L$. Lean checks the local identities for individual blocks.

## 1. The Margolus elastic block gas and diagonal channels

For background on reversible cellular automata and block dynamics see [1, 2]. Let $\Lambda := (\mathbb{Z}/L\mathbb{Z})^2$ with even $L \ge 4$ carry binary configurations $g \in \{0, 1\}^{\Lambda}$. At integer time $t \in \mathbb{Z}$, set $\pi_t := t \bmod 2$ and partition $\Lambda$ into disjoint $2 \times 2$ blocks anchored at $(2i + \pi_t, 2j + \pi_t) \pmod L$. On each $2 \times 2$ block with entries $(a, b; d, e)$ and mass $k = a + b + d + e$, the **Margolus elastic block gas** applies the local involution $\Phi$:
- For the two diagonal head-on collision states $(1, 0; 0, 1) \leftrightarrow (0, 1; 1, 0)$: $\Phi(a, b; d, e) = (d, a; e, b)$ ($90^\circ$ scattering).
- For all other $14$ block states: $\Phi(a, b; d, e) = (e, d; b, a)$ (identical to the non-interacting $180^\circ$ free shift $\Phi_{\mathrm{free}}$).

At tick $t$, define each site's **block-relative parity**
$$\sigma(r, c; t) := \bigl((r - \pi_t) \bmod 2,\; (c - \pi_t) \bmod 2\bigr) \in \{0, 1\}^2.$$
Under $\Phi_{\mathrm{free}}$, every live bit translates by one diagonal unit while preserving $\sigma$ on the shifted partition $\pi_{t+1} = 1 - \pi_t$: velocities are $\mathbf{v}_{++} = (+1, +1)$ for $\sigma = (0, 0)$, $\mathbf{v}_{--} = (-1, -1)$ for $\sigma = (1, 1)$, $\mathbf{v}_{+-} = (+1, -1)$ for $\sigma = (0, 1)$, and $\mathbf{v}_{-+} = (-1, +1)$ for $\sigma = (1, 0)$. Every site with $\sigma \in \{(0, 0), (1, 1)\}$ satisfies $(r - c) \equiv 0 \pmod 2$, taking only the $L/2$ even values $u \in \{0, 2, \dots, L - 2\}$; every site with $\sigma \in \{(0, 1), (1, 0)\}$ satisfies $(r + c) \equiv 1 \pmod 2$, taking only the $L/2$ odd values $v \in \{1, 3, \dots, L - 1\}$. Define the $L$ directed diagonal line momenta:
$$P_-(u; t) := \sum_{\substack{(r, c) \in \Lambda \\ (r - c) \equiv u \pmod L}} \bigl(\mathbf{1}_{\sigma(r,c;t)=(0,0)} - \mathbf{1}_{\sigma(r,c;t)=(1,1)}\bigr) g_t(r, c),$$
$$P_+(v; t) := \sum_{\substack{(r, c) \in \Lambda \\ (r + c) \equiv v \pmod L}} \bigl(\mathbf{1}_{\sigma(r,c;t)=(0,1)} - \mathbf{1}_{\sigma(r,c;t)=(1,0)}\bigr) g_t(r, c).$$

## 2. Main theorems

**Theorem 1 (Conservation of $L$ diagonal line momenta).** *For every initial state $g_0 \in \{0, 1\}^\Lambda$, every even $u \in \{0, 2, \dots, L - 2\}$, every odd $v \in \{1, 3, \dots, L - 1\}$, and every $t \in \mathbb{Z}$, both $P_-(u; t) = P_-(u; 0)$ and $P_+(v; t) = P_+(v; 0)$ are exact dynamical invariants, together with total particle number $\sum_{r,c} g_t(r, c)$.*

**Proof.** Fix any $2 \times 2$ block $\beta$ at step $t$ anchored at $(r_0, c_0)$ with $r_0 \equiv c_0 \equiv \pi_t \pmod 2$. Its main-diagonal sites $(r_0, c_0)$ and $(r_0 + 1, c_0 + 1)$ lie on the same even main diagonal $u_\beta = (r_0 - c_0) \bmod L$, and its anti-diagonal sites $(r_0, c_0 + 1)$ and $(r_0 + 1, c_0)$ lie on the same odd anti-diagonal $v_\beta = (r_0 + c_0 + 1) \bmod L$. Passing from $t$ to $t + 1$ swaps relative parities within $\beta$: $(0, 0) \leftrightarrow (1, 1)$ and $(0, 1) \leftrightarrow (1, 0)$. Hence $\beta$'s contribution to $P_-(u_\beta)$ changes from $a - e$ to $e' - a'$, and its contribution to $P_+(v_\beta)$ changes from $b - d$ to $d' - b'$. On every non-colliding block, $(a', b', d', e') = (e, d, b, a)$ gives $e' - a' = a - e$ and $d' - b' = b - d$ identically. On both colliding states $(1, 0; 0, 1) \leftrightarrow (0, 1; 1, 0)$, both sides satisfy $a - e = 0 = e' - a'$ and $b - d = 0 = d' - b'$. Every block update permutes its four bits and preserves mass. Summing over the disjoint blocks gives both claims for each step, and invertibility gives the identities at negative times. $\square$

**Theorem 2 (Exact Cartesian-envelope invariance).** *Let $B_0 = I \times J \subseteq \Lambda$ be any rectangle ($I = [r_{\min}, r_{\max})$, $J = [c_{\min}, c_{\max})$). Define the four ballistically translated channel rectangles*
$$B_{++}(t) = (I + t) \times (J + t), \quad B_{--}(t) = (I - t) \times (J - t),$$
$$B_{+-}(t) = (I + t) \times (J - t), \quad B_{-+}(t) = (I - t) \times (J + t),$$
*where interval membership and shifts are taken modulo $L$. Identify a parity bit $b$ with velocity sign $1-2b$ in each coordinate. Define the channel-restricted support set*
$$S(t) := \bigl\{ g \in \{0, 1\}^\Lambda : \forall (r, c) \text{ with } g(r, c) = 1,\; (r, c) \in B_{\sigma(r, c; t)}(t) \bigr\}.$$
*Then $S(t)$ is an exact bijective invariant of the dynamics: if $g_0 \in S(0)$ then $g_t \in S(t)$ for all $t \in \mathbb{Z}$.*

**Proof.** Assume $g_t \in S(t)$ and consider any $2 \times 2$ block $\beta$ anchored at $(r_0, c_0)$. Under $\Phi_{\mathrm{free}}$, every live bit translates by $\mathbf{v}_\sigma$ while keeping relative parity $\sigma$ at $t + 1$, preserving membership in $B_\sigma(t + 1)$. If $\beta$ holds the main-diagonal collision $(1, 0; 0, 1)$, then $r_0 \in I + t$, $c_0 \in J + t$, $r_0 + 1 \in I - t$, and $c_0 + 1 \in J - t$. The $90^\circ$ scatter places outgoing bits at $(r_0, c_0 + 1)$ (relative parity $(- +)$ at $t + 1$) and $(r_0 + 1, c_0)$ (relative parity $(+ -)$ at $t + 1$). Shifting the four inclusions by $\pm 1$ gives $r_0 \in I - (t + 1)$, $c_0 + 1 \in J + (t + 1)$—so $(r_0, c_0 + 1) \in B_{-+}(t + 1)$—and $r_0 + 1 \in I + (t + 1)$, $c_0 \in J - (t + 1)$—so $(r_0 + 1, c_0) \in B_{+-}(t + 1)$. The anti-diagonal collision $(0, 1; 1, 0)$ is symmetric. Since free transport bijects the allowed site sets at $t$ and $t + 1$, $|S(t)| = |S(t + 1)|$; thus the one-step bijection maps $S(t)$ onto $S(t + 1)$ and its inverse maps $S(t + 1)$ onto $S(t)$, extending invariance to all $t \in \mathbb{Z}$. $\square$

## 3. Formal verification in Lean 4

Local involutivity, mass conservation, both diagonal line-momentum conservation identities, and the single-block integer-interval Cartesian-envelope identity over all $(r_{\min}, r_{\max}, c_{\min}, c_{\max}, t, r_0, c_0) \in \mathbb{Z}^7$ and all $16$ block states are formally verified in Lean 4.37.1 in `EmergenceProofs/MargolusLineInvariants.lean` (`margolusGasBlock_involutive`, `margolusGasBlock_conserves_mass`, `margolusGasBlock_conserves_main_diag_momentum`, `margolusGasBlock_conserves_anti_diag_momentum`, `margolusGasBlock_preserves_cartesian_envelope`). The modular argument, assembly over a full partition and extension to all integer times are given in Section 2.

## References

1. N. Margolus, *Physics-like models of computation*, Physica D **10** (1984), 81–95.
2. T. Toffoli and N. Margolus, *Invertible cellular automata: a review*, Physica D **45** (1990), 229–253.
