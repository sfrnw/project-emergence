# Formal Proof Papers & Collected Theorem Monograph (PDF)

Publication-grade AMS/arXiv-style Computer Modern PDFs compiled directly from our audited proofs in [`mathematics/proofs/`](../proofs/) and cross-referenced against our **60 pure Lean 4.37.1 kernel-verified core proofs** in [`mathematics/lean/`](../lean/).

## Collected Flagship Monograph

- **[`project_emergence_theorems.pdf`](project_emergence_theorems.pdf)** ([GitHub Pages copy](https://sfrnw.github.io/project-emergence/papers/project_emergence_theorems.pdf)) — Master index of all 24 audited proof documents (26 certified `[DERIVED]` theorems, 60 Lean 4.37.1 core proofs across 12 modules) plus complete typeset proofs and embedded real-data figures for all 12 Lean-verified flagship theorems.

## Standalone Proof PDFs (All 24 Proof Documents)

| Result | Stage | Standalone PDF | Markdown Source | Lean 4.37.1 Verification |
| :--- | :--- | :--- | :--- | :--- |
| **Theorem 2** | Stage 1 · METRIC | [`symmetric_binary_correlation_metric_theorem.pdf`](proofs/symmetric_binary_correlation_metric_theorem.pdf) | [`symmetric_binary_correlation_metric_theorem.md`](../proofs/symmetric_binary_correlation_metric_theorem.md) | [`SymmetricBinaryMetric.lean (2)`](../lean/EmergenceProofs/SymmetricBinaryMetric.lean) |
| **Theorem 1** | Stage 2 · SPACE | [`pure_edge_confluent_nogo_theorem.pdf`](proofs/pure_edge_confluent_nogo_theorem.pdf) | [`pure_edge_confluent_nogo_theorem.md`](../proofs/pure_edge_confluent_nogo_theorem.md) | [`PureEdgeNoGo.lean (5)`](../lean/EmergenceProofs/PureEdgeNoGo.lean) |
| **Square-Counting Limit** | Stage 2 · SPACE | [`bits_count_squares.pdf`](proofs/bits_count_squares.pdf) | [`bits_count_squares.md`](../proofs/bits_count_squares.md) | [`LocalityAndSquareBounds.lean (3)`](../lean/EmergenceProofs/LocalityAndSquareBounds.lean) |
| **Discrete Gauss–Bonnet** | Stage 2 · SPACE | [`bits_make_closed_surfaces.pdf`](proofs/bits_make_closed_surfaces.pdf) | [`bits_make_closed_surfaces.md`](../proofs/bits_make_closed_surfaces.md) | [`ClosedSurfaceGaussBonnet.lean (5)`](../lean/EmergenceProofs/ClosedSurfaceGaussBonnet.lean) |
| **Zero-Action Classification** | Stage 2 · SPACE | [`zero_action_sheets_or_chains.pdf`](proofs/zero_action_sheets_or_chains.pdf) | [`zero_action_sheets_or_chains.md`](../proofs/zero_action_sheets_or_chains.md) | — |
| **Cubic Curvature Ground States** | Stage 2 · SPACE | [`cubic_curvature_ground_states.pdf`](proofs/cubic_curvature_ground_states.pdf) | [`cubic_curvature_ground_states.md`](../proofs/cubic_curvature_ground_states.md) | — |
| **Fixed-Temperature Breakdown** | Stage 2 · SPACE | [`flat_sheets_need_growing_beta.pdf`](proofs/flat_sheets_need_growing_beta.pdf) | [`flat_sheets_need_growing_beta.md`](../proofs/flat_sheets_need_growing_beta.md) | — |
| **Flat Torus Shape Law** | Stage 2 · SPACE | [`flat_torus_shape_law.pdf`](proofs/flat_torus_shape_law.pdf) | [`flat_torus_shape_law.md`](../proofs/flat_torus_shape_law.md) | — |
| **Dimension Obstruction** | Stage 2 · SPACE | [`saturation_capacity_and_dimension_obstruction.pdf`](proofs/saturation_capacity_and_dimension_obstruction.pdf) | [`saturation_capacity_and_dimension_obstruction.md`](../proofs/saturation_capacity_and_dimension_obstruction.md) | — |
| **CCM Clique Instability** | Stage 2 · SPACE | [`ccm_hastings_and_flat_ricci.pdf`](proofs/ccm_hastings_and_flat_ricci.pdf) | [`ccm_hastings_and_flat_ricci.md`](../proofs/ccm_hastings_and_flat_ricci.md) | — |
| **Spin-Graph Fragmentation** | Stage 2 · SPACE | [`coevolving_spin_graph_fragmentation.pdf`](proofs/coevolving_spin_graph_fragmentation.pdf) | [`coevolving_spin_graph_fragmentation.md`](../proofs/coevolving_spin_graph_fragmentation.md) | — |
| **Hypercube Fragmentation** | Stage 2 · SPACE | [`cn2_hypercube_fragmentation.pdf`](proofs/cn2_hypercube_fragmentation.pdf) | [`cn2_hypercube_fragmentation.md`](../proofs/cn2_hypercube_fragmentation.md) | — |
| **Ricci-Flat Ground States** | Stage 2 · SPACE | [`cn2_ricci_flat_surface_theorem.pdf`](proofs/cn2_ricci_flat_surface_theorem.pdf) | [`cn2_ricci_flat_surface_theorem.md`](../proofs/cn2_ricci_flat_surface_theorem.md) | — |
| **Odd-(3,5)-Free Quantization** | Stage 2 · SPACE | [`ricci_flat_quantization_and_k23_nonmanifolds.pdf`](proofs/ricci_flat_quantization_and_k23_nonmanifolds.pdf) | [`ricci_flat_quantization_and_k23_nonmanifolds.md`](../proofs/ricci_flat_quantization_and_k23_nonmanifolds.md) | — |
| **Theorem 18** | Stage 2 · SPACE | [`unconstrained_flat_surface_fission_theorem.pdf`](proofs/unconstrained_flat_surface_fission_theorem.pdf) | [`unconstrained_flat_surface_fission_theorem.md`](../proofs/unconstrained_flat_surface_fission_theorem.md) | — |
| **Theorem 19** | Stage 2 · SPACE | [`dimension_free_wedge_ricci_quantization_theorem.pdf`](proofs/dimension_free_wedge_ricci_quantization_theorem.pdf) | [`dimension_free_wedge_ricci_quantization_theorem.md`](../proofs/dimension_free_wedge_ricci_quantization_theorem.md) | [`WedgeRicciQuantization.lean (5)`](../lean/EmergenceProofs/WedgeRicciQuantization.lean) |
| **Theorem 20** | Stage 2 · SPACE | [`strictly_local_topological_conservation_theorem.pdf`](proofs/strictly_local_topological_conservation_theorem.pdf) | [`strictly_local_topological_conservation_theorem.md`](../proofs/strictly_local_topological_conservation_theorem.md) | [`StrictlyLocalConservation.lean (6)`](../lean/EmergenceProofs/StrictlyLocalConservation.lean) |
| **Theorem 24** | Stage 2 · SPACE | [`barrier_free_wedge_local_dynamics_theorem.pdf`](proofs/barrier_free_wedge_local_dynamics_theorem.pdf) | [`barrier_free_wedge_local_dynamics_theorem.md`](../proofs/barrier_free_wedge_local_dynamics_theorem.md) | [`BipartiteMagnetizationBound.lean (2)`](../lean/EmergenceProofs/BipartiteMagnetizationBound.lean) |
| **Theorem 25** | Stage 2 · SPACE | [`universal_magnetization_gap_pt_theorem.pdf`](proofs/universal_magnetization_gap_pt_theorem.pdf) | [`universal_magnetization_gap_pt_theorem.md`](../proofs/universal_magnetization_gap_pt_theorem.md) | [`MagnetizationEnergyGap.lean (7)`](../lean/EmergenceProofs/MagnetizationEnergyGap.lean) |
| **Theorem 22** | Stage 3 · LOCALITY | [`all_to_all_emergent_locality_theorem.pdf`](proofs/all_to_all_emergent_locality_theorem.pdf) | [`all_to_all_emergent_locality_theorem.md`](../proofs/all_to_all_emergent_locality_theorem.md) | [`LocalityAndSquareBounds.lean (5)`](../lean/EmergenceProofs/LocalityAndSquareBounds.lean) |
| **Theorem 26** | Stage 3 · LOCALITY | [`continuous_plaquette_locality_theorem.pdf`](proofs/continuous_plaquette_locality_theorem.pdf) | [`continuous_plaquette_locality_theorem.md`](../proofs/continuous_plaquette_locality_theorem.md) | [`ContinuousPlaquetteLocality.lean (6)`](../lean/EmergenceProofs/ContinuousPlaquetteLocality.lean) |
| **Margolus Line Invariants** | Stage 4 · TIME | [`margolus_gas_line_invariants.pdf`](proofs/margolus_gas_line_invariants.pdf) | [`margolus_gas_line_invariants.md`](../proofs/margolus_gas_line_invariants.md) | [`MargolusLineInvariants.lean (5)`](../lean/EmergenceProofs/MargolusLineInvariants.lean) |
| **Theorem 21** | Stage 4–5 · TIME / OBJECTS | [`coordinate_free_emergent_surface_reversibility_theorem.pdf`](proofs/coordinate_free_emergent_surface_reversibility_theorem.pdf) | [`coordinate_free_emergent_surface_reversibility_theorem.md`](../proofs/coordinate_free_emergent_surface_reversibility_theorem.md) | [`CoordinateFreeReversibility.lean (5)`](../lean/EmergenceProofs/CoordinateFreeReversibility.lean) |
| **Theorem 23** | Stage 7 · REALITY | [`discrete_einstein_hilbert_backreaction_theorem.pdf`](proofs/discrete_einstein_hilbert_backreaction_theorem.pdf) | [`discrete_einstein_hilbert_backreaction_theorem.md`](../proofs/discrete_einstein_hilbert_backreaction_theorem.md) | [`DiscreteEinsteinHilbert.lean (4)`](../lean/EmergenceProofs/DiscreteEinsteinHilbert.lean) |

## Rebuilding All PDFs

```bash
python mathematics/papers/build_proof_pdfs.py
```
