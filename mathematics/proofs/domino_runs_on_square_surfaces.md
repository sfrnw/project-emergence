# A domino runs forever on every bipartite square surface

Status: [FORMALLY VERIFIED] for Theorems 1 to 4 in [DominoRuns.lean](../lean/EmergenceProofs/DominoRuns.lean); [reviewed](../../reports/negative_results/adversarial_review_lean_travelers.md). The examples of failure are proved here in prose and checked by [a test](../../tests/test_lean_travelers.py).

## Setting

Let G be a simple graph with finitely many neighbors at each dot. Two different dots are **close** if a link joins them or if they share at least two neighbors. The state has a previous and a present configuration. With c(v) live close dots around v the rule is

next(v) = F(now(v), c(v)) XOR previous(v).

We need five entries of the table, F(0, 0) = F(0, 1) = 0, F(0, 2) = 1 and F(1, 0) = F(1, 1) = 0. The rule in which a dead dot reacts at 2, 3, 5, 6 or 7 has these entries. A pair {a, b} is the configuration with exactly these two live dots.

## Theorem 1 (exact criterion for one tick)

*Let a ≠ b, and let the pair {a, b} follow the pair {a', b'}. The next configuration is the pair {a'', b''} if and only if the dots that are close to both a and b are exactly those in one of the pairs {a', b'} and {a'', b''} and not in both.*

*Proof.* A dead dot sees 0, 1 or 2 live close dots and reacts only at 2. A live dot sees at most one, its partner, and does not react. So the reaction marks the dots close to both a and b. XOR with {a', b'} gives {a'', b''} exactly under the stated condition. QED.

## Theorem 2 (the infinite grid)

*On Z × Z, where the eight surrounding cells are the close ones, the pair {p, p + f}, preceded by {p − e, p − e + f}, moves by e in every tick, forever. Here e is any of the four unit steps and f is a unit step across it.*

*Proof.* The cells close to both p and p + f are p ± e and p + f ± e. Theorem 1 applies in every tick. QED.

## Theorem 3 (any graph that looks like the grid along the path)

For a link a–b we call a, b, d, c a **square** if a–c, b–d and c–d are links, c ≠ b and d ≠ a. The local hypothesis for a tick, with the pairs {a', b'} behind and {a'', b''} ahead, reads as follows.

1. The link a–b lies in exactly two squares. One contains a' and b', the other a'' and b'', with a' and a'' next to a.
2. The two squares share only the link, so a' ≠ a'' and b' ≠ b''.
3. No dot is linked to both a and b.
4. No dot that is linked to neither a nor b shares two neighbors with a and also two with b.

*If two paths a(0), a(1), … and b(0), b(1), … satisfy the hypothesis at every tick, then the domino that starts with {a(0), b(0)} and {a(1), b(1)} shows the pairs {a(t), b(t)} and {a(t+1), b(t+1)} at tick t for all t.*

*Proof.* Let v be close to both a and b. If v is linked to a, then by 3 it is not linked to b, so it shares two neighbors with b. One of them differs from a, and together with a, b and v it forms a square. By 1 the dot v is a' or a''. If v is linked to b the same argument gives b' or b''. By 4 there is no other case. Conversely, a' is linked to a and shares the neighbors a and b' with b, so it is close to both. The other three corners are alike. By 2 and 3 the two pairs are disjoint, and Theorem 1 applies. QED.

The hypothesis concerns only dots at most two links away from the pair. It does not ask for degree four. The paths may cross themselves and may run around a closed surface any number of times.

## Theorem 4 (sheets that wired themselves)

*Let G be bipartite, and let every link lie in exactly two squares that share only this link. Then every square starts a domino that runs forever, in every direction. This holds in particular for every bipartite graph that passes the ring test: at each dot u two different neighbors have at most one common neighbor besides u, and each neighbor has such a common neighbor with exactly two others.*

*Proof.* In a bipartite graph 3 and 4 hold by themselves. The ends a and b have different colors, and a dot that shares a neighbor with a has the color of a. So no dot is linked to both ends, and no dot shares neighbors with both. The domino has come through one of the two squares at a–b. The other square is the way ahead, and its far link again lies in two squares. Repeating this choice gives the two paths. For the ring test, consider the squares at a link a–b. The third dot next to a is one of the two partners of b at a, and the fourth dot is then unique. The two fourth dots differ, because otherwise the partners would be two further common neighbors of a and that dot as seen from b. QED.

For connected bipartite graphs with four links at every dot the ring test expresses the ring condition of the project's surface test. That test also demands connectedness and excludes triangles. All 39 closed sheets of EXP-075 are bipartite and pass it. The 57 open networks fail it.

## What can go wrong

Two pairs differ in at most four dots. By Theorem 1 a domino therefore breaks as soon as five dots are close to both of its members.

* **One extra dot.** Join a new dot w to the two cells a = (0, 0) and b = (0, 1) of the infinite grid and to nothing else. For this link conditions 1, 2 and 4 still hold, and 3 fails. Besides the four corners of the squares, w is close to both a and b, so the domino breaks. Condition 3 cannot be dropped.
* **A sheet with a triangle.** On the torus with side lengths 3 and n ≥ 5 the ring test passes, but the graph is not bipartite. Let the pair be a = (0, 0) and b = (1, 0) along the short loop. The dot (2, 0) is linked to both, and with the four corners (0, ±1) and (1, ±1) at least five dots are close to both. The domino breaks. In Theorem 4 the ring test alone is not enough. Dominoes whose pair lies along the side of length n run on.
* **A loop of five links without a triangle.** Take the grid modulo the lattice spanned by (2, −3) and (11, 0). The ring test passes and there is no triangle. For a = (0, 0) and b = (0, 1) the cell (1, −1) is diagonal to a, and it is the same dot as (−1, 2), which is diagonal to b. It is a fifth dot close to both and the domino breaks. The other three conditions hold for this link. So condition 4 cannot be dropped.
* **Odd surfaces can work.** On the torus with sides 5 and 7 all dominoes run. Being bipartite is sufficient and not necessary. Theorem 3 decides each case.

## Prior art

Moving signals in reversible rules of second order with eight neighbors are known. A. Yu. Vlasov (Physica D 464, 2024, 134186, arXiv:2312.13034) describes lines of three or more cells that move at one cell per tick and builds logic gates from them. His rules count corner and edge neighbors separately. We make no claim that the domino on the grid is new. We did not find a version for graphs without coordinates.
