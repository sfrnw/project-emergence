# Moving Links and Fixed Cells | Independent mathematical review

## 2 January 2027 · Second check of the rewritten draft

**Ready after two local wording corrections.** Checked manuscript blob `f35b98968568c29afbcf5a2a46d1c6fa2176629f`. No new simulation or change to a theorem is needed.

1. After Theorem 2 replace “and opens the strip again” with “and undoes the uniform shift of the partners”. The unqualified reopening still fails on the very 3 by 7 example in the next paragraph. After the third exchange the partner order is 0, 2, 1. Every consecutive pair is adjacent. Define an open square here by nonadjacency of consecutive partners.
2. In Theorem 4 replace the sentence ending “only at the column X_(j+1), behind the builder”. The passenger exchanges a port at that column, but the other end of the altered link may be the west port at the builder's current departure vertex one column farther east. Its eastward flight and vertical ports are unaffected. Say “The passenger may change the link behind the builder, even at its trailing port, but never its forward link or a vertical port.” The two-step description concerns the crossing and departure. The preceding arrival in the top row also touches the strip, without affecting the builder.

The recommendations below apply to earlier versions.

**Decision. Revise before publication.** The obstruction using builders and a passenger works. The bounded-link simulation and the obstruction for a local state representation also work under explicit uniform quantifiers. The port permutation in Theorem 2 is correct. The proposed test for square surfaces and the unqualified geometric conclusions following Theorem 2 are false. The simultaneous sign rule needs an unambiguous definition before Lemma 1 can be certified. No priority claim or stage credit is warranted.

## Recheck of the 2 January revision

The [revised draft](https://github.com/sfrnw/project-emergence/blob/d638e019cf760fbbf9d2fc6102a32ac0322f0e68/mathematics/papers/drafts/moving_links_and_fixed_cells.md) at d638e01 contains the corrections made in 2b12e84 at 05:41 UTC. The review concerns *Moving Links and Fixed Cells*. The review filename was requested before the separate paper on curvature took number XV.

1. **Theorem 2.** The new endpoint counts work for an embedded strip with an induced partner cycle of length at least five. Insert these conditions before the count. The current hypotheses also admit the ordinary 3 by 7 torus. All 21 local rings pass the strengthened test. At k=1=L−2 the partner order is 1,0,2. All three consecutive pairs are adjacent in reverse order. Zero squares are open by the draft's adjacency criterion, although the revised text says two. The [checker](../verification/paper15_check.py) verifies this case and every step on ordinary cylinders closed periodically in both directions for L=5 through 24. The 48-vertex ring and 36-vertex skew examples below still apply. In the abstract replace the claim about every passage with a shift of the designated strip after L−1 exchanges.
2. **Theorem 3.** Accept the added bound of eight for a set of distinct initial slots. Cite the permutation of walker slots at a fixed matching directly. A bijection of whole configurations alone would not prove it. In the added generalization require a common finite alphabet, uniformly bounded neighborhood records and radius, and bounded degree of the fixed graph. The original coloring and dependency clarification below supplies the missing argument for the concrete rule.
3. **Finite systems.** Accept the added exact-imitation qualification. The diameter gives a universal upper bound with adequate encoding. Delete any suggestion of a finite lower bound without a specified family and uniform locality assumptions.
4. **Unchanged issues.** The sign update, the interruption of the carried link at contact, and the encoding and readout assumptions still need the changes below. The abstract should explicitly say that insertion and readout are uniformly local. Replace “links which travel cannot” by the impossibility of reproducing all initial walker sets on this grid with these locality conditions. A single long link need not transmit a detectable difference.

The original review below concerns [d572d6c](https://github.com/sfrnw/project-emergence/blob/d572d6c6967cb8f09c7ed4b9d487eee305716394/mathematics/papers/drafts/moving_links_and_fixed_cells.md). The [separate simulator](../verification/paper15_check.py) imports no implementation of the rule. The checks below are mathematical arguments and finite tests, without formal verification.

## 1. Domain and Lemma 1

**Replace the neighborhood test.** At every vertex require that the graph on its four neighbors, joining pairs with exactly one further common neighbor, *is a four-cycle*. Require that opposite pairs have no further common neighbor. Merely specifying four pairs of the first kind and two of the second fails.

Take the Cartesian product of the truncated octahedron graph with a two-vertex edge. Construct the first factor on permutations of four letters by the three adjacent swaps. At each vertex the two outer swaps commute and give one square. The extra product direction commutes with all three swaps. No other pairs give squares. The six common-neighbor counts are 1, 1, 2, 2, 2, 2 at all 48 vertices, but the four-pair graph has degrees 1, 2, 2, 3. The two purported opposite pairs share a neighbor. No cyclic port ordering realizes them.

With a four-cycle, an edge belongs to two local squares. Their continuations at its other endpoint are distinct, since otherwise the same neighbor pair there would have two further common neighbors. These continuations are the adjacent ports in the other ring, so the sign convention is symmetric. Under a reflection of the frame at v, flip the hand at v and multiply every incident sign by the orientation change at each end. Rotations preserve the hand. This is the precise sense in which a change of frames only changes coordinates.

**Use port incidences, not distinct neighbors.** A fixed-point-free matching permits loops through two different ports of one vertex and parallel links. Replace “preserves ... the four links at every vertex” by “preserves the matching of all ports, four incidences per vertex and the number of walkers”. Individual links change. Simplicity is not invariant.

**Make the simultaneous update explicit.** For each step, let P exchange the two selected ports of every free walker and fix all others. Let f equal the crossed sign on both exchanged ports of that walker and +1 elsewhere. For each old edge with ends p,q and sign e, give the new edge with ends Pp,Pq sign

$$e' = e f(p) f(q).$$

This also handles an edge between the two exchanged ports, since the two equal factors cancel. Two free walkers can touch opposite ends of one side edge. For example, two walkers move east on adjacent rows with their old hand sides pointing toward each other. Choose their crossed signs +1 and −1, with the old vertical side edge positive. Both departure-side ports are exchanged. Reading both sign assignments from the old state would give conflicting signs at the two new ends. The product gives −1. Equivalently perform the signed swaps in any order, reading intermediate signs.

No exchanged port belongs to any traversed edge. Indeed a different traveler sharing either endpoint would disqualify the swap. From the output port b and hand g recover the departure port as the current partner of opp(b), and the old hand as g times the sign there. This recovers every flight, hence the identical free set, P and f. Apply the same signed swaps to undo them. This proves reversibility even when side edges join different swaps.

## 2. Theorem 2 and the slip

Keep the permutation claim, explicitly for one walker with the specified distinct line vertices. The longitudinal ports are never exchanged. The selected side ports stay fixed as names and none of their initial partners is moved by the permutations. The displayed product gives exactly the claimed cycle. If signed geometry matters, let e_i denote the initial side signs and c_i the crossed signs going from i to i+1. The new side sign at i below k is c_i e_{i+1}, and at k it is e_0 times the product of c_0 through c_{k−1}. To interpret the final shifted strip consistently, require the transported hand to return to itself after a circuit.

**Change “after each passage” to “after the first L−1 exchanges”.** The walker has yet to cross the closing edge. Its Lth exchange swaps the last side port and the first, breaking the completed shift. There is no stopping mechanism in the stated dynamics.

**Distinguish designated faces from all graph squares.** A sufficient geometric version assumes an embedded two-sided strip with disjoint simple boundary cycles, distinct corners, no identifications with the rest that create duplicate edges, and specified square faces. A cyclic shift gives a replacement strip, preserving the four face corners around each vertex. To recover the graph-defined test one must additionally exclude unintended short cycles. A designated quadrangulation does not prove that condition.

Counterexample. Quotient the square grid by (9,0) and (1,4). The shortest nonzero translation in grid distance has length five, and the initial graph passes the corrected neighborhood test. Send a walker east on row zero with hand side up. After eight steps the upward link goes from (i,0) to (i+1,1). Four upward steps now return to the start because (i+1,4) represents (i,0). Thus an opposite pair of vertical neighbors shares a second common vertex. At the origin the six counts are 1, 2, 2, 2, 2, 2. The designated strip is flat as a cell complex, but the graph fails the original square test.

**Delete the unconditional count of three open squares.** Even on the ordinary 9 by 7 torus the consecutive partner pairs with no joining edge number 0, 2, 3, 3, 3, 3, 3, 2, 0, 2 for steps 0 through 9. At k=1 the pair (x_1,x_0) is adjacent in reverse order. At k=L−2 the same happens to (x_0,x_{L−1}). On an induced partner cycle of length at least five the count is three only for 2 through L−3. Alternatively one can count failures of *oriented successor order*, including reversals. These are different observables.

## 3. Theorem 3

For each fixed S, R and common capacity B specify one finite alphabet, one update, a local readout and the fixed coloring as part of the encoding. Valid histories must stay inside the class. Complete the local transition table arbitrarily on malformed inputs and overflows. No claim follows that the simulator itself is bijective on all encodings.

A proper coloring of the distance-2R graph exists by sequential greedy coloring using at most one more than its maximum degree. It distinguishes all possible partners inside each radius-R ball. For a requested output port p, determine Pp, find its old partner q, then determine Pq and both sign factors. Locating q takes at most two old links from the output vertex. At each endpoint, an exchange is decided by crossings there and at a possible other endpoint one link farther out. Every competing flight starts at that endpoint or one neighbor beyond. The necessary origins are at most four old links away. For outermost competitors only incidence with the candidate endpoint matters, checked from its own four partner records and the corresponding origin ports. No fifth hop is needed. This proves 4R under the cell rule as defined, with the fixed graph available in its local ball.

**Clarify multiplicities.** For sets of (port, hand) pairs, eight per vertex is automatic. The cross map is a permutation on these slots, and the exchange does not move walkers. For multisets with at most B initially at each vertex, each final slot has at most B, hence 8B at a vertex at every time. B itself need not persist. Four walkers initially at four different neighbors can all enter the same vertex. If multiplicities are unrestricted and must be read exactly, no uniform finite local alphabet suffices. Distinguish a fixed common bound from a separate finite bound for each history. Restrict the generalization following the proof to uniformly finite local records, bounded degree and a uniform radius on the current graph.

## 4. Theorem 4

**Accept the separation. Correct the induction.** Specify the usual oriented grid with every initial sign +1, both possible passenger hands, one simulated step per clock tick, a uniform finite edge-length bound c on S, finite r and uniform finite insertion and readout radii. Arbitrary alphabet size is allowed. No bound depending on the input or the observation time is allowed.

Write t for elapsed steps. Until and including time t_j, builder j carries the original downward port at (X_j,−3j) to its upward port at (X_j+t,−3j−1). This follows by the next free eastward swap. In the passenger run the link then remains at (X_{j+1},−3j−1), because the swap in step t_j+1 is suppressed. It does **not** follow the builder forever. The no-passenger control keeps extending the link.

At time t the passenger's height is k−t and its column is X_i, where i counts the indices with t_j strictly less than t. The only possible intersections between its one-step vertical span and builder row −3j−1 are these two.

- From t_j to t_j+1 it lands at the builder's departure vertex. Both are blocked from exchanging. Crossing is unaffected.
- From t_j+1 to t_j+2 it leaves that vertex. The builder starts one column farther east and moves another column east. The two endpoint sets are disjoint. Both are free. If the passenger's hand points east, its side swap can move the west port at the builder's departure vertex through the other end of that link. This is behind the builder. Its eastward flight, new forward port and vertical side ports are unchanged. The other hand acts farther west.

Other builder rows are distinct and separated by three. Passenger swaps affect only horizontal links. They may connect different rows, but those rows already lie on its traversed path. On a builder row the first possible horizontal swap there is the second case above. It cannot change a future eastward edge. Builder swaps affect only vertical links in that builder's two-row strip. A downward passenger crosses such a strip only at the calculated contact. These invariants prove the flight and freedom assertions jointly. There is one blocked step per builder, including the final arrival.

At the target the missing passenger changes occupancy. If insertion and readout radii in S are a,b then grid distance is bounded by c(a+rT+b). With radii measured in the grid use a+crT+b. For k=3M, M at least two, T=6M−2 and X_M=(9M²−3M)/2. Horizontal displacement alone violates either bound as M grows. The contradiction survives any fixed bounded slowdown. It says nothing about unbounded slowdown, nonlocal preprocessing, or a changing interpretation of vertex names.

## 5. Theorem 5 and finite systems

Accept for **all** finitely modified configurations as legal inputs, with a uniform instantaneous local encoding and decoder. Local records contain the walkers at the inspected vertex, partner identities and signs. They do not include the walker states of arbitrarily distant partners. Start both comparison states at the same clock time, one with the added downward walker. Their encodings differ only in the radius-d ball at the origin. A radius-r step and radius-d readout imply every (t,−1) is in the origin's fixed radius-(r+2d) ball. Local finiteness suffices for the contradiction. Arbitrary hidden memory is not excluded by this proof. If only trajectories launched from the untouched grid were allowed, the inserted state would require a reachability argument. This is why the stronger input class matters.

The finite connected remark needs enough states to encode the data, a specified decoding and access to vertex identities or a fixed naming scheme. State the diameter bound as an upper bound. An asymptotic lower bound for finite implementations requires a family in which the construction fits before wraparound and the simulation radii are comparable. The infinite theorem gives no numerical lower bound for an unspecified finite graph.

## Independent checks

Run the [checker](../verification/paper15_check.py) with the repository environment and src on the import path. It keeps a sparse perturbation of an infinite matching and transports each end of old edges. No finite wraparound is used in the builder experiment. For every row it tests both hands and the no-passenger control, every crossing, the entire free set, the carried link, target occupancy and complete reversal. It also checks 1,000 seeded signed trials on eight vertices, the two slip examples and all 48 local rings of the product example.

| k | M | Steps | Horizontal displacement |
| ---: | ---: | ---: | ---: |
| 6 | 1 | 7 | 6 |
| 6 | 2 | 10 | 15 |
| 6 | 6 | 22 | 81 |
| 7 | 3 | 14 | 30 |
| 12 | 4 | 22 | 66 |
| 24 | 12 | 58 | 486 |
| 36 | 12 | 70 | 630 |
| 60 | 20 | 118 | 1770 |

## Prior art and editorial scope

- [Ilachinski and Halpern](https://www.complex-systems.com/abstracts/v01_i03_a07/) already couple binary values and topology by local rules. Do not claim that idea.
- Add the original [Hasslacher and Meyer paper](https://mathweb.ucsd.edu/~dmeyer/research/publications/dglga/abs.html), *Modelling Dynamical Geometry with Lattice Gas Automata*, International Journal of Modern Physics C 9 (1998), 1597–1605. [Baur, Rabin and Meyer](https://arxiv.org/abs/nlin/0506065) study periodicity and growth of the one-dimensional variable-site model. Cite the published [Physical Review E version](https://doi.org/10.1103/PhysRevE.73.026129) as well.
- [Klales and collaborators](https://arxiv.org/abs/1002.4841) study two-dimensional dynamical geometry in a lattice gas. Distinguish changing triangulations from a permutation of signed ports on a fixed vertex set.
- [Causal graph dynamics](https://arxiv.org/abs/1202.1098) and [reversible causal graph dynamics](https://arxiv.org/abs/1502.04368) provide the relevant broader framework. Locality in the current graph and bounded speed relative to a fixed background are distinct. The passenger example does not contradict their causality condition.
- [Hirth and Lothe, second edition](https://books.google.com/books/about/Theory_of_Dislocations.html?id=1QfwAAAAMAAJ) supports the classical vocabulary. Give an exact section or page before claiming a specific correspondence with dislocation glide. The bibliographic record alone cannot verify the proposed microscopic identification. An oriented combinatorial slip does not by itself establish crystal mechanics.

The defensible contribution is the explicit reversible signed-port construction and its separation under stated encoding assumptions. The light-cone argument is standard. This targeted search cannot establish a first-in-literature result.
