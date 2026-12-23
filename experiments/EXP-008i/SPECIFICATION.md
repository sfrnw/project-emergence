# EXP-008i | H034 | Fresh validation of a fixed edge budget

23 December 2026 · Session 10 · RQ02, RQ03, RQ15

## Question

The Session 9 reviewer selected the strongest 3N links after seeing EXP-008g. Does near-total coverage at this budget repeat on new trajectories with constant Fiedler feedback? Is it informative about retained weight, stable links and predictive power? The rule imposes a global prior and extraction imposes a density ceiling. The tests cannot establish emergent space.

## Design locked before new simulations

Reuse the EXP-008g update at capacity .85 with constant Fiedler gain .25 or no feedback. Use sizes 36, 64, 100, six fresh streams (indices 0–5) each, 120 epochs. No size 144 in this confirmation. Archive epochs 40, 80 and 120. Use paired random numbers across arms only. Generate distinct uint32 seeds with SeedSequence([810, N, index, slot]) for initialization (0), training (1 through 120), and evaluation (121). Check uniqueness before running. Test streams do not overlap the previous small numeric seed range.

Choose the largest descending prefix of strictly positive undirected weights containing at most 3N edges, with complete tie groups rounded to 1e-12 as in EXP-008h. No forced spanning edges, no splitting ties. Record degree, retained mass, connected fraction and maximum original row-budget residual. For empty selections, coverage is 1/N. Snapshot 40 is descriptive.

* H034a replicates the coverage observation if at least five of six constant-arm seeds at EACH size have largest component fraction >= .98 AND maximum absolute original row error <= .0085 at BOTH late checkpoints. H0a is failure of this conjunction. Record exact full coverage separately, plus the same metrics for the ablation.
* H034b tests a stronger interpretation. In the SAME five or more seeds per size also require retained mass >= .90 at both late checkpoints, edge Jaccard >= .50 between 80 and 120, and final held-out four-neighbor predictive gain >= .015 bits over random neighbors using EXP-008g on the full model. H0b is failure at any size. This score measures prediction from the strongest four neighbors on the full process. It cannot certify prediction by the extracted graph.
* Discrimination check, descriptive only. Rewire each late binary graph five times with 10E accepted NetworkX double-edge swaps per replicate, maximum 200E attempts, fresh seed slots 2000 + 10*epoch + replicate. Verify degree sequences. Report LCC and clustering paired differences against these nulls. No assumption of exact uniformity or inference from repeated rewires. Fixed four-regular random graphs (slot 500) and square tori give positive coverage controls. Disjoint cliques and uniform complete graphs provide negative controls of extraction. Use six-seed ranges and exact counts. No pooled significance claims.
* Budget one process, one BLAS thread, 36 trajectories, 30 min, 100 MB. Preserve intermediate matrices, raw observations and provenance. Run pytest and an independent within-session adversarial review before interpretation.
