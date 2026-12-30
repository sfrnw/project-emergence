# Does the lower cold peak survive on larger even tori?

30 December 2026. Follow-up to the [all-neighbor study](../star/REPORT.md) at e293a01, frozen before any code or energy evaluation for side lengths other than six. Keep every definition of the [star protocol](../star/SPECIFICATION.md) and replace the 6 by 6 grid by the periodic L by L checkerboard with L even. Label sites by (x,y) modulo L. Site 0 = (0,0) may take either sign and any nonempty set of other sites as neighbors. The rest of the grid and all other signs stay fixed. The 56 starts have positive sign at 0 and three of the eight sites at grid distance two. The target is the balanced torus.

**Claim to challenge.** The minimum full peak stays at 751/10 for every even L from eight onward, and the wedge and spin peak stays at 72.

**Reason to doubt it, recorded in advance.** With half of the mass at the site, the curvature of an edge depends only on the two degrees and on cycles of length at most five through that edge. At L = 6 the best reversal joined (0,1) and (3,1), which are linked by two different straight paths of length three because three is half of six. From L = 8 onward only one such path has length three. This suggests a periodic effect at side six. No value for L = 8 has been computed.

## Tests

* **Screen.** Recheck that the count of retained positive, new positive and negative neighbors gives the same endpoint bound for every L, and that all reversals with wedge and spin level below 76 have one retained positive and one negative neighbor.
* **Finite tables.** Evaluate the full energy exactly for all 4(L²/2 − 1) such pairs at L = 8, 10 and 12, with L = 6 as a positive control that must reproduce the archived ten-class table.
* **All even L.** Decide whether the table of distinct classes is the same from L = 8 onward. A claim for all L requires a proof that far negative neighbors share one value and that near ones are independent of L. Agreement of three sizes is insufficient.
* **Attainment.** If the least pair value is below 76, give explicit legal paths with that peak for all 56 starts at each tested size, and prove that the same coordinates work for all larger L. If the least value is 76 or more, extend the screen before drawing a conclusion.

The claim fails if any tested size has a different minimum peak. Report which pairs attain the minimum. Verify each pair and each path state with two transport implementations and reversed numbering. Include negative controls, automated tests and skeptical review. No statement about changes elsewhere in the graph, entropy, rates or spontaneous formation. Budget five minutes per verifier and 5 MB archived.
