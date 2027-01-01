# When a second-order rule runs its history backward

Status: [FORMALLY VERIFIED] in [HistoryReversal.lean](../lean/EmergenceProofs/HistoryReversal.lean); [reviewed](../../reports/negative_results/adversarial_review_lean_travelers.md) as correct and classical. The general statements are a special case of known facts on reversible maps.

## Setting

A rule of second order computes the next state from the last two, x(t+1) = Φ(x(t), x(t−1)). We assume that for each fixed present state q the map p ↦ Φ(q, p) is its own inverse. The rule next = R(now) XOR previous is an example. A **history** is a family of states x(t), one for every integer t, that obeys the rule. For the XOR rule every pair of states extends to exactly one history.

The equation can be read in both directions, x(t−1) = Φ(x(t), x(t+1)). So if x is a history, then t ↦ x(n − t) is a history as well, for every integer n. A history has a **mirror** at n/2 if x(n − t) = x(t) for all t.

## Theorem 1 (the two causes)

1. *There is a mirror at the tick m if and only if Φ(x(m), x(m−1)) = x(m−1). For the XOR rule this means R(x(m)) = 0. The state x(m) is silent, no cell reacts.*
2. *There is a mirror halfway between m and m + 1 if and only if x(m+1) = x(m).*
3. *If a history shows two consecutive states somewhere again in reversed order, then it has a mirror, and hence one of the two causes above.*

*Proof.* Two histories that agree at two consecutive ticks agree everywhere, since the rule determines the state after and the state before. For 1, the histories x(t) and x(2m − t) agree at m, and they agree at m − 1 exactly if x(m+1) = x(m−1). For 2, compare x(t) and x(2m + 1 − t) at m and m + 1. For 3, let x(s) = x(r+1) and x(s+1) = x(r). Then x(t) and x(s + r + 1 − t) agree at s and s + 1, so there is a mirror at (s + r + 1)/2. If this number is an integer, 1 applies. Otherwise 2 applies. QED.

## Theorem 2 (runs with a beginning)

*Let the present state at tick m of a run be silent. Then the next state equals the previous one, and at tick m + k the run shows the state of tick m − k, for every k back to the start. In particular this happens for a counting rule with F(0, 0) = 0 whenever the present state is empty.*

Silence is weaker than emptiness. In the rule with births at 2, 3, 5, 6 and 7 a single live dot is silent, and so is every state in which each dead dot sees 0, 1, 4 or 8 live close dots.

## Theorem 3 (two mirrors)

*Let a history have a mirror at n/2. It has a mirror at n'/2 if and only if it repeats after n' − n ticks.*

*Proof.* If both mirrors exist, x(t + n' − n) = x(n' − (n − t)) = x(n − t) = x(t). Conversely x(n' − t) = x(n − t + (n' − n)) = x(n − t) = x(t). QED.

So a run that meets two silent states repeats forever. This is what happens to a domino that is thrown back at both ends of its way.

**On the square grid** let F(0, 0) = 0 and F(0, 1) = 1 for a rule that counts linked neighbors. The empty state is the only finite silent state, because the cell above a highest live cell reacts. The history of a nonempty finite pattern has at most one mirror. Two would make it periodic, which [the theorem on travelers](no_travelers_under_neighbor_counts.md) excludes.

## Prior art

The state pair moves by the map L(p, q) = (q, Φ(q, p)), and the exchange S(p, q) = (q, p) satisfies S L S = L⁻¹. So S is a reversing symmetry, and mirrors correspond to points of the orbit fixed by S or by L S. This paragraph is not part of the formal version. J. S. W. Lamb and J. A. G. Roberts (Physica D 112, 1998, 1–39, Theorem 4.2) state for such maps that an orbit is symmetric exactly if it meets these fixed sets, and that it meets them in two points exactly if it is also periodic and not a fixed point. They call these results folklore and mention R. DeVogelaere (1958). The new part here is only the translation into silent and repeated states and the case of the grid.
