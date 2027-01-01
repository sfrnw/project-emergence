# In equilibrium, tied shapes weigh the inverse of their symmetry

Status: [FORMALLY VERIFIED] in [ShapeCounting.lean](../lean/EmergenceProofs/ShapeCounting.lean); [reviewed](../../reports/negative_results/adversarial_review_lean_travelers.md) as correct and classical, for chains whose weights and transition probabilities are rational numbers. The proof below does not use this restriction. The ingredients are classical.

## Setting

A labelled graph is a simple graph on the vertices 0, …, n − 1. A relabeling is a permutation of these labels, and there are n! of them. Two labelled graphs have the same **shape** if a relabeling carries one into the other, that is, if they are isomorphic. Let Aut(G) be the set of relabelings that leave G unchanged.

A Markov chain moves on a finite set Ω of labelled graphs with transition probabilities P(G, H) ≥ 0 that sum to one in each row. It obeys detailed balance for the positive weight w(G) = b(E(G)), that is, w(G) P(G, H) = w(H) P(H, G). For temperature 1/β one has b(E) = exp(−βE). The energy E takes the same value on isomorphic graphs. Every graph of Ω can be reached from every other one by transitions of positive probability. The formal version allows energies of any kind and asks for rational weights b(E) and rational probabilities. It does not cover irrational values of exp(−βE), because the core library has no real numbers.

A set A of **ties** is a subset of Ω on which E is constant and which contains all relabelings of its members.

## Theorem

*The chain has up to a factor one stationary distribution, namely w. Conditioned on A, the shape of a graph G in A has probability*

n! / (|A| · |Aut(G)|).

*Here A must contain at least one graph. It then has positive probability.*

*Two tied shapes therefore occur in the inverse ratio of their numbers of symmetries.*

Without the condition on A, the shape of G has total weight proportional to w(G) / |Aut(G)|, provided that Ω contains all relabelings of its members.

## Proof

**Equilibrium.** Summing detailed balance over G gives w(H), so w is stationary. Let μ be stationary and f = μ/w. By detailed balance f(H) is the average of f(G) with the weights P(H, G). At a graph where f is largest, every G with P(H, G) > 0 must have the same value. Since the chain connects all graphs, f is constant.

**Orbits.** Send each of the n! relabelings g to the graph g·G. If H = h·G has the shape of G, then g ↦ h⁻¹g matches the relabelings that carry G to H with those that fix G. So each graph of this shape is hit |Aut(G)| times, and there are n!/|Aut(G)| graphs of this shape. All of them lie in A.

**Together.** On A the equilibrium weight is one constant. The shape of G has n!/|Aut(G)| of the |A| graphs. QED.

## Hypotheses that carry weight

* **Reachability.** If the moves preserve a quantity such as the number of connected components, the theorem holds separately in each class of graphs that can reach one another. Such a class need not contain all relabelings of its members, and then the count changes.
* **All graphs of the shape.** If Ω is restricted by a condition that depends on labels, A may miss relabelings, and the formula fails.
* **Equilibrium.** The statement says nothing about a run of finite length.

The theorem supplies the counting measure used in [the census of flat surfaces](../../research/astra/A01/REPORT.md) and in [the shape law of flat tori](flat_torus_shape_law.md). Whether a given chain on graphs meets the hypothesis of reachability has to be checked for that chain.

## Prior art

The same weight is known as the symmetry number. [Meng et al. 2010](https://people.seas.harvard.edu/~vnm/pdf/Meng-Science-2010-postprint.pdf) measured it on clusters of colloidal spheres, and [Perry et al. 2015](https://link.aps.org/accepted/10.1103/PhysRevLett.114.228301) measured rates of change between tied shapes. The number n!/|Aut(G)| of labelings of a graph is standard, see the chapter on labeled enumeration in F. Harary and E. M. Palmer, Graphical Enumeration, Academic Press 1973. Uniqueness of the stationary distribution of an irreducible finite chain is standard as well. We claim no new mathematics here, only a checked statement with all hypotheses in the open.
