# L1 vs. L2 Ollivier–Ricci Curvature Funnel Gap and Simultaneous Fluidity–Suppression Separation

**Author:** Aleksandr Safronov, in collaboration with AI  
**Status:** `[DERIVED]` quarter-integer lazy ($\alpha = 1/2$) Ollivier–Ricci curvature spectrum on 4-regular bipartite $(0, 2)$-graphs + `[FORMALLY VERIFIED]` exact L1-vs-L2 dominance, $4\times$ shallow-defect gap amplification, ground-state manifold invariance, and simultaneous fluidity–suppression separation in pure Lean 4.37.1 (`mathematics/lean/EmergenceProofs/L1RicciFunnelGap.lean`, 8 kernel-audited statements, zero `sorry`, zero `native_decide`, standard axioms only). Companion engineering corollary supporting `EXP-086` (no standalone credited theorem claimed prior to independent review).

---

## Setting and Motivation

In `EXP-085` (Notebook 109) and `Notebook 105`, quadratic Ollivier–Ricci curvature energy $H_{\mathrm{L2}}(G) = \dots + \gamma \sum_{e \in E} \kappa(e)^2$ hit a dual thermodynamic–kinetic wall at $N = 256$:
1. **Entropy melting on shallow flaws**: A minimal 8-edge local switch (`LS`) on a flat 2D square surface creates eight edges with $|\kappa(e)| = 1/4$, costing only $8\gamma(1/4)^2 = \gamma/2 = 5.0$ at $\gamma = 10$. Consequently, the equilibrium balance temperature falls to $T^*_{\mathrm{L2}}(256) \approx 0.377$, below the annealing plateau $T = 0.43$.
2. **Glassy freezing on deep defects**: Simply multiplying quadratic $\gamma$ by $4\times$ (or lowering $T$ by $4\times$) freezes unit-curvature deep defects ($|\kappa| = 1$, hubs, and handles) by $\exp(-4\beta\gamma)$, trapping disordered $N = 256$ starts in glassy polycrystalline basins (`flat = 0.78`, `d = 6.31 < 7.55`).

Replacing quadratic $\kappa^2$ with **L1 Ricci flatness** $|\kappa|$ —

$$H_{\mathrm{L1}}(G) = -J \sum_{\{u,v\} \in E} s_u s_v + \gamma \sum_{e \in E} |\kappa(e)| + \lambda \sum_{v \in V} (d_v - 4)^2 + \eta \sum_{u < v} (\mathrm{cn}(u, v) - 2)_+^2$$

— keeps the exact same coordinate-free local observable $\kappa(e)$ and exact same zero-curvature flat 2D ground-state manifold while reshaping the energy landscape from a flat-bottomed quadratic bowl into a **V-shaped funnel**.

---

## Main Results (Verified in `L1RicciFunnelGap.lean`)

On 4-regular bipartite $(0, 2)$-graphs, lazy ($\alpha = 1/2$) Ollivier–Ricci edge curvatures lie on the exact quarter-integer grid $\kappa(e) = k/4$ with $k \in \mathbb{Z}$, $|k| \le 4$ (`[DERIVED]` from exact optimal transport on 4-regular neighborhoods). Scaling energies by $16$ gives $16|\kappa| = 4|k|$ and $16\kappa^2 = k^2$.

1. **Exact Flat & Unit-Curvature Matching (`unit_curvature_matching`)**: $|\kappa| = \kappa^2$ if and only if $\kappa = 0$ (flat) or $|\kappa| = 1$ (unit-curvature deep defect).
2. **Strict Fractional-Curvature Dominance (`strict_fractional_dominance`)**: For every fractional curvature $|\kappa| \in \{1/4, 1/2, 3/4\}$, $|\kappa| > \kappa^2$ strictly.
3. **Universal $4\times$ Linear-in-Defect Floor (`list_l1_dominates_l2_and_4x_defect_floor`)**: Over every finite edge-curvature list with $|\kappa(e)| \le 1$,
   $$\sum_e \kappa(e)^2 \le \sum_e |\kappa(e)|, \qquad \sum_e \kappa(e)^2 \ge \frac{1}{16} N_{\mathrm{curved}}, \qquad \sum_e |\kappa(e)| \ge \frac{1}{4} N_{\mathrm{curved}}.$$
4. **Exact Ground-State Invariance (`l1_l2_ground_state_invariance`)**: $\sum_e |\kappa(e)| = 0 \iff \sum_e \kappa(e)^2 = 0 \iff \kappa \equiv 0$.
5. **Exact $4\times$ Shallow-Move Gap Amplification (`l1_flat_move_4x_gap_amplification`)**: At $\gamma = 10$, any 4-edge quarter-integer patch jumps from $5/2$ (`L2`) to $10$ (`L1`) and the minimal 4-regular 8-edge `LS` flaw jumps from $5$ (`L2`) to $20$ (`L1`, exact $4\times$), while unit-curvature deep defects stay unchanged at $10$. (For non-regular `L3`-deletion, which introduces two degree-3 endpoints and eight curved edges $\{-1/4, -1/4, -1/6, -1/6, -1/6, -1/6, +1/12, +1/12\}$, the curvature jump is amplified even further from $5/2$ to $40/3$, an exact $16/3 \approx 5.33\times$ boost!)
6. **Simultaneous Fluidity–Suppression Separation (`simultaneous_fluidity_and_shallow_suppression`, `concrete_exp086_operating_point`)**: For any inverse temperatures satisfying $\beta_{\mathrm{L2}}/4 < \beta_{\mathrm{L1}} < \beta_{\mathrm{L2}}$, `H_L1` simultaneously achieves:
   - **Strictly softer deep-defect Boltzmann exponent** ($\beta_{\mathrm{L1}}\gamma < \beta_{\mathrm{L2}}\gamma$), AND
   - **Strictly stronger minimal-flaw Boltzmann suppression** ($2\beta_{\mathrm{L1}}\gamma > \frac{1}{2}\beta_{\mathrm{L2}}\gamma$).
   At `EXP-086`'s concrete operating point ($\gamma = 10$, $T_{\mathrm{L2}} = 0.43$, $T_{\mathrm{L1}} = 1.40$):
   - Deep-defect Boltzmann weight $\exp(-\gamma/T)$ jumps from $\exp(-10/0.43) \approx 7.9 \times 10^{-11}$ (`L2`) to $\exp(-10/1.40) \approx 7.9 \times 10^{-4}$ (`L1`, a **$10^7\times$ fluidity boost**!).
   - Shallow 8-edge flaw Boltzmann weight jumps in the **opposite** direction from $\exp(-5/0.43) \approx 8.9 \times 10^{-6}$ (`L2`) down to $\exp(-20/1.40) \approx 6.2 \times 10^{-7}$ (`L1`, a **$14\times$ stronger suppression**!).

---

## Scope & Boundaries

- Lean 4 verifies the exact integer-scaled inequalities, list inductions, ground-state equivalence, and concrete `EXP-086` operating-point arithmetic (`8` audited statements).
- On graphs containing vertices with $d_v \neq 4$, lazy Ollivier–Ricci curvatures can take other rational denominators ($1/\mathrm{lcm}(d_u, d_v)$); the theorem applies verbatim once degree defects anneal into the 4-regular bipartite $(0, 2)$-sector (which `EXP-086` verifies empirically via HiGHS LP).
