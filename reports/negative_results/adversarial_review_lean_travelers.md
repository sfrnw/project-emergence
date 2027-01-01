# Independent review of four Lean modules | Travelers, dominoes, reversal and tied shapes

1 January 2027 · 2 theorems certified · 22 statements added to the Lean library · no stage credit

**Decision.** No mathematical error and no vacuous statement was found. The theorems on [travelers](../../mathematics/proofs/no_travelers_under_neighbor_counts.md) and [dominoes](../../mathematics/proofs/domino_runs_on_square_surfaces.md) count as certified results of the project, which now has 28. The modules on [reversal](../../mathematics/proofs/when_history_runs_backward.md) and [tied shapes](../../mathematics/proofs/tied_shapes_weigh_inverse_symmetry.md) are correct and classical, so they do not raise that number.

## Checks by the reviewer

* A fresh build passed, and a separate program replayed the four modules. All 130 named theorems use only the standard axioms `propext`, `Classical.choice` and `Quot.sound`. There is no `sorry`, `admit` or `native_decide`.
* The main theorems were applied to concrete examples in Lean, among them an archived sheet of 100 dots from EXP-075, a traveler table with a given pattern, a history with exactly one mirror, and labelled graphs on three vertices under a chain with unequal weights.
* On the 96 networks of EXP-075 all 39 closed sheets satisfy the hypotheses of the domino theorem. All 57 open networks fail them, although all are bipartite. All 15,776 dominoes ran for the 60 ticks tested.
* Random starts over all 512 tables gave no exception to the traveler theorem, including returns up to rotation and reflection. Every example of failure in the notes reproduces.

## Changes made after the review

* The proof about falling sides now says that finite nonempty states stay finite and nonempty. The Lean proof already contained this.
* The ring test is no longer called the surface test of the project. The surface test also demands connectedness and excludes triangles. A torus of 3 by 8 dots passes the first and fails the second.
* The comments on tied shapes state which hypotheses are used. A list without repetition is needed to read the total as a probability.
* The draft paper says that the domino on the grid is not claimed as new.

## Novelty

The cited papers by Eppstein and Vlasov match their descriptions. The book chapter by Lamb and Roberts was not accessible to the reviewer. A short search found no earlier version of the traveler theorem. The wording stays at "we did not find".
