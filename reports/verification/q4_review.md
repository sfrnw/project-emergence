# Finite graph data and verification of the three configurations

**Independent mathematical review, 29 December 2026.** The revised Paper XIII is correct for its three specified 36-vertex configurations. The obstruction uses a disconnected graph. It gives no obstruction restricted to connected graphs. The interval in Theorem 3 compares two competitors with a particular adjacent pair. Another archived adjacent pair has strictly lower energy at the numerical example.

## Input records

The vertex indices below start at zero. Append **__A**, **__S**, **__phi** and **__R** to each record key for the adjacency matrix, spins, occupancy and stored scalar curvatures respectively. All reported curvatures were recomputed from adjacency. The assignments are the actual occupied sites in the archives.

| Configuration | Original data | Record key | Sites | Distance | $K$ | $P$ | $X$ | $Y$ |
|---|---|---|---|---:|---:|---:|---:|---:|
| A | [EXP-062c, 3ff8648](../../results/EXP-062c/final_graphs.npz) | coupled_2p_N36_s3 | 19, 33 | 4 | 1 | 5/2 | 2 | 1/4 |
| D | [EXP-062b, 3d82fa3](../../results/EXP-062b/final_graphs.npz) | coupled_2p_N36_s0 | 6, 24 | 1 | 5/4 | 5/2 | 2 | 1/2 |
| Additional check | [EXP-062c, 3ff8648](../../results/EXP-062c/final_graphs.npz) | coupled_2p_N36_s4 | 4, 5 | 1 | 13/8 | 9/4 | 2 | 5/8 |

Here $K$ sums squared edge curvatures, $P$ sums their positive parts, $X$ sums scalar curvature over occupied sites, and $Y$ sums the neighbor means at those sites. The spin and degree terms are common to these alternating, four-regular graphs. The common-neighbor penalty vanishes. The comparison evaluates the same energy on all configurations, independently of the coefficients originally used to sample each archive.

## Reconstructing the graph inputs

Run the [independent graph verifier](check_q4_graphs.py) from a checkout containing all four archives, with Python assertions enabled.

~~~sh
python reports/verification/check_q4_graphs.py
~~~

The verifier inspected 408 terminal records at revision ff87a79. For each eligible graph it checked a feasible transport plan against a 1-Lipschitz potential on each edge support. The common-neighbor bound ensures that the outer neighbors of the endpoints are joined by a matching. Bipartiteness forces each unmatched cross distance to be three. The proposed transport cost and dual lower bound agree at $(12-2m)/8$ for an edge belonging to $m$ squares. This proves the asserted curvature $(m-2)/4$.

For A and D the counts of positive, zero and negative edges were respectively (10, 56, 6) and (10, 52, 10). As a separate check, I solved the eight-by-eight minimum-cost assignment problem for each edge of all three tabulated graphs. Four copies of the central vertex and one of each neighbor represent the half-lazy measure in eighths of mass. Exact accumulation of these integer costs recovered all twelve entries in the last four columns.

For C the verifier constructs the disjoint union of the four-dimensional cube and a quotient of the square grid. The period pairs are $(4,2),(-2,4)$ for 20 torus vertices and $(4,4),(-4,4)$ for 32. The 32 cube edges have curvature $1/4$ and the torus edges have curvature zero. All 120 unordered placements inside each cube give $(K,P,X,Y)=(2,8,2,2)$, including pairs at each distance from one to four. The scan found no 48-vertex match for the complete A or D record among eligible archived graphs, even allowing relocation of the pair. This leaves existence outside the archive open.

## Adversarial checks on the claims

1. **Quantifiers.** For $\alpha=0$, the competitor that beats D can depend on $Bt$. At $Bt=0$ only A beats D. At $Bt=2\gamma$ only C beats D. The weighted average in Theorem 2 gives the pointwise minimum inequality for every admissible pair of parameters.
2. **Flat reference.** Both energy gaps are positive exactly when $\gamma<Bt<\gamma/2+11\alpha/3$. At $(\gamma,\alpha,B,t)=(5,3,6,1)$ the inequalities hold while $E_D=43/4>0$. Beating the flat graph requires the additional inequality stated in the paper.
3. **Global optimality.** At $(5,3,16,2/3)$ the energies of A, D and C are $-5/6,-9/4,2$. The additional connected graph in the table gives $-59/24$, below D by $5/24$. A claim that D minimizes the energy over all graphs would therefore be false.
4. **Uniqueness.** Two connected flat quotients with periods $(6,0),(s,6)$ at $s=0,2$ have respective diameters six and five. Both have 72 zero-curvature edges. The criterion for each edge does not select a unique graph.
5. **Dynamics.** A disconnected C is unreachable by component-preserving moves from D regardless of its energy. In an ensemble allowing C, positive energy relative to a flat graph gives positive Boltzmann weight at every finite positive temperature. Neither argument establishes an equilibrium frequency.

## Formal scope

I compared the seven rational statement signatures in the [frozen challenge](https://github.com/sfrnw/project-emergence/blob/9f070273e1e38903a218eab9e492826393addde1/mathematics/lean/EmergenceProofs/Q4PinchOffChallenge.lean) against the [solution](https://github.com/sfrnw/project-emergence/blob/7626105294528646fe77774a5ef035207a933e84/mathematics/lean/EmergenceProofs/Q4PinchOffNoGo.lean). They match after whitespace normalization. The shared definitions and comparator configuration remained unchanged between the freeze and ff87a79. The three source files in the local comparison matched those at ff87a79. The Lean 4.37.1 comparator report recorded successful statement, axiom and default-kernel checks on Windows without a sandbox. The challenge contains deliberately unproved statements and serves only as a specification. The checked proofs are in the solution module.

The seven statements cover a weighted identity, the disjunction of strict inequalities, the per-edge zero criterion, two gap identities, sufficiency of the strict interval and the rational numerical witness. Necessity follows by rearranging the two gaps. Graph realization, optimal transport, the real-variable argument and the nonisomorphic flat examples are separate from the formalized rational claims. This review confers no experimental stage credit.
