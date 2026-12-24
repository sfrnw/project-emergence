# Session 33 skeptical review of EXP-008v

**Role 6 verdicts** under the [registered protocol](../../experiments/EXP-008v/SPECIFICATION.md). H057a [OBSERVED], 12/12 connected and 12/12 fragmented. H057b [OBSERVED], 6/6 and 4/4. H057c [OBSERVED], 12/12. H057d [REFUTED] as registered. Condition (i) holds in 22/22 runs (ratios 0.956 to 0.979), but the index ratio is 0.8308 against 0.85. **LOCALITY stays at 2/4. Promotion vetoed.**

**Replay.** Separate code reproduced C, R and degree for all 52 runs and the index for the 28 connected ones. Specification, runner and amendment precede the data. The amendment is legitimate, since the original engine reproduces A0 and E3 within 1e-15. The aborted launch left no record.

**What the H057d failure means.** It does not indicate finite dimension. The index falls from 0.671 (N=64) to 0.600 and 0.558, towards its rewired null (0.532, 0.519, 0.545). Index over null falls from 1.25 to 1.03. Mean degree falls from 4.00 to 3.65. Random graphs with the same degrees and no triangles or squares miss 0.85 in 36% of draws. The index shows no growth, so Proposition 4 excludes nothing here.

**Defects**

- Arm F is not a symmetric start. Its weights tie, and [line 41](../../experiments/EXP-008m/run_exp008m.py#L41) breaks ties by a random priority permutation that the specification never mentions. Its mutual top-six graph contains 88% to 98% of final edges. On three seeds, new sampling noise keeps Jaccard overlap at 0.81 and a new permutation leaves 0.04, the chance level.
- Proposition 2 is false as stated. It needs more than K candidates per vertex. Equal drives on a triangle with K=2, or on four vertices with K=3, put every edge at the cap. All arms meet the missing condition. Propositions 1, 3 and 4 are sound [DERIVED], the last given Naor's theorem.
- Pilot outputs are not archived, so the thresholds cannot be traced.

**Exploratory, not registered**

- With tied weights and no tie-break, sampling noise alone gives C of 0.81 to 0.89 and passes 0/6. Arm A with the same first step passes 4/4.
- In arm A 83% to 91% of final edges were in the initial mutual top-six graph.
- Replacing measured information by a function of the pair's own weight passes 12/12, 6/6 and 4/4. Overlap with arm A is 0.82, about the same as redrawing the noise (0.80). Constant information passes 12/12 at N=64 but 0/6 and 0/4 at larger sizes.
- Without curvature, measured information does produce the cliques of arm E.
- Maximum degree is six in every connected run and equals the hard-coded neighbor count for counts three to six. For eight to twelve, median mean degree is 4.3 to 4.5, so the count is not the only source of sparsity.
- Random greedy pairing with matched degrees meets the C and degree conditions in every draw at all sizes. Median distances are within 5% of the backbone.

**What this does not show.** The result is a frozen sparse random-like graph grown from injected random ranks. It shows no locality, metric, dimension or space. Whether the rule connects a truly symmetric start under other parameters is [UNKNOWN].

**Wording to avoid.** "Self-organized space", "emergent locality", "from symmetric couplings", "information builds the backbone", "sampling noise alone breaks the symmetry", "proved not finite-dimensional", and "H057d nearly passed".
