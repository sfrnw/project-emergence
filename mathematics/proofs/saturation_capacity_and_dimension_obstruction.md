# Saturation capacity and an obstruction to fixed dimension

Status: [DERIVED] for Propositions 1 to 3 with the elementary proofs below. Proposition 4 uses a published theorem that we did not re-prove.

## Setting

Let E be a symmetric set of candidate pairs on N vertices, d_ij = d_ji > 0 on E, B > 0, K a positive integer and q = B/K. Put P_ij = B d_ij / sum_k d_ik and T_ij = min(q, P_ij, P_ji). The update is w' = (1-m) w + m T with 0 < m < 1. The drive d may depend on w in any way.

## Proposition 1 (capacity)

If vertex i has more than K candidates, then at most K-1 of its edges satisfy T_ij = q.

*Proof.* T_ij = q implies P_ij >= B/K. If s edges at i do so, then sB/K <= sum over those edges of P_ij. All P_ij are positive and sum to B. If s >= K then K of these edges already use at least B, so no other candidate can have a positive share. That contradicts having more than K candidates. QED.

If the set of edges with T = q is constant from some time on, their weights converge to q and every vertex keeps at most K-1 of them.

## Proposition 2 (necessary capacity for connection)

Suppose every vertex has more than K candidates. A connected graph on N >= 3 vertices whose edges all satisfy T = q needs K >= 3. With K = 3 it can only be a path or a cycle.

*Proof.* A connected graph has at least N-1 edges, so its mean degree is at least 2 - 2/N > 1. By Proposition 1 the maximum degree is at most K-1. K = 3 leaves maximum degree two, and a connected graph with maximum degree two is a path or a cycle. QED.

The candidate condition is needed. Equal drives on a triangle with K = 2, or on four vertices with K = 3, put every edge at the cap. The first version of this note omitted the condition. The Session 33 review found the gap. All runs of EXP-008v satisfy it.

Capacity is necessary, not sufficient. In EXP-008u K = 4 allowed three saturated edges per vertex and the observed mean stayed below two.

## Proposition 3 (spectral lower bound)

Let G be connected with stationary law pi of the simple random walk and spectral gap g = 1 - lambda_2. Let f map vertices to a Hilbert space with |f(u)-f(v)|^2 <= dist(u,v) for all u, v. Then the mean of |f(u)-f(v)|^2 over independent u, v from pi is at most 1/g. The squared quadratic average distortion of the square-root metric is therefore at least g times the pi x pi mean distance. Call that product the obstruction index.

*Proof.* The Poincare inequality gives Var_pi(f) <= (1/g) * (1/2) * mean over stationary edges of |f(u)-f(v)|^2 <= 1/(2g). The mean over independent pairs is 2 Var_pi(f). Divide the mean distance by it. QED.

The same bound holds for a connected subset S with an induced walk when distances are those of G, because distances across its edges are still one.

## Proposition 4 (every norm, uses Naor's theorem)

Naor's average John theorem ([Naor 2021](https://arxiv.org/abs/1905.01280)) gives a universal constant c > 0 such that every probability measure on a D-dimensional normed space X has a map f into Hilbert space with |f(x)-f(y)|^2 <= |x-y|_X and mean |f(x)-f(y)|^2 >= c * mean |x-y|_X / log(2D). Suppose vertices of G are placed in X with dist <= |.|_X <= a * dist. Then index(G) <= a log(2D)/c.

*Proof.* f composed with the placement and scaled by a^(-1/2) satisfies the hypothesis of Proposition 3, and its mean squared distance is at least c * mean dist / (a log(2D)). Compare with 1/g. QED.

Consequence: a family of graphs with unbounded index has no placements with bounded a and bounded D, whatever norms are used. The constant c is not explicit here, so a single value at one size gives no numerical dimension. A small index gives no information. Trees can have a small index because of bottlenecks and still fail to be finite-dimensional.

A recent manuscript communicated by Nikolov, Razenshteyn, Wagner and Waingarten ([repository](https://github.com/thesasho/NNS-anynorm), December 2026, not peer reviewed, produced largely with an AI system by its own disclosure) gives a constructive version of the theorem for finite data and restates the expander argument that motivated this index. We rely on Naor's published theorem and on the proofs above, not on that manuscript.
