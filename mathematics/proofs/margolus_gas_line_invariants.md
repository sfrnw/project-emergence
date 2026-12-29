# Exact Diagonal Line-Momentum Invariants and Cartesian-Envelope Confinement in the Margolus-Partitioned Elastic Block Gas

**Status**: `[DERIVED]` (Audited and accepted by Role 6 in `reports/negative_results/adversarial_review_exp020b.md`; core involution, mass, diagonal line-momentum, and universal Cartesian-envelope invariance theorems machine-verified in Lean 4.37.1 at [`mathematics/lean/EmergenceProofs/MargolusLineInvariants.lean`](../lean/EmergenceProofs/MargolusLineInvariants.lean) with zero `sorry` and zero custom axioms)  
**Date**: 2026-12-27  
**Linked Experiments**: `EXP-020`, `EXP-020b`, `EXP-020c` (Stage 4 `TIME`)

---

## 1. Setup and Rule Definition

Let $\Lambda = (\mathbb{Z}/L\mathbb{Z})^2$ with even $L \ge 4$ carry binary configurations $g \in \{0, 1\}^{\Lambda}$. At time step $t \in \mathbb{Z}$, let $\pi_t = t \bmod 2$ and partition $\Lambda$ into disjoint $2 \times 2$ blocks anchored at $(2i + \pi_t, 2j + \pi_t) \pmod L$. Inside each $2 \times 2$ block with entries $(a, b; d, e)$ and occupation $k = a + b + d + e$, the **Margolus elastic block gas** (`margolus_gas`, Margolus-partitioned HPP lattice gas) applies the involution $\Phi$:

- For $k \in \{0, 4\}$: $\Phi(a, b; d, e) = (a, b; d, e)$ (identity).
- For $k \in \{1, 3\}$ or adjacent pairs ($k = 2$ with $a + e = 1$): $\Phi(a, b; d, e) = (e, d; b, a)$ ($180^\circ$ rotation).
- For diagonal pairs ($k = 2$ with $a = e = 1, b = d = 0$ or $b = d = 1, a = e = 0$): $\Phi(a, b; d, e) = (d, a; e, b)$ ($90^\circ$ rotation, swapping the two diagonals).

On every $2 \times 2$ block except the two diagonal head-on collision states $(1, 0; 0, 1) \leftrightarrow (0, 1; 1, 0)$, $\Phi$ coincides identically with the non-interacting $180^\circ$ block rotation $\Phi_{\mathrm{free}}(a, b; d, e) = (e, d; b, a)$ (`free_shift_null`).

---

## 2. Decomposition into Four Ballistic Diagonal Channels

At any tick $t \in \mathbb{Z}$ (even or odd), define each site's **block-relative parity**
$$\sigma(r, c; t) := \big((r - \pi_t) \bmod 2,\ (c - \pi_t) \bmod 2\big) \in \{0, 1\}^2.$$
Under a single step $t \to t + 1$ of $\Phi_{\mathrm{free}}$, every site moves by one lattice unit diagonally AND keeps the **same** block-relative parity $\sigma$ on the shifted partition $\pi_{t+1} = 1 - \pi_t$:
- $\sigma = (0, 0)$ (top-left of current block): $(r, c) \mapsto (r + 1, c + 1) \pmod L$, velocity $\mathbf{v}_{++} = (+1, +1)$;
- $\sigma = (1, 1)$ (bottom-right): $(r, c) \mapsto (r - 1, c - 1) \pmod L$, velocity $\mathbf{v}_{--} = (-1, -1)$;
- $\sigma = (0, 1)$ (top-right): $(r, c) \mapsto (r + 1, c - 1) \pmod L$, velocity $\mathbf{v}_{+-} = (+1, -1)$;
- $\sigma = (1, 0)$ (bottom-left): $(r, c) \mapsto (r - 1, c + 1) \pmod L$, velocity $\mathbf{v}_{-+} = (-1, +1)$.

Notice the exact parity constraints on diagonal coordinates:
- Every site with $\sigma \in \{(0,0), (1,1)\}$ satisfies $(r - c) \equiv 0 \pmod 2$ at **every** tick $t$, so $u = (r - c) \bmod L$ takes only the **$L/2$ even** values $u \in \{0, 2, \dots, L - 2\}$.
- Every site with $\sigma \in \{(0,1), (1,0)\}$ satisfies $(r + c) \equiv 1 \pmod 2$ at **every** tick $t$, so $v = (r + c) \bmod L$ takes only the **$L/2$ odd** values $v \in \{1, 3, \dots, L - 1\}$.

Define the **$L$ non-trivial directed diagonal line-momentum sums** ($L/2$ main diagonals + $L/2$ anti-diagonals):
$$P_-(u; t) := \sum_{\substack{(r, c) \in \Lambda \\ (r - c) \equiv u \pmod L}} \big(\mathbf{1}_{\sigma(r,c;t)=(0,0)} - \mathbf{1}_{\sigma(r,c;t)=(1,1)}\big) g_t(r, c), \quad u \in \{0, 2, \dots, L-2\},$$
$$P_+(v; t) := \sum_{\substack{(r, c) \in \Lambda \\ (r + c) \equiv v \pmod L}} \big(\mathbf{1}_{\sigma(r,c;t)=(0,1)} - \mathbf{1}_{\sigma(r,c;t)=(1,0)}\big) g_t(r, c), \quad v \in \{1, 3, \dots, L-1\}.$$
*(The complementary $L$ sums with odd $u$ or even $v$ are vacuously $0$ on every configuration and every rule.)*

---

## 3. Theorem 1 (Exact Conservation of $L$ Non-Trivial Diagonal Line Momenta)

**Proposition 1.** *For every initial state $g_0 \in \{0, 1\}^\Lambda$, every even $u \in \{0, 2, \dots, L-2\}$, every odd $v \in \{1, 3, \dots, L-1\}$, and every integer step $t \in \mathbb{Z}$, both $P_-(u; t) = P_-(u; 0)$ and $P_+(v; t) = P_+(v; 0)$ (alongside total particle count $N = \sum_{r,c} g_t(r,c)$) are exact invariants of `margolus_gas`.*

**Proof.** Consider any $2 \times 2$ block $\beta$ at step $t$ anchored at $(r_0, c_0)$ with $r_0 \equiv c_0 \equiv \pi_t \pmod 2$. Its main-diagonal pair $(r_0, c_0)$ and $(r_0 + 1, c_0 + 1)$ both lie on the **same** even main diagonal $u_\beta = (r_0 - c_0) \bmod L$, and its anti-diagonal pair $(r_0, c_0 + 1)$ and $(r_0 + 1, c_0)$ both lie on the **same** odd anti-diagonal $v_\beta = (r_0 + c_0 + 1) \bmod L$.

Under one step $t \to t + 1$, the four sites of $\beta$ swap relative parities into the next partition $\pi_{t+1} = 1 - \pi_t$: $(r_0, c_0)$ becomes $\sigma=(1,1)$ at $t+1$, $(r_0+1, c_0+1)$ becomes $\sigma=(0,0)$, $(r_0, c_0+1)$ becomes $\sigma=(1,0)$, and $(r_0+1, c_0)$ becomes $\sigma=(0,1)$. Thus block $\beta$'s contribution to $P_-(u_\beta)$ changes from $(a - e)$ to $(e' - a')$, and its contribution to $P_+(v_\beta)$ changes from $(b - d)$ to $(d' - b')$.
1. Whenever $\Phi = \Phi_{\mathrm{free}}$, $(a', b', d', e') = (e, d, b, a)$, so $e' - a' = a - e$ and $d' - b' = b - d$: exact invariance on every block.
2. On the two colliding states $(1, 0; 0, 1) \leftrightarrow (0, 1; 1, 0)$, both pre-collision and post-collision blocks satisfy $a - e = 0 = e' - a'$ and $b - d = 0 = d' - b'$.

Summing over all disjoint $2 \times 2$ blocks yields $P_-(u; t+1) = P_-(u; t)$ and $P_+(v; t+1) = P_+(v; t)$ for all $t \in \mathbb{Z}$. $\square$

---

## 4. Theorem 2 (Exact Cartesian-Envelope Invariance for Rectangular Droplets)

**Proposition 2.** *Let $B_0 = I \times J \subseteq \Lambda$ be any rectangle ($I = [r_{\min}, r_{\max}), J = [c_{\min}, c_{\max})$). Define the four ballistically translated channel rectangles at step $t$:*
$$B_{++}(t) = (I + t) \times (J + t), \quad B_{--}(t) = (I - t) \times (J - t),$$
$$B_{+-}(t) = (I + t) \times (J - t), \quad B_{-+}(t) = (I - t) \times (J + t),$$
*and the channel-restricted support set*
$$S(t) := \big\{ g \in \{0, 1\}^\Lambda : \forall (r,c) \text{ with } g(r,c)=1,\ (r,c) \in B_{\sigma(r,c;t)}(t) \big\}.$$
*Then $S(t)$ is an **exact dynamical invariant** of `margolus_gas`: if $g_0 \in S(0)$ then $g_t \in S(t)$ for all $t \in \mathbb{Z}$.*

**Proof.** Assume $g_t \in S(t)$, and consider any $2 \times 2$ block $\beta$ at step $t$ anchored at $(r_0, c_0)$.
1. Under $\Phi_{\mathrm{free}}$, each live bit translates by $\mathbf{v}_\sigma$ while retaining relative parity $\sigma$ at $t + 1$: e.g., $(r_0, c_0) \in B_{++}(t) \implies (r_0 + 1, c_0 + 1) \in (I + t + 1) \times (J + t + 1) = B_{++}(t + 1)$, and identically for $(--), (+-), (-+)$.
2. Suppose $\beta$ contains the main-diagonal collision $(1, 0; 0, 1)$, so $(r_0, c_0) \in B_{++}(t)$ and $(r_0 + 1, c_0 + 1) \in B_{--}(t)$. That means:
   $$r_0 \in I + t,\quad c_0 \in J + t,\quad r_0 + 1 \in I - t,\quad c_0 + 1 \in J - t.$$
   The $90^\circ$ collision outputs live bits at $(r_0, c_0 + 1)$ (which has relative parity $\sigma = (1, 0) = (-+)$ at $t + 1$) and $(r_0 + 1, c_0)$ (which has relative parity $\sigma = (0, 1) = (+-)$ at $t + 1$). Check their exact memberships at $t + 1$:
   - From $r_0 + 1 \in I - t$, subtracting $1$ gives $r_0 \in I - (t + 1)$; from $c_0 \in J + t$, adding $1$ gives $c_0 + 1 \in J + (t + 1)$. Hence $(r_0, c_0 + 1) \in (I - (t + 1)) \times (J + (t + 1)) = B_{-+}(t + 1)$!
   - From $r_0 \in I + t$, adding $1$ gives $r_0 + 1 \in I + (t + 1)$; from $c_0 + 1 \in J - t$, subtracting $1$ gives $c_0 \in J - (t + 1)$. Hence $(r_0 + 1, c_0) \in (I + (t + 1)) \times (J - (t + 1)) = B_{+-}(t + 1)$!
3. Symmetrically, an anti-diagonal collision $(0, 1; 1, 0)$ satisfies $r_0 \in I + t, c_0 + 1 \in J - t, r_0 + 1 \in I - t, c_0 \in J + t$, placing its outgoing bits at $(r_0, c_0) \in B_{--}(t + 1)$ and $(r_0 + 1, c_0 + 1) \in B_{++}(t + 1)$.

Because free transport bijects the allowed site sets at $t$ and $t + 1$, the finite configuration sets $S(t)$ and $S(t + 1)$ have equal cardinality; the one-step bijection of `margolus_gas` maps $S(t)$ into $S(t + 1)$ and therefore onto $S(t + 1)$, so its inverse maps $S(t + 1)$ onto $S(t)$, proving $g_t \in S(t)$ for all $t \in \mathbb{Z}$ (for both even-aligned and odd-aligned rectangles). $\square$

---

## 5. Empirical Scope Verified in `EXP-020`, `EXP-020b`, and `EXP-020c`

1. **Exact Rectangular Echo Confinement (`EXP-020`)**: For $B_0 = [L/4, 3L/4)^2$, provided the perturbed midpoint configuration remains inside $S(T)$, `100%` of echo-damaged bits in `margolus_gas` (`263.6` at `L=64`, `650.1` at `L=96`, `0` exterior bits across `32/32` runs) return inside $B_0$ ($\Delta S_{\mathrm{echo}} = +0.0008$ bits/site).
2. **Non-Cartesian Circular Disk (`EXP-020b`, `EXP-020c`)**: Replacing $B_0$ with a circular disk leaves the rectangle hypothesis of Proposition 2 (`f_out = 0.0696` vs `0.0000`), while Proposition 1's $L$ non-trivial diagonal line momenta remain exact (`max|dP| == 0` across `64/64` runs). Empirically, `margolus_gas` exhibits periodic revivals and `12.17×–21.11×` smaller disk echo entropy gaps than the three tested line-momentum-breaking rules (`critters`, `c4comp_1_1_0_3`, `c4comp_1_0_0_3`), though line conservation alone does not mathematically prove the revival period or sole causation of the echo gap.
