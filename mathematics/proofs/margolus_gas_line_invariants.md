# Exact Diagonal Line-Momentum Invariants and Cartesian-Envelope Confinement in the Margolus-Partitioned Elastic Block Gas

**Status**: `[DERIVED]` (Verified algebraically and computationally in `EXP-020` and `reports/negative_results/adversarial_review_exp020.md`)  
**Date**: 2026-12-27  
**Linked Experiment**: `EXP-020` (`H067a`–`H067c`, Stage 4 `TIME`)

---

## 1. Setup and Rule Definition

Let $\Lambda = (\mathbb{Z}/L\mathbb{Z})^2$ with even $L \ge 4$ carry binary configurations $g \in \{0, 1\}^{\Lambda}$. At time step $t \in \mathbb{Z}$, partition $\Lambda$ into disjoint $2 \times 2$ blocks anchored at $(2i + \pi_t, 2j + \pi_t) \pmod L$ where $\pi_t = t \bmod 2$. Inside each $2 \times 2$ block with entries $(a, b; d, e)$ and occupation $k = a + b + d + e$, the **Margolus elastic block gas** (`margolus_gas`, the Margolus-neighborhood HPP lattice gas) applies the involution $\Phi$:

- For $k \in \{0, 4\}$: $\Phi(a, b; d, e) = (a, b; d, e)$ (identity).
- For $k \in \{1, 3\}$ or adjacent pairs ($k = 2$ with $a + e = 1$): $\Phi(a, b; d, e) = (e, d; b, a)$ ($180^\circ$ rotation).
- For diagonal pairs ($k = 2$ with $a = e = 1, b = d = 0$ or $b = d = 1, a = e = 0$): $\Phi(a, b; d, e) = (d, a; e, b)$ ($90^\circ$ rotation, swapping the two diagonals).

Observe that on **every** $2 \times 2$ block except the two diagonal head-on collision states $(1, 0; 0, 1) \leftrightarrow (0, 1; 1, 0)$, $\Phi$ coincides identically with the non-interacting $180^\circ$ block rotation $\Phi_{\mathrm{free}}(a, b; d, e) = (e, d; b, a)$ (`free_shift_null`).

---

## 2. Decomposition into Four Ballistic Diagonal Channels

At any even time $t = 2m$, classify each lattice site $(r, c) \in \Lambda$ by its parity pair $(\sigma_r, \sigma_c) \in \{0, 1\}^2$ where $\sigma_r = r \bmod 2$, $\sigma_c = c \bmod 2$. Under $\Phi_{\mathrm{free}}$ over two ticks ($t \to t + 2$), every site translates rigidly without interaction:

- Channel $(0, 0)$ (top-left of even block, velocity $\mathbf{v}_{++} = (+1, +1)$): moves by $(+2, +2)$ every 2 ticks.
- Channel $(1, 1)$ (bottom-right of even block, velocity $\mathbf{v}_{--} = (-1, -1)$): moves by $(-2, -2)$ every 2 ticks.
- Channel $(0, 1)$ (top-right of even block, velocity $\mathbf{v}_{+-} = (+1, -1)$): moves by $(+2, -2)$ every 2 ticks.
- Channel $(1, 0)$ (bottom-left of even block, velocity $\mathbf{v}_{-+} = (-1, +1)$): moves by $(-2, +2)$ every 2 ticks.

For each diagonal coordinate $u \in \mathbb{Z}/L\mathbb{Z}$, define the two **directed diagonal line-momentum sums** at even $t$:
$$P_-(u; t) := \sum_{\substack{(r, c) \in \Lambda \\ (r - c) \equiv u \pmod L}} \big(\mathbf{1}_{(r, c) \in (0, 0)} - \mathbf{1}_{(r, c) \in (1, 1)}\big) g_t(r, c),$$
$$P_+(u; t) := \sum_{\substack{(r, c) \in \Lambda \\ (r + c) \equiv u \pmod L}} \big(\mathbf{1}_{(r, c) \in (0, 1)} - \mathbf{1}_{(r, c) \in (1, 0)}\big) g_t(r, c).$$

---

## 3. Theorem 1 (Exact Conservation of $2L$ Diagonal Line Momenta)

**Proposition 1.** *For every initial state $g_0 \in \{0, 1\}^\Lambda$, every diagonal index $u \in \mathbb{Z}/L\mathbb{Z}$, and every integer $m \in \mathbb{Z}$, both $P_-(u; 2m) = P_-(u; 0)$ and $P_+(u; 2m) = P_+(u; 0)$ are exact invariants of `margolus_gas`.*

**Proof.** Every $2 \times 2$ block anchored at $(r_0, c_0)$ contains two main-diagonal sites $(r_0, c_0)$ and $(r_0 + 1, c_0 + 1)$ that share the **same** difference $(r_0 + 1) - (c_0 + 1) \equiv r_0 - c_0 \pmod L$, and two anti-diagonal sites $(r_0, c_0 + 1)$ and $(r_0 + 1, c_0)$ that share the **same** sum $(r_0 + 1) + c_0 \equiv r_0 + (c_0 + 1) \pmod L$.

Check the change in local block contributions $(a - e)$ on the main diagonal and $(b - d)$ on the anti-diagonal under $\Phi$ (remembering that after a $180^\circ$ swap across the block center, the site roles $(0,0) \leftrightarrow (1,1)$ and $(0,1) \leftrightarrow (1,0)$ reverse parity on the shifted partition, so preserving directed velocity means $(a - e)$ maps to $(e' - a')$ on the next step):
1. Whenever $\Phi = \Phi_{\mathrm{free}}$, every particle continues along its own diagonal line $r - c = \text{const}$ or $r + c = \text{const}$ with unchanged signed velocity, so all $2L$ sums are preserved identically.
2. On the only two colliding states:
   - $(a, b; d, e) = (1, 0; 0, 1)$ has $a - e = 0$ and $b - d = 0$.
   - Its image $(0, 1; 1, 0)$ ALSO has $a' - e' = 0$ and $b' - d' = 0$.

Because every head-on collision exchanges two opposite-velocity particles whose net momentum along BOTH diagonals is zero, every single one of the $2L$ diagonal line momenta $P_-(u)$ and $P_+(u)$ is conserved exactly at every even tick. $\square$

---

## 4. Theorem 2 (Exact Cartesian-Envelope Invariance for Rectangular Droplets)

**Proposition 2.** *Let $B_0 = I \times J \subseteq \Lambda$ be an even-aligned rectangle ($I = [r_{\min}, r_{\max}), J = [c_{\min}, c_{\max})$ with even endpoints). Define the four ballistically translated channel rectangles at time $t$:*
$$B_{++}(t) = (I + t) \times (J + t), \quad B_{--}(t) = (I - t) \times (J - t),$$
$$B_{+-}(t) = (I + t) \times (J - t), \quad B_{-+}(t) = (I - t) \times (J + t),$$
*and their channel-restricted support set*
$$S(t) := \big\{ g \in \{0, 1\}^\Lambda : \text{every } 1\text{-bit in channel } \sigma \text{ lies inside } B_\sigma(t) \big\}.$$
*Then $S(t)$ is an **exact dynamical invariant** of `margolus_gas`: if $g_0 \in S(0)$ then $g_t \in S(t)$ for all $t \in \mathbb{Z}$.*

**Proof.** Suppose at step $t$ we have $g_t \in S(t)$. Under $\Phi_{\mathrm{free}}$, each channel translates rigidly by $\mathbf{v}_\sigma$, mapping $S(t)$ bijectively onto $S(t + 1)$. A collision occurs inside a $2 \times 2$ block $\beta$ only if:
- Case 1: $\beta$ holds a main-diagonal pair $(1, 0; 0, 1)$, meaning its $(++)$ and $(--)$ sites are both occupied. By hypothesis, the block coordinates lie in $B_{++}(t) \cap B_{--}(t) = [(I+t) \cap (I-t)] \times [(J+t) \cap (J-t)]$. Because Cartesian products distribute over intersection, this set equals **identically** $B_{+-}(t) \cap B_{-+}(t) = [(I+t) \cap (I-t)] \times [(J-t) \cap (J+t)]$. Hence the outgoing $(+-)$ and $(-+)$ particles produced by the $90^\circ$ rotation lie inside $B_{+-}(t+1)$ and $B_{-+}(t+1)$ respectively.
- Case 2: Symmetrically, an anti-diagonal pair $(0, 1; 1, 0)$ occurs only in $B_{+-}(t) \cap B_{-+}(t) = B_{++}(t) \cap B_{--}(t)$, placing outgoing $(++)$ and $(--)$ particles inside $B_{++}(t+1)$ and $B_{--}(t+1)$.

By induction (and identically under the self-inverse backward evolution), $g_t \in S(t)$ for all $t \in \mathbb{Z}$. $\square$

---

## 5. Physical Consequences Verified in `EXP-020`

1. **Exact Macroscopic Echo Confinement Despite Microscopic Butterfly Chaos**: In `EXP-020` (`L = 64, T = 80` and `L = 96, T = 120`, $B_0 = [L/4, 3L/4)^2$), at $T = 5L/4$ the center flip $(L/2, L/2)$ lies inside $B_{\sigma}(T)$ for its channel, so the 1-bit perturbed state $g_{\mathrm{fwd,pert}}$ STILL belongs to $S(T)$. Rewinding $T$ steps therefore forces **100% of all damaged bits** (`263.6` bits at `L = 64`, `650.1` bits at `L = 96`, `0` particles outside $B_0$ across `32/32` runs) back inside $B_0$, yielding macroscopic entropy gap $\Delta S_{\mathrm{echo}} = +0.0008$ bits/site despite strong microscopic butterfly spreading ($v_B \approx 0.95$–$1.00$ in uniform backgrounds)!
2. **Breaking Proposition 2 While Retaining Proposition 1**: For non-Cartesian droplets (such as a circular disk $D_R$, where $D_{++}(t) \cap D_{--}(t) \ne D_{+-}(t) \cap D_{-+}(t)$), Proposition 2 no longer holds and particles leak weakly outside the initial mask (`104`–`140` bits at `L = 96`), yet Proposition 1's $2L$ exact line-momentum conservation laws still suppress macroscopic echo irreversibility by $>10\times$ relative to non-integrable thermalizing scramblers (`critters`, `c4comp_1_1_0_3`, `c4comp_1_0_0_3`) that break all $2L$ invariants.
