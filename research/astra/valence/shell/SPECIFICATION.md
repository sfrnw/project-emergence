# Counting all unequal-degree links at a reversal

31 December 2026. Follow-up to [the first bound](../curvature/PROOF.md). Same graphs, reversal, costs and signs. The last review suggested 72.05. This test asks for **H at least 72.25**, ten times the first correction.

Power before freeze. A deterministic covering argument replaces a statistical test. All cases outside W = 72 and C = 0 are already settled for this threshold. For nonadjacent p and q, the two open neighbor sets away from v have at most 3 and 4 members. The largest cross-incidence matrix therefore needs at most 4096 binary masks before filtering. The four degree exceptions have finitely many places within these sets or outside. Complete enumeration detects any subthreshold value of the specified relaxation, conditional on correct coverage. A low relaxed value by itself is not a graph counterexample.

Bound the curvature cost on the two links at v, all links from p and q, and all links joining the two sets. Allow missing square counts to vary independently within necessary bounds, using the capacity constraints of the matching of square shortcuts. Include the remaining links at degree exceptions, with shared links charged at most once. Treat adjacent p,q separately. Record the minimum certified by the relaxation, including failure if below target. Do not tune the threshold. Give a proof for all orders or explicitly restrict the conclusion to a finite computation.

Compare enumeration and cost calculations by independent implementations, including a direct transport check on local cases and comparison with the archived 64-site example. Require skeptical review. No new stage, exact-minimum, dynamics or sharpness claim.
