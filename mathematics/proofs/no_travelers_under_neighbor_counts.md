# No finite pattern travels under neighbor counts

Status: [FORMALLY VERIFIED] for Theorems 1 to 3 and for the example on the line, in [SecondOrderTravelers.lean](../lean/EmergenceProofs/SecondOrderTravelers.lean); [reviewed](../../reports/negative_results/adversarial_review_lean_travelers.md). The remarks on symmetries and on other rules are proved here in prose only.

## Setting

A cell of the infinite square grid is linked to its four nearest neighbors. A state consists of two configurations, the previous one p and the present one q, each with finitely many live cells. The state is nonempty if at least one of the two has a live cell. One tick maps (p, q) to (q, r) with

r(v) = F(q(v), n(v)) XOR p(v),

where n(v) is the number of live linked neighbors of v in q. The table F is any function of a bit and a number from 0 to 4 with F(0, 0) = 0. There are 512 such tables.

A state **returns** after T ≥ 1 ticks with shift (a, b) if both of its configurations then look as at the start, moved by (a, b).

## Theorem 1 (no traveler)

*If a nonempty finite state returns after T ≥ 1 ticks with shift (a, b), then a = b = 0. Moreover F(0, 1) = 0.*

## Theorem 2 (what repeats in place)

*Let F(0, 1) = 0. Every finite state stays inside each rectangle that contains it, and it returns in place after at most 4^(mk) ticks if the rectangle has m columns and k rows.*

*Let F(0, 1) = 1. No nonempty finite state ever returns, not even in place. From some tick on, each of the four sides of the live cells moves outward by exactly one row or column per tick.*

So the single entry F(0, 1) decides. Either every finite pattern repeats in place, or no nonempty one does. The other eight entries do not matter.

## Proof

Only two facts about the reaction R(q)(v) = F(q(v), n(v)) are used. A dead cell without live neighbors does not react. A dead cell with exactly one live neighbor reacts with the constant c = F(0, 1).

**Lemma A (light cone).** Let h be a function on the cells that changes by at most one along a link. If h ≤ m on all live cells of a state, then h ≤ m + t on all live cells after t ticks. *Proof.* A cell with h > m + 1 is dead now, was dead before, and has only dead neighbors. It does not react and stays dead.

Now let h be one of the four functions x, −x, y, −y. Every cell has a neighbor where h is larger by one, and exactly one neighbor where h is smaller. A cell above the largest height a of the present configuration can therefore touch at most one live cell, and it touches one only if its height is a + 1.

**Lemma B (c = 0).** If h ≤ m on all live cells of the state, the same holds at all later ticks. *Proof.* A cell with h > m is dead in both configurations and has at most one live neighbor. It does not react.

**Lemma C (c = 1).** Let a be the largest height in the present configuration, and suppose the previous one has no cell above a. Then the same is true one tick later with a + 1. *Proof.* The cell above a highest cell was dead before and sees exactly one live neighbor, so it is born. By Lemma A nothing appears above a + 1.

We say that the side h **rises** in such a state. By Lemma C a rising side rises for good, by one row per tick. If a nonempty finite state does not rise, then its previous configuration has a cell higher than all cells of the present one. This covers an empty present configuration as well. In that case the next tick shows the previous configuration again and the side rises from then on.

Finite nonempty states stay finite and nonempty, since influence crosses one link per tick and the rule can be run backward.

**Lemma D (c = 1).** Let b(t) be the largest height in the previous configuration at tick t. As long as the side has not started to rise, b(t) ≤ b(0) − t. *Proof.* If the state at tick t does not rise, the present configuration lies strictly below b(t). It is the previous configuration of tick t + 1.

*Theorem 1 for c = 0.* Let m be the largest value of h over all live cells of the state. After T ticks the largest value is m + s, where s is the shift in the direction h. Lemma B gives s ≤ 0. For the four sides together a = b = 0.

*Theorem 1 for c = 1.* Consider one side h with shift s. If it rises at the start, then s = T by Lemma C. If it does not rise at the start, it does not rise at tick T either, since the state there is a copy. It never rose in between, since rising is permanent. Lemma D gives s ≤ −T. Hence |s| ≥ T for every side, so |a| ≥ T and |b| ≥ T. The functions ±x ± y change by one along a link, so Lemma A gives |a| + |b| ≤ T. Together 2T ≤ T, which contradicts T ≥ 1. No return exists.

*Theorem 2 for c = 0.* Confinement is Lemma B for the four sides. The rule can be run backward, so two equal states have equal predecessors. Among the first 4^(mk) + 1 states two coincide, and stepping back from them shows that the start occurs again.

*Theorem 2 for c = 1.* It remains to show that each side starts to rise at some tick. Suppose the side x never does. By Lemma D all live cells of tick t have x ≤ B − t with a fixed B. By Lemma A they also satisfy −x ± y ≤ m + t. Adding the two gives ±y ≤ m + B for all ticks, so y stays bounded. But the side y either starts to rise and passes every bound, or it falls by one row per tick and passes every bound in the other direction. This is a contradiction. The other three sides follow by symmetry. QED.

**What this adds to the first version.** The argument in the experiment report compares the top rows of consecutive ticks. It is correct, and for F(0, 1) = 1 it already excludes returns in place. Two questions stayed open there. Does every pattern repeat when F(0, 1) = 0? The counting argument for c = 0 in Theorem 2 answers yes. Must a pattern grow when F(0, 1) = 1? The last paragraph of the proof answers yes, since no side can fall forever.

## Theorem 3 (other dimensions)

*Theorem 1 holds on the grid Z^d for every d ≥ 2.* Two coordinates suffice for the proof. The Lean version covers every locally finite graph with two such axes and every reaction with the two facts above. Rules that see how the live neighbors are arranged are included, as long as all four single neighbors have the same effect.

**The line is different.** For d = 1 let a cell react if exactly one of its two neighbors is live. The state with one live cell at 0 before and one at 1 now moves by one link per tick forever. In the proof above one coordinate gives |s| = T, which the light cone allows.

## Remarks proved in prose

* **Turned and reflected returns.** Let a state return as its image under a symmetry g of the grid. The counting rule commutes with g. Some power of g with exponent k ≤ 4 is a translation, so the state returns after kT ticks with a shift. Theorem 1 applies. For F(0, 1) = 1 there is no such return, and for F(0, 1) = 0 the power g^k is the identity.
* **Eight surrounding cells.** With diagonal neighbors a cell above the top row can see up to three live cells, and the theorem fails. [Dominoes](domino_runs_on_square_surfaces.md) travel under such rules.
* **F(0, 0) = 1.** Then the empty plane does not stay empty and patterns are not finite. The theorem says nothing about this case.

## Checks

[Tests](../../tests/test_lean_travelers.py) run all 512 tables from random nonempty starts in a square of four cells with a separate program. The [Lean statements](../lean/CheckTravelers.lean) are compared with expected types.

## Prior art

E. Fredkin's construction of reversible rules by XOR with the previous state is described by N. Margolus (Physica D 10, 1984, 81–95) and T. Toffoli and N. Margolus (Physica D 45, 1990, 229–253). For ordinary rules of first order with eight neighbors, D. Eppstein (Growth and decay in Life-like cellular automata, 2010, arXiv:0911.2890) shows that patterns cannot escape a bounding box if births need at least four neighbors, that a single live cell grows by one cell per side and tick if one neighbor suffices for birth, and that there are no spaceships when the bounding box cannot shrink. Our Lemma B follows the same idea. A. Yu. Vlasov (arXiv:1407.6553) counts the live cells that grow from a single cell under rules of second order. Two of his rules read the four linked neighbors and have F(0, 1) = 1. We did not find Theorem 1 in the literature. Our search covered open sources only.
