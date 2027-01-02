# Find a proof, a paper or a Lean statement

[Search the web edition](https://sfrnw.github.io/project-emergence/proofs/) · [By notebook entry](#by-notebook-entry) · [Paper decisions](../reports/verification/paper_decisions.md) · [Theorem map](FOUNDATIONAL_THEOREMS_MAP.md) · [Lean audit](lean/CheckAxioms.lean)

The 16 published papers cover 108 of the 142 statements in the Lean library. The other 34 are in proof notes. 12 separate Lean files sit outside that count.

Of 37 main proof notes, 19 link to both a published paper and library statements, 2 to a paper only, 5 to the library only and 11 to neither. A link can cover just part of a note. Drafts are counted as unpublished.

The 58 indexed results include background arguments, parts of papers and research notes. The [credited theorem count](../assets/progress.json) uses a separate unit.

Read the scope before using a proof. One theorem can need several Lean statements. A paper can include a calculation checked only by a finite test. Related mathematics does not certify an experimental outcome. A missing link means no matching source is indexed here.

<details><summary>Main proof notes without a published paper or library proof</summary>

- [Flat links without a surface](../mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md) · No paper linked
  - [Paper and Lean decisions](../reports/verification/proof_routes_2027-01-02.md#ricci_flat_quantization_and_k23_nonmanifolds) · Pair with the width note as a contrasting family outside the common-neighbor cap. Move transport algebra to an appendix. Prove the integer residual bound for positive and negative degree deviations. Then verify the layer graph construction and the transport witnesses separately.
- [How wide is a typical flat torus?](../mathematics/proofs/flat_torus_shape_law.md) · No paper linked
  - [Paper and Lean decisions](../reports/verification/proof_routes_2027-01-02.md#flat_torus_shape_law) · Pair the local width obstruction with the nonmanifold example below as a comparison of what local data can determine. Prove injectivity and edge reflection on a radius R ball under displacement greater than 2R + 1. Defer the measure limit.
- [Sheets and chains with the same score](../mathematics/proofs/zero_action_sheets_or_chains.md) · No paper linked
  - [Paper and Lean decisions](../reports/verification/proof_routes_2027-01-02.md#zero_action_sheets_or_chains) · Combine with the surface criterion below, conditional on a reproducible exhaustive-search certificate. Check the link trichotomy and develop a small certificate checker for the complete-link branch before treating the global decomposition.
- [The lowest cost with three neighbors](../mathematics/proofs/cubic_curvature_ground_states.md) · No paper linked
  - [Paper and Lean decisions](../reports/verification/proof_routes_2027-01-02.md#cubic_curvature_ground_states) · Prepare a standalone treatment of the cubic tile bounds after a second check of the equality cases. First formalize the incidence count, then the two sharp inequalities. Keep the cycle argument as a separate obligation.
- [When a graph move needs a correction](../mathematics/proofs/ccm_hastings_and_flat_ricci.md) · No paper linked
  - [Paper and Lean decisions](../reports/verification/proof_routes_2027-01-02.md#ccm_hastings_and_flat_ricci) · Keep as background for reversible samplers. Cite the corrected odds when introducing a new move. Defer a separate module. A useful reusable target is two-state flux equality with unequal proposals, including zero reverse probability.
- [When counting common neighbors makes islands](../mathematics/proofs/cn2_hypercube_fragmentation.md) · No paper linked
  - [Paper and Lean decisions](../reports/verification/proof_routes_2027-01-02.md#cn2_hypercube_fragmentation) · Keep the component bound as attributed background. Reconsider only the explicit model-specific weight comparison. Reuse the three counting statements in Paper III. The missing work is deriving the shell hypotheses and checking the two graph completions.
- [When spin choices split a network](../mathematics/proofs/coevolving_spin_graph_fragmentation.md) · No paper linked
  - [Paper and Lean decisions](../reports/verification/proof_routes_2027-01-02.md#coevolving_spin_graph_fragmentation) · Cite the existing extremal Ising result. Keep the expansion as a worked example with the finite experiments. Defer formalizing the general partition-function theorem. If reused, check only the cycle coefficients with divisibility conditions explicit.
- [Which zero energy graphs are surfaces](../mathematics/proofs/cn2_ricci_flat_surface_theorem.md) · No paper linked
  - [Paper and Lean decisions](../reports/verification/proof_routes_2027-01-02.md#cn2_ricci_flat_surface_theorem) · Use as the exact-two-square case of the classification paper. Retain the energy and coloring assumptions in the converse. Encode the simple four-vertex link and show that degree two everywhere gives a cycle. Then prove that the local squares glue.
- [Why a surface can split](../mathematics/proofs/unconstrained_flat_surface_fission_theorem.md) · No paper linked
  - [Paper and Lean decisions](../reports/verification/proof_routes_2027-01-02.md#unconstrained_flat_surface_fission_theorem) · Prepare one paper on equilibrium fission conditional on the flat sector, after reconciling its counting conventions with the census. Start with the finite coefficient recurrence, including the empty assembly, then check the lower-bound summand with integer factorials.
- [Why larger sheets need more cooling](../mathematics/proofs/flat_sheets_need_growing_beta.md) · No paper linked
  - [Paper and Lean decisions](../reports/verification/proof_routes_2027-01-02.md#flat_sheets_need_growing_beta) · Combine the cube construction with the later fixed-temperature proof after checking the original counting sources. Certify the finite factorial comparison and energy normalization conditional on an admissible matching count. Leave the probability estimate open.
- [How many strong links fit?](../mathematics/proofs/saturation_capacity_and_dimension_obstruction.md) · No paper linked
  - [Paper and Lean decisions](../reports/verification/proof_routes_2027-01-02.md#saturation_capacity_and_dimension_obstruction) · Keep as a teaching note on why a local cap gives little information about dimension. Defer the spectral argument. If needed, prove the strict positive-share bound with more than K candidates at every vertex.

</details>

## Metric

| Written argument | Paper | Lean | What it covers |
| --- | --- | --- | --- |
| [Distance along an Ising tree](../mathematics/derivations/ising_tree_distance_theorem.md) | No paper linked | No Lean linked | The tree identity is a baseline. Cycles can change the answer. |
| [When bit disagreement measures distance](../mathematics/proofs/symmetric_binary_correlation_metric_theorem.md) | [Paper I](../mathematics/papers/paper_01_symmetric_binary_metric.pdf) | Lean library · 2 · [SymmetricBinaryMetric.lean](../mathematics/lean/EmergenceProofs/SymmetricBinaryMetric.lean) | Lean checks the triangle bound and a biased counterexample. Fair bits share a sample space. |

## Space

| Written argument | Paper | Lean | What it covers |
| --- | --- | --- | --- |
| [A cold reversal on an even grid](../research/astra/valence/grids/PROOF.md) | No paper linked | No Lean linked | The calculation follows one site on a periodic grid. |
| [A correction to the reversal bound](../research/astra/valence/curvature/PROOF.md) | No paper linked | Separate Lean file · [Separate Lean file](../research/astra/valence/curvature/Gap.lean) | The separate Lean file checks arithmetic after the geometric correction. |
| [A route reaching the endpoint cost](../research/astra/valence/path/PROOF.md) | No paper linked | Separate Lean file · [Separate Lean file](../research/astra/valence/path/PathBound.lean) | The formal trace only tracks magnetization and excess. |
| [A threshold on a torus](../research/astra/valence/torus/REPORT.md) | No paper linked | Separate Lean file · [Separate Lean file](../research/astra/valence/torus/TorusCut.lean) | A separate Lean file checks a threshold certificate. |
| [Deleting more links at reversal](../research/astra/valence/balance/PROOF.md) | No paper linked | Separate Lean file · [Separate Lean file](../research/astra/valence/balance/Balance.lean) | The deletion bound does not settle arbitrary insertions. |
| [Equilibrium as cooling grows with size](../research/astra/valence/defects/PROOF.md) | No paper linked | No Lean linked | The comparison fixes the multiplier of log size. |
| [Flat links without a surface](../mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md) | No paper linked | No Lean linked | Some flat neighborhoods fail to make a surface. |
| [How a flaw changes the Euler number](../research/astra/valence/handles/PROOF.md) | No paper linked | Separate Lean file · [Separate Lean file](../research/astra/valence/handles/Handles.lean) | The separate Lean file checks face arithmetic under assumptions. Choosing the faces needs a graph argument. |
| [How square counts raise the cost](../research/astra/valence/squares/PROOF.md) | No paper linked | Separate Lean file · [Separate Lean file](../research/astra/valence/squares/Parity.lean) | Lean covers arithmetic consequences of the supplied case analysis. |
| [How symmetry changes equilibrium counts](../mathematics/proofs/tied_shapes_weigh_inverse_symmetry.md) | No paper linked | Lean library · 4 · [ShapeCounting.lean](../mathematics/lean/EmergenceProofs/ShapeCounting.lean) | The count concerns equilibrium. It does not predict the first shape to close. |
| [How wide is a typical flat torus?](../mathematics/proofs/flat_torus_shape_law.md) | No paper linked | No Lean linked | The shape argument is restricted to tori. |
| [No perfect sheet at fixed temperature](../research/astra/valence/limit/PROOF.md) | No paper linked | No Lean linked | The equilibrium proof adapts an earlier argument. The finite size estimates are separate. |
| [One specified extra link](../research/astra/valence/forced/PROOF.md) | No paper linked | Separate Lean file · [Separate Lean file](../research/astra/valence/forced/Forced.lean) | The optimality argument fixes the inserted link. |
| [Repeating a route on larger grids](../research/astra/valence/lift/PROOF.md) | No paper linked | Separate Lean file · [Separate Lean file](../research/astra/valence/lift/Period.lean) | Lean covers the coordinate calculation for even periodic grids. |
| [Reversal on a punctured torus](../research/astra/valence/star/PROOF.md) | No paper linked | Separate Lean file · [Separate Lean file](../research/astra/valence/star/Star.lean) | The count depends on the specified neighborhood. |
| [Sheets and chains with the same score](../mathematics/proofs/zero_action_sheets_or_chains.md) | No paper linked | No Lean linked | A zero score can leave more than one type of geometry. |
| [Splitting mass between two pieces](../research/astra/valence/pair/PROOF.md) | No paper linked | No Lean linked | This calculation compares two components. |
| [The cost at the moment of reversal](../research/astra/valence/flip/PROOF.md) | No paper linked | Separate Lean file · [Separate Lean file](../research/astra/valence/flip/Flip.lean) | The residual inequality uses graph counts supplied in prose. |
| [The largest exact sheet](../research/astra/valence/giant/PROOF.md) | No paper linked | No Lean linked | The calculation concerns exact sheets. |
| [The lowest cost with three neighbors](../mathematics/proofs/cubic_curvature_ground_states.md) | No paper linked | No Lean linked | The graph has degree three and restrictions on short cycles. |
| [What a connectivity penalty changes](../research/astra/valence/penalty/PROOF.md) | No paper linked | No Lean linked | The result assumes an imposed penalty. |
| [What replacing each edge can build](../mathematics/proofs/pure_edge_confluent_nogo_theorem.md) | [Paper II](../mathematics/papers/paper_02_pure_edge_substitution_nogo.pdf) | Lean library · 5 · [PureEdgeNoGo.lean](../mathematics/lean/EmergenceProofs/PureEdgeNoGo.lean) | Lean checks recurrences and bounds under the substitution assumptions. |
| [What the outer neighbors cost](../research/astra/valence/shell/PROOF.md) | No paper linked | Separate Lean file · [Separate Lean file](../research/astra/valence/shell/Exterior.lean) | The outside contribution needs a separate transport argument. |
| [When a graph move needs a correction](../mathematics/proofs/ccm_hastings_and_flat_ricci.md) | No paper linked | No Lean linked | The balance calculation depends on how moves are proposed. |
| [When counting common neighbors makes islands](../mathematics/proofs/cn2_hypercube_fragmentation.md) | No paper linked | No Lean linked | The obstruction assumes a specific rule for common neighbors. |
| [When spin choices split a network](../mathematics/proofs/coevolving_spin_graph_fragmentation.md) | No paper linked | No Lean linked | This argument concerns the specified spin and graph rule. |
| [When squares form a closed surface](../mathematics/proofs/bits_make_closed_surfaces.md) | [Paper III](../mathematics/papers/paper_03_square_counting_and_gauss_bonnet.pdf) | Lean library · 5 · [ClosedSurfaceGaussBonnet.lean](../mathematics/lean/EmergenceProofs/ClosedSurfaceGaussBonnet.lean) | Lean checks energy and Euler identities. The surface interpretation requires local conditions. |
| [Where a missing edge can lie](../research/astra/valence/anycut/PROOF.md) | No paper linked | Separate Lean file · [Separate Lean file](../research/astra/valence/anycut/Cut.lean) | Lean checks counting arithmetic. The transport tables are separate. |
| [Which degrees can meet on a flat link](../mathematics/proofs/dimension_free_wedge_ricci_quantization_theorem.md) | [Paper V](../mathematics/papers/paper_05_wedge_ricci_quantization.pdf) | Lean library · 5 · [WedgeRicciQuantization.lean](../mathematics/lean/EmergenceProofs/WedgeRicciQuantization.lean) | The arithmetic uses the stated curvature formula. |
| [Which zero energy graphs are surfaces](../mathematics/proofs/cn2_ricci_flat_surface_theorem.md) | No paper linked | No Lean linked | The local hypotheses matter for the surface interpretation. |
| [Why a surface can split](../mathematics/proofs/unconstrained_flat_surface_fission_theorem.md) | No paper linked | No Lean linked | The argument allows disconnected competitors. |
| [Why bits favor squares](../mathematics/proofs/bits_count_squares.md) | [Paper III](../mathematics/papers/paper_03_square_counting_and_gauss_bonnet.pdf) | Lean library · 3 · [LocalityAndSquareBounds.lean](../mathematics/lean/EmergenceProofs/LocalityAndSquareBounds.lean) | Lean checks three counting bounds. The weak coupling argument is in prose. |
| [Why energy alone cannot give a probability](../research/astra/valence/sectors/PROOF.md) | No paper linked | No Lean linked | The number of configurations matters too. |
| [Why larger sheets need more cooling](../mathematics/proofs/flat_sheets_need_growing_beta.md) | No paper linked | No Lean linked | The counting bound gives a necessary condition at equilibrium. |
| [Why mean degree alone does not give a sheet](../research/astra/valence/PROOF.md) | No paper linked | No Lean linked | This argument constrains the average degree. |

## Locality

| Written argument | Paper | Lean | What it covers |
| --- | --- | --- | --- |
| [Can local moves join two islands?](../mathematics/proofs/strictly_local_topological_conservation_theorem.md) | [Paper VI](../mathematics/papers/paper_06_strictly_local_conservation.pdf) | Lean library · 6 · [StrictlyLocalConservation.lean](../mathematics/lean/EmergenceProofs/StrictlyLocalConservation.lean) | Lean checks reachability for three specified moves. |
| [Can square loops preserve links?](../mathematics/proofs/continuous_plaquette_locality_theorem.md) | [Paper IX](../mathematics/papers/paper_09_continuous_plaquette_locality.pdf) | Lean library · 6 · [ContinuousPlaquetteLocality.lean](../mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean) | Lean checks bounds under the stated energy rule. Link retention is measured. |
| [How many strong links fit?](../mathematics/proofs/saturation_capacity_and_dimension_obstruction.md) | No paper linked | No Lean linked | A bound on link weights leaves dimension open. |
| [How much a local change costs](../mathematics/proofs/flat_sheet_local_barrier_theorem.md) | No paper linked | Lean library · 7 · [FlatSheetLocalBarrier.lean](../mathematics/lean/EmergenceProofs/FlatSheetLocalBarrier.lean) | Lean checks arithmetic and lists. The graph incidence argument and torus checks are separate. |
| [Separating sheets from well connected graphs](../mathematics/proofs/all_to_all_emergent_locality_theorem.md) | [Paper VIII](../mathematics/papers/paper_08_all_to_all_locality_separation.pdf) | Lean library · 5 · [LocalityAndSquareBounds.lean](../mathematics/lean/EmergenceProofs/LocalityAndSquareBounds.lean) | Lean checks ball, diameter, cut and energy bounds. Formation is measured separately. |
| [When remembering the first links hinders repair](../mathematics/proofs/synaptic_inertia_flat_barrier_theorem.md) | No paper linked | Lean library · 7 · [SynapticInertiaFlatBarrier.lean](../mathematics/lean/EmergenceProofs/SynapticInertiaFlatBarrier.lean) | Lean checks the stability bounds and a witness for excessive pinning. The graph reduction is in prose. |

## Time

| Written argument | Paper | Lean | What it covers |
| --- | --- | --- | --- |
| [Reversible motion without coordinates](../mathematics/proofs/coordinate_free_emergent_surface_reversibility_theorem.md) | [Paper VII](../mathematics/papers/paper_07_coordinate_free_reversibility.pdf) | Lean library · 5 · [CoordinateFreeReversibility.lean](../mathematics/lean/EmergenceProofs/CoordinateFreeReversibility.lean) | Lean checks update identities and a periodic example on valid inputs. |
| [What a block gas keeps unchanged](../mathematics/proofs/margolus_gas_line_invariants.md) | [Paper IV](../mathematics/papers/paper_04_margolus_line_invariants.pdf) | Lean library · 5 · [MargolusLineInvariants.lean](../mathematics/lean/EmergenceProofs/MargolusLineInvariants.lean) | Lean checks the block update and line invariants. Echo measurements are separate. |
| [When a history runs in reverse](../mathematics/proofs/when_history_runs_backward.md) | [Paper XIV](../mathematics/papers/paper_14_travelers_of_reversible_counting_rules.pdf) | Lean library · 6 · [HistoryReversal.lean](../mathematics/lean/EmergenceProofs/HistoryReversal.lean) | Section 5 checks classical reversal identities. These alone cannot establish a collision rule. |

## Objects

| Written argument | Paper | Lean | What it covers |
| --- | --- | --- | --- |
| [Which collisions reverse both lines?](../mathematics/proofs/head_on_lines_rewind.md) | [Paper XIV](../mathematics/papers/paper_14_travelers_of_reversible_counting_rules.pdf) | No Lean linked | Section 6 uses a finite check on line ends. There is no Lean proof of this collision result. |
| [Why a pair runs on a perfect sheet](../mathematics/proofs/domino_runs_on_square_surfaces.md) | [Paper XIV](../mathematics/papers/paper_14_travelers_of_reversible_counting_rules.pdf) | Lean library · 5 · [DominoRuns.lean](../mathematics/lean/EmergenceProofs/DominoRuns.lean) | The result needs a two-colorable square surface. It does not cover damaged networks. |
| [Why counting neighbors can stop motion](../mathematics/proofs/no_travelers_under_neighbor_counts.md) | [Paper XIV](../mathematics/papers/paper_14_travelers_of_reversible_counting_rules.pdf) | Lean library · 7 · [SecondOrderTravelers.lean](../mathematics/lean/EmergenceProofs/SecondOrderTravelers.lean) | Lean covers the obstruction and the example on a line. The running pair uses a different rule. |

## Scale

| Written argument | Paper | Lean | What it covers |
| --- | --- | --- | --- |
| [How short can trips on a flat sheet be?](../mathematics/proofs/flat_surface_universal_distance_bound.md) | No paper linked | Lean library · 8 · [FlatSurfaceDistanceBound.lean](../mathematics/lean/EmergenceProofs/FlatSurfaceDistanceBound.lean) | Lean checks eight packing and distance bounds. The covering map is proved in prose. Growth results are measurements. |
| [When plain curvature beats squared curvature](../mathematics/proofs/l1_ricci_funnel_gap_theorem.md) | No paper linked | Lean library · 8 · [L1RicciFunnelGap.lean](../mathematics/lean/EmergenceProofs/L1RicciFunnelGap.lean) | Lean checks the arithmetic of a few local flaws. It does not predict how networks grow. |

## Reality

| Written argument | Paper | Lean | What it covers |
| --- | --- | --- | --- |
| [Can curvature prevent a sheet from breaking?](../mathematics/proofs/q4_pinchoff_nogo_and_positive_curvature_stabilization.md) | [Paper XIII](../mathematics/papers/paper_13_positive_curvature_stabilization_emergent_gravity.pdf) | Lean library · 7 · [Q4PinchOffNoGo.lean](../mathematics/lean/EmergenceProofs/Q4PinchOffNoGo.lean) | Only three specified energy rows. Graph reconstruction is checked separately. |
| [Can fixed cells copy moving links?](../mathematics/proofs/links_or_cells.md) | [Paper XVI](../mathematics/papers/paper_16_moving_links_and_fixed_cells.pdf) | No Lean linked | The paper states the conditions in full. Nothing here separates links from cells on a finite sheet. |
| [How color imbalance forces degree defects](../mathematics/proofs/barrier_free_wedge_local_dynamics_theorem.md) | [Paper XI](../mathematics/papers/paper_11_magnetization_energy_gap.pdf) | Lean library · 2 · [BipartiteMagnetizationBound.lean](../mathematics/lean/EmergenceProofs/BipartiteMagnetizationBound.lean) | Only the two bipartite bounds appear in XI. The rest of the local dynamics note is deferred. |
| [How particles change the cost of a link](../mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md) | [Paper X](../mathematics/papers/paper_10_discrete_einstein_hilbert_backreaction.pdf) | Lean library · 10 · [DiscreteEinsteinHilbert.lean](../mathematics/lean/EmergenceProofs/DiscreteEinsteinHilbert.lean) · [GHremdCancellation.lean](../mathematics/lean/EmergenceProofs/GHremdCancellation.lean) | Lean checks energy identities and exchange cancellations. Particle binding is a separate test. |
| [What changes when the handle stays connected](../mathematics/proofs/connected_q4_handle_obstruction_theorem.md) | [Paper XV](../mathematics/papers/paper_15_connected_q4_handle_and_crossed_stabilization.pdf) | Lean library · 10 · [ConnectedQ4Handle.lean](../mathematics/lean/EmergenceProofs/ConnectedQ4Handle.lean) | In the EXP-062f follow-up, Lean compares specified energy rows. The graph and transport certificates are separate. |
| [What exchanging two copies can change](../mathematics/proofs/lambda_scale_hremd_pumping_theorem.md) | [Paper XII](../mathematics/papers/paper_12_replica_exchange.pdf) | Lean library · 7 · [LambdaScaleHremdPumping.lean](../mathematics/lean/EmergenceProofs/LambdaScaleHremdPumping.lean) | Lean checks the swap formula and bounds. It cannot certify mixing in a run. |
| [Why unequal colors can cost energy](../mathematics/proofs/universal_magnetization_gap_pt_theorem.md) | [Paper XI](../mathematics/papers/paper_11_magnetization_energy_gap.pdf) | Lean library · 7 · [MagnetizationEnergyGap.lean](../mathematics/lean/EmergenceProofs/MagnetizationEnergyGap.lean) | Lean checks bounds and exchange algebra. Paper XI also uses the two degree bounds listed separately. |

## By notebook entry

| Entry | Related mathematics |
| --- | --- |
| [№ 1 · Reading a hidden map from bits](https://sfrnw.github.io/project-emergence/notebook/001.html) (Session 1) | [Distance along an Ising tree](../mathematics/derivations/ising_tree_distance_theorem.md) · No paper linked · No Lean linked<br>[When bit disagreement measures distance](../mathematics/proofs/symmetric_binary_correlation_metric_theorem.md) · Paper I · Lean library · 2 |
| [№ 2 · When a shortcut is a false lead](https://sfrnw.github.io/project-emergence/notebook/002.html) (Session 2) | [When bit disagreement measures distance](../mathematics/proofs/symmetric_binary_correlation_metric_theorem.md) · Paper I · Lean library · 2 |
| [№ 3 · A tracker finds motion in static](https://sfrnw.github.io/project-emergence/notebook/003.html) (Session 3) | [When bit disagreement measures distance](../mathematics/proofs/symmetric_binary_correlation_metric_theorem.md) · Paper I · Lean library · 2 |
| [№ 4 · Finding every wire in a grid](https://sfrnw.github.io/project-emergence/notebook/004.html) (Session 4) | [What replacing each edge can build](../mathematics/proofs/pure_edge_confluent_nogo_theorem.md) · Paper II · Lean library · 5 |
| [№ 5 · One bit spoils the rewind](https://sfrnw.github.io/project-emergence/notebook/005.html) (Session 5) | No separate paper or Lean proof linked |
| [№ 6 · A ceiling on each link](https://sfrnw.github.io/project-emergence/notebook/006.html) (Session 6) | No separate paper or Lean proof linked |
| [№ 7 · The network that fell apart](https://sfrnw.github.io/project-emergence/notebook/007.html) (Session 7) | No separate paper or Lean proof linked |
| [№ 8 · The cost of ignoring weak links](https://sfrnw.github.io/project-emergence/notebook/008.html) (Session 8) | [What replacing each edge can build](../mathematics/proofs/pure_edge_confluent_nogo_theorem.md) · Paper II · Lean library · 5 |
| [№ 9 · Keeping nine tenths of the network](https://sfrnw.github.io/project-emergence/notebook/009.html) (Session 9) | No separate paper or Lean proof linked |
| [№ 10 · A connected map with changing roads](https://sfrnw.github.io/project-emergence/notebook/010.html) (Session 10) | No separate paper or Lean proof linked |
| [№ 11 · Did the glider actually hit anything?](https://sfrnw.github.io/project-emergence/notebook/011.html) (Session 11) | No separate paper or Lean proof linked |
| [№ 12 · Which bridges stay in place?](https://sfrnw.github.io/project-emergence/notebook/012.html) (Session 12) | No separate paper or Lean proof linked |
| [№ 13 · Letting the map stay blank](https://sfrnw.github.io/project-emergence/notebook/013.html) (Session 13) | No separate paper or Lean proof linked |
| [№ 14 · The secret shared by three bits](https://sfrnw.github.io/project-emergence/notebook/014.html) (Session 14) | No separate paper or Lean proof linked |
| [№ 15 · Keeping a path across the network](https://sfrnw.github.io/project-emergence/notebook/015.html) (Session 15) | No separate paper or Lean proof linked |
| [№ 16 · A penalty that cuts the bridges](https://sfrnw.github.io/project-emergence/notebook/016.html) (Session 16) | No separate paper or Lean proof linked |
| [№ 17 · The glider hidden by its own shape](https://sfrnw.github.io/project-emergence/notebook/017.html) (Session 17) | No separate paper or Lean proof linked |
| [№ 18 · Reversible collisions can break a pattern](https://sfrnw.github.io/project-emergence/notebook/018.html) (Session 18) | No separate paper or Lean proof linked |
| [№ 19 · A slow signal can invent neighbors](https://sfrnw.github.io/project-emergence/notebook/019.html) (Session 19) | No separate paper or Lean proof linked |
| [№ 20 · Three rules near a tipping point](https://sfrnw.github.io/project-emergence/notebook/020.html) (Session 20) | No separate paper or Lean proof linked |
| [№ 21 · A second meeting on the far side](https://sfrnw.github.io/project-emergence/notebook/021.html) (Session 21) | No separate paper or Lean proof linked |
| [№ 22 · A glider born two steps late](https://sfrnw.github.io/project-emergence/notebook/022.html) (Session 22) | No separate paper or Lean proof linked |
| [№ 23 · Following every frame after impact](https://sfrnw.github.io/project-emergence/notebook/023.html) (Session 23) | No separate paper or Lean proof linked |
| [№ 24 · Too few lasting links to connect](https://sfrnw.github.io/project-emergence/notebook/024.html) (Session 24) | No separate paper or Lean proof linked |
| [№ 25 · How much does a longer look help?](https://sfrnw.github.io/project-emergence/notebook/025.html) (Session 25) | No separate paper or Lean proof linked |
| [№ 26 · When the measurements stay still](https://sfrnw.github.io/project-emergence/notebook/026.html) (Session 26) | No separate paper or Lean proof linked |
| [№ 27 · The gap that protects a choice](https://sfrnw.github.io/project-emergence/notebook/027.html) (Session 27) | No separate paper or Lean proof linked |
| [№ 28 · One pulse changes a neighbor](https://sfrnw.github.io/project-emergence/notebook/028.html) (Session 28) | No separate paper or Lean proof linked |
| [№ 29 · Which link remembers the pulse?](https://sfrnw.github.io/project-emergence/notebook/029.html) (Session 29) | No separate paper or Lean proof linked |
| [№ 30 · A new measurement breaks the pattern](https://sfrnw.github.io/project-emergence/notebook/030.html) (Session 30) | No separate paper or Lean proof linked |
| [№ 31 · Two nearly weightless links](https://sfrnw.github.io/project-emergence/notebook/031.html) (Session 31) | No separate paper or Lean proof linked |
| [№ 32 · Strong links survive in small islands](https://sfrnw.github.io/project-emergence/notebook/032.html) (Session 32) | No separate paper or Lean proof linked |
| [№ 33 · A stable network with short paths](https://sfrnw.github.io/project-emergence/notebook/033.html) (Session 33) | [How many strong links fit?](../mathematics/proofs/saturation_capacity_and_dimension_obstruction.md) · No paper linked · No Lean linked |
| [№ 34 · A ring made of triangles](https://sfrnw.github.io/project-emergence/notebook/034.html) (Session 34) | [The lowest cost with three neighbors](../mathematics/proofs/cubic_curvature_ground_states.md) · No paper linked · No Lean linked |
| [№ 35 · An average that looks like squared paper](https://sfrnw.github.io/project-emergence/notebook/035.html) (Session 35) | No separate paper or Lean proof linked |
| [№ 36 · Why bits reward too many squares](https://sfrnw.github.io/project-emergence/notebook/036.html) (Session 36) | [Why bits favor squares](../mathematics/proofs/bits_count_squares.md) · Paper III · Lean library · 3 |
| [№ 37 · A passing resemblance to a square grid](https://sfrnw.github.io/project-emergence/notebook/037.html) (Session 37) | No separate paper or Lean proof linked |
| [№ 38 · Two ways to get a perfect score](https://sfrnw.github.io/project-emergence/notebook/038.html) (Session 38) | [Sheets and chains with the same score](../mathematics/proofs/zero_action_sheets_or_chains.md) · No paper linked · No Lean linked |
| [№ 39 · How wide is a random torus?](https://sfrnw.github.io/project-emergence/notebook/039.html) (Session 39) | [How wide is a typical flat torus?](../mathematics/proofs/flat_torus_shape_law.md) · No paper linked · No Lean linked |
| [№ 40 · A tangle closes into a surface](https://sfrnw.github.io/project-emergence/notebook/040.html) (Session 40) | [Sheets and chains with the same score](../mathematics/proofs/zero_action_sheets_or_chains.md) · No paper linked · No Lean linked<br>[When squares form a closed surface](../mathematics/proofs/bits_make_closed_surfaces.md) · Paper III · Lean library · 5 |
| [№ 41 · What a bit on every link changes](https://sfrnw.github.io/project-emergence/notebook/041.html) (Session 41) | [When squares form a closed surface](../mathematics/proofs/bits_make_closed_surfaces.md) · Paper III · Lean library · 5 |
| [№ 42 · How one flipped bit changes a rewind](https://sfrnw.github.io/project-emergence/notebook/042.html) (EXP-020, EXP-020b, EXP-020c) | [What a block gas keeps unchanged](../mathematics/proofs/margolus_gas_line_invariants.md) · Paper IV · Lean library · 5 |
| [№ 43 · Magnets and a flipped bit on fixed networks](https://sfrnw.github.io/project-emergence/notebook/043.html) (EXP-022b) | No separate paper or Lean proof linked |
| [№ 44 · Two colors emerge without a coloring rule](https://sfrnw.github.io/project-emergence/notebook/044.html) (EXP-024) | [When spin choices split a network](../mathematics/proofs/coevolving_spin_graph_fragmentation.md) · No paper linked · No Lean linked |
| [№ 45 · Many magnets break a network into islands](https://sfrnw.github.io/project-emergence/notebook/045.html) (EXP-026) | [When counting common neighbors makes islands](../mathematics/proofs/cn2_hypercube_fragmentation.md) · No paper linked · No Lean linked |
| [№ 46 · The odds of undoing a change](https://sfrnw.github.io/project-emergence/notebook/046.html) (EXP-028) | [When a graph move needs a correction](../mathematics/proofs/ccm_hastings_and_flat_ricci.md) · No paper linked · No Lean linked |
| [№ 47 · Long paths without a fragile bridge](https://sfrnw.github.io/project-emergence/notebook/047.html) (EXP-030) | [When a graph move needs a correction](../mathematics/proofs/ccm_hastings_and_flat_ricci.md) · No paper linked · No Lean linked |
| [№ 48 · More flat links can mean larger errors](https://sfrnw.github.io/project-emergence/notebook/048.html) (EXP-032) | [Flat links without a surface](../mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md) · No paper linked · No Lean linked |
| [№ 49 · A chessboard coloring can hide defects](https://sfrnw.github.io/project-emergence/notebook/049.html) (EXP-034) | [Flat links without a surface](../mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md) · No paper linked · No Lean linked<br>[Which zero energy graphs are surfaces](../mathematics/proofs/cn2_ricci_flat_surface_theorem.md) · No paper linked · No Lean linked |
| [№ 50 · A torus and a Klein bottle](https://sfrnw.github.io/project-emergence/notebook/050.html) (EXP-036) | [Flat links without a surface](../mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md) · No paper linked · No Lean linked<br>[Which zero energy graphs are surfaces](../mathematics/proofs/cn2_ricci_flat_surface_theorem.md) · No paper linked · No Lean linked |
| [№ 51 · What happens when a network freezes early?](https://sfrnw.github.io/project-emergence/notebook/051.html) (EXP-038) | [Flat links without a surface](../mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md) · No paper linked · No Lean linked |
| [№ 52 · Warming cycles worked at one size](https://sfrnw.github.io/project-emergence/notebook/052.html) (EXP-040) | No separate paper or Lean proof linked |
| [№ 53 · A six by six grid closes up](https://sfrnw.github.io/project-emergence/notebook/053.html) (EXP-042) | No separate paper or Lean proof linked |
| [№ 54 · A torus and a Klein bottle at 48 dots](https://sfrnw.github.io/project-emergence/notebook/054.html) (EXP-044) | No separate paper or Lean proof linked |
| [№ 55 · Eight cooling cycles pass both size tests](https://sfrnw.github.io/project-emergence/notebook/055.html) (EXP-046) | No separate paper or Lean proof linked |
| [№ 56 · How many ways can a sheet lose?](https://sfrnw.github.io/project-emergence/notebook/056.html) (EXP-019) | [Why larger sheets need more cooling](../mathematics/proofs/flat_sheets_need_growing_beta.md) · No paper linked · No Lean linked |
| [№ 57 · Recovering hidden links from changing signs](https://sfrnw.github.io/project-emergence/notebook/057.html) (EXP-047) | No separate paper or Lean proof linked |
| [№ 58 · A width measurement that always returned one](https://sfrnw.github.io/project-emergence/notebook/058.html) (EXP-048) | No separate paper or Lean proof linked |
| [№ 59 · A narrow neck between two flat regions](https://sfrnw.github.io/project-emergence/notebook/059.html) (EXP-050) | [Can local moves join two islands?](../mathematics/proofs/strictly_local_topological_conservation_theorem.md) · Paper VI · Lean library · 6 |
| [№ 60 · Random halves merge while tori stay apart](https://sfrnw.github.io/project-emergence/notebook/060.html) (EXP-052) | [Why a surface can split](../mathematics/proofs/unconstrained_flat_surface_fission_theorem.md) · No paper linked · No Lean linked<br>[Can local moves join two islands?](../mathematics/proofs/strictly_local_topological_conservation_theorem.md) · Paper VI · Lean library · 6 |
| [№ 61 · Choosing the number of neighbors](https://sfrnw.github.io/project-emergence/notebook/061.html) (EXP-054) | [Which degrees can meet on a flat link](../mathematics/proofs/dimension_free_wedge_ricci_quantization_theorem.md) · Paper V · Lean library · 5 |
| [№ 62 · Keeping a network connected with nearby moves](https://sfrnw.github.io/project-emergence/notebook/062.html) (EXP-056) | [Can local moves join two islands?](../mathematics/proofs/strictly_local_topological_conservation_theorem.md) · Paper VI · Lean library · 6 |
| [№ 63 · A pair of particles keeps its spacing](https://sfrnw.github.io/project-emergence/notebook/063.html) (EXP-058) | [Reversible motion without coordinates](../mathematics/proofs/coordinate_free_emergent_surface_reversibility_theorem.md) · Paper VII · Lean library · 5 |
| [№ 64 · How much of the first wiring survives?](https://sfrnw.github.io/project-emergence/notebook/064.html) (EXP-060) | [Separating sheets from well connected graphs](../mathematics/proofs/all_to_all_emergent_locality_theorem.md) · Paper VIII · Lean library · 5 |
| [№ 65 · Two particles can make separate pockets](https://sfrnw.github.io/project-emergence/notebook/065.html) (EXP-062) | [How particles change the cost of a link](../mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md) · Paper X · Lean library · 10 |
| [№ 66 · A counting rule explains stubborn defects](https://sfrnw.github.io/project-emergence/notebook/066.html) (EXP-064) | [How color imbalance forces degree defects](../mathematics/proofs/barrier_free_wedge_local_dynamics_theorem.md) · Paper XI · Lean library · 2 |
| [№ 67 · One particle finds the peak](https://sfrnw.github.io/project-emergence/notebook/067.html) (EXP-062b) | [How particles change the cost of a link](../mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md) · Paper X · Lean library · 10 |
| [№ 68 · Frequent swaps can leave the balance unchanged](https://sfrnw.github.io/project-emergence/notebook/068.html) (EXP-068) | [Why unequal colors can cost energy](../mathematics/proofs/universal_magnetization_gap_pt_theorem.md) · Paper XI · Lean library · 7 |
| [№ 69 · Square loops help the network remember](https://sfrnw.github.io/project-emergence/notebook/069.html) (EXP-066) | [Can square loops preserve links?](../mathematics/proofs/continuous_plaquette_locality_theorem.md) · Paper IX · Lean library · 6 |
| [№ 70 · More than half the final links came from the first stage](https://sfrnw.github.io/project-emergence/notebook/070.html) (EXP-066b) | [Can square loops preserve links?](../mathematics/proofs/continuous_plaquette_locality_theorem.md) · Paper IX · Lean library · 6 |
| [№ 71 · Two cooling methods tied on flat sheets](https://sfrnw.github.io/project-emergence/notebook/071.html) (EXP-070) | [Can local moves join two islands?](../mathematics/proofs/strictly_local_topological_conservation_theorem.md) · Paper VI · Lean library · 6<br>[What exchanging two copies can change](../mathematics/proofs/lambda_scale_hremd_pumping_theorem.md) · Paper XII · Lean library · 7 |
| [№ 72 · Frequent contact can hide long separations](https://sfrnw.github.io/project-emergence/notebook/072.html) (EXP-062c) | [How particles change the cost of a link](../mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md) · Paper X · Lean library · 10 |
| [№ 73 · A weaker rule nearly matched the pair](https://sfrnw.github.io/project-emergence/notebook/073.html) (EXP-062d) | [How particles change the cost of a link](../mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md) · Paper X · Lean library · 10 |
| [№ 74 · Neighboring sites matter at equal field strength](https://sfrnw.github.io/project-emergence/notebook/074.html) (EXP-062e) | [Can curvature prevent a sheet from breaking?](../mathematics/proofs/q4_pinchoff_nogo_and_positive_curvature_stabilization.md) · Paper XIII · Lean library · 7<br>[How particles change the cost of a link](../mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md) · Paper X · Lean library · 10<br>[What changes when the handle stays connected](../mathematics/proofs/connected_q4_handle_obstruction_theorem.md) · Paper XV · Lean library · 10 |
| [№ 75 · Seven balanced networks either way](https://sfrnw.github.io/project-emergence/notebook/075.html) (EXP-070b) | [What exchanging two copies can change](../mathematics/proofs/lambda_scale_hremd_pumping_theorem.md) · Paper XII · Lean library · 7 |
| [№ 76 · Balanced networks with opposite signs across every link](https://sfrnw.github.io/project-emergence/notebook/076.html) (EXP-070c) | [What exchanging two copies can change](../mathematics/proofs/lambda_scale_hremd_pumping_theorem.md) · Paper XII · Lean library · 7 |
| [№ 77 · The advantage was visible before the final ten rounds](https://sfrnw.github.io/project-emergence/notebook/077.html) (EXP-070d) | [What exchanging two copies can change](../mathematics/proofs/lambda_scale_hremd_pumping_theorem.md) · Paper XII · Lean library · 7 |
| [№ 78 · When does an exchange help?](https://sfrnw.github.io/project-emergence/notebook/078.html) (EXP-070e) | [What exchanging two copies can change](../mathematics/proofs/lambda_scale_hremd_pumping_theorem.md) · Paper XII · Lean library · 7 |
| [№ 79 · Which copy reached the top?](https://sfrnw.github.io/project-emergence/notebook/079.html) (EXP-070f) | [What exchanging two copies can change](../mathematics/proofs/lambda_scale_hremd_pumping_theorem.md) · Paper XII · Lean library · 7 |
| [№ 80 · When every trade succeeds, a label can still get stuck](https://sfrnw.github.io/project-emergence/notebook/080.html) (EXP-070g) | [What exchanging two copies can change](../mathematics/proofs/lambda_scale_hremd_pumping_theorem.md) · Paper XII · Lean library · 7 |
| [№ 81 · The advantage we could no longer see](https://sfrnw.github.io/project-emergence/notebook/081.html) (EXP-070h) | [What exchanging two copies can change](../mathematics/proofs/lambda_scale_hremd_pumping_theorem.md) · Paper XII · Lean library · 7 |
| [№ 82 · The slowest crossing changed](https://sfrnw.github.io/project-emergence/notebook/082.html) (EXP-070i) | [What exchanging two copies can change](../mathematics/proofs/lambda_scale_hremd_pumping_theorem.md) · Paper XII · Lean library · 7 |
| [№ 83 · How much comes back after one mistake?](https://sfrnw.github.io/project-emergence/notebook/083.html) (EXP-071) | No separate paper or Lean proof linked |
| [№ 84 · Three rules turn near the grid value](https://sfrnw.github.io/project-emergence/notebook/084.html) (EXP-072) | No separate paper or Lean proof linked |
| [№ 85 · A sheet with shortcuts](https://sfrnw.github.io/project-emergence/notebook/085.html) (EXP-073) | [How short can trips on a flat sheet be?](../mathematics/proofs/flat_surface_universal_distance_bound.md) · No paper linked · Lean library · 8 |
| [№ 86 · More arrivals with fewer trades](https://sfrnw.github.io/project-emergence/notebook/086.html) (EXP-070j) | [What exchanging two copies can change](../mathematics/proofs/lambda_scale_hremd_pumping_theorem.md) · Paper XII · Lean library · 7 |
| [№ 87 · Two flat links can hide a cost](https://sfrnw.github.io/project-emergence/notebook/087.html) (Session 87) | [A correction to the reversal bound](../research/astra/valence/curvature/PROOF.md) · No paper linked · Separate Lean file<br>[The cost at the moment of reversal](../research/astra/valence/flip/PROOF.md) · No paper linked · Separate Lean file |
| [№ 88 · Where the neighbors spend energy](https://sfrnw.github.io/project-emergence/notebook/088.html) (Session 88) | [A correction to the reversal bound](../research/astra/valence/curvature/PROOF.md) · No paper linked · Separate Lean file<br>[What the outer neighbors cost](../research/astra/valence/shell/PROOF.md) · No paper linked · Separate Lean file |
| [№ 89 · Patience closes the sheet, up to a point](https://sfrnw.github.io/project-emergence/notebook/089.html) (EXP-074) | No separate paper or Lean proof linked |
| [№ 90 · Why thirteen rules out a pattern](https://sfrnw.github.io/project-emergence/notebook/090.html) (Session 90) | [A correction to the reversal bound](../research/astra/valence/curvature/PROOF.md) · No paper linked · Separate Lean file<br>[How square counts raise the cost](../research/astra/valence/squares/PROOF.md) · No paper linked · Separate Lean file |
| [№ 91 · One missing link lowers the peak](https://sfrnw.github.io/project-emergence/notebook/091.html) (Session 91) | [A route reaching the endpoint cost](../research/astra/valence/path/PROOF.md) · No paper linked · Separate Lean file |
| [№ 92 · All 56 starts share the same peak](https://sfrnw.github.io/project-emergence/notebook/092.html) (Session 92) | [One specified extra link](../research/astra/valence/forced/PROOF.md) · No paper linked · Separate Lean file<br>[Repeating a route on larger grids](../research/astra/valence/lift/PROOF.md) · No paper linked · Separate Lean file |
| [№ 93 · Hold still and wait](https://sfrnw.github.io/project-emergence/notebook/093.html) (EXP-075) | No separate paper or Lean proof linked |
| [№ 94 · Eight places to open a link](https://sfrnw.github.io/project-emergence/notebook/094.html) (Session 94) | [Deleting more links at reversal](../research/astra/valence/balance/PROOF.md) · No paper linked · Separate Lean file<br>[Where a missing edge can lie](../research/astra/valence/anycut/PROOF.md) · No paper linked · Separate Lean file |
| [№ 95 · Something travels across the sheet](https://sfrnw.github.io/project-emergence/notebook/095.html) (EXP-076) | [When a history runs in reverse](../mathematics/proofs/when_history_runs_backward.md) · Paper XIV · Lean library · 6<br>[Why a pair runs on a perfect sheet](../mathematics/proofs/domino_runs_on_square_surfaces.md) · Paper XIV · Lean library · 5<br>[Why counting neighbors can stop motion](../mathematics/proofs/no_travelers_under_neighbor_counts.md) · Paper XIV · Lean library · 7 |
| [№ 96 · One new link leaves the peak unchanged](https://sfrnw.github.io/project-emergence/notebook/096.html) (Session 96) | [Deleting more links at reversal](../research/astra/valence/balance/PROOF.md) · No paper linked · Separate Lean file |
| [№ 97 · Counting the ways to be flat](https://sfrnw.github.io/project-emergence/notebook/097.html) (EXP-077) | [How symmetry changes equilibrium counts](../mathematics/proofs/tied_shapes_weigh_inverse_symmetry.md) · No paper linked · Lean library · 4 |
| [№ 98 · Two mistakes on the same color](https://sfrnw.github.io/project-emergence/notebook/098.html) (EXP-071b) | No separate paper or Lean proof linked |
| [№ 99 · Flaws stick together](https://sfrnw.github.io/project-emergence/notebook/099.html) (Session 99) | [How a flaw changes the Euler number](../research/astra/valence/handles/PROOF.md) · No paper linked · Separate Lean file |
| [№ 100 · A walker that writes on the sheet](https://sfrnw.github.io/project-emergence/notebook/100.html) (EXP-078) | [Can fixed cells copy moving links?](../mathematics/proofs/links_or_cells.md) · Paper XVI · No Lean linked |
| [№ 101 · The favorite we could not explain](https://sfrnw.github.io/project-emergence/notebook/101.html) (EXP-079) | [How symmetry changes equilibrium counts](../mathematics/proofs/tied_shapes_weigh_inverse_symmetry.md) · No paper linked · Lean library · 4 |
| [№ 102 · What the gas remembers](https://sfrnw.github.io/project-emergence/notebook/102.html) (EXP-071c, EXP-071d) | No separate paper or Lean proof linked |
| [№ 103 · A crash that undoes itself](https://sfrnw.github.io/project-emergence/notebook/103.html) (EXP-081) | [When a history runs in reverse](../mathematics/proofs/when_history_runs_backward.md) · Paper XIV · Lean library · 6<br>[Which collisions reverse both lines?](../mathematics/proofs/head_on_lines_rewind.md) · Paper XIV · No Lean linked |
| [№ 104 · Sheets that close forget where they started](https://sfrnw.github.io/project-emergence/notebook/104.html) (EXP-066c) | [How much a local change costs](../mathematics/proofs/flat_sheet_local_barrier_theorem.md) · No paper linked · Lean library · 7 |
| [№ 105 · Big sheets need more cold](https://sfrnw.github.io/project-emergence/notebook/105.html) (Session 105) | [No perfect sheet at fixed temperature](../research/astra/valence/limit/PROOF.md) · No paper linked · No Lean linked<br>[Why larger sheets need more cooling](../mathematics/proofs/flat_sheets_need_growing_beta.md) · No paper linked · No Lean linked |
| [№ 106 · A narrower sheet can sound like a shortcut](https://sfrnw.github.io/project-emergence/notebook/106.html) (EXP-083) | [How short can trips on a flat sheet be?](../mathematics/proofs/flat_surface_universal_distance_bound.md) · No paper linked · Lean library · 8 |
| [№ 107 · Two walkers on slipping ground](https://sfrnw.github.io/project-emergence/notebook/107.html) (EXP-080) | [Can fixed cells copy moving links?](../mathematics/proofs/links_or_cells.md) · Paper XVI · No Lean linked |
| [№ 108 · One swap can hide the shape](https://sfrnw.github.io/project-emergence/notebook/108.html) (EXP-084) | [How short can trips on a flat sheet be?](../mathematics/proofs/flat_surface_universal_distance_bound.md) · No paper linked · Lean library · 8 |
| [№ 109 · Four times the patience does not remove the shortcuts](https://sfrnw.github.io/project-emergence/notebook/109.html) (EXP-085) | [How short can trips on a flat sheet be?](../mathematics/proofs/flat_surface_universal_distance_bound.md) · No paper linked · Lean library · 8 |
| [№ 110 · A gentle bias keeps a flat sheet's memory](https://sfrnw.github.io/project-emergence/notebook/110.html) (EXP-066d) | [When remembering the first links hinders repair](../mathematics/proofs/synaptic_inertia_flat_barrier_theorem.md) · No paper linked · Lean library · 7 |
| [№ 111 · Flatter sheets, joined by narrow necks](https://sfrnw.github.io/project-emergence/notebook/111.html) (EXP-086) | [When plain curvature beats squared curvature](../mathematics/proofs/l1_ricci_funnel_gap_theorem.md) · No paper linked · Lean library · 8 |

## Exact statements by result

### When bit disagreement measures distance

- [Emergence.SymmetricBinaryMetric.hammingSum_triangle](../mathematics/lean/EmergenceProofs/SymmetricBinaryMetric.lean#L32)
- [Emergence.SymmetricBinaryMetric.bern_two_thirds_and_collider_violation_5_27](../mathematics/lean/EmergenceProofs/SymmetricBinaryMetric.lean#L75)

### How symmetry changes equilibrium counts

- [Emergence.ShapeCounting.class_size_mul_aut](../mathematics/lean/EmergenceProofs/ShapeCounting.lean#L128)
- [Emergence.ShapeCounting.stationary_is_weight](../mathematics/lean/EmergenceProofs/ShapeCounting.lean#L259)
- [Emergence.ShapeCounting.equilibrium_shape_weight](../mathematics/lean/EmergenceProofs/ShapeCounting.lean#L358)
- [Emergence.ShapeCounting.tied_graphs_conditional_probability](../mathematics/lean/EmergenceProofs/ShapeCounting.lean#L675)

### What replacing each edge can build

- [Emergence.PureEdgeNoGo.degree_recurrence_closed_form](../mathematics/lean/EmergenceProofs/PureEdgeNoGo.lean#L17)
- [Emergence.PureEdgeNoGo.degree_invariant_when_dH_eq_1](../mathematics/lean/EmergenceProofs/PureEdgeNoGo.lean#L27)
- [Emergence.PureEdgeNoGo.degree_unbounded_when_dH_ge_2](../mathematics/lean/EmergenceProofs/PureEdgeNoGo.lean#L51)
- [Emergence.PureEdgeNoGo.two_sum_treewidth_bound_invariant](../mathematics/lean/EmergenceProofs/PureEdgeNoGo.lean#L68)
- [Emergence.PureEdgeNoGo.pure_edge_excludes_large_grid_minor](../mathematics/lean/EmergenceProofs/PureEdgeNoGo.lean#L79)

### When squares form a closed surface

- [Emergence.ClosedSurfaceGaussBonnet.two_bits_edge_energy_unique_min_at_two](../mathematics/lean/EmergenceProofs/ClosedSurfaceGaussBonnet.lean#L27)
- [Emergence.ClosedSurfaceGaussBonnet.two_bits_edge_energy_third_square_wins_below_threshold](../mathematics/lean/EmergenceProofs/ClosedSurfaceGaussBonnet.lean#L40)
- [Emergence.ClosedSurfaceGaussBonnet.even_state_long_links_and_euler](../mathematics/lean/EmergenceProofs/ClosedSurfaceGaussBonnet.lean#L54)
- [Emergence.ClosedSurfaceGaussBonnet.closed_surface_discrete_gauss_bonnet](../mathematics/lean/EmergenceProofs/ClosedSurfaceGaussBonnet.lean#L66)
- [Emergence.ClosedSurfaceGaussBonnet.closed_surface_topological_classification](../mathematics/lean/EmergenceProofs/ClosedSurfaceGaussBonnet.lean#L79)

### Which degrees can meet on a flat link

- [Emergence.WedgeRicciQuantization.flat_equal_degree_iff](../mathematics/lean/EmergenceProofs/WedgeRicciQuantization.lean#L17)
- [Emergence.WedgeRicciQuantization.flat_mixed_degree_unique_2_4](../mathematics/lean/EmergenceProofs/WedgeRicciQuantization.lean#L34)
- [Emergence.WedgeRicciQuantization.dimensional_staircase_unique_minimizer](../mathematics/lean/EmergenceProofs/WedgeRicciQuantization.lean#L100)
- [Emergence.WedgeRicciQuantization.curvature_forced_3_to_4_energy_advantage](../mathematics/lean/EmergenceProofs/WedgeRicciQuantization.lean#L166)
- [Emergence.WedgeRicciQuantization.wedge_frustrated_edge_deletion_barrier_free](../mathematics/lean/EmergenceProofs/WedgeRicciQuantization.lean#L174)

### Why bits favor squares

- [Emergence.LocalityAndSquareBounds.square_count_upper_bound_4reg](../mathematics/lean/EmergenceProofs/LocalityAndSquareBounds.lean#L13)
- [Emergence.LocalityAndSquareBounds.square_extremal_diophantine_14_or_16](../mathematics/lean/EmergenceProofs/LocalityAndSquareBounds.lean#L24)
- [Emergence.LocalityAndSquareBounds.square_count_gap_over_flat_sheet](../mathematics/lean/EmergenceProofs/LocalityAndSquareBounds.lean#L32)

### Can local moves join two islands?

- [Emergence.StrictlyLocalConservation.l2_center_neighborhood_invariant](../mathematics/lean/EmergenceProofs/StrictlyLocalConservation.lean#L109)
- [Emergence.StrictlyLocalConservation.l2_preserves_reachable](../mathematics/lean/EmergenceProofs/StrictlyLocalConservation.lean#L148)
- [Emergence.StrictlyLocalConservation.l3_preserves_reachable](../mathematics/lean/EmergenceProofs/StrictlyLocalConservation.lean#L164)
- [Emergence.StrictlyLocalConservation.ls_preserves_reachable](../mathematics/lean/EmergenceProofs/StrictlyLocalConservation.lean#L181)
- [Emergence.StrictlyLocalConservation.star_has_no_l3_move](../mathematics/lean/EmergenceProofs/StrictlyLocalConservation.lean#L269)
- [Emergence.StrictlyLocalConservation.star_has_no_ls_move](../mathematics/lean/EmergenceProofs/StrictlyLocalConservation.lean#L287)

### Can square loops preserve links?

- [Emergence.ContinuousPlaquetteLocality.phi_second_deriv_le_two](../mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean#L58)
- [Emergence.ContinuousPlaquetteLocality.phi_exact_sandwich_orc](../mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean#L103)
- [Emergence.ContinuousPlaquetteLocality.plaquette_gap_list_lower_bound](../mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean#L149)
- [Emergence.ContinuousPlaquetteLocality.plaquette_zero_iff_all_two](../mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean#L164)
- [Emergence.ContinuousPlaquetteLocality.plaquette_gap_hypercube_q4](../mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean#L190)
- [Emergence.ContinuousPlaquetteLocality.edge_retention_step_bound](../mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean#L230)

### How much a local change costs

- [Emergence.FlatSheetLocalBarrier.l2_add_barrier_lower_bound](../mathematics/lean/EmergenceProofs/FlatSheetLocalBarrier.lean#L36)
- [Emergence.FlatSheetLocalBarrier.l3_add_barrier_lower_bound](../mathematics/lean/EmergenceProofs/FlatSheetLocalBarrier.lean#L49)
- [Emergence.FlatSheetLocalBarrier.l3_del_barrier_lower_bound](../mathematics/lean/EmergenceProofs/FlatSheetLocalBarrier.lean#L62)
- [Emergence.FlatSheetLocalBarrier.single_edge_stability_gap_unique_max_at_r7](../mathematics/lean/EmergenceProofs/FlatSheetLocalBarrier.lean#L76)
- [Emergence.FlatSheetLocalBarrier.l3_del_flat_surface_exact_curv_jump](../mathematics/lean/EmergenceProofs/FlatSheetLocalBarrier.lean#L93)
- [Emergence.FlatSheetLocalBarrier.ls_flat_sheet_twist_eight_edges_exact](../mathematics/lean/EmergenceProofs/FlatSheetLocalBarrier.lean#L113)
- [Emergence.FlatSheetLocalBarrier.ls_flat_4reg_curvature_quantization_lower_bound](../mathematics/lean/EmergenceProofs/FlatSheetLocalBarrier.lean#L143)

### Separating sheets from well connected graphs

- [Emergence.LocalityAndSquareBounds.z2BallSize_closed_form](../mathematics/lean/EmergenceProofs/LocalityAndSquareBounds.lean#L41)
- [Emergence.LocalityAndSquareBounds.flat_2d_diam_lower_bound](../mathematics/lean/EmergenceProofs/LocalityAndSquareBounds.lean#L54)
- [Emergence.LocalityAndSquareBounds.flat_2d_diam_concrete_thresholds](../mathematics/lean/EmergenceProofs/LocalityAndSquareBounds.lean#L59)
- [Emergence.LocalityAndSquareBounds.cycle_blowup_fiber_cut_bound](../mathematics/lean/EmergenceProofs/LocalityAndSquareBounds.lean#L79)
- [Emergence.LocalityAndSquareBounds.expander_rayleigh_edge_indicator](../mathematics/lean/EmergenceProofs/LocalityAndSquareBounds.lean#L93)

### When remembering the first links hinders repair

- [Emergence.SynapticInertiaFlatBarrier.l2_add_inertia_barrier](../mathematics/lean/EmergenceProofs/SynapticInertiaFlatBarrier.lean#L30)
- [Emergence.SynapticInertiaFlatBarrier.l3_add_inertia_barrier](../mathematics/lean/EmergenceProofs/SynapticInertiaFlatBarrier.lean#L43)
- [Emergence.SynapticInertiaFlatBarrier.l3_del_inertia_barrier](../mathematics/lean/EmergenceProofs/SynapticInertiaFlatBarrier.lean#L57)
- [Emergence.SynapticInertiaFlatBarrier.ls_twist_inertia_sharp_bound](../mathematics/lean/EmergenceProofs/SynapticInertiaFlatBarrier.lean#L76)
- [Emergence.SynapticInertiaFlatBarrier.ls_twist_overpinning_instability_witness](../mathematics/lean/EmergenceProofs/SynapticInertiaFlatBarrier.lean#L97)
- [Emergence.SynapticInertiaFlatBarrier.flat_orbit_degeneracy_breaking](../mathematics/lean/EmergenceProofs/SynapticInertiaFlatBarrier.lean#L116)
- [Emergence.SynapticInertiaFlatBarrier.concrete_inertia_stability_window](../mathematics/lean/EmergenceProofs/SynapticInertiaFlatBarrier.lean#L134)

### Reversible motion without coordinates

- [Emergence.CoordinateFreeReversibility.ispgLocalK_involutive](../mathematics/lean/EmergenceProofs/CoordinateFreeReversibility.lean#L30)
- [Emergence.CoordinateFreeReversibility.ispgLocalK_conserves_mass](../mathematics/lean/EmergenceProofs/CoordinateFreeReversibility.lean#L35)
- [Emergence.CoordinateFreeReversibility.involution_pair_time_reversal](../mathematics/lean/EmergenceProofs/CoordinateFreeReversibility.lean#L55)
- [Emergence.CoordinateFreeReversibility.cf_q2r_sublattice_involutive](../mathematics/lean/EmergenceProofs/CoordinateFreeReversibility.lean#L71)
- [Emergence.CoordinateFreeReversibility.cf_q2r_square_breather_exact_period6](../mathematics/lean/EmergenceProofs/CoordinateFreeReversibility.lean#L118)

### What a block gas keeps unchanged

- [Emergence.MargolusLineInvariants.margolusGasBlock_involutive](../mathematics/lean/EmergenceProofs/MargolusLineInvariants.lean#L33)
- [Emergence.MargolusLineInvariants.margolusGasBlock_conserves_mass](../mathematics/lean/EmergenceProofs/MargolusLineInvariants.lean#L39)
- [Emergence.MargolusLineInvariants.margolusGasBlock_conserves_main_diag_momentum](../mathematics/lean/EmergenceProofs/MargolusLineInvariants.lean#L49)
- [Emergence.MargolusLineInvariants.margolusGasBlock_conserves_anti_diag_momentum](../mathematics/lean/EmergenceProofs/MargolusLineInvariants.lean#L61)
- [Emergence.MargolusLineInvariants.margolusGasBlock_preserves_cartesian_envelope](../mathematics/lean/EmergenceProofs/MargolusLineInvariants.lean#L86)

### When a history runs in reverse

- [Emergence.HistoryReversal.mirror_at_tick_iff](../mathematics/lean/EmergenceProofs/HistoryReversal.lean#L75)
- [Emergence.HistoryReversal.mirror_between_ticks_iff](../mathematics/lean/EmergenceProofs/HistoryReversal.lean#L94)
- [Emergence.HistoryReversal.reversed_pair_iff](../mathematics/lean/EmergenceProofs/HistoryReversal.lean#L113)
- [Emergence.HistoryReversal.second_mirror_iff_period](../mathematics/lean/EmergenceProofs/HistoryReversal.lean#L144)
- [Emergence.HistoryReversal.run_retraces](../mathematics/lean/EmergenceProofs/HistoryReversal.lean#L246)
- [Emergence.HistoryReversal.grid_mirror_unique](../mathematics/lean/EmergenceProofs/HistoryReversal.lean#L305)

### Why a pair runs on a perfect sheet

- [Emergence.DominoRuns.pair_step_iff](../mathematics/lean/EmergenceProofs/DominoRuns.lean#L86)
- [Emergence.DominoRuns.grid_domino_runs](../mathematics/lean/EmergenceProofs/DominoRuns.lean#L163)
- [Emergence.DominoRuns.domino_runs_along_path](../mathematics/lean/EmergenceProofs/DominoRuns.lean#L402)
- [Emergence.DominoRuns.every_domino_runs_forever](../mathematics/lean/EmergenceProofs/DominoRuns.lean#L467)
- [Emergence.DominoRuns.dominoes_run_on_ring_tested_sheets](../mathematics/lean/EmergenceProofs/DominoRuns.lean#L538)

### Why counting neighbors can stop motion

- [Emergence.SecondOrderTravelers.no_traveler_under_neighbor_counts](../mathematics/lean/EmergenceProofs/SecondOrderTravelers.lean#L829)
- [Emergence.SecondOrderTravelers.no_traveler_in_dimension](../mathematics/lean/EmergenceProofs/SecondOrderTravelers.lean#L1084)
- [Emergence.SecondOrderTravelers.grid_confined](../mathematics/lean/EmergenceProofs/SecondOrderTravelers.lean#L854)
- [Emergence.SecondOrderTravelers.grid_periodic](../mathematics/lean/EmergenceProofs/SecondOrderTravelers.lean#L901)
- [Emergence.SecondOrderTravelers.repeats_in_place_iff](../mathematics/lean/EmergenceProofs/SecondOrderTravelers.lean#L913)
- [Emergence.SecondOrderTravelers.grid_growth](../mathematics/lean/EmergenceProofs/SecondOrderTravelers.lean#L839)
- [Emergence.SecondOrderTravelers.line_has_traveler](../mathematics/lean/EmergenceProofs/SecondOrderTravelers.lean#L1138)

### How short can trips on a flat sheet be?

- [Emergence.FlatSurfaceDistanceBound.sumDistBall_closed_form](../mathematics/lean/EmergenceProofs/FlatSurfaceDistanceBound.lean#L38)
- [Emergence.FlatSurfaceDistanceBound.flat_2d_sqrt_scaling_identity](../mathematics/lean/EmergenceProofs/FlatSurfaceDistanceBound.lean#L50)
- [Emergence.FlatSurfaceDistanceBound.sumTailCounts_le_sumDist](../mathematics/lean/EmergenceProofs/FlatSurfaceDistanceBound.lean#L129)
- [Emergence.FlatSurfaceDistanceBound.sumBallDeficit_exact](../mathematics/lean/EmergenceProofs/FlatSurfaceDistanceBound.lean#L156)
- [Emergence.FlatSurfaceDistanceBound.flat_2d_universal_sumDist_lower_bound](../mathematics/lean/EmergenceProofs/FlatSurfaceDistanceBound.lean#L176)
- [Emergence.FlatSurfaceDistanceBound.flat_2d_piecewise_cube_square_le](../mathematics/lean/EmergenceProofs/FlatSurfaceDistanceBound.lean#L203)
- [Emergence.FlatSurfaceDistanceBound.flat_2d_universal_sqrt_bound](../mathematics/lean/EmergenceProofs/FlatSurfaceDistanceBound.lean#L267)
- [Emergence.FlatSurfaceDistanceBound.flat_2d_concrete_size_bounds](../mathematics/lean/EmergenceProofs/FlatSurfaceDistanceBound.lean#L289)

### When plain curvature beats squared curvature

- [Emergence.L1RicciFunnelGap.unit_curvature_matching](../mathematics/lean/EmergenceProofs/L1RicciFunnelGap.lean#L39)
- [Emergence.L1RicciFunnelGap.strict_fractional_dominance](../mathematics/lean/EmergenceProofs/L1RicciFunnelGap.lean#L47)
- [Emergence.L1RicciFunnelGap.exact_shallow_amplification_4x](../mathematics/lean/EmergenceProofs/L1RicciFunnelGap.lean#L56)
- [Emergence.L1RicciFunnelGap.list_l1_dominates_l2_and_4x_defect_floor](../mathematics/lean/EmergenceProofs/L1RicciFunnelGap.lean#L68)
- [Emergence.L1RicciFunnelGap.l1_l2_ground_state_invariance](../mathematics/lean/EmergenceProofs/L1RicciFunnelGap.lean#L96)
- [Emergence.L1RicciFunnelGap.l1_flat_move_4x_gap_amplification](../mathematics/lean/EmergenceProofs/L1RicciFunnelGap.lean#L142)
- [Emergence.L1RicciFunnelGap.simultaneous_fluidity_and_shallow_suppression](../mathematics/lean/EmergenceProofs/L1RicciFunnelGap.lean#L160)
- [Emergence.L1RicciFunnelGap.concrete_exp086_operating_point](../mathematics/lean/EmergenceProofs/L1RicciFunnelGap.lean#L175)

### Can curvature prevent a sheet from breaking?

- [EmergenceProofs.Q4PinchOffNoGo.pure_quadratic_convex_identity](../mathematics/lean/EmergenceProofs/Q4PinchOffNoGo.lean#L32)
- [EmergenceProofs.Q4PinchOffNoGo.pure_quadratic_no_go_either_saddle_or_q4](../mathematics/lean/EmergenceProofs/Q4PinchOffNoGo.lean#L42)
- [EmergenceProofs.Q4PinchOffNoGo.flat_vacuum_unique_minimizer](../mathematics/lean/EmergenceProofs/Q4PinchOffNoGo.lean#L51)
- [EmergenceProofs.Q4PinchOffNoGo.dimer_vs_saddle_gap](../mathematics/lean/EmergenceProofs/Q4PinchOffNoGo.lean#L83)
- [EmergenceProofs.Q4PinchOffNoGo.q4_vs_dimer_gap](../mathematics/lean/EmergenceProofs/Q4PinchOffNoGo.lean#L90)
- [EmergenceProofs.Q4PinchOffNoGo.dimer_beats_both_in_window](../mathematics/lean/EmergenceProofs/Q4PinchOffNoGo.lean#L98)
- [EmergenceProofs.Q4PinchOffNoGo.stabilized_witness_exact](../mathematics/lean/EmergenceProofs/Q4PinchOffNoGo.lean#L112)

### How color imbalance forces degree defects

- [Emergence.BipartiteMagnetizationBound.bipartite_magnetization_defect_lower_bound](../mathematics/lean/EmergenceProofs/BipartiteMagnetizationBound.lean#L67)
- [Emergence.BipartiteMagnetizationBound.bipartite_non_deg4_vertex_count_bound](../mathematics/lean/EmergenceProofs/BipartiteMagnetizationBound.lean#L110)

### How particles change the cost of a link

- [Emergence.DiscreteEinsteinHilbert.kawasaki_energy_delta_exact](../mathematics/lean/EmergenceProofs/DiscreteEinsteinHilbert.lean#L23)
- [Emergence.DiscreteEinsteinHilbert.quadratic_completion_binding_identity](../mathematics/lean/EmergenceProofs/DiscreteEinsteinHilbert.lean#L32)
- [Emergence.DiscreteEinsteinHilbert.binary_sum_sq](../mathematics/lean/EmergenceProofs/DiscreteEinsteinHilbert.lean#L39)
- [Emergence.DiscreteEinsteinHilbert.quadratic_non_collapse_vertex_bound](../mathematics/lean/EmergenceProofs/DiscreteEinsteinHilbert.lean#L48)
- [EmergenceProofs.GHremdCancellation.g_hremd_swap_cancellation_exact](../mathematics/lean/EmergenceProofs/GHremdCancellation.lean#L59)
- [EmergenceProofs.GHremdCancellation.g_hremd_swap_detailed_balance_negation](../mathematics/lean/EmergenceProofs/GHremdCancellation.lean#L69)
- [EmergenceProofs.GHremdCancellation.g_hremd_swap_index_symmetry](../mathematics/lean/EmergenceProofs/GHremdCancellation.lean#L77)
- [EmergenceProofs.GHremdCancellation.g_hremd_null_arm_zero_exponent](../mathematics/lean/EmergenceProofs/GHremdCancellation.lean#L85)
- [EmergenceProofs.GHremdCancellation.g_hremd_flat_torus_zero_exponent](../mathematics/lean/EmergenceProofs/GHremdCancellation.lean#L93)
- [EmergenceProofs.GHremdCancellation.g_hremd_downhill_well_promotion](../mathematics/lean/EmergenceProofs/GHremdCancellation.lean#L103)

### What changes when the handle stays connected

- [EmergenceProofs.ConnectedQ4Handle.connected_q4_convex_identity_dimer](../mathematics/lean/EmergenceProofs/ConnectedQ4Handle.lean#L18)
- [EmergenceProofs.ConnectedQ4Handle.connected_q4_no_go_dimer](../mathematics/lean/EmergenceProofs/ConnectedQ4Handle.lean#L24)
- [EmergenceProofs.ConnectedQ4Handle.connected_q4_convex_identity_dimer_alt](../mathematics/lean/EmergenceProofs/ConnectedQ4Handle.lean#L31)
- [EmergenceProofs.ConnectedQ4Handle.connected_q4_no_go_dimer_alt](../mathematics/lean/EmergenceProofs/ConnectedQ4Handle.lean#L37)
- [EmergenceProofs.ConnectedQ4Handle.connected_handle_beats_disconnected_q4](../mathematics/lean/EmergenceProofs/ConnectedQ4Handle.lean#L44)
- [EmergenceProofs.ConnectedQ4Handle.connected_handle_vs_dimer_gap](../mathematics/lean/EmergenceProofs/ConnectedQ4Handle.lean#L50)
- [EmergenceProofs.ConnectedQ4Handle.connected_window_iff](../mathematics/lean/EmergenceProofs/ConnectedQ4Handle.lean#L56)
- [EmergenceProofs.ConnectedQ4Handle.paper_xiii_witness_violates_connected_handle](../mathematics/lean/EmergenceProofs/ConnectedQ4Handle.lean#L64)
- [EmergenceProofs.ConnectedQ4Handle.interior_connected_witness_exact](../mathematics/lean/EmergenceProofs/ConnectedQ4Handle.lean#L70)
- [EmergenceProofs.ConnectedQ4Handle.factorial_energy_separation](../mathematics/lean/EmergenceProofs/ConnectedQ4Handle.lean#L79)

### What exchanging two copies can change

- [Emergence.LambdaScaleHremdPumping.lambda_scale_hremd_curvature_cancellation](../mathematics/lean/EmergenceProofs/LambdaScaleHremdPumping.lean#L40)
- [Emergence.LambdaScaleHremdPumping.lambda_scale_ratio_invariant_vertex_bound](../mathematics/lean/EmergenceProofs/LambdaScaleHremdPumping.lean#L54)
- [Emergence.LambdaScaleHremdPumping.lambda_scale_unique_deg4_minimizer](../mathematics/lean/EmergenceProofs/LambdaScaleHremdPumping.lean#L64)
- [Emergence.LambdaScaleHremdPumping.lambda_scale_general_magnetization_gap](../mathematics/lean/EmergenceProofs/LambdaScaleHremdPumping.lean#L92)
- [Emergence.LambdaScaleHremdPumping.lambda_scale_asymmetric_downward_pumping](../mathematics/lean/EmergenceProofs/LambdaScaleHremdPumping.lean#L122)
- [Emergence.LambdaScaleHremdPumping.lambda_scale_thermal_defect_pumping_margin](../mathematics/lean/EmergenceProofs/LambdaScaleHremdPumping.lean#L180)
- [Emergence.LambdaScaleHremdPumping.frust_hremd_zero_bipartite_pumping_contrast](../mathematics/lean/EmergenceProofs/LambdaScaleHremdPumping.lean#L222)

### Why unequal colors can cost energy

- [Emergence.MagnetizationEnergyGap.twoWedgeExcess_factored](../mathematics/lean/EmergenceProofs/MagnetizationEnergyGap.lean#L40)
- [Emergence.MagnetizationEnergyGap.vertex_wedge_excess_lower_bound](../mathematics/lean/EmergenceProofs/MagnetizationEnergyGap.lean#L47)
- [Emergence.MagnetizationEnergyGap.sum_wedge_excess_ge_delta_sumAbsDiff](../mathematics/lean/EmergenceProofs/MagnetizationEnergyGap.lean#L84)
- [Emergence.MagnetizationEnergyGap.general_graph_magnetization_energy_gap](../mathematics/lean/EmergenceProofs/MagnetizationEnergyGap.lean#L104)
- [Emergence.MagnetizationEnergyGap.pt_swap_log_weight_delta_exact](../mathematics/lean/EmergenceProofs/MagnetizationEnergyGap.lean#L171)
- [Emergence.MagnetizationEnergyGap.hremd_swap_log_weight_delta_exact](../mathematics/lean/EmergenceProofs/MagnetizationEnergyGap.lean#L176)
- [Emergence.MagnetizationEnergyGap.frust_hremd_decomposition_and_swap](../mathematics/lean/EmergenceProofs/MagnetizationEnergyGap.lean#L191)

Update [the source table](evidence.psv) and run the dashboard builder to refresh both editions.
