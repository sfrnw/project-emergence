# Proposed Theorem #27 (Companion to EXP-070): Curvature-Canceling $\lambda$-Scale H-REMD Asymmetric Magnetization Pumping, Non-Melting Degree-4 Preservation & Frustration-H-REMD Zero-Bias Contrast

**Status**: `PROPOSED (Lean 4.37.1 Core [FORMALLY VERIFIED]; Pending Role 6 Audit)`  
**Date**: 2026-12-29  
**Lean 4.37.1 Kernel Verification**: [`mathematics/lean/EmergenceProofs/LambdaScaleHremdPumping.lean`](../lean/EmergenceProofs/LambdaScaleHremdPumping.lean) (`7` core theorems verified via `lake build` + `CheckAxioms.lean`, zero `sorry`, zero `native_decide`, zero custom axioms).  
**Companion Experiment**: `EXP-070` (`experiments/EXP-070/SPECIFICATION.md`).  
**Foundational Dependencies**: Theorem #19 (zero target-4 wedge potential), Theorem #20 (strictly local radius-3 dynamics), Theorem #24 (bipartite magnetization-defect law), Theorem #25 (`MagnetizationEnergyGap.lean`).

---

## 1. Setup & Curvature-Canceling $\lambda$-Scale H-REMD Family

Let $G = (V, E)$ be any finite simple graph on $N = |V| \ge 3$ vertices with vertex degrees $d_v$ and binary spin configuration $S \in \{-1, +1\}^N$. Decompose the zero-target-4, coordinate-free Hamiltonian (Theorems #19, #24, #25) into its 1-hop wedge–spin component and its geometric curvature–congestion component:
$$H_{\mathrm{ws}}(G, S) := |J_0| \sum_{\{u, v\} \in E(G)} S_u S_v + \alpha_0 \sum_{v \in V} \binom{d_v}{2},$$
$$H_{\mathrm{curv}}(G) := \sum_{e \in E(G)} \kappa_{\mathrm{OR}}^{(1/2)}(e)^2, \qquad H_{\mathrm{cong}}(G) := \sum_{u < v} \max\bigl(0, (A^2)_{uv} - 2\bigr)^2,$$
with $\alpha_0 > 0$, $|J_0| \in (6\alpha_0, 8\alpha_0)$, $\gamma_0 \ge 0$, $\eta_0 \ge 0$, vertex potential $f(d) := \alpha_0 \binom{d}{2} - \frac{|J_0|}{2} d$, and positive wedge–spin gap $\Delta := \min(|J_0| - 6\alpha_0, 8\alpha_0 - |J_0|) > 0$. Let $M(S) := \sum_{v \in V} S_v = |V_+| - |V_-|$ and $E_{\mathrm{frust}}(G, S) := |\{\{u,v\} \in E : S_u = S_v\}|$.

For $K \ge 2$ replicas with strictly decreasing positive wedge–spin scales $1 = \lambda_0 > \lambda_1 > \dots > \lambda_{K-1} > 0$ at a **common** inverse temperature $\beta_0 = 1/T_0 > 0$, define the **Curvature-Canceling $\lambda$-Scale H-REMD** replica Hamiltonians:
$$H_k(G, S) := \lambda_k H_{\mathrm{ws}}(G, S) + \gamma_0 H_{\mathrm{curv}}(G) + \eta_0 H_{\mathrm{cong}}(G), \qquad k \in \{0, \dots, K-1\}.$$
Equivalently, replica $k$ evolves under the exact same zero-target-4 functional form with jointly scaled 1-hop couplings $(J_k, \alpha_k) = (\lambda_k J_0, \lambda_k \alpha_0)$ and **unmodified** geometric couplings $(\gamma_0, \eta_0)$. Replica $k = 0$ ($\lambda_0 = 1$) equals the exact unmodified target Hamiltonian $H(G, S)$.

---

## 2. Theorem Statement

### Part 1 (Exact Curvature & Congestion Cancellation and Swap Antisymmetry — Lean 4 Kernel-Verified)
For any pair of adjacent replicas $(k, k+1)$ and any pair of states $X_k = (G_k, S_k)$, $X_{k+1} = (G_{k+1}, S_{k+1})$, both $\gamma_0 H_{\mathrm{curv}}$ and $\eta_0 H_{\mathrm{cong}}$ cancel **identically** from the joint Boltzmann swap log-weight ratio:
$$\Delta_{\mathrm{swap}}^{(\lambda)}(X_k, X_{k+1}) := \log\frac{\Pi_{\beta_0}(\dots, X_{k+1}, X_k, \dots)}{\Pi_{\beta_0}(\dots, X_k, X_{k+1}, \dots)} = \beta_0(\lambda_k - \lambda_{k+1})\bigl(H_{\mathrm{ws}}(X_k) - H_{\mathrm{ws}}(X_{k+1})\bigr).$$
Moreover, $\Delta_{\mathrm{swap}}^{(\lambda)}(X_{k+1}, X_k) = -\Delta_{\mathrm{swap}}^{(\lambda)}(X_k, X_{k+1})$ identically. Consequently, the Metropolis acceptance probability $A_{\mathrm{swap}}^{(\lambda)}(X_k, X_{k+1}) = \min\bigl(1, \exp(\Delta_{\mathrm{swap}}^{(\lambda)}(X_k, X_{k+1}))\bigr)$ is independent of all $O(N)$ curvature and congestion energies and satisfies exact pairwise detailed balance for the joint Gibbs measure $\Pi_{\beta_0}(X_0, \dots, X_{K-1}) \propto \prod_{k=0}^{K-1} \exp(-\beta_0 H_k(X_k))$.

### Part 2 (Strict Asymmetric Downward $|M| \to 0$ Pumping Inequality & Thermal-Defect Pumping Margin — Lean 4 Kernel-Verified)
Let $\beta_0 > 0$, $\lambda_k > \lambda_{k+1} > 0$, $X_k = (G_k, S_k)$ be **any** finite simple graph and spin state (bipartite or non-bipartite) on $N$ vertices with magnetization $M_k = M(S_k)$ and frustrated edge count $E_{\mathrm{frust}}(X_k)$, and $X_{k+1} = (G_{k+1}, S_{k+1})$ be any state on $N$ vertices with wedge–spin excess $\varepsilon := H_{\mathrm{ws}}(X_{k+1}) - N f(4)$.
1. **Exact Ground-Balanced Asymmetric Pumping**: If $X_{k+1}$ is any balanced 4-regular bipartite state ($\varepsilon = 0$, $M_{k+1} = 0$, $E_{\mathrm{frust}}(X_{k+1}) = 0$), then:
   $$\Delta_{\mathrm{swap}}^{(\lambda)}(X_k, X_{k+1}) \ge \beta_0(\lambda_k - \lambda_{k+1})\Bigl(2\Delta |M_k| + (2|J_0| - \Delta) E_{\mathrm{frust}}(X_k)\Bigr) \ge 2\beta_0(\lambda_k - \lambda_{k+1})\Delta |M_k|.$$
   Whenever $|M_k| > 0$:
   - **Downward $|M| \to 0$ swap** ($X_{k+1}$ enters colder replica $k$): $\Delta_{\mathrm{swap}}^{(\lambda)}(X_k, X_{k+1}) > 0$ strictly, so the Metropolis acceptance probability is **identically $1$**.
   - **Upward / re-imbalancing reverse swap** ($X_k$ re-enters colder replica $k$ against $X_{k+1}$):
     $$\Delta_{\mathrm{swap}}^{(\lambda)}(X_{k+1}, X_k) \le -2\beta_0(\lambda_k - \lambda_{k+1})\Delta |M_k| < 0,$$
     so the reverse acceptance probability is exponentially suppressed by $\le \exp\bigl(-2\beta_0(\lambda_k - \lambda_{k+1})\Delta |M_k|\bigr) < 1$.
2. **Generalized Thermal-Defect Pumping Margin**: Even when the warm balanced state $X_{k+1}$ carries positive thermal wedge excess $\varepsilon > 0$ (e.g., thermal degree-$3/5$ pairs in replica $k+1$), downward pumping remains **strictly positive** (exact acceptance probability $1$, reverse probability $\le \exp\bigl(-\beta_0(\lambda_k - \lambda_{k+1})(2\Delta |M_k| - \varepsilon)\bigr) < 1$) whenever $\varepsilon < 2\Delta |M_k|$:
   $$\Delta_{\mathrm{swap}}^{(\lambda)}(X_k, X_{k+1}) \ge \beta_0(\lambda_k - \lambda_{k+1})\bigl(2\Delta |M_k| - \varepsilon\bigr) > 0.$$
3. **Strict Contrast Against Constant-$\beta$ Frustration-H-REMD (`EXP-068` Zero-Bias Deadlock)**: Under the Frustration-H-REMD family $H_k^{\mathrm{frust}}(G, S) := H_{\mathrm{base}}(G) + 2\lambda_k |J_0| E_{\mathrm{frust}}(G, S)$ at common $\beta_0$ (Theorem #25 Part 4), for **every** pair of bipartite states $X_k, X_{k+1}$ ($E_{\mathrm{frust}}(X_k) = E_{\mathrm{frust}}(X_{k+1}) = 0$), regardless of $|M_k| > 0$ and $|M_{k+1}| = 0$,
   $$\Delta_{\mathrm{swap}}^{\mathrm{frust}}(X_k, X_{k+1}) = \Delta_{\mathrm{swap}}^{\mathrm{frust}}(X_{k+1}, X_k) = 0,$$
   yielding symmetric probability-$1$ swaps in both directions with **zero pumping bias**, strictly dominated by $\Delta_{\mathrm{swap}}^{(\lambda)}(X_k, X_{k+1}) \ge 2\beta_0(\lambda_k - \lambda_{k+1})\Delta|M_k| > 0$ whenever $|M_k| > 0$ and $\varepsilon = 0$.

### Part 3 (Scale-Invariant Non-Melting Degree-4 Preservation Across All $\lambda_k > 0$ — Lean 4 Kernel-Verified)
For **every** replica $k$ with $\lambda_k > 0$:
1. **Dimensionless Ratio Invariance & Unique Degree-4 Minimizer**: Scaling $(J_k, \alpha_k) = (\lambda_k J_0, \lambda_k \alpha_0)$ preserves $6\alpha_k < |J_k| < 8\alpha_k$ and $|J_k|/\alpha_k = |J_0|/\alpha_0 \in (6, 8)$ identically, with scaled gap $\Delta_k = \lambda_k \Delta > 0$. For every integer degree $d \in \mathbb{N}$:
   $$2\lambda_k\bigl(f(d) - f(4)\bigr) \ge \lambda_k \Delta |d - 4| \ge 0, \qquad\text{with } 2\lambda_k\bigl(f(d) - f(4)\bigr) = 0 \iff d = 4.$$
2. **Scaled Universal Magnetization Gap & Non-Melting Geometry**: Every replica obeys the exact scaled universal lower bound
   $$H_k(G, S) - \lambda_k N f(4) \ge 2\lambda_k\Delta|M| + \lambda_k(2|J_0| - \Delta)E_{\mathrm{frust}}(G, S) + \gamma_0 H_{\mathrm{curv}}(G) + \eta_0 H_{\mathrm{cong}}(G).$$
   Thus warm replicas ($\lambda_{K-1} \ll 1$) retain both a strictly convex degree-4 minimum (preventing high-degree star/clique collapse) and full unscaled curvature + congestion penalties ($\gamma_0, \eta_0$), while reducing the single-spin flip energy barrier linearly by $\lambda_{K-1}$ so radius-1 single-spin heat-bath updates rapidly mix $M$ across $0$ without Wolff cluster moves.

### Part 4 (Exact Multi-Replica Joint Boltzmann Invariance, Single-Universe Conservation & Ergodicity)
On the connected single-universe state space $\Omega_N := \{-1, +1\}^N \times \mathcal{C}_N$ ($N \ge 3$), let $K \ge 2$ replicas evolve by alternating:
- Independent strictly local radius-$\le 3$ sweeps (`L2` with $p_2 > 0$, `L3`, `LS`, and radius-1 single-spin heat-bath at couplings $(\lambda_k J_0, \lambda_k \alpha_0, \gamma_0, \eta_0)$ and inverse temperature $\beta_0$; zero Tarjan/BFS, zero Wolff, zero target-4, zero global moves); and
- Adjacent replica-exchange sweeps (even and odd disjoint-pair sweeps using $A_{\mathrm{swap}}^{(\lambda)}$).

Then:
1. Each individual local move and each individual even/odd disjoint-pair swap sweep satisfies exact detailed balance with respect to the product Gibbs measure $\Pi_{\beta_0}(X_0, \dots, X_{K-1}) \propto \prod_{k=0}^{K-1} \exp(-\beta_0 H_k(X_k))$, so their sequential composition preserves $\Pi_{\beta_0}$ identically, with replica $k = 0$ ($\lambda_0 = 1$) having exact marginal Gibbs distribution $\propto \exp(-\beta_0 H(G, S))$.
2. Every replica preserves its exact connected-component partition identically for all time without any global connectivity check (Theorem #20 Part 1).
3. The joint chain is irreducible and aperiodic on $\Omega_N^K$ (by Theorem #20 Part 3 on each replica plus strictly positive swap probabilities $A_{\mathrm{swap}}^{(\lambda)} > 0$ on every adjacent pair).

---

## 3. Proofs

### Proof of Part 1
Expand the log-ratio of the swapped versus unswapped joint Boltzmann weights:
$$\Delta_{\mathrm{swap}}^{(\lambda)}(X_k, X_{k+1}) = \beta_0\Bigl[\bigl(H_k(X_k) + H_{k+1}(X_{k+1})\bigr) - \bigl(H_k(X_{k+1}) + H_{k+1}(X_k)\bigr)\Bigr].$$
Substituting $H_r(X) = \lambda_r H_{\mathrm{ws}}(X) + \gamma_0 H_{\mathrm{curv}}(X) + \eta_0 H_{\mathrm{cong}}(X)$:
$$\bigl(\lambda_k H_{\mathrm{ws}}(X_k) + \gamma_0 H_{\mathrm{curv}}(X_k) + \eta_0 H_{\mathrm{cong}}(X_k)\bigr) + \bigl(\lambda_{k+1} H_{\mathrm{ws}}(X_{k+1}) + \gamma_0 H_{\mathrm{curv}}(X_{k+1}) + \eta_0 H_{\mathrm{cong}}(X_{k+1})\bigr)$$
$$- \bigl(\lambda_k H_{\mathrm{ws}}(X_{k+1}) + \gamma_0 H_{\mathrm{curv}}(X_{k+1}) + \eta_0 H_{\mathrm{cong}}(X_{k+1})\bigr) - \bigl(\lambda_{k+1} H_{\mathrm{ws}}(X_k) + \gamma_0 H_{\mathrm{curv}}(X_k) + \eta_0 H_{\mathrm{cong}}(X_k)\bigr)$$
$$= (\lambda_k - \lambda_{k+1})\bigl(H_{\mathrm{ws}}(X_k) - H_{\mathrm{ws}}(X_{k+1})\bigr).$$
Both $\gamma_0 H_{\mathrm{curv}}$ and $\eta_0 H_{\mathrm{cong}}$ cancel identically, and swapping $X_k \leftrightarrow X_{k+1}$ negates the expression. Machine-verified in Lean 4.37.1 (`lambda_scale_hremd_curvature_cancellation`). $\square$

### Proof of Part 2
By Theorem #25 Part 2 (`general_graph_magnetization_energy_gap`), for any finite simple graph $G_k$ and spin state $S_k$ on $N$ vertices,
$$H_{\mathrm{ws}}(X_k) - N f(4) \ge 2\Delta |M_k| + (2|J_0| - \Delta) E_{\mathrm{frust}}(X_k) \ge 2\Delta |M_k|,$$
where $2|J_0| - \Delta > 12\alpha_0 > 0$. Subtracting $\varepsilon = H_{\mathrm{ws}}(X_{k+1}) - N f(4)$ gives
$$H_{\mathrm{ws}}(X_k) - H_{\mathrm{ws}}(X_{k+1}) = \bigl(H_{\mathrm{ws}}(X_k) - N f(4)\bigr) - \varepsilon \ge 2\Delta|M_k| + (2|J_0| - \Delta)E_{\mathrm{frust}}(X_k) - \varepsilon \ge 2\Delta|M_k| - \varepsilon.$$
Multiplying by the strictly positive factor $\beta_0(\lambda_k - \lambda_{k+1}) > 0$ yields Part 2.2 directly, and setting $\varepsilon = 0$ yields Part 2.1, together with the reversed-sign bound $\Delta_{\mathrm{swap}}^{(\lambda)}(X_{k+1}, X_k) = -\Delta_{\mathrm{swap}}^{(\lambda)}(X_k, X_{k+1}) \le -2\beta_0(\lambda_k - \lambda_{k+1})\Delta|M_k|$. Since $\Delta > 0$, whenever $|M_k| > 0$ and $\varepsilon = 0$, the forward exponent is strictly positive ($\implies \min(1, e^{\Delta_{\mathrm{swap}}}) = 1$) and the reverse exponent is strictly negative ($\implies e^{-\Delta_{\mathrm{swap}}} < 1$). Finally, for Frustration-H-REMD, Theorem #25 Part 4 gives $\Delta_{\mathrm{swap}}^{\mathrm{frust}} = 2\beta_0|J_0|(\lambda_k - \lambda_{k+1})(E_{\mathrm{frust}}(X_k) - E_{\mathrm{frust}}(X_{k+1}))$, which vanishes identically whenever $E_{\mathrm{frust}}(X_k) = E_{\mathrm{frust}}(X_{k+1}) = 0$. Machine-verified in Lean 4.37.1 (`lambda_scale_asymmetric_downward_pumping`, `lambda_scale_thermal_defect_pumping_margin`, `frust_hremd_zero_bipartite_pumping_contrast`). $\square$

### Proof of Part 3
Since $\lambda_k > 0$, multiplying $0 < \alpha_0$ and $6\alpha_0 < |J_0| < 8\alpha_0$ by $\lambda_k$ gives $0 < \lambda_k\alpha_0$ and $6(\lambda_k\alpha_0) < \lambda_k|J_0| < 8(\lambda_k\alpha_0)$, with $\Delta(\lambda_k\alpha_0, \lambda_k|J_0|) = \lambda_k \Delta(\alpha_0, |J_0|) > 0$. By Theorem #25 Part 1, $2(f(d) - f(4)) \ge \Delta|d - 4|$ for every $d \in \mathbb{N}$; multiplying by $\lambda_k > 0$ yields $2\lambda_k(f(d) - f(4)) \ge \lambda_k\Delta|d - 4| \ge 0$. If $d = 4$, $f(4) - f(4) = 0$; conversely if $2\lambda_k(f(d) - f(4)) = 0$, then $0 \ge \lambda_k\Delta|d - 4|$ with $\lambda_k\Delta > 0$ forces $|d - 4| = 0$, hence $d = 4$. Multiplying Theorem #25 Part 2 by $\lambda_k > 0$ and adding the nonnegative terms $\gamma_0 H_{\mathrm{curv}}(G) + \eta_0 H_{\mathrm{cong}}(G) \ge 0$ yields Part 3.2. Machine-verified in Lean 4.37.1 (`lambda_scale_ratio_invariant_vertex_bound`, `lambda_scale_unique_deg4_minimizer`, `lambda_scale_general_magnetization_gap`). $\square$

### Proof of Part 4
Direct specialization of Theorem #25 Part 3 to the constant-temperature schedule $\beta_0 = \beta_1 = \dots = \beta_{K-1}$ combined with Theorem #20 (Parts 1–3) on each replica and Part 1 above for pairwise swap detailed balance. Notice that alternating `(even, odd)` and `(odd, even)` disjoint-pair swap sweeps preserves $\Pi_{\beta_0}$ at every half-sweep, keeps diagonal states $(X, \dots, X)$ fixed with probability $1$, and preserves irreducibility and aperiodicity on $\Omega_N^K$. $\square$

---

## 4. Machine Verification Summary (`Lean 4.37.1`)

All algebraic, discrete-convex, combinatorial, and asymmetric swap-pumping steps of Parts 1–3 are formally verified in [`mathematics/lean/EmergenceProofs/LambdaScaleHremdPumping.lean`](../lean/EmergenceProofs/LambdaScaleHremdPumping.lean) and audited via `pytest -v tests/test_lean_proofs.py` (`lake build` + `CheckAxioms.lean`):
- `Emergence.LambdaScaleHremdPumping.lambda_scale_hremd_curvature_cancellation`
- `Emergence.LambdaScaleHremdPumping.lambda_scale_ratio_invariant_vertex_bound`
- `Emergence.LambdaScaleHremdPumping.lambda_scale_unique_deg4_minimizer`
- `Emergence.LambdaScaleHremdPumping.lambda_scale_general_magnetization_gap`
- `Emergence.LambdaScaleHremdPumping.lambda_scale_asymmetric_downward_pumping`
- `Emergence.LambdaScaleHremdPumping.lambda_scale_thermal_defect_pumping_margin`
- `Emergence.LambdaScaleHremdPumping.frust_hremd_zero_bipartite_pumping_contrast`

Zero `sorry`, zero `native_decide`, zero custom axioms (standard Lean 4 core axioms `propext`, `Classical.choice`, `Quot.sound` only).
