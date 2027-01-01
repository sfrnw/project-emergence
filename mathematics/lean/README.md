# Lean 4 Machine-Verified Theorems (`EmergenceProofs`)

Pure **Lean 4.37.1** (zero external dependencies, zero `sorry`, zero `native_decide`, zero custom axioms) formal verification of Project Emergence's core algebraic, combinatorial, and dynamical theorems.

The [exchange statement checks](CheckExchange.lean) require all seven replica-exchange proofs to have the types recorded at `de42805`. Run `lake env lean CheckExchange.lean` after building the library. These checks use the imported definitions.

## Verified Modules (`102` Statements Across `19` Modules)

| Module | Linked Prose Proof | Machine-Verified Claims (`[FORMALLY VERIFIED]`) |
|---|---|---|
| [Q4PinchOffNoGo.lean](EmergenceProofs/Q4PinchOffNoGo.lean) | [Three curvature configurations](../papers/manuscripts/paper_13_positive_curvature_stabilization_emergent_gravity.md) | Seven rational statements for three specified energy rows, including a per-edge zero criterion. [Graph checks](../../reports/verification/q4_review.md) are separate. |
| [`GHremdCancellation.lean`](EmergenceProofs/GHremdCancellation.lean) | [Curvature and exchange](../papers/manuscripts/paper_10_discrete_einstein_hilbert_backreaction.md) | Six rational identities and inequalities for constant-temperature coupling swaps. |
| [`LambdaScaleHremdPumping.lean`](EmergenceProofs/LambdaScaleHremdPumping.lean) | [Replica exchange](../papers/manuscripts/paper_12_replica_exchange.md) | Seven integer statements covering cancellation, degree and energy bounds, conditional swap bias and the frustration-only comparison. |
| [`SymmetricBinaryMetric.lean`](EmergenceProofs/SymmetricBinaryMetric.lean) | [Theorem #2](../proofs/symmetric_binary_correlation_metric_theorem.md) | Fair-bit Hamming/TV triangle inequality & symmetry over arbitrary finite sample spaces; exact `5/27` (`15/81`) `Bern(2/3)` AND-collider triangle-inequality counterexample. |
| [`PureEdgeNoGo.lean`](EmergenceProofs/PureEdgeNoGo.lean) | [Theorem #1](../proofs/pure_edge_confluent_nogo_theorem.md) | Exact inductive degree recurrence $\deg_{G_g}(v) = \deg_{G_0}(v)\,d_H^g$, invariance at $d_H = 1$, unbounded exponential hub blowup exceeding any degree cap $B$ for $d_H \ge 2$, uniform 2-sum treewidth cap $\mathrm{tw}(G_g) \le \max(\mathrm{tw}(G_0), \mathrm{tw}(H+ab))$, and exclusion of arbitrarily large 2D square-grid minors. |
| [`ClosedSurfaceGaussBonnet.lean`](EmergenceProofs/ClosedSurfaceGaussBonnet.lean) | [Two-Bit Closed Surfaces](../proofs/bits_make_closed_surfaces.md) | Sharp $c > \beta/4$ unique flat-edge minimizer at $s = 2$ (and $s = 3$ dominance below threshold), exact even-state long-link & Euler characteristic identities $L = 2\chi(X)$ and $Q = N - \chi(X)$, discrete Gauss–Bonnet $4\chi(S) = c \ge 0$ ruling out negative-Euler handles, and exact $(\chi, c) \in \{(0,0), (1,4), (2,8)\}$ classification (flat $T^2/K^2$, $\mathbb{RP}^2$, $S^2$). |
| [`MargolusLineInvariants.lean`](EmergenceProofs/MargolusLineInvariants.lean) | [Margolus Line Invariants](../proofs/margolus_gas_line_invariants.md) | Exact local involution $\Phi^2 = \mathrm{id}$, particle-number conservation, exact main-diagonal and anti-diagonal line-momentum conservation ($e'-a' = a-e$, $d'-b' = b-d$) across all 16 `2x2` states, and universal Cartesian-envelope invariance for arbitrary integer rectangles $I \times J \subset \mathbb{Z}^2$ and all ticks $t \in \mathbb{Z}$. |
| [`LocalityAndSquareBounds.lean`](EmergenceProofs/LocalityAndSquareBounds.lean) | [Bits Count Squares](../proofs/bits_count_squares.md) & [Theorem #22](../proofs/all_to_all_emergent_locality_theorem.md) | Exact 4-regular $(0,2)$-graph square packing $2Q \le 3N$, exact Diophantine 14-vs-16 shell classification (Fano complement vs $Q_4$) & strict gap over flat sheets; exact $\mathbb{Z}^2$ $\ell_1$-ball volume $1 + 2r(r+1)$ by induction, concrete 2D diameter bounds ($N \ge 26 \Rightarrow D \ge 4$, $N \ge 42 \Rightarrow D \ge 5$), 1D cycle blow-up fiber-cut bound $a(2-b)+(2-a)b \ge 2|a-b|$, and expander Rayleigh edge-indicator identity. |
| [`WedgeRicciQuantization.lean`](EmergenceProofs/WedgeRicciQuantization.lean) | [Theorem #19](../proofs/dimension_free_wedge_ricci_quantization_theorem.md) | Equal-degree flatness `M + 2 = d`; unique mixed-degree flat solution `(d_u=2, d_v=4, M=1)` across all of $\mathbb{N}^3$; zero-target-degree dimensional staircase (`d = 2D` unique global minimizer on `(4D-2, 4D)`); sharp discharging `3 -> 4` jump threshold $\gamma > 72(6\alpha - |J|)$; barrier-free frustrated-edge deletion under wedge cost. |
| [`StrictlyLocalConservation.lean`](EmergenceProofs/StrictlyLocalConservation.lean) | [Theorem #20](../proofs/strictly_local_topological_conservation_theorem.md) | Exact `L2` center-neighborhood invariance ($Q_{\mathrm{L2}}$ symmetry); exact connected-component reachability conservation `Reachable G' x y ↔ Reachable G x y` by walk induction for ALL three strictly local moves (`L2`, `L3`, `LS`); exact non-existence of `L3` and `LS` moves on star graphs $K_{1, n-1}$ (necessity of $p_2 > 0$). |
| [`CoordinateFreeReversibility.lean`](EmergenceProofs/CoordinateFreeReversibility.lean) | [Theorem #21](../proofs/coordinate_free_emergent_surface_reversibility_theorem.md) | Exact `ISPG` local collision involution $K_v^2 = \mathrm{id}$ & particle-number conservation on all 16 local states; general involution time-reversal identity $R T_+^t R = T_-^t$ for all $t \in \mathbb{N}$; `CF-Q2R` sublattice involution $F_{V_c}^2 = \mathrm{id}$; exact period-6 half-step (minimal full-tick period-3, $U^3(\mathbf{1}_Q) = \mathbf{1}_Q$) `CF-Q2R` localized square breather. |
| [`DiscreteEinsteinHilbert.lean`](EmergenceProofs/DiscreteEinsteinHilbert.lean) | [Theorem #23](../proofs/discrete_einstein_hilbert_backreaction_theorem.md) | Exact 1-hop Kawasaki matter-swap energy delta $-g(\phi_v - \phi_u)(R_u - R_v)$; exact quadratic-completion curvature-mediated binding identity & binary cross-term $(\phi_u + \phi_v)^2 = \phi_u + \phi_v + 2\phi_u\phi_v$; exact quadratic non-collapse vertex lower bound across all integer degrees $d$. |
| [`BipartiteMagnetizationBound.lean`](EmergenceProofs/BipartiteMagnetizationBound.lean) | [Theorem #24](../proofs/barrier_free_wedge_local_dynamics_theorem.md) | Exact bipartite magnetization-defect lower bound $\sum_v |d_v - k| \ge k|M|$ for all finite bipartite graphs and all $k \ge 1$; sharp unit-defect non-degree-4 count bound $\mathrm{frac}_{d=4}(G) \le 1 - 4|M|/N$. |
| [`MagnetizationEnergyGap.lean`](EmergenceProofs/MagnetizationEnergyGap.lean) | [Theorem #25](../proofs/universal_magnetization_gap_pt_theorem.md) | Vertexwise discrete-convex wedge excess bound $2(f(d)-f(4)) \ge \Delta|d-4|$; universal **non-bipartite** magnetization energy gap $2(H_{\mathrm{wedge+spin}} - N f(4)) \ge 4\Delta|M| + (4|J|-2\Delta)E_{\mathrm{frust}} \ge 4\Delta|M|$ across ALL finite graphs (frustrated edges cannot evade the gap); exact Parallel Tempering and Frustration-H-REMD swap log-weight identities. |
| [`ContinuousPlaquetteLocality.lean`](EmergenceProofs/ContinuousPlaquetteLocality.lean) | [Theorem #26](../proofs/continuous_plaquette_locality_theorem.md) | Universal bounded-plaquette curvature bound $\Phi''(z) \le 2$ (integer numerator sum-of-squares); exact two-sided Ollivier–Ricci sandwich $\frac{16}{5}\kappa^2 \le \Phi(c_4) \le 8\kappa^2$; extensive $\frac{8\beta}{5}|N_\square - N|$ plaquette energy gap, exact zero-gap iff $c_4 \equiv 2$ characterization, exact $+\beta N$ 4D hypercube $Q_4$ gap, and step-by-step strictly-local edge-retention bound $|E(A_1) \cap E(A)| \ge |E(A_1)| - K_{\mathrm{del}} - 2 K_{\mathrm{sw}}$. |

## Reversible counting rules and tied shapes

These four modules hold 22 of the 102 statements. An [independent review](../../reports/negative_results/adversarial_review_lean_travelers.md) certified the theorems on travelers and dominoes as new results of the project and the other two modules as correct and classical. [CheckTravelers.lean](CheckTravelers.lean) compares their main statements with expected types and prints their axioms. [Tests](../../tests/test_lean_travelers.py) repeat the statements by brute force.

| Module | Linked prose proof | Statements |
|---|---|---|
| [SecondOrderTravelers.lean](EmergenceProofs/SecondOrderTravelers.lean) | [No travelers under neighbor counts](../proofs/no_travelers_under_neighbor_counts.md) | No nonempty finite pattern of a second-order rule that counts linked neighbors, with `F(0,0) = 0`, returns with a nonzero shift on the grid in two or more dimensions. On the square grid every finite pattern repeats in place if `F(0,1) = 0`, and no nonempty one does if `F(0,1) = 1`. A traveler exists on the line. |
| [DominoRuns.lean](EmergenceProofs/DominoRuns.lean) | [Dominoes on square surfaces](../proofs/domino_runs_on_square_surfaces.md) | A pair of live dots runs forever on the grid, along every path that looks like the grid, and on every bipartite graph that passes the ring test. |
| [HistoryReversal.lean](EmergenceProofs/HistoryReversal.lean) | [When history runs backward](../proofs/when_history_runs_backward.md) | A history is its own mirror image exactly if some state does not react or two consecutive states coincide. |
| [ShapeCounting.lean](EmergenceProofs/ShapeCounting.lean) | [Tied shapes weigh inverse symmetry](../proofs/tied_shapes_weigh_inverse_symmetry.md) | Equilibrium of a connected reversible chain on labelled graphs with rational weights, conditioned on ties, gives each isomorphism class the probability `n! / (|A| |Aut|)`. |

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

## Frozen Q4 comparison

The [challenge template](challenges/Q4PinchOffChallenge.lean.in) preserves the unproved specification from 9f07027 byte for byte under Git line-ending normalization. It stays outside the library. The [test](../../tests/test_lean_proofs.py) checks its digest, the shared definitions and all seven types against compiled proofs. To repeat the original comparison in a fresh scratch directory, copy the Lean project without build artifacts, place a copy of the template at `EmergenceProofs/Q4PinchOffChallenge.lean` there and run `lake comparator --config comparator_q4.json` in the scratch copy with Lean 4.37.1 on Linux. Only the solution enters the library. The number of modules above counts files contributing audited theorems.
