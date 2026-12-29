# Lean 4 Machine-Verified Theorems (`EmergenceProofs`)

Pure **Lean 4.37.1** (zero external dependencies, zero `sorry`, zero `native_decide`, zero custom axioms) formal verification of Project Emergence's core algebraic, combinatorial, and dynamical theorems.

## Verified Modules (`31` Core Theorems Across `7` Flagship Proofs)

| Module | Linked Prose Proof | Machine-Verified Claims (`[FORMALLY VERIFIED]`) |
|---|---|---|
| [`SymmetricBinaryMetric.lean`](EmergenceProofs/SymmetricBinaryMetric.lean) | [Theorem #2](../proofs/symmetric_binary_correlation_metric_theorem.md) | Fair-bit Hamming/TV triangle inequality & symmetry over arbitrary finite sample spaces; exact `5/27` (`15/81`) `Bern(2/3)` AND-collider triangle-inequality counterexample. |
| [`WedgeRicciQuantization.lean`](EmergenceProofs/WedgeRicciQuantization.lean) | [Theorem #19](../proofs/dimension_free_wedge_ricci_quantization_theorem.md) | Equal-degree flatness `M + 2 = d`; unique mixed-degree flat solution `(d_u=2, d_v=4, M=1)` across all of $\mathbb{N}^3$; zero-target-degree dimensional staircase (`d = 2D` unique global minimizer on `(4D-2, 4D)`); sharp discharging `3 -> 4` jump threshold $\gamma > 72(6\alpha - |J|)$; barrier-free frustrated-edge deletion under wedge cost. |
| [`StrictlyLocalConservation.lean`](EmergenceProofs/StrictlyLocalConservation.lean) | [Theorem #20](../proofs/strictly_local_topological_conservation_theorem.md) | Exact `L2` center-neighborhood invariance ($Q_{\mathrm{L2}}$ symmetry); exact connected-component reachability conservation `Reachable G' x y ↔ Reachable G x y` by walk induction for ALL three strictly local moves (`L2`, `L3`, `LS`); exact non-existence of `L3` and `LS` moves on star graphs $K_{1, n-1}$ (necessity of $p_2 > 0$). |
| [`CoordinateFreeReversibility.lean`](EmergenceProofs/CoordinateFreeReversibility.lean) | [Theorem #21](../proofs/coordinate_free_emergent_surface_reversibility_theorem.md) | Exact `ISPG` local collision involution $K_v^2 = \mathrm{id}$ & particle-number conservation on all 16 local states; general involution time-reversal identity $R T_+^t R = T_-^t$ for all $t \in \mathbb{N}$; `CF-Q2R` sublattice involution $F_{V_c}^2 = \mathrm{id}$; exact period-6 half-step (minimal full-tick period-3, $U^3(\mathbf{1}_Q) = \mathbf{1}_Q$) `CF-Q2R` localized square breather. |
| [`DiscreteEinsteinHilbert.lean`](EmergenceProofs/DiscreteEinsteinHilbert.lean) | [Theorem #23](../proofs/discrete_einstein_hilbert_backreaction_theorem.md) | Exact 1-hop Kawasaki matter-swap energy delta $-g(\phi_v - \phi_u)(R_u - R_v)$; exact quadratic-completion curvature-mediated binding identity & binary cross-term $(\phi_u + \phi_v)^2 = \phi_u + \phi_v + 2\phi_u\phi_v$; exact quadratic non-collapse vertex lower bound across all integer degrees $d$. |
| [`BipartiteMagnetizationBound.lean`](EmergenceProofs/BipartiteMagnetizationBound.lean) | [Theorem #24](../proofs/barrier_free_wedge_local_dynamics_theorem.md) | Exact bipartite magnetization-defect lower bound $\sum_v |d_v - k| \ge k|M|$ for all finite bipartite graphs and all $k \ge 1$; sharp unit-defect non-degree-4 count bound $\mathrm{frac}_{d=4}(G) \le 1 - 4|M|/N$. |
| [`MagnetizationEnergyGap.lean`](EmergenceProofs/MagnetizationEnergyGap.lean) | [Proposed Theorem #25](../proofs/universal_magnetization_gap_pt_theorem.md) | Vertexwise discrete-convex wedge excess bound $2(f(d)-f(4)) \ge \Delta|d-4|$; universal **non-bipartite** magnetization energy gap $2(H_{\mathrm{wedge+spin}} - N f(4)) \ge 4\Delta|M| + (4|J|-2\Delta)E_{\mathrm{frust}} \ge 4\Delta|M|$ across ALL finite graphs (frustrated edges cannot evade the gap); exact Parallel Tempering swap log-weight antisymmetry. |

## How to Verify Locally

```bash
cd mathematics/lean
lake build
lake env lean CheckAxioms.lean
```

Or run the automated test suite from the repository root:

```bash
pytest -v tests/test_lean_proofs.py
```
