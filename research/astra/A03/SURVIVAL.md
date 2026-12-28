# When does the first error branch?

Statement frozen at 784634d, original checks at 2ad81f9, extension frozen at
71378da. [DERIVED] with finite exact checks. No shared theorem credit requested.

## Result

Use a finite simple four-regular graph with L=4N ports and any fixed local
perfect matchings. In one inverse tick exchange ports across edges, then
apply the A02 collision. Start from a clean gas and a copy differing by one
fixed port. Trace the free path of that port through k collision sites,
even after a hypothetical split. Take k >= 1 and 2k <= L.

At each site test whether a single toggle on the clean collision input
along that path would produce three differences. The first true indicator
is the first split in the real copies. Later potential events need not
describe the damaged copy.

**Claim.** If the k sites form a unique shortest path of length k-1, in
a stationary iid Bernoulli(p) gas these indicators are independent with
probability q = p(1-p). Survival through k collisions has probability
$(1-q)^k$. Under uniform fixed mass m the survival probability is exactly

$$
\frac{[z^m](1+z)^{L-2k}(1+z+z^2)^k}{\binom{L}{m}}.
$$

At k=1 the fixed-mass split probability is $m(L-m)/(L(L-1))$.
The law includes m=0 and L, both giving survival one. Independence at
fixed mass is not asserted.

## Proof

1. **Local derivative.** Call the toggled input i, its mate j and the other
   two ports the cross ports. A toggle changes the decision to scatter
   exactly when the three bits (j, cross, cross) are 100 or 011. Indeed
   scattering requires the two occupied ports to be precisely one matched
   pair. If neither input scatters the difference exits only at j. If
   exactly one scatters, complementing that output changes the single
   difference into the other three differences. This proves the assertion
   about the first split by induction. In the clean postcollision slice
   the same event can be read from (i, cross, cross), excluding j.
   Ordinary matching exchanges i and j and permutes the cross pair.
   Scattering complements the resulting four bits, preserving membership
   in the two complementary patterns.

2. **Independence.** Every clean time slice has iid bits. The update is a
   bijection preserving mass, so a configuration's probability is unchanged.
   At site r read the potential event on the postcollision slice. Its three
   test bits all leave along edges other than the free exit. If one could
   influence a later test at s, it could reach that site by a walk of length
   s-r starting with a different edge. Every subpath of a unique shortest
   path is uniquely shortest, excluding such a walk. The entire vector of
   later events therefore depends only on other bits of this slice.
   Independence from that vector follows. Applying this successively gives
   joint independence. Each event has probability $p(1-p)^2+(1-p)p^2=q$.

3. **Fixed mass.** Let $a_m$ count surviving backgrounds with m occupied
   ports. Substitute $p=z/(1+z)$ in the iid survival probability and multiply
   by $(1+z)^L$. The left side becomes $\sum_m a_m z^m$ and the right side
   becomes the numerator polynomial in the claim. Equality on positive z
   implies coefficient equality. Divide by the number of backgrounds at
   that mass. For one step, counting patterns 100 and 011 gives the
   displayed split probability directly.

4. **Intrinsic range.** A01 straight routes lift to coordinate lines in
   the unit square grid. If the systole is g and $2(k-1)<g$, a competing
   path no longer than k-1 closes a loop with the given segment of length
   less than g. Its lift closes. On the grid, a straight segment is the
   unique shortest path between its endpoints. This proves the claim for
   $k\le\lceil g/2\rceil$. Equality in the doubled-length bound can give
   a tie around an even periodic direction.

## A weaker sufficient condition and its limit

The first bend test gave **exact agreement**, including every fixed mass.
To explain why, allow among the three postcollision dependency ports at
most one that can reach any later test in time, and require it to be a
cross port. Impose this at each event. Conditional on the value c of that
cross bit and all bits except the other two private ones, the event still
has probability q. The private cross bit must equal c and the distinguished
bit must differ from c. The two probabilities multiply to q for either c.
This gives the same independence argument and coefficient law.

In the frozen example on C6 x C6 let A=(0,0), B=(1,0), C=(1,1), D=(0,1).
A toggle enters A from the west, goes east to B and turns north to C.
Only B has its straight pairing changed. The alternative path A-D-C
accesses just the north cross port of A. The weaker condition applies.

For a **counterexample**, keep the free route A-B-C but let the toggle
enter A from the north. Use pairings north-east at A, west-north at B,
south-west at C and south-east at D. The remaining two incident edges
at each site are automatically paired. All other sites stay straight.
Both endpoints now distinguish the alternate path bit. The third collision
at C receives the free toggle from the south and its mate from the west.

Read the clean slice after collision one. Let X travel A to D and let Y
be the output D sends to C after collision two. Both have mean p.
Given X=1, Y=0 only for the head-on input on this line, with conditional
probability $p(1-p)^2$. Given X=0, Y=1 only for the other head-on pair,
with probability $(1-p)p^2$. Thus the conditional mean slope is $1-q$
and $\mathrm{Cov}(X,Y)=q(1-q)$.

The first potential event depends on X and two private iid bits. The third
depends on Y and two other private iid bits from distinct neighbors of C.
Those two neighbors use disjoint streamed inputs, separate from the inputs
of D and B and the outputs of A. At both ends the event probability given
the distinguished bit is $(1-p)^2$ for one and $p^2$ for zero. The middle
event excludes the A-B edge, and its remaining bits are independent of
these endpoint tests. It follows that the endpoint covariance is
$(1-2p)^2q(1-q)$, and the survival probability exceeds the product law by

$$
q(1-q)^2(1-2p)^2.
$$

This equals 507/16384 at p=1/4. The mass-count difference polynomial
is $z(1-z)^2(1+z+z^2)^2(1+z)^{136}$. At m=1, survival increases by
exactly 1/144. At p=1/2 the correction vanishes, so testing only fair
bits would miss this failure.

## Verification and scope

[survival.py](survival.py) enumerates 1,048,576 clean backgrounds and
their toggled copies on K5 for two steps, with 589,824 survivors. On the
grid it enumerates all bits supporting the tests on the post-first slice,
including the local inverse used to recover the first collision input.
The straight example has 19 enumerated bits, both bent examples have 18.
All omitted bits are free and contribute binomial factors. Once a split
occurs survival has already failed, so it suffices to propagate a difference
toward the next site on surviving paths. [Tests](test_survival.py) compare
every coefficient including those of the counterexample.

This local result concerns an unchanged clean graph, a fixed free route
and a stationary ensemble. It does not imply product survival for the
whole measured echo, nor predict recombination or final Hamming distance.
