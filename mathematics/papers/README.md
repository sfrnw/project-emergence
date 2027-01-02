# Mathematical Papers & Collected Monograph (PDF)

**Aleksandr Safronov** · *in collaboration with AI*

Mathematical papers with 108 statements formally verified in **Lean 4.37.1** ([`mathematics/lean/`](../lean/)).

## Collected Monograph

- **[`project_emergence_theorems.pdf`](project_emergence_theorems.pdf)** ([GitHub Pages](https://sfrnw.github.io/project-emergence/papers/project_emergence_theorems.pdf)) — *Mathematical Foundations of Emergent Geometry, Locality, Reversibility, and Discrete Curvature Backreaction* (all 16 papers + Lean 4 verification index).

## Individual Papers

| No. | Title | PDF | Lean 4.37.1 Module |
| :---: | :--- | :---: | :--- |
| **I** | Hamming-Quotient Pseudometricity of Correlation Distances on Symmetric Binary Variables | [`PDF`](paper_01_symmetric_binary_metric.pdf) | `SymmetricBinaryMetric.lean` (2) |
| **II** | Uniform Treewidth Bounds and Exponential Degree Growth in Synchronous Pure 1-Edge Graph Substitution | [`PDF`](paper_02_pure_edge_substitution_nogo.pdf) | `PureEdgeNoGo.lean` (5) |
| **III** | Ising Square-Counting Limits, Extremal Square Counts, and Discrete Gauss–Bonnet Topology on Degree-Four Graphs | [`PDF`](paper_03_square_counting_and_gauss_bonnet.pdf) | `ClosedSurfaceGaussBonnet.lean & LocalityAndSquareBounds.lean` (8) |
| **IV** | Diagonal Line-Momentum Conservation and Exact Cartesian-Envelope Invariance in the Margolus Elastic Block Gas | [`PDF`](paper_04_margolus_line_invariants.pdf) | `MargolusLineInvariants.lean` (5) |
| **V** | Mixed-Degree Ollivier–Ricci Quantization and the Wedge-Cost Dimensional Staircase | [`PDF`](paper_05_wedge_ricci_quantization.pdf) | `WedgeRicciQuantization.lean` (5) |
| **VI** | Proposal Symmetry and Exact Connected-Component Conservation Under Strictly Local Graph Moves | [`PDF`](paper_06_strictly_local_conservation.pdf) | `StrictlyLocalConservation.lean` (6) |
| **VII** | Coordinate-Free Reversible Block Dynamics, Exact Lieb–Robinson Cones, and Period-Three Breathers on Flat Surfaces | [`PDF`](paper_07_coordinate_free_reversibility.pdf) | `CoordinateFreeReversibility.lean` (5) |
| **VIII** | Continuous-to-Discrete Hypercube Collapse and Exact Bisection–Diameter Separation Between Flat Surfaces and Expanders | [`PDF`](paper_08_all_to_all_locality_separation.pdf) | `LocalityAndSquareBounds.lean` (5) |
| **IX** | Continuous Simple-3-Path Plaquette Potentials, Ollivier–Ricci Energy Gaps, and Strictly-Local Edge Retention | [`PDF`](paper_09_continuous_plaquette_locality.pdf) | `ContinuousPlaquetteLocality.lean` (6) |
| **X** | Curvature Coupling and Replica Exchange on Finite Graphs | [`PDF`](paper_10_discrete_einstein_hilbert_backreaction.pdf) | `DiscreteEinsteinHilbert.lean & GHremdCancellation.lean` (10) |
| **XI** | Universal Non-Bipartite Magnetization Energy Gaps and Replica-Exchange Cancellation on Finite Simple Graphs | [`PDF`](paper_11_magnetization_energy_gap.pdf) | `BipartiteMagnetizationBound.lean & MagnetizationEnergyGap.lean` (9) |
| **XII** | Magnetization Bias in Replica Exchange on Finite Graphs | [`PDF`](paper_12_replica_exchange.pdf) | `LambdaScaleHremdPumping.lean` (7) |
| **XIII** | Curvature Averaging and the Energy of Three Finite Graph Configurations | [`PDF`](paper_13_positive_curvature_stabilization_emergent_gravity.pdf) | `Q4PinchOffNoGo.lean` (7) |
| **XIV** | Travelers of Reversible Counting Rules on Square Surfaces | [`PDF`](paper_14_travelers_of_reversible_counting_rules.pdf) | `SecondOrderTravelers.lean, DominoRuns.lean & HistoryReversal.lean` (18) |
| **XV** | Connected Hypercube Handles, Tighter Stabilization Windows, and Additive Decomposition of Curvature Stiffness and Averaging | [`PDF`](paper_15_connected_q4_handle_and_crossed_stabilization.pdf) | `ConnectedQ4Handle.lean` (10) |
| **XVI** | Moving Links and Fixed Cells | [`PDF`](paper_16_moving_links_and_fixed_cells.pdf) | Proofs in prose |

## Rebuilding

```bash
python mathematics/papers/build_proof_pdfs.py
```
