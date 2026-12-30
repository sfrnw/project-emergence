# Can changes elsewhere lower the cold reversal peak?

30 December 2026. Follow-up to the [side-length study](../grids/REPORT.md) at 7fe7607, frozen before any energy evaluation outside the fixed core. Keep the cold energies W and H = W + 10K + 2C on 64 vertices with the signs of the 8 by 8 checkerboard and site 0 as the site to be reversed. Edges anywhere may now change.

**What is already settled.** In units of W the [single-flip bound](../flip/PROOF.md) is 72 for every connected graph, and its equality case requires a reversal site of degree two with one neighbor of each sign, no other equal-sign edge, positive degrees 3 or 4, negative degrees 4 or 5 and exactly four degree deviations away from the site. W is even and its next possible reversal value has to be determined from the same count.

**Claim to challenge.** No reversal state reached from the ten pair classes of the side-eight torus by rearrangements that keep the equality conditions has H below 13559/180.

**Search.** From one representative of each of the ten classes, consider every slide (move one end of an edge to another site of the same sign) and every exchange of the ends of two edges that keeps the equality conditions and connectivity. Evaluate all of them exactly for the best class and all slides for the others. Then repeat from the best state found, always taking the best improvement, for at most six steps or five minutes. This is a search, so failure to improve proves nothing beyond the listed neighborhoods.

**If a lower state is found.** It refutes the claim as stated. It lowers the peak of a path only if legal two- or three-edge-supported toggles connect it to a prescribed start and to the torus with H below 13559/180 throughout. Report the state alone if such a path is not established. Verify every reported state with both transport methods and reversed numbering, include a control that breaks an equality condition, and obtain skeptical review. No claims about rates or entropy.
