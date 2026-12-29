# Theorem 25 (Companion to EXP-068): Universal Non-Bipartite Magnetization Energy Gap Under Pure Wedge–Spin Coupling & Strictly Local H-REMD Detailed Balance

**Status**: `DERIVED (CERTIFIED — Role 6 Audited 2026-12-29; Lean 4.37.1 Core [FORMALLY VERIFIED])`  
**Audit**: [adversarial_review_exp068.md](../../reports/negative_results/adversarial_review_exp068.md)  
**Lean 4.37.1 Kernel Verification**: [`mathematics/lean/EmergenceProofs/MagnetizationEnergyGap.lean`](../lean/EmergenceProofs/MagnetizationEnergyGap.lean) (`7` core theorems verified via `lake build` + `CheckAxioms.lean`, zero `sorry`, zero custom axioms).  
**Companion Experiment**: `EXP-068` (`experiments/EXP-068/SPECIFICATION.md`).

---

## 1. Setup & Zero-Target-4 Coordinate-Free Hamiltonian

For any finite simple graph $G = (V, E)$ on $N = |V| \ge 3$ vertices with adjacency matrix $A$, vertex degrees $d_v = \sum_{u} A_{uv}$, and binary spin configuration $S \in \{-1, +1\}^N$, define the zero-target-4, coordinate-free wedge–spin–Ricci–congestion Hamiltonian (Theorems 19 & 24):
$$H(G, S) := |J| \sum_{uv \in E} S_u S_v + \alpha \sum_{v \in V} \binom{d_v}{2} + \gamma \sum_{uv \in E} \kappa(u, v)^2 + \eta \sum_{u < v} \max\bigl(0, (A^2)_{uv} - 2\bigr)^2,$$
with antiferromagnetic coupling $J = -|J| < 0$ (so $-J = |J| > 0$), $\alpha > 0$, $|J| \in (6\alpha, 8\alpha)$, $\gamma \ge 0$, and $\eta \ge 0$. Notice that the integer $4$ appears nowhere in $H(G, S)$: the degree preference emerges strictly from the competition between 1-hop antiferromagnetic edge rewards ($-|J|$ on antiparallel edges $S_u S_v = -1$) and 1-hop wedge costs ($\alpha\binom{d_v}{2}$).

Define the vertex potential $f(d) := \alpha\binom{d}{2} - \frac{|J|}{2} d$, the positive wedge–spin gap constant
$$\Delta := \min\bigl(|J| - 6\alpha,\; 8\alpha - |J|\bigr) > 0,$$
the spin partition $V_+ := \{v \in V : S_v = +1\}$, $V_- := \{v \in V : S_v = -1\}$, total spin magnetization
$$M := \sum_{v \in V} S_v = |V_+| - |V_-|,$$
and the frustrated edge count $E_{\mathrm{frust}}(G, S) := e_{++} + e_{--} = |\{uv \in E : S_u = S_v\}|$, where $e_{++}$ (resp. $e_{--}$) counts edges inside $V_+$ (resp. $V_-$), and $e_{+-}$ counts unfrustrated edges between $V_+$ and $V_-$.

---

## 2. Theorem Statement

### Part 1 (Vertexwise Discrete-Convex Wedge Excess Bound — Lean 4 Kernel-Verified)
For all $\alpha > 0$, $|J| \in (6\alpha, 8\alpha)$, and every integer degree $d \in \mathbb{N}$:
$$2\bigl(f(d) - f(4)\bigr) = (d - 4)\bigl(\alpha(d - 4) + (7\alpha - |J|)\bigr) \ge \Delta\,|d - 4|.$$
Equality holds at $d = 4$ for all $|J| \in (6\alpha, 8\alpha)$, and additionally at $d \in \{3, 5\}$ when $|J| = 7\alpha$ (where $\Delta = \alpha$ and $f(d) - f(4) = \frac{\alpha}{2}(d - 4)^2$).

### Part 2 (Universal Non-Bipartite Magnetization Energy Gap — Lean 4 Kernel-Verified)
For **every** finite simple graph $G = (V, E)$ (bipartite **or** non-bipartite) and **every** spin assignment $S \in \{-1, +1\}^N$:
$$H(G, S) - N f(4) \ge 2\Delta\,|M| + \bigl(2|J| - \Delta\bigr)\,E_{\mathrm{frust}}(G, S) \ge 2\Delta\,|M|,$$
where the frustration coefficient satisfies $2|J| - \Delta > 11\alpha > 0$ strictly. Consequently:
1. **Non-evasion by frustration**: Adding frustrated (non-bipartite) edges strictly *increases* the energy lower bound; no odd cycle or non-bipartite rewiring can bypass the $2\Delta|M|$ penalty.
2. **Size-independent $O(1)$ thermodynamic gap**: Unlike continuous relaxation bounds that decay as $O(M^2/N)$, the exact integer-degree gap $2\Delta|M|$ does **not** vanish as $N \to \infty$. At $|J| = 7\alpha$, every minimally imbalanced even-$N$ configuration ($|M| = 2$) lies at least $+4\alpha$ above the balanced $M = 0$ Ricci-flat 2D ground manifold at *every* even $N \ge 18$ (where connected bipartite flat 2D surfaces exist for $\gamma, \eta > 0$; for $\gamma = \eta = 0$, $4$-regular bipartite graphs already attain $N f(4)$ from even $N \ge 8$ via $K_{4,4}$).
3. **Sharpness**:
   - When $|J| = 7\alpha$ and $N$ is even with $2 \le |M| \le N/4$ even, the wedge+spin lower bound $2\alpha|M|$ is attained with exact equality by bipartite graphs having $E_{\mathrm{frust}} = 0$, $a_3$ vertices of degree $3$ in the majority class $V_+$, $b_5$ vertices of degree $5$ in the minority class $V_-$, and all remaining $N - 4|M|$ vertices of degree $4$, for any integer choice $a_3 \le |V_+|$, $b_5 \le |V_-|$ with $a_3 + b_5 = 4|M|$ (in particular, the symmetric split $a_3 = b_5 = 2|M|$ is valid whenever $2 \le |M| \le N/5$, e.g., $N = 36, 48, 64$ with $|M| = 2, 4$; while on $N/5 < |M| \le N/4$, asymmetric splits such as $K_{5,3}$ at $N = 8, |M| = 2$ with $a_3 = 5, b_5 = 3$ still achieve exact zero slack).
   - Even for non-bipartite graphs with $E_{\mathrm{frust}} > 0$, the combined lower bound $2\Delta|M| + (2|J| - \Delta)E_{\mathrm{frust}}$ is sharp with zero slack: for $H_{\mathrm{wedge+spin}}$ ($\gamma = \eta = 0$), brute-force enumeration over all $2^{10} \times 2^5 = 32{,}768$ labeled `(graph, spin)` pairs on $N = 5$ confirms `0` violations and exact `min_slack = 0.0` at $(\alpha, |J|) \in \{(4, 28), (2, 13), (1, 7.5)\}$ (attained e.g. by $K_5$ with all spins $+1$); moreover, for **full** $H$ at arbitrary $\gamma, \eta \ge 0$, any flat $4$-regular non-bipartite torus such as $C_7 \square C_7$ ($N = 49$, $\kappa \equiv 0$, $\mathrm{sc} = 0$) with all spins $+1$ attains exact zero slack (`0.00e+00`).

### Part 3 (Strictly Local Hamiltonian Parallel Tempering / H-REMD Detailed Balance & Single-Universe Ergodicity — Lean 4 Kernel-Verified)
Let $R \ge 2$ replicas with strictly increasing temperatures $0 < T_0 < T_1 < \dots < T_{R-1}$ ($\beta_r = 1/T_r$) and non-increasing wedge–spin coupling scales $1 = \lambda_0 \ge \lambda_1 \ge \dots \ge \lambda_{R-1} > 0$ evolve under
$$H_r(G, S) := \lambda_r E_{\mathrm{ws}}(G, S) + E_{\mathrm{geom}}(G), \qquad E_{\mathrm{ws}} := |J|\sum_{uv \in E} S_u S_v + \alpha \sum_{v \in V}\binom{d_v}{2}, \qquad E_{\mathrm{geom}} := \gamma\sum_{e \in E}\kappa(e)^2 + \eta\sum_{u<v}\max(0, (A^2)_{uv}-2)^2$$
on the connected single-universe state space $\Omega_N := \{-1, +1\}^N \times \mathcal{C}_N$ ($N \ge 3$) by alternating:
- **Strictly local sweeps**: On each replica $r$ independently, apply the radius-$\le 3$ symmetric local kernel (`L2` with $p_2 > 0$, `L3`, `LS`, and radius-1 single-spin heat-bath at coupling $(\lambda_r J, \lambda_r \alpha, \gamma, \eta)$ and temperature $T_r$; zero Tarjan/BFS connectivity checks, zero Wolff cluster flips, zero global edge add/delete, zero global 2-switches, zero global $|E|$ Hastings ratios; Theorem 20);
- **Replica exchange sweeps**: Propose adjacent swaps $(X_r, X_{r+1}) \leftrightarrow (X_{r+1}, X_r)$ (alternating even/odd parity pairs) accepted with exact Metropolis probability
  $$A_{\mathrm{swap}}(X_r, X_{r+1}) = \min\!\Bigl(1,\; \exp\Bigl[(\beta_r \lambda_r - \beta_{r+1}\lambda_{r+1})\bigl(E_{\mathrm{ws}}(X_r) - E_{\mathrm{ws}}(X_{r+1})\bigr) + (\beta_r - \beta_{r+1})\bigl(E_{\mathrm{geom}}(X_r) - E_{\mathrm{geom}}(X_{r+1})\bigr)\Bigr]\Bigr).$$

Then:
1. **Exact joint Gibbs invariance**: Each individual local sub-sweep (within each replica) and each individual replica-exchange pair swap satisfies exact detailed balance with respect to the product Gibbs measure $\Pi(X_0, \dots, X_{R-1}) \propto \prod_{r=0}^{R-1} \exp(-\beta_r H_r(X_r))$ on $\Omega_N^R$; therefore their sequential composition preserves $\Pi$ as its exact stationary measure (matching Theorem 20 Part 3), and replica $r = 0$ ($\lambda_0 = 1$) has exact marginal Gibbs distribution $\propto \exp(-\beta_0 H(G, S))$.
2. **Exact single-universe conservation**: Every replica preserves its exact connected-component partition identically for all time without any global graph traversal.
3. **Ergodicity & magnetization-barrier elimination without melting geometry**: Because each replica's local kernel is irreducible and aperiodic on $\Omega_N$ (Theorem 20 Part 3) and maintains exact ratio $|\lambda_r J| / (\lambda_r \alpha) = |J|/\alpha \in (6, 8)$, the joint H-REMD chain is ergodic on $\Omega_N^R$. Scaling down $\lambda_{R-1} \ll 1$ lowers the single-spin flip barrier to $8\lambda_{R-1}|J|/T_{R-1} = O(1)$ while keeping $\gamma/T_{R-1}$ and $\eta/T_{R-1}$ strong so the graph never melts into dense high-degree triangle clusters; balanced $M = 0$ configurations then descend to $r = 0$ where Part 2 suppresses every $|M| \ge 2$ sector by $\exp(-2\Delta|M|/T_0)$.

### Part 4 (Companion Family — Frustration-Interpolating H-REMD Base-Energy Cancellation & Unit Bipartite Swap Rate — Lean 4 Kernel-Verified)
As an alternative companion H-REMD family at a single common inverse temperature $\beta > 0$ with unscaled wedge cost $\alpha$, define $\mu_r := (1 - \lambda_r)|J|$ and
$$H_r(G, S) := \lambda_r |J|\sum_{uv \in E} S_u S_v - \mu_r\,|E| + \alpha\sum_{v \in V}\binom{d_v}{2} + \gamma\sum_{e \in E}\kappa(e)^2 + \eta\sum_{u<v}\max(0, (A^2)_{uv}-2)^2$$
with $1 = \lambda_0 > \lambda_1 > \dots > \lambda_{R-1} > 0$:
1. **Exact base-energy decoupling**: Because $\sum_{uv \in E} S_u S_v = 2 E_{\mathrm{frust}}(G, S) - |E|$, every replica satisfies
   $$H_r(G, S) = H_{\mathrm{base}}(G) + 2\lambda_r |J|\,E_{\mathrm{frust}}(G, S),$$
   where $H_{\mathrm{base}}(G) = -|J|\,|E| + \alpha\sum_v \binom{d_v}{2} + E_{\mathrm{geom}}(G)$ is independent of $\lambda_r$. Thus every replica maintains full-strength wedge regulation ($\alpha$) and geometry ($\gamma, \eta$) with zero high-degree melting, while replica $r = 0$ ($\lambda_0 = 1$, $\mu_0 = 0$) recovers the exact unmodified zero-target-4 target Hamiltonian $H(G, S)$.
2. **Exact swap cancellation (and symmetric bipartite diffusion caveat)**: Adjacent swaps $(X_r, X_{r+1}) \leftrightarrow (X_{r+1}, X_r)$ at common $\beta$ depend **exclusively** on the frustrated edge counts:
   $$\Delta_{\mathrm{swap}} = 2\beta |J|\,(\lambda_r - \lambda_{r+1})\bigl(E_{\mathrm{frust}}(X_r) - E_{\mathrm{frust}}(X_{r+1})\bigr).$$
   Thus any two bipartite configurations ($E_{\mathrm{frust}} = 0$) exchange with **exact probability $1$** regardless of graph topology or energy. Crucially, however, because $H_{\mathrm{base}}(G)$ cancels identically from $\Delta_{\mathrm{swap}}$, swaps between bipartite replicas exert **zero direct pumping bias** favoring $|M| = 0$ over $|M| = 2$ (selection of $M = 0$ relies solely on finite-temperature equilibration within each replica, confirmed empirically in `EXP-068`).

---

## 3. Proofs

### Proof of Part 1
Expand the right-hand side directly:
$$(d - 4)\bigl(\alpha(d - 4) + 7\alpha - |J|\bigr) = \alpha(d^2 - 8d + 16) + (7\alpha - |J|)(d - 4) = \alpha d(d - 1) - |J| d - (12\alpha - 4|J|) = 2\bigl(f(d) - f(4)\bigr).$$
- If $d = 4$, both sides vanish.
- If $d \ge 5$, then $d - 4 \ge 1$ and $\alpha(d - 4) + (7\alpha - |J|) \ge \alpha + 7\alpha - |J| = 8\alpha - |J| \ge \Delta$, so multiplying by $d - 4 = |d - 4| > 0$ yields $2(f(d) - f(4)) \ge \Delta|d - 4|$.
- If $d \le 3$, then $4 - d \ge 1$ and $\alpha(4 - d) - (7\alpha - |J|) \ge \alpha + |J| - 7\alpha = |J| - 6\alpha \ge \Delta$, so multiplying by $4 - d = |d - 4| > 0$ yields $2(f(d) - f(4)) = (4 - d)\bigl(\alpha(4 - d) - (7\alpha - |J|)\bigr) \ge \Delta|d - 4|$.

Machine-verified in Lean 4.37.1 (`twoWedgeExcess_factored`, `vertex_wedge_excess_lower_bound`, `sum_wedge_excess_ge_delta_sumAbsDiff`). $\square$

### Proof of Part 2
By edge accounting on the partition $V = V_+ \sqcup V_-$, the total edge count is $|E| = e_{+-} + e_{++} + e_{--}$, while $\sum_{uv \in E} S_u S_v = (e_{++} + e_{--}) - e_{+-} = -|E| + 2(e_{++} + e_{--})$. Using $2|E| = \sum_{v \in V} d_v$, the spin + wedge energy is exactly:
$$H_{\mathrm{wedge+spin}}(G, S) = \sum_{v \in V} \left(\alpha\binom{d_v}{2} - \frac{|J|}{2} d_v\right) + 2|J|(e_{++} + e_{--}) = \sum_{v \in V} f(d_v) + 2|J|\,E_{\mathrm{frust}}(G, S).$$
Doubling and subtracting $2 N f(4)$ gives
$$2\bigl(H_{\mathrm{wedge+spin}}(G, S) - N f(4)\bigr) = \sum_{v \in V} 2\bigl(f(d_v) - f(4)\bigr) + 4|J|(e_{++} + e_{--}) \ge \Delta \sum_{v \in V} |d_v - 4| + 4|J|(e_{++} + e_{--})$$
by Part 1. Next, exact handshaking within $V_+$ and $V_-$ gives $\sum_{v \in V_+} d_v = e_{+-} + 2 e_{++}$ and $\sum_{v \in V_-} d_v = e_{+-} + 2 e_{--}$, hence
$$\sum_{v \in V_-} (d_v - 4) - \sum_{v \in V_+} (d_v - 4) = 4(|V_+| - |V_-|) - 2(e_{++} - e_{--}) = 4M - 2(e_{++} - e_{--}).$$
By the triangle inequality,
$$\sum_{v \in V} |d_v - 4| \ge \left|\sum_{v \in V_-}(d_v - 4) - \sum_{v \in V_+}(d_v - 4)\right| \ge 4|M| - 2|e_{++} - e_{--}| \ge 4|M| - 2(e_{++} + e_{--}).$$
Multiplying by $\Delta > 0$ and adding $4|J|(e_{++} + e_{--})$ yields:
$$2\bigl(H_{\mathrm{wedge+spin}}(G, S) - N f(4)\bigr) \ge 4\Delta|M| + (4|J| - 2\Delta)(e_{++} + e_{--}).$$
Since $|J| \in (6\alpha, 8\alpha)$, we have $2\Delta \le (|J| - 6\alpha) + (8\alpha - |J|) = 2\alpha$, so $\Delta \le \alpha$ and $4|J| - 2\Delta > 24\alpha - 2\alpha = 22\alpha > 0$. Finally, since $\gamma \sum \kappa^2 \ge 0$ and $\eta \sum \max(0, (A^2)_{uv}-2)^2 \ge 0$, dividing by $2$ gives
$$H(G, S) - N f(4) \ge H_{\mathrm{wedge+spin}}(G, S) - N f(4) \ge 2\Delta|M| + (2|J| - \Delta) E_{\mathrm{frust}}(G, S) \ge 2\Delta|M|.$$
Machine-verified in Lean 4.37.1 (`general_graph_magnetization_energy_gap`). $\square$

### Proof of Part 3
For any pair of states $(X_r, X_{r+1}) \in \Omega_N^2$ with decomposed energies $(E_{\mathrm{ws}}(X_r), E_{\mathrm{geom}}(X_r))$ and $(E_{\mathrm{ws}}(X_{r+1}), E_{\mathrm{geom}}(X_{r+1}))$, the ratio of swapped to unswapped joint Boltzmann weights is
$$\frac{\Pi(\dots, X_{r+1}, X_r, \dots)}{\Pi(\dots, X_r, X_{r+1}, \dots)} = \exp\Bigl[\bigl(\beta_r H_r(X_r) + \beta_{r+1} H_{r+1}(X_{r+1})\bigr) - \bigl(\beta_r H_r(X_{r+1}) + \beta_{r+1} H_{r+1}(X_r)\bigr)\Bigr]$$
$$= \exp\Bigl[(\beta_r \lambda_r - \beta_{r+1}\lambda_{r+1})\bigl(E_{\mathrm{ws}}(X_r) - E_{\mathrm{ws}}(X_{r+1})\bigr) + (\beta_r - \beta_{r+1})\bigl(E_{\mathrm{geom}}(X_r) - E_{\mathrm{geom}}(X_{r+1})\bigr)\Bigr],$$
whose exponent is strictly antisymmetric under $X_r \leftrightarrow X_{r+1}$ (machine-verified in Lean 4.37.1, `pt_swap_log_weight_delta_exact` and `hremd_swap_log_weight_delta_exact`). Thus the Metropolis acceptance rule satisfies exact detailed balance with respect to $\Pi$. By Theorem 20 (Parts 1–3), each replica's strictly local `L2+L3+LS` + heat-bath sweep preserves connected components identically, satisfies exact single-replica Gibbs detailed balance at $(\beta_r, \lambda_r)$, and is irreducible and aperiodic on $\Omega_N$; alternating even/odd H-REMD swap sweeps with independent local sweeps therefore leaves $\Pi$ invariant and preserves irreducibility and aperiodicity on $\Omega_N^R$. $\square$

### Proof of Part 4
Writing $\sum_{uv \in E} S_u S_v = 2 E_{\mathrm{frust}}(G, S) - |E|$ and $\mu_r = (1 - \lambda_r)|J|$, the first two terms of $H_r(G, S)$ combine directly:
$$\lambda_r |J|(2 E_{\mathrm{frust}} - |E|) - (1 - \lambda_r)|J|\,|E| = -|J|\,|E| + 2\lambda_r |J|\,E_{\mathrm{frust}}(G, S).$$
Adding $\alpha\sum_v \binom{d_v}{2} + E_{\mathrm{geom}}(G)$ yields $H_r(G, S) = H_{\mathrm{base}}(G) + 2\lambda_r |J| E_{\mathrm{frust}}(G, S)$ with $H_{\mathrm{base}}$ independent of $\lambda_r$. For any pair of states $(X_r, X_{r+1})$ at common inverse temperature $\beta$, subtracting the swapped from unswapped joint energies cancels $H_{\mathrm{base}}(X_r) + H_{\mathrm{base}}(X_{r+1})$ identically:
$$\beta\Bigl[\bigl(H_r(X_r) + H_{r+1}(X_{r+1})\bigr) - \bigl(H_r(X_{r+1}) + H_{r+1}(X_r)\bigr)\Bigr] = 2\beta |J|(\lambda_r - \lambda_{r+1})\bigl(E_{\mathrm{frust}}(X_r) - E_{\mathrm{frust}}(X_{r+1})\bigr),$$
machine-verified in Lean 4.37.1 (`frust_hremd_decomposition_and_swap`). Because this exponent is strictly antisymmetric under $X_r \leftrightarrow X_{r+1}$, Metropolis acceptance $\min(1, e^{\Delta_{\mathrm{swap}}})$ satisfies exact pair-wise detailed balance for the joint Gibbs measure $\Pi_{\mathrm{frust}} \propto \prod_r \exp(-\beta H_r(X_r))$ on $\Omega_N^R$; whenever $E_{\mathrm{frust}}(X_r) = E_{\mathrm{frust}}(X_{r+1}) = 0$, $\Delta_{\mathrm{swap}} = 0$ and the swap accepts with probability $1$. $\square$

---

## 4. Machine Verification Summary (`Lean 4.37.1`)

All algebraic and combinatorial steps of Parts 1–4 are formally verified in [`mathematics/lean/EmergenceProofs/MagnetizationEnergyGap.lean`](../lean/EmergenceProofs/MagnetizationEnergyGap.lean) and audited via `pytest -v tests/test_lean_proofs.py` (`lake build` + `CheckAxioms.lean`):
- `Emergence.MagnetizationEnergyGap.twoWedgeExcess_factored`
- `Emergence.MagnetizationEnergyGap.vertex_wedge_excess_lower_bound`
- `Emergence.MagnetizationEnergyGap.sum_wedge_excess_ge_delta_sumAbsDiff`
- `Emergence.MagnetizationEnergyGap.general_graph_magnetization_energy_gap`
- `Emergence.MagnetizationEnergyGap.pt_swap_log_weight_delta_exact`
- `Emergence.MagnetizationEnergyGap.hremd_swap_log_weight_delta_exact`
- `Emergence.MagnetizationEnergyGap.frust_hremd_decomposition_and_swap`

Zero `sorry`, zero custom axioms (standard Lean core `propext`, `Classical.choice`, and `Quot.sound` only).
