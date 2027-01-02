# Proof decisions and daily paper digest

[Match a result to its paper and Lean statements](../../mathematics/README.md)

This is a live index of [proof notes](../../mathematics/proofs/). A row records an editorial route. Related papers may cover only part of a note. The [paper catalog](../../mathematics/papers/README.md) defines the published scope. The [Lean inventory](../../mathematics/lean/README.md) includes additional material.

## Daily digest, 2 January 2027

The [review of twelve remaining proof notes](proof_routes_2027-01-02.md) gives separate paper and Lean decisions for each. Pursue the cubic tile bounds and equilibrium fission individually. Combine five notes with related results, retain four as background and review the moving-links draft separately. No new proof credit. Check remaining blockers by 4 January. These decisions update the January 1 inventory below.

The [moving-link review](../negative_results/adversarial_review_paper15.md) calls for revision before publication. [EXP-084](../daily/2027-01-02_exp084_technical.md) remains a numerical development study. Keep the elementary observation about lost square support with its data. Neither adds a paper or a certified theorem.

The collection covers **108 statements in 15 published papers** following the addition of [Paper XV](../../mathematics/papers/paper_15_connected_q4_handle_and_crossed_stabilization.pdf) (`ConnectedQ4Handle.lean`, 10 statements certified after independent review [adversarial_review_exp062f.md](../negative_results/adversarial_review_exp062f.md) and required prose revisions). The Lean 4 library now covers **142 audited statements across 24 modules**, and the project stays at **29 credited theorems**. Outside the 15-paper collection sit the 4 classical tied-shape statements (`ShapeCounting.lean`), the 7 local-barrier arithmetic identities (`FlatSheetLocalBarrier.lean`), the 8 discrete packing/rearrangement identities (`FlatSurfaceDistanceBound.lean`), the 7 synaptic-inertia perturbation bounds (`SynapticInertiaFlatBarrier.lean`, deferred after [adversarial_review_exp066d.md](../negative_results/adversarial_review_exp066d.md)), and the 8 L1 curvature-funnel algebraic lemmas (`L1RicciFunnelGap.lean`, deferred after [adversarial_review_exp086.md](../negative_results/adversarial_review_exp086.md)).

### Previous digest (1 January 2027)

At journal entry 101 the collection covers 80 statements in 13 papers. The library covers 102 in 19 modules. The project counts 28 certified results. These are three different units. The [review of four additional modules](../negative_results/adversarial_review_lean_travelers.md) adds two results, with the other two modules documenting classical arguments. Later the same day the draft on travelers became [paper XIV](../../mathematics/papers/paper_14_travelers_of_reversible_counting_rules.pdf). The collection now covers 98 statements in 14 papers. The remaining four statements belong to the classical note on tied shapes.

This initial inventory records editorial decisions on 1 January, without assigning retrospective decision dates. Several older notes have waited more than 48 hours. The review below records their blockers and next steps. Revisit unresolved items in the next daily digest and review each at 48 hours since the last substantive action, at the latest on 3 January for this batch. Keep earlier dates when copying open items forward. Include new proofs in reports and research directories even before a standalone note exists.

| Proof note | Decision on 1 January | Scope or next action |
| --- | --- | --- |
| [Symmetric metric](../../mathematics/proofs/symmetric_binary_correlation_metric_theorem.md) | I | Keep the quotient and symmetry assumptions. |
| [Pure edge rules](../../mathematics/proofs/pure_edge_confluent_nogo_theorem.md) | II | Only the stated substitution class. |
| [Square counts](../../mathematics/proofs/bits_count_squares.md) | III | Keep the counting identity with its degree constraint. |
| [Closed surfaces](../../mathematics/proofs/bits_make_closed_surfaces.md) | III | Retain the hypotheses for the surface interpretation. |
| [Gas invariants](../../mathematics/proofs/margolus_gas_line_invariants.md) | IV | Keep the block rule explicit. |
| [Wedge quantization](../../mathematics/proofs/dimension_free_wedge_ricci_quantization_theorem.md) | V | Keep the finite wedge scope. |
| [Strict locality](../../mathematics/proofs/strictly_local_topological_conservation_theorem.md) | VI | Preserve the component obstruction. |
| [Surface reversibility](../../mathematics/proofs/coordinate_free_emergent_surface_reversibility_theorem.md) | VII | Specify valid flat inputs. |
| [All-to-all locality](../../mathematics/proofs/all_to_all_emergent_locality_theorem.md) | VIII | Separate observed emergence from the proved bound. |
| [Continuous plaquettes](../../mathematics/proofs/continuous_plaquette_locality_theorem.md) | IX | Keep the exact energy assumptions. |
| [Backreaction](../../mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md) | X | Keep the model-specific coupling. |
| [Magnetization gap](../../mathematics/proofs/universal_magnetization_gap_pt_theorem.md) | XI | Retain the gap hypotheses. |
| [Exchange](../../mathematics/proofs/lambda_scale_hremd_pumping_theorem.md) | XII | Restrict to checked exchange identities. |
| [Pinch-off](../../mathematics/proofs/q4_pinchoff_nogo_and_positive_curvature_stabilization.md) | XIII | Only three configurations. See [review](q4_review.md). |
| [Travelers](../../mathematics/proofs/no_travelers_under_neighbor_counts.md) | XIV | Keep finite support and the one-dimensional exception. |
| [Dominoes](../../mathematics/proofs/domino_runs_on_square_surfaces.md) | XIV | Preserve the local square conditions. |
| [Head-on lines](../../mathematics/proofs/head_on_lines_rewind.md) | XIV, section 6 | Finite check, no Lean proof. Nothing is claimed about crashes whose ends do not fit. |
| [Reversal](../../mathematics/proofs/when_history_runs_backward.md) | XIV, section 5 | Classical. Cited as such. |
| [Tied shapes](../../mathematics/proofs/tied_shapes_weigh_inverse_symmetry.md) | Background | Classical. Distinguish equilibrium from first closure. |
| [Local wedge dynamics](../../mathematics/proofs/barrier_free_wedge_local_dynamics_theorem.md) | Defer | Compare admissible moves with VI before proposing an extension. |
| [Hastings correction](../../mathematics/proofs/ccm_hastings_and_flat_ricci.md) | Defer | Separate standard balance from the curvature claim. |
| [Hypercube fragmentation](../../mathematics/proofs/cn2_hypercube_fragmentation.md) | Defer | Compare the certificate with the fission result below. |
| [Flat surfaces](../../mathematics/proofs/cn2_ricci_flat_surface_theorem.md) | Defer | Check surface hypotheses against the nonmanifold cases. |
| [Spin fragmentation](../../mathematics/proofs/coevolving_spin_graph_fragmentation.md) | Defer | Identify the role of the spin constraint before combining results. |
| [Cubic ground states](../../mathematics/proofs/cubic_curvature_ground_states.md) | Defer | Check the degree-three boundary separately. |
| [Growing inverse temperature](../../mathematics/proofs/flat_sheets_need_growing_beta.md) | Defer | Separate the necessary bound from equilibrium simulations. |
| [Torus shapes](../../mathematics/proofs/flat_torus_shape_law.md) | Defer | Check overlap with classification literature and the restriction to tori. |
| [Nonmanifolds](../../mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md) | Defer | Check the obstruction against the hypotheses of III. |
| [Capacity](../../mathematics/proofs/saturation_capacity_and_dimension_obstruction.md) | Defer | Verify which dimensions and local constraints are excluded. |
| [Fission](../../mathematics/proofs/unconstrained_flat_surface_fission_theorem.md) | Defer | Compare connected and unrestricted cases. |
| [Sheets or chains](../../mathematics/proofs/zero_action_sheets_or_chains.md) | Defer | Compare assumptions with the closed-surface note. |
| [Flat-sheet local barriers](../../mathematics/proofs/flat_sheet_local_barrier_theorem.md) | Defer (2 January) | Elementary arithmetic corollary of V/VI (`FlatSheetLocalBarrier.lean`, 7 statements); independent review declined standalone paper and kept credited theorems at 28. |
| [Connected hypercube handles](../../mathematics/proofs/connected_q4_handle_obstruction_theorem.md) | XV (2 January) | Connected-sector $Q_4$-handle obstruction, tighter window $\gamma < Bt < \frac{2}{3}\gamma + 2\alpha_+$, and additive separation (`ConnectedQ4Handle.lean`, 10 statements; primal-dual graph checks separate). Certified after review revisions; raises credited theorems to 29. |
| [Links or cells](../../mathematics/proofs/links_or_cells.md) | Revise, 2 January | [Study review](../negative_results/adversarial_review_exp080.md) and [draft review](../negative_results/adversarial_review_paper15.md). Tighten the local ring and strip hypotheses, define the simultaneous signs, correct the induction at contact and specify uniform locality before resubmitting the [draft](../../mathematics/papers/drafts/moving_links_and_fixed_cells.md). |
| [Universal flat-2D distance floor](../../mathematics/proofs/flat_surface_universal_distance_bound.md) | Defer (2 January) | Elementary discrete packing/rearrangement corollary (`FlatSurfaceDistanceBound.lean`, 8 statements; 1-Lipschitz covering map `[DERIVED]` in prose). [Independent review](../negative_results/adversarial_review_exp085.md) recorded all 8 statements in the Lean inventory (`127` across `22` modules) and kept credited theorems at 29. |
| [Synaptic-inertia flat-sheet stability ceiling](../../mathematics/proofs/synaptic_inertia_flat_barrier_theorem.md) | Defer (2 January) | Elementary linear-perturbation corollary extending `FlatSheetLocalBarrier.lean` (`SynapticInertiaFlatBarrier.lean`, 7 statements; graph incidence & 8-edge twist `[DERIVED]` in prose). [Independent review](../negative_results/adversarial_review_exp066d.md) recorded all 7 statements in the Lean inventory (`134` across `23` modules) and kept credited theorems at 29. |
| [L1 curvature funnel gap](../../mathematics/proofs/l1_ricci_funnel_gap_theorem.md) | Defer (2 January) | Elementary integer/list algebraic and operating-point design lemma module (`L1RicciFunnelGap.lean`, 8 statements; mixed degree-3/4 `L3`-deletion `16/3×` `[DERIVED]` / HiGHS LP verified in prose). [Independent review](../negative_results/adversarial_review_exp086.md) recorded all 8 statements in the Lean inventory (`142` across `24` modules) and kept credited theorems at 29. |

## Other proof candidates at handoff

- 2 January 2027 · [No perfect sheet at a fixed temperature](../../research/astra/valence/limit/PROOF.md). **Defer.** The [independent review](../negative_results/adversarial_review_session105.md) accepted the proof. The mechanism is due to Chen and Plotkin, and the note adapts it. Next step: combine it with [growing inverse temperature](../../mathematics/proofs/flat_sheets_need_growing_beta.md) and the measured balance temperatures in one short paper, or leave both as background. Blocker: the original papers of O'Neil and of Norine and colleagues must be read in full first. No Lean proof. Review by 4 January.
- [EXP-083](../daily/2027-01-01_exp083_technical.md) supplies a numerical counterexample on periodic grids and a power study. Keep the example with the measurements. The grid spectrum is classical. No new proof or manuscript is claimed.
- [Handle reading](../../research/astra/valence/handles/PROOF.md) stays a working note pending review of the exceptions to the rim argument.
- [Walker obstruction](../daily/2027-01-01_exp078_technical.md) stays with the study until separately reviewed as a mathematical result.
- [Stationary passages](../daily/2027-01-01_exp079_technical.md) supply background for a failed prediction. Keep the distinction between stationary and fresh starts.
