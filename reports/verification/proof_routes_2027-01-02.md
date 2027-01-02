# Which written arguments still need a paper or a formal proof?

2 January 2027 · [Searchable index](../../mathematics/README.md) · [Publication ledger](paper_decisions.md)

This review uses the 36 main proof notes at 87cdda1. Twelve had neither a numbered paper linked to the argument nor a direct library proof. A related lemma, a draft and an independent computation are three different kinds of evidence. A proposed Lean target below has **not** been checked by Lean. The list records editorial recommendations, without allocating paper numbers, changing theorem credit or claiming priority.

Two candidates deserve individual manuscripts, five belong in three paired treatments including the later fixed-temperature proof, four are background and one is an existing draft. For unfinished items, check progress by 4 January. Carry forward any earlier due date. A new index entry is not a substantive advance on the proof.

## cubic_curvature_ground_states

**Paper.** Prepare a standalone treatment of the cubic tile bounds after a second check of the equality cases.
**Lean.** First formalize the incidence count, then the two sharp inequalities. Keep the cycle argument as a separate obligation.

[Note](../../mathematics/proofs/cubic_curvature_ground_states.md) · [Review](../negative_results/adversarial_review_session34.md). With assigned counts n1, n2, n3, the slack in 3N minus ten times the number of good edges is at least 11 n1 + 10 n2. A connected graph larger than ten excludes n3 and gives the stronger bound. Formalizing this inequality alone would miss why a triangle can be assigned only once and why a saturated group is isolated. Correct the attainment paragraph's “1 from triangles” to **3 per tile** as used in its sum. A connected ring of tiles still has a circular limit. The [earlier paper's abstract](https://arxiv.org/abs/2008.11779) restricts its rigorous limit claim to girth at least four. The tile contains triangles.

## unconstrained_flat_surface_fission_theorem

**Paper.** Prepare one paper on equilibrium fission conditional on the flat sector, after reconciling its counting conventions with the census.
**Lean.** Start with the finite coefficient recurrence, including the empty assembly, then check the lower-bound summand with integer factorials.

[Note](../../mathematics/proofs/unconstrained_flat_surface_fission_theorem.md) · [Review](../negative_results/adversarial_review_exp052.md). For connected weights a and assembly weights z, the exponential formula gives n z(n) = sum over k from 1 to n of k a(k) z(n−k), with z(0)=1. Audit the two sign assignments per connected bipartite component and which vertex labels have already been divided out. The [finite table](../../results/EXP-052/theorem18_egf_table.csv) cannot certify the asymptotic tail or the penalty argument. Neither equilibrium odds nor a conditional counting proof gives a mixing time. Keep this separate from suppression of the flat sector itself.

## zero_action_sheets_or_chains

**Paper.** Combine with the surface criterion below, conditional on a reproducible exhaustive-search certificate.
**Lean.** Check the link trichotomy and develop a small certificate checker for the complete-link branch before treating the global decomposition.

[Note](../../mathematics/proofs/zero_action_sheets_or_chains.md) · [Review](../negative_results/adversarial_review_session38.md). The action here allows three squares on an edge. On four vertices minimum degree two gives a cycle, a complete graph minus one edge or a complete graph. The claim that one complete link forces size 14 or 16 relies on [search](../../experiments/EXP-015/closure_search.py). Replay every allowed extension including fresh vertices, justify symmetry reduction and show no size cutoff was used. Keep the classification at N > 24. A proof covering only graphs with every link complete would not discharge this case.

## cn2_ricci_flat_surface_theorem

**Paper.** Use as the exact-two-square case of the classification paper. Retain the energy and coloring assumptions in the converse.
**Lean.** Encode the simple four-vertex link and show that degree two everywhere gives a cycle. Then prove that the local squares glue.

[Note](../../mathematics/proofs/cn2_ricci_flat_surface_theorem.md) · [Review](../negative_results/adversarial_review_exp036.md) · [Recheck](../../research/astra/A01/proof_reaudit_ff09fd3.md). The common-neighbor cap makes the link simple. Four edges alone would also allow a triangle with a pendant edge. Require degree two at each node. A graph admitting a proper coloring may still be supplied with the wrong spins. The arithmetic in [Paper III](../../mathematics/papers/manuscripts/paper_03_square_counting_and_gauss_bonnet.md) cannot replace either step.

## flat_torus_shape_law

**Paper.** Pair the local width obstruction with the nonmanifold example below as a comparison of what local data can determine.
**Lean.** Prove injectivity and edge reflection on a radius R ball under displacement greater than 2R + 1. Defer the measure limit.

[Note](../../mathematics/proofs/flat_torus_shape_law.md) · [Review](../negative_results/adversarial_review_session39.md). The extra unit rules out an unintended edge between boundary vertices. For the statistical part distinguish weight per lattice from total weight of its symmetry orbit. State why excluding inadmissible short periods has negligible limiting mass. The probability 0.848 concerns half the square root of the size. Half the maximal width gives about 0.696. Keep the torus law separate from averaged Klein-bottle counts. Equidistribution and the primitive-vector formula are imported results.

## ricci_flat_quantization_and_k23_nonmanifolds

**Paper.** Pair with the width note as a contrasting family outside the common-neighbor cap. Move transport algebra to an appendix.
**Lean.** Prove the integer residual bound for positive and negative degree deviations. Then verify the layer graph construction and the transport witnesses separately.

[Note](../../mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md) · [Recheck](../../research/astra/A01/proof_reaudit_ff09fd3.md). At variable degree strict positivity off zero needs 2λ > |J|. Equality only gives nonnegativity. Below it a five-regular bipartite competitor can win for small curvature cost. Fixed degree removes that term. The doubled cycle permits shared neighbors forbidden by the surface criterion. Flat curvature here cannot imply a sheet. The lower bound on magnetization-related defects in Paper XI is a different statement.

## flat_sheets_need_growing_beta

**Paper.** Combine the cube construction with the later fixed-temperature proof after checking the original counting sources.
**Lean.** Certify the finite factorial comparison and energy normalization conditional on an admissible matching count. Leave the probability estimate open.

[Note](../../mathematics/proofs/flat_sheets_need_growing_beta.md) · [Later proof](../../research/astra/valence/limit/PROOF.md) · [Review](../negative_results/adversarial_review_session105.md). For N = 8K the cube contribution contains (4K)! divided by K! times the symmetry factor 48 to power K in the denominator. The leading log term is 3K log K against cost 4βK. Bounded expected forbidden events alone do not ensure a positive probability of none. Supply a joint limit or a direct avoidance bound and justify connectivity. Read the original counting papers identified in the [decision log](paper_decisions.md) before submission. The sphere comparison remains conditional.

## ccm_hastings_and_flat_ricci

**Paper.** Keep as background for reversible samplers. Cite the corrected odds when introducing a new move.
**Lean.** Defer a separate module. A useful reusable target is two-state flux equality with unequal proposals, including zero reverse probability.

[Note](../../mathematics/proofs/ccm_hastings_and_flat_ricci.md) · [Recheck](../../research/astra/A01/proof_reaudit_ff09fd3.md). With positive temperature and both rates positive, omitting the correction changes target odds r to r/h where h is reverse over forward proposal probability. A product around a cycle depends on the proposal convention. Do not infer the same bias for every direction policy. The local curvature examples are distinct from the balance identity.

## cn2_hypercube_fragmentation

**Paper.** Keep the component bound as attributed background. Reconsider only the explicit model-specific weight comparison.
**Lean.** Reuse the three counting statements in Paper III. The missing work is deriving the shell hypotheses and checking the two graph completions.

[Note](../../mathematics/proofs/cn2_hypercube_fragmentation.md) · [Review](../negative_results/adversarial_review_exp026.md). A connected (0,2)-graph of valency four has at most sixteen vertices, with equality only at the cube, as recalled in [(0,2)-Graphs and Root Systems](https://doi.org/10.1155/2013/140537). Prove the reduction from the triangle-free saturated model first. The [library arithmetic](../../mathematics/lean/EmergenceProofs/LocalityAndSquareBounds.lean) alone cannot identify the 14-vertex graph or compare spin sums. The unrestricted clique and biclique examples violate this cap.

## coevolving_spin_graph_fragmentation

**Paper.** Cite the existing extremal Ising result. Keep the expansion as a worked example with the finite experiments.
**Lean.** Defer formalizing the general partition-function theorem. If reused, check only the cycle coefficients with divisibility conditions explicit.

[Note](../../mathematics/proofs/coevolving_spin_graph_fragmentation.md) · [Review](../negative_results/adversarial_review_exp024.md). The [abstract of Sah, Sawhney, Stoner and Zhao](https://arxiv.org/abs/1809.09462) already reports the clique and complete bipartite extremizers for the two spin regimes. Check equality cases separately before attributing uniqueness. Raising positive weights to an integer power preserves their order. A highest-weight individual graph need not dominate the total mass of a labeled ensemble.

## saturation_capacity_and_dimension_obstruction

**Paper.** Keep as a teaching note on why a local cap gives little information about dimension.
**Lean.** Defer the spectral argument. If needed, prove the strict positive-share bound with more than K candidates at every vertex.

[Note](../../mathematics/proofs/saturation_capacity_and_dimension_obstruction.md) · [Review](../negative_results/adversarial_review_session33.md). K saturated shares already spend the entire budget. The trailing sentence of Proposition 1 also needs the candidate hypothesis on every vertex. Equal drives on a triangle with K = 2 violate the unconditional claim. The Hilbert-space argument uses stationary pair weights. The extension to normed spaces imports [Naor's theorem](https://arxiv.org/abs/1905.01280). A non-growing obstruction index cannot certify low dimension.

## links_or_cells

**Paper.** Published as [Paper XVI](../../mathematics/papers/paper_16_moving_links_and_fixed_cells.pdf) on 2 January after two rounds of review.
**Lean.** Begin with the simultaneous signed matching update and inverse. Treat the passenger construction and bounded-range separation as independent later targets.

[Note](../../mathematics/proofs/links_or_cells.md) · [Manuscript review](../negative_results/adversarial_review_paper15.md). A finite simulator tests contact and reversal. It cannot certify the universal quantifiers in a simulation obstruction. Fix the representation of walker slots, insertion and readout before translating the infinite-family statement. A manuscript revision does not automatically repair the original proof note.
