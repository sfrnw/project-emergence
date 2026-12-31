# Arbitrarily many grid deletions cannot lower the reversal peak

Aleksandr Safronov, in collaboration with AI

**Proposition.** Keep the [single-cut setting](../anycut/PROOF.md) but allow arbitrarily many core links to be missing at the reversal. Require that every remaining core link belongs to the original periodic square grid. The least peak is $2687/36$ for each of the 56 starts on every even side from six. This also holds if the subgraph restriction applies at every step.

**Proof.** The [known route](../lift/PROOF.md) meets the stronger restriction. For the lower bound we prove a necessary condition even for cores with added links. Let A and D be the numbers of new and missing links in the core at the first reversal relative to the original grid with 0 removed. These are counts in the configuration, independent of how the path reached it.

If the higher endpoint energy is less than 76, the [single-flip inequality](../flip/PROOF.md) and divisibility of W by four imply $W=72$. In particular every core link joins unlike signs. Of the two links at 0, exactly one reaches a negative vertex. Write m for the number of negative vertices away from 0. None lost a link when 0 was removed from the original grid because its original neighbors were positive. Hence the original core had $4m$ links. The negative vertices away from 0 now have total degree $4m+A-D+1$, including the one link to 0.

The equality conditions also give total degree $4m+f$ there, where f counts the negative vertices of degree five. There are exactly four unit deviations away from 0, so $0\le f\le4$. Thus
$$
 A-D=f-1,\qquad -1\le A-D\le3.
$$
With no additions, $D\le1$. The [arbitrary single-cut lower bound](../anycut/PROOF.md) now applies. A reversal of energy at least 76 already exceeds $2687/36$. This proves the proposition. $\square$

**Scope.** In particular any path improving the peak while only 0 reverses would require at least one new core link at the reversal. Adding a link need not help. The [examples](checked.json) on side six attain both net counts at W equal to 72, without asserting an upper bound on H at the positive end. The [Lean check](Balance.lean) verifies the count implication conditional on the two degree totals.
