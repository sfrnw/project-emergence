# Exact Strictly-Local Stability Barriers on Closed Flat 2D Square Surfaces and Unique Optimality of the Symmetric Wedge Midpoint

**Authors:** Aleksandr Safronov, in collaboration with AI  
**Status:** `[DERIVED]` (graph-theoretic derivation and exhaustive finite-torus verification in `tests/test_exp066c.py`; 7 underlying integer-arithmetic and list-quantization identities `[FORMALLY VERIFIED]` in Lean 4.37.1, `mathematics/lean/EmergenceProofs/FlatSheetLocalBarrier.lean`, zero `sorry`, zero `native_decide`, standard axioms only; recorded as an elementary corollary of Theorems #19 and #20 without incrementing the credited theorem ledger)  
**Scope:** Finite simple bipartite 4-regular $(0, 2)$-graphs with alternating spin assignments under the zero-target-degree wedge-plus-curvature Hamiltonian and strictly local radius-$\le 3$ elementary transitions (`L2`, `L3`, `LS`).

---

## 1. Setup & Motivation

Consider a finite simple graph $G = (V, E)$ with spin assignment $S \in \{-1, +1\}^V$ governed by the coordinate-free, target-degree-free local Hamiltonian
$$
H(S, G) = -J \sum_{(u, v) \in E} S_u S_v + \alpha \sum_{v \in V} \binom{d_v}{2} + \gamma \sum_{e \in E} \kappa_{\mathrm{OR}}^{(1/2)}(e)^2 + \eta \sum_{u < v} \max\!\bigl(0, (A^2)_{uv} - 2\bigr)^2,
$$
where $J < 0$ is antiferromagnetic ($|J| = -J > 0$), $\alpha > 0$, $\gamma > 0$, $\eta > 0$, $d_v$ is the degree of vertex $v$, $(A^2)_{uv}$ is the number of common neighbors of $u$ and $v$, and $\kappa_{\mathrm{OR}}^{(1/2)}(e)$ is the lazy ($\alpha_{\mathrm{lazy}} = 1/2$) Ollivier–Ricci curvature of edge $e$ (Ollivier, 2009).

A **closed flat 2D square surface** is a connected 4-regular bipartite $(0, 2)$-graph (triangle-free, with every pair of vertices sharing at most two common neighbors) in which every edge lies in exactly $c_4(e) = 2$ four-cycles, so $\kappa_{\mathrm{OR}}^{(1/2)}(e) = 0$ on every edge and $\sum_{u < v} \max(0, (A^2)_{uv} - 2)^2 = 0$. Paired with an alternating bipartition spin assignment ($S_u S_v = -1$ for all $uv \in E$), every such state minimizes $H(S, G)$ within the 2D wedge window $r = |J| / \alpha \in (6, 8)$.

Under strictly local radius-$\le 3$ topology dynamics (`L2` 2-hop wedge toggle, `L3` 3-hop path toggle, and `LS` radius-2 local 2-switch around a common center $z$), how strongly is a closed flat 2D square surface protected against single elementary transitions? We derive exact, sharp activation barriers for every elementary move type.

---

## 2. Main Results & Proofs

### Proposition 1 (Universal Single-Edge `L2` and `L3` Stability Barriers)
Let $(S, G)$ be a bipartite 4-regular graph with alternating ground-state spins ($S_u S_v = -1$ on all $uv \in E$), zero curvature penalty, and zero congestion penalty. Under any strictly local single-edge transition:
1. **(`L2` addition, `l2_add_barrier_lower_bound`)**: Every `L2` proposal connects two distinct neighbors $u, v \in N(z)$ of a common center $z$. Because $G$ is bipartite, $S_u = S_v$ ($S_u S_v = +1$) and $uv \notin E$. Adding $uv$ raises $d_u, d_v: 4 \to 5$, so $\Delta E_{\mathrm{spin}} = +|J|$, $\Delta E_{\mathrm{wedge}} = 2\alpha\bigl(\binom{5}{2} - \binom{4}{2}\bigr) = 8\alpha$, and since $\Delta E_{\mathrm{curv}} \ge 0$, $\Delta E_{\mathrm{cong}} \ge 0$,
   $$
   \Delta H_{\mathrm{L2\text{-}add}} \ge |J| + 8\alpha.
   $$
2. **(`L3` addition, `l3_add_barrier_lower_bound`)**: Every `L3` addition connects two non-adjacent vertices $u, v$ joined by a simple 3-path $u - z_1 - z_2 - v$. By bipartiteness $S_u S_v = -1$, so $\Delta E_{\mathrm{spin}} = -|J|$ and $\Delta E_{\mathrm{wedge}} = 8\alpha$, giving
   $$
   \Delta H_{\mathrm{L3\text{-}add}} \ge 8\alpha - |J| > 0 \qquad \text{whenever } |J| < 8\alpha.
   $$
3. **(`L3` deletion, `l3_del_barrier_lower_bound`)**: Because $G$ is triangle-free, no existing edge can be proposed by `L2`; every single-edge deletion occurs via `L3` (since every edge of a flat surface lies in $c_4(e) = 2$ four-cycles). Deleting $uv \in E$ lowers $d_u, d_v: 4 \to 3$, giving $\Delta E_{\mathrm{spin}} = +|J|$ and $\Delta E_{\mathrm{wedge}} = 2\alpha\bigl(\binom{3}{2} - \binom{4}{2}\bigr) = -6\alpha$, hence
   $$
   \Delta H_{\mathrm{L3\text{-}del}} \ge |J| - 6\alpha > 0 \qquad \text{whenever } |J| > 6\alpha.
   $$
4. **(Unique optimality of the symmetric midpoint $r = 7$, `single_edge_stability_gap_unique_max_at_r7`)**: For all $|J|$ and $\alpha > 0$,
   $$
   \min(8\alpha - |J|,\, |J| - 6\alpha) \le \alpha,
   $$
   with equality **if and only if** $|J| = 7\alpha$.

*Proof.* Parts 1–3 follow directly from the exact degree increments $\binom{5}{2} - \binom{4}{2} = 4$ and $\binom{3}{2} - \binom{4}{2} = -3$ together with non-negativity of $\gamma \sum \kappa^2$ and $\eta \sum \max(0, (A^2)_{uv} - 2)^2$. For Part 4, $(8\alpha - |J|) + (|J| - 6\alpha) = 2\alpha$, so $\min(8\alpha - |J|, |J| - 6\alpha) \le \alpha$, with equality iff $8\alpha - |J| = |J| - 6\alpha = \alpha$, i.e., $|J| = 7\alpha$. $\square$

### Proposition 2 (Exact `L3`-Deletion Curvature Jump on a Flat $\mathbb{Z}^2$ Patch)
(`l3_del_flat_surface_exact_curv_jump`) Let $G$ be a closed flat 2D square surface and $e = uv \in E$ an edge whose local 2-neighborhood is isomorphic to a patch of $\mathbb{Z}^2$ (ensuring the 8 neighboring edges of the two squares containing $uv$ and the two opposite incident edges are pairwise distinct and remain bipartite $(0, 2)$-edges upon deleting $uv$). Deleting $uv$ leaves zero congestion excess and produces nonzero Ollivier–Ricci curvature on exactly 8 edges:
- 4 incident $(3, 4)$-edges belonging to the two broken squares, each with matching count $M = 1$ and exact curvature $\kappa = \frac{1}{3} + \frac{1 + 1}{4} - 1 = -\frac{1}{6}$;
- 2 incident $(3, 4)$-edges opposite $uv$, each with $M = 2$ and exact curvature $\kappa = \frac{1}{3} + \frac{1 + 2}{4} - 1 = +\frac{1}{12}$;
- 2 parallel $(4, 4)$-edges across the two broken squares, each dropping $c_4: 2 \to 1$ and acquiring $\kappa = -\frac{1}{4}$.

Consequently,
$$
\Delta\!\left(\sum_{e \in E} \kappa(e)^2\right) = 4\!\left(-\frac{1}{6}\right)^2 + 2\!\left(\frac{1}{12}\right)^2 + 2\!\left(-\frac{1}{4}\right)^2 = \frac{16 + 2 + 18}{144} = \frac{36}{144} = \frac{1}{4},
$$
and the exact single-edge deletion barrier is
$$
\Delta H_{\mathrm{L3\text{-}del}} = (|J| - 6\alpha) + \frac{1}{4}\gamma.
$$

*Proof.* Immediate from the mixed-degree bipartite $(0, 2)$-graph curvature formula $\kappa_{\mathrm{OR}}^{(1/2)}(x, y) = \frac{1}{d_x} + \frac{1 + M}{d_y} - 1$ for $d_x \le d_y$ (proved in `mathematics/proofs/dimension_free_wedge_ricci_quantization_theorem.md`) and direct rational summation cleared by $12^2 = 144$. $\square$

### Theorem 3 (Exact Minimal `LS` Local 2-Switch Barrier & Quantized Curvature Bound)
(`ls_flat_sheet_twist_eight_edges_exact`, `ls_flat_4reg_curvature_quantization_lower_bound`) Let $G$ be a closed flat 2D square surface and let an `LS` local 2-switch around center $z$ replace $\{ac, bd\} \to \{ad, bc\}$ where $a, b \in N(z)$, $c \in N(a)\setminus\{z\}$, $d \in N(b)\setminus\{z\}$. Because $a, b$ share color (opposite to $z$) and $c, d$ share color (same as $z$), every `LS` move preserves all vertex degrees ($d_v = 4$) and bipartition ($\Delta E_{\mathrm{spin}} = 0$, $\Delta E_{\mathrm{wedge}} = 0$).

1. **(Quantized lower bound)**: On any 4-regular bipartite $(0, 2)$-graph, every edge with $c_4(e) \neq 2$ satisfies $16\,\kappa(e)^2 = (c_4(e) - 2)^2 \ge 1$. Hence
   $$
   16 \sum_{e \in E} \kappa(e)^2 \ge \bigl|\{e \in E : c_4(e) \neq 2\}\bigr|.
   $$
   Whenever a local switch leaves at least 8 curved edges, $\sum_{e \in E} \kappa(e)^2 \ge \frac{1}{2}$ and $\Delta H_{\mathrm{LS}} \ge \frac{1}{2}\gamma$.
2. **(Exact minimal $\mathbb{Z}^2$ twist attainment)**: On any flat 2D square surface whose local 3-ball around $z$ is isomorphic to the flat $\mathbb{Z}^2$ 3-ball ($|B_3(z)| = 25$, e.g., $C_8 \square C_8$ and larger tori), choosing opposite neighbors $a = (0, 1)$, $b = (0, -1)$ of $z = (0, 0)$ and parallel neighbors $c = (1, 1)$, $d = (1, -1)$ breaks both outer squares (6 surviving edges drop $c_4: 2 \to 1$, $\kappa = -1/4$) while both newly inserted edges $ad, bc$ lie in exactly 1 square ($c_4 = 1$, $\kappa = -1/4$) with zero congestion excess ($\Delta E_{\mathrm{cong}} = 0$). Thus exactly 8 edges acquire $\kappa = -1/4$, yielding
   $$
   \Delta\!\left(\sum_{e \in E} \kappa(e)^2\right) = 8 \cdot \left(-\frac{1}{4}\right)^2 = \frac{1}{2}, \qquad \Delta H_{\mathrm{LS}}^{\min} = \frac{1}{2}\gamma.
   $$
   Exhaustive computational enumeration over all 34 valid `LS` moves around a vertex confirms this exact minimum $\frac{1}{2}\gamma$ on $C_6 \square C_6$, $C_6 \square C_8$, $C_8 \square C_8$, and $C_{10} \square C_{10}$ (not an analytic case-exhaustion proof inside Lean).

### Concrete Evaluation at $(J_2, \alpha, \gamma, \eta) = (-28, 4, 10, 2)$
At the canonical symmetric midpoint $r = |J_2|/\alpha = 7$:
- $\Delta H_{\mathrm{L2\text{-}add}} \ge 60.0$,
- $\Delta H_{\mathrm{L3\text{-}add}} \ge 4.0$,
- $\Delta H_{\mathrm{L3\text{-}del}} = 6.5$ (on flat $\mathbb{Z}^2$ patches),
- $\Delta H_{\mathrm{LS}}^{\min} = 5.0$ (exact 34-move spectra verified computationally: $\{5.0, 7.5, 11.5, 12.0, 12.5\}$ on $C_8 \square C_8$ and $C_{10} \square C_{10}$ where $|B_3| = 25$; $\{5.0, 7.5, 10.75, 11.5, 12.5\}$ on $C_6 \square C_6$ where $|B_3| = 23$ introduces a distance-3 wrap-around value $10.75$; and $\{5.0, 7.5, 10.75, 11.5, 12.0, 12.5\}$ on $C_6 \square C_8$ where $|B_3| = 24$).

---

## 3. Lean 4 Machine Verification & Prior Art

All 7 core algebraic and combinatorial statements are formally verified in pure Lean 4.37.1 (`mathematics/lean/EmergenceProofs/FlatSheetLocalBarrier.lean`), registered in `mathematics/lean/CheckAxioms.lean`, and audited with zero `sorry`, zero `native_decide`, and standard kernel axioms only:
- `Emergence.FlatSheetLocalBarrier.l2_add_barrier_lower_bound`
- `Emergence.FlatSheetLocalBarrier.l3_add_barrier_lower_bound`
- `Emergence.FlatSheetLocalBarrier.l3_del_barrier_lower_bound`
- `Emergence.FlatSheetLocalBarrier.single_edge_stability_gap_unique_max_at_r7`
- `Emergence.FlatSheetLocalBarrier.l3_del_flat_surface_exact_curv_jump`
- `Emergence.FlatSheetLocalBarrier.ls_flat_sheet_twist_eight_edges_exact`
- `Emergence.FlatSheetLocalBarrier.ls_flat_4reg_curvature_quantization_lower_bound`

**Scope & Prior-Art Boundaries**:
- Propositions 1–2 rely on elementary degree-combinatorics and the mixed-degree bipartite Ollivier–Ricci formula (Ollivier, 2009; Jost & Liu, 2014). The local $\mathbb{Z}^2$ injectivity condition (local 2-ball / 3-ball isomorphism) is required for the exact curvature constants $\frac{1}{4}\gamma$ and $\frac{1}{2}\gamma$; thin non-flat graphs such as $C_4 \square C_M$ already have nonzero initial curvature ($c_4(e) = 3$) and are excluded by flatness.
- The Lean 4 module verifies **only** the 7 underlying integer-arithmetic inequalities, the unique $r = 7$ optimality, the exact rational curvature sums, and the `List Nat` curved-edge count bound — it contains no graph types, curvature definitions, or `L2`/`L3`/`LS` move definitions. The graph-theoretic incidence counts (Propositions 1–2, Theorem 3) rest on the prose argument above, and the exhaustive 34-move minimum $\Delta H_{\mathrm{LS}}^{\min} = 5.0$ is verified computationally on $C_6 \square C_6$ and $C_8 \square C_8$ in `tests/test_exp066c.py`.

## References

- Ollivier, Y. (2009). *Ricci curvature of Markov chains on metric spaces*. Journal of Functional Analysis, 256(3), 810–864. `https://doi.org/10.1016/j.jfa.2008.11.001`
- Jost, J., & Liu, S. (2014). *Ollivier's Ricci curvature, local clustering and curvature-dimension inequalities on graphs*. Discrete & Computational Geometry, 51(2), 300–322. `https://doi.org/10.1007/s00454-013-9558-1`
