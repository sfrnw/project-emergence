# Local square rules and global shape: what Sessions 31 to 42 show

24 December 2026 | Historical synthesis of the Sessions 31–42 hard-degree-4 square-counting track. Every statement links to its report and independent review.

> **Scope update (28 December 2026)**: This document summarizes the *hard-degree-4, bipartite, explicit square-counting* track (Sessions 31–42). Subsequent Session 55 [`EXP-046`](daily/2026-12-28_exp046_technical.md) removed hard degree-4, hard bipartition, and explicit square counting (using soft valence-4 + antiferromagnetic spins + exact LP Ollivier–Ricci flatness + 2-hop congestion under finite-time cyclic annealing) and advanced Stage 2 `SPACE` to `3/4` at `N = 36, 48`. However, the **large-$N$ thermodynamic survival barrier** proved here (`beta >= (3/4) ln N - C`, Proposition 1 of `flat_sheets_need_growing_beta.md`) remains directly relevant to equilibrium selection and Stage 2 `SPACE: 4/4`.

## The question

Can a network without coordinates, driven by a local rule or by bits, turn into something with the distances of a space?

## One picture

Take graphs in which every vertex has four links, there are no odd loops and two vertices share at most two neighbors. Count for every link the small squares it belongs to. Two squares per link is what a sheet of squared paper looks like from close up.

| Rule | Perfect states | What annealing gives |
|---|---|---|
| Reward every square (weakly coupled vertex bits) | Closed pieces of 14 or 16 vertices ([Session 36](daily/2026-12-24_session36_technical.md), graph phases known since Gorsky and Valba 2021) | The same pieces, or a ring of them |
| Reward up to two squares (curvature action) | Flat tori, flat Klein bottles and thin chains, exact list and weights ([Session 38](daily/2026-12-24_session38_technical.md)) | Long defective networks ([37](daily/2026-12-24_session37_technical.md)) |
| Reward two, charge for a third | Flat tori and Klein bottles only, most tori wide ([39](daily/2026-12-24_session39_technical.md)) | Perfect surfaces up to 80 vertices when held near freezing ([40](daily/2026-12-24_session40_technical.md)), otherwise several closed pieces |
| Vertex bits plus signed edge bits | The same surfaces, in the weak-coupling limit only ([41](daily/2026-12-24_session41_technical.md)) | Many small spheres |

## Results that are proved

1. [Every graph with zero curvature action and more than 24 vertices is a flat torus, a flat Klein bottle or a chain of layers with at most 10 vertices.](../mathematics/proofs/zero_action_sheets_or_chains.md) One lemma rests on an exhaustive search.
2. [A random labelled flat torus has width at least c sqrt(N) with probability 1 - 6c^2/pi^2.](../mathematics/proofs/flat_torus_shape_law.md)
3. [When every link lies in 0 or 2 squares, the number of links in no square is twice the Euler characteristic of the rest.](../mathematics/proofs/bits_make_closed_surfaces.md) Energy then counts spheres and projective planes and nothing else.
4. [Signed bits on links cancel every link in an odd number of squares.](../mathematics/proofs/bits_make_closed_surfaces.md)
5. [At any fixed temperature flat sheets lose to a foam of small spheres when N is large.](../mathematics/proofs/flat_sheets_need_growing_beta.md) To keep a sheet, beta has to grow at least like (3/4) ln N.
6. [For cubic graphs the same kind of action has exact minimizers that are not circles when triangles are allowed.](../mathematics/proofs/cubic_curvature_ground_states.md)

## What this means for the project

**A local rule fixes the neighborhood. It does not fix the shape.** Tori, tubes and spheres look the same from close up. The shape is decided by how many graphs of each kind exist, and that number favors small pieces joined by long links.

**Two-dimensionality was an input every time.** Four links per vertex and two squares per link describe a surface locally. No session derived the number two.

**Finding perfect surfaces at N below 100 does not extrapolate.** Result 5 says so.

**In the plasticity rule of EXP-008 measured information was not needed** for the connected network of [Session 33](daily/2026-12-24_session33_technical.md). That network looks like a random graph.

## Traps we fell into

* Averages that match a grid while almost no single vertex does (Session 35).
* A gate that thin tubes or damaged sheets also pass (35, 39).
* A state that looks right because the process is passing through it (37).
* A catalog too small to contain the true maximum (41).
* Links that are ranked but have almost no weight (31, 32).
* Phases that were already published (36).

Each was caught by an independent review. None was caught by the tests written in advance.

## Open questions

* Is there a local rule under which the entropy of long links does not win? Long links are what makes small pieces cheap. A ban on links in no square, or growth by local insertion instead of free swapping, would remove that entropy.
* How do the number and size of closed pieces depend on temperature? The exact counts of Session 42 allow a prediction without free parameters.
* Does the same analysis hold for six links per vertex, where a perfect neighborhood is three-dimensional?
