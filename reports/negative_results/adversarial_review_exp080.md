# Independent review of EXP-080 | Two walkers that rewrite links

2 January 2027 · H120a, H120b, H120c and H120d pass · REALITY stays at 1/4

**Decision.** The registered gates pass and the numbers reproduce. I withhold a second REALITY check. A fixed sheet with one bit per link shows the same mutual action, and the pairs that act on each other are the ones that wear the sheet out.

**Supported sentence.** Under one chosen reversible rule with stored directions, two walkers placed by hand on a closed grown sheet can change each other's path through the links they rewrite, but walkers on crossing lines wear the sheet out.

## What holds

* Protocol 17eb15e, code ba7990a, data f89f4e6 and checker ec15e08 came in this order. Nothing changed after the data.
* My own simulator matches 9,600 free pairs, 3,900 tied pairs and 960 pairs on twins in every recorded column. It undid 1,152 of 1,152 runs of 300 ticks with one to six walkers. In 780 fresh lone runs every walker on a two-sided sheet left it flat exactly at ticks L−1 and 2(L−1).
* The result does not hang on the cut in distance or time.

| Smallest allowed distance | Mutual pairs, mean of 39 sheets | Lowest sheet |
|---|---:|---:|
| 2 | 39.3% | 23.3% |
| 3, as registered | 18.9% | 8.5% |
| 4 | 5.2% | 1.25% |

At distance 3 the share is 18.7% after 30 ticks and 18.9% after 60 and 120.

* A stricter test holds as well. I let the partner repeat what it writes when undisturbed. In all 2,947 registered pairs at least one course then differed from the true run within 60 ticks. So the effect of one walker on the other alters what the other does to it.

## What is overstated

* **Crossing lines decide.** On two-sided sheets all 3,931 pairs on crossing lines were mutual and none of the 4,069 on parallel lines.
* **The sheet must be closed.** On a grid of 97 by 101 dots, before anything wraps around, 7,056 starts gave 864 changes in one direction and no mutual one.
* **Stored directions carry a lattice.** The ports keep the directions of the first sheet. If a walker read them again from the current links it would be stuck at once, because its own dot had no ring after any of its first five ticks (0 of 5,850). With random ports on the shuffled twins 99.3% of the pairs were mutual and 13.5% without contact. Ports are needed. Flatness is not.
* **Settled in advance.** The silent partner cannot act without contact. Walkers on twins can only bounce. The return of the sheet is a theorem.
* **The tied rival is weak.** Its refused exchanges leave cuts unfinished. Even a lone tied walker keeps only 70% of the corners after 60 ticks.

## A better rival

Nobody moves a link. A walker flips a bit on the link it crosses. If the link on its hand side is marked, it steps across it and changes hands. This is exactly reversible, never moves more than two links and keeps the sheet perfect. It gives 26.4% mutual pairs without contact, on the lowest sheet 5.25%, and passes the stricter test too. Bits in cells therefore reproduce the mutual action. What links add is another global shape and now and then a long jump.

## Wear

| Corners left, two-sided sheets | 100 ticks | 1,000 | 10,000 |
|---|---:|---:|---:|
| Parallel lines | 94% | 92% | 95% |
| Crossing lines | 86% | 41% | 8% |

A random network has about 6%.

## Proofs

Theorems B, B′ and C are correct, C trivially so. Lemma 0 had to cover blind dots and the case in which the two hand-side ports are linked to each other. Theorem 1 wrongly claimed three broken squares at every tick. Right after the start and right before the end there are two. Theorem A holds for local rules only. The [proofs](../../mathematics/proofs/links_or_cells.md) are corrected. The claim in the protocol that no result depends on the numbering of ports fails for starts at blind dots (155 of 2,496 runs changed, against 0 of 3,204 starts at dots with a ring).

## Earlier work

Slip, gliding dislocations and Burgers vectors are textbook physics. Theorem 1 is the shear of a cylinder by one step, as in Dehn twists of square-tiled surfaces. Reversible particles that change their lattice are known in [one dimension](https://arxiv.org/abs/nlin/0506065) and, with Pachner moves, in [two](https://arxiv.org/abs/1002.4841). Reversible local rules on changing graphs have a [general theory](https://arxiv.org/abs/1502.04368). New at most are this rule, its counts on self-grown networks and the relay in Theorem B. I read abstracts and searched briefly, so this is no claim of priority.

## Sentences I reject

Matter and geometry act on each other. The sheet stays a sheet. Links do what bits in cells cannot. A fixed sheet does worse. Mutual action shows a flat space. Walkers feel curvature or gravity. One rule makes space and matter.

## What would count

One local rule that grows the sheet and moves the patterns, with directions read from the current links at every tick. Patterns arise by themselves. Crossing pairs keep 95% of the corners after 10,000 ticks. Mutual change occurs before any line closes. The rival with one bit per link fails at least one named measurement.
