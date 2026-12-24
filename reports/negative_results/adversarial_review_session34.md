# Session 34 skeptical review of EXP-011

**Role 6 verdicts** under the [registered protocol](../../experiments/EXP-011/SPECIFICATION.md). H058a to H058d [OBSERVED] as registered. **The sentence "low-action states are not circles" is [REFUTED] for connected graphs.** The [theorem](../../mathematics/proofs/cubic_curvature_ground_states.md) is correct with small gaps in wording [DERIVED]. No stage credit.

**Replay.** Separate code reproduced all 156 actions within 3.4e-10 and every count. U reaches -6 in 18/20, Uc reaches -4 in 15/20, B gives 20/20 twice, G gives 10 and 9, then 11 and 8. B0 splits in 14/20.

**Theorem.** All cubic graphs on 10 to 16 vertices and 440 annealing runs at N = 14 to 50 gave no counterexample. One edge can be good at two outside vertices, so only the assignment rule carries that step. The neighbors of z lie in different triangles, which is used but not stated. The connected bound is also attained at k = 2.

**The connected minimizer is a circle [DERIVED].** Equality in the connected bound forces a single ring of tiles. All 15 Uc states at -4 are that ring. Its diameter is 17, against 16 for the prism. At N = 480 it is 122 against 121. Rescaled rings converge to a circle. The controls omit the ring's distances.

**Relation to the paper**

- Condition, action and normalization agree.
- Section 3 says graphs with this condition have only ladders as classical configurations. A tile beside a ladder refutes that for every even N from 18. Section 3.1 claims only high probability.
- Lemma 17 does not state connectivity. Two cubes violate its literal wording.
- Figure 2(a), the truncated tetrahedron, is already an allowed graph with A = 0 that is not a ladder.
- The paper itself expects both ladder types equally often.

**Alternation.** Figure 9 shows 100 of 100 at all 16 sizes. Parity is a sufficient explanation, not an established one. Figure 4 shows odd cycles at N = 500, so that run did not stay bipartite. It shows none at beta = exp(-8), where the stated space should give about 1.3 triangles. The cause is [UNKNOWN].

**Severity.** Low for H058a, H058b and H058d. The pilot, rerun here, passed with wide margins. Its output was not archived. Ladder type in B is forced by parity. H058c is the most informative test.

**Equilibrium, exploratory**

- Truncated cubic graphs have A = 0. At N = 60 they have 2.4e7 times as many labelled copies as ladders, so ladders cannot dominate the triangle-allowed space at any beta.
- At fixed beta and large N, random graphs outweigh ladders in every arm.
- Uniform weights predict 10.9 splits in B0. The observed 14 is compatible (one-sided p = 0.12).
- U and Uc were not registered at the paper's sizes. My runs at N = 20 to 50 gave ladders in 3 of 320.

**What this does not show.** Annealing outcomes are not equilibrium frequencies. Why the published runs found only ladders is [UNKNOWN]. Priority needs a literature search.

**Wording to avoid.** "Not circles", "the chain beats the circle", "the published runs were bipartite", "refutes the emergence of the circle", "first proof".
