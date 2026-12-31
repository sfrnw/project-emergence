# Review of the geometric correction to the reversal bound

31 December 2026. [Scope](../../research/astra/valence/curvature/SPECIFICATION.md) and [proof](../../research/astra/valence/curvature/PROOF.md).

**Decision.** Accept the lower bound 72.025 and reject a strictly positive contribution from the incident edges alone. No stage credit.

The independent reviewer checked the endpoint reduction, mass cancellation, square matching, pentagon capacity and the count of distinct edges. In particular, counting incident edges twice would inflate the cost. The proof divides the remaining degree count by two. The edges counted this way cannot be the edges already selected at p and q.

The reviewer separately enumerated all 4,096 and 1,048,576 binary core matrices and filtered by degree cost and connectivity. A dual calculation with integral Lipschitz potentials reproduced the census and all 19 nonzero curvatures in the 64-site example. The two small censuses contain **no** graph with C zero. The universal claim depends on the proof. The dual check was an independent audit, with two other repeatable primal solvers in the [archive](../../research/astra/valence/curvature/verify.py).

The reviewer did not audit Lean. The local kernel check covers arithmetic only. No optimal path, exact minimum or physical interpretation follows.
