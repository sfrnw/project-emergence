# Local defects under logarithmic cooling

[Protocol](COOLING_SPEC.md) frozen at c5ac76f. Same spin-graph Hamiltonian and uniform labelled reference measure as [SHARP](SHARP.md), without tilts. Write $\Delta=H+6n$, $Q=\sum_v(d_v-4)^2$, I the number of edges joining equal spins, and C the sum of squared positive common-neighbor excesses before weighting. Set $K=\sum_e\kappa_e^2$. The set F comprises vertices failing one or more tests in the protocol. Write $N_r(F)$ for the closed r-neighborhood, with fixed integer $r\ge0$.

## Deterministic bound

For every connected simple input with n≥2 and arbitrary binary spins,
$$
 |N_r(F)|\le A_r\Delta,\qquad A_r=4+\frac{97}{6}\frac{3^{r+2}-1}{2}.
$$
Indeed
$$
 \Delta=7.5Q-1.5\sum_v(d_v-4)+6I+C/2+16K\ge 6Q+6I+C/2+16K,
$$
by integrality. Form a set B from degree exceptions, endpoints of equal-spin edges, both members of every excess pair and both endpoints of each nonflat edge with two degree-four ends. For those edges, transport is a multiple of 1/8 by matching eight equal tokens on each side with integral hop costs. The assignment optimum equals the transport optimum by doubly stochastic decomposition after splitting atoms. Thus
$$
 |B|\le Q+2I+2C+128K\le 8\Delta.
$$

A sharper count uses parity locally. Outside the radius-two neighborhood of the first three kinds of exceptions, each incident edge xy has two degree-four ends, no triangle or pentagon through it (an odd cycle forces an equal-spin edge within two hops of x), and its cross-neighbor pairs at distance one are a matching. Two such pairs sharing a port would give three common neighbors for a vertex and an opposite port within two hops. The other cross distances equal three. With s matching pairs the residual assignment in [SHARP](SHARP.md) costs $(12-2s)/8$, so $\kappa=(s-2)/4$.

Consequently replace the fourth part of B by endpoints of degree-four edges with $|\kappa|\ge1/4$. With this smaller B we still have $F\subset N_2(B)$, and
$$
 |B|\le Q+2I+2C+32K\le4\Delta,\qquad
 \sum_{v\in B}d_v\le4|B|+Q\le(97/6)\Delta.
$$
This controls hubs. For a shortest path leaving B all subsequent vertices have degree four and at most three forward edges. Summing layers to radius r+2 proves the bound. It may exceed n.

## Equilibrium consequence

Take n divisible by 36. A 6 by n/6 periodic grid with alternating spins has zero gap. Its two side lengths are even and at least six, so a four-step cycle closes already on the square lattice, and each incident edge has two square partners. Common-neighbor counts are at most two. The transport calculation above applies. Its distinct labelled copies number at least $n!/(n4^n)$ since a graph automorphism is specified by the image of one root and at most four choices per tree edge along a fixed spanning tree.

Write $L=\log n$, $M=\binom n2$ and $a=\beta-(L+1)/12$. If a>0, for any x>0
$$
 P(\Delta\ge x)\le
 (M+1)2^n n4^n \exp(2n(L+1)-a x)/n!.
$$
Indeed $m\le2n+\Delta/12$ by $6Q\le\Delta$ and integrality. At each edge count use $\binom Mm\le\exp(m(L+1))$ for connected graphs, then the largest Gibbs weight on the event in that count, cancelling the common ground energy. Sum over counts and divide by the labelled witness count.

The log right side is at most $nL+O(n)-ax$. Hence for $\beta=cL$ with $c>1/12$, the probability that $|N_r(F)|/n$ exceeds any fixed $\epsilon>A_r/(c-1/12)$ vanishes. The statement is useful only when the threshold falls below one. For $\beta/L\to\infty$ the fraction converges to zero in probability for every fixed r. The same proof holds on any sequence with a connected zero-gap witness and the same degree bound. Coordinates only describe a lower-bound witness. No coordinate is an input to the Gibbs law.

**Limits.** This is local order. A thin periodic strip of fixed width six passes every test. Vanishing density does not imply zero defects, growing injectivity radius, two-dimensional large-scale behavior, rapid mixing or success in an annealing experiment. The constants for suppression and local order concern different events. They do not bracket a single transition.
