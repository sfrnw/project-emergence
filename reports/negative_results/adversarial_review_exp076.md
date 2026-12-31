# Independent review of EXP-076 | Straight travel on self-grown sheets

31 December 2026 · H117a, H117b and H117c pass · OBJECTS moves to 3/4, narrowly · 18/28

**Decision.** The registered gates pass. The third OBJECTS check asks whether the effect is free of hidden coordinates and supplied lattices. It is. The words "the sheet is needed" and "particles die" are rejected, and the fourth check is withheld.

## Checks by the reviewer

* The protocol, the code and the data were committed in that order. A separate simulator reproduces every life on all 96 networks and on the twins. Running 200 ticks forward and back is exact on every network.
* Sixteen of the 39 sheets have the shape of one of three pilot sheets on which the rule had been tried. The runs are fresh, while the shapes are not all new.
* The rule uses links only. It also encodes squares through common neighbors, and it was tuned on a square grid. With links alone, with one common neighbor or with distance two no domino survives.

## What the closed sheets add

On a sheet that passes the surface test, straight motion for 200 ticks is a mathematical certainty for 15,776 of 15,776 dominoes. The same holds for collisions with room. The run shows that code and argument agree and that the grown sheets offer enough room.

## What counts as a collision?

Four of the ten head-on classes in the protocol are no collisions. At offset ±2 the two dominoes pass each other in exact superposition. The other six interact. A census on the grid finds 21 encounters that interact, and 9 of them return two dominoes.

| Encounter | Outcome |
|---|---|
| Head-on, offset 0 or ±1 | two dominoes return |
| Head-on, offset ±3 | growth without visible limit |
| Crossing, offset −1 to 1 | two dominoes return |
| Crossing, offset ±2 | about 10 live dots remain, no domino |
| Crossing, offset ±3 to ±5 | growth continues |

With randomly placed pairs on the 39 sheets 34% are two dominoes after 200 ticks and 62% have filled the sheet. A single flipped dot near a domino starts runaway growth in 24 of 72 cases. The dominoes are identical, so their identity through a collision is undefined.

## What happens at bent links?

The protocol called it death when a domino left its straight path. That word is wrong. The author found after the outcome that most such dominoes persist, and the review confirms it.

* Of 24,870 dominoes that left the path, 17,300 (70%) reverse exactly within 80 ticks and retrace their way.
* Averaged over the open networks 59% of all dominoes are clean moving dominoes at tick 1,000, and 35% of the runs have filled the network.
* On the shuffled twins all 1,564 dominoes reverse at once and stay caged on about four dots. Persistence therefore does not separate sheets from twins. **Straight travel does.**
* The registered nearness test is generous. It holds for 90% of starting positions. A tighter one informs more. A bent link touches a current or next dot in 99.9% of the departures and in 18% of the surviving steps. Away from bent links no step in 68,510 fails, which can be proved.

## Other graphs

The diamond lattice and the kagome lattice have no dominoes. On a simple cubic lattice none stays on course. On square tori with 1, 2, 4 and 8 random swaps about 46%, 21%, 1% and 0% do. Ladders and one product graph that are no flat sheets reach 50%. Flatness is therefore not necessary.

## The statement about neighbors only

The argument that rules counting linked neighbors alone have no moving finite pattern is sound. It covers rules of second order with two states and a quiet empty background on the infinite square grid. A test of 20,201 random starts over all 512 rules found no exception.

## Why credit, and how it compares

TIME received its third check for a gas on selected and fixed surfaces. SCALE was held twice, because rival networks reproduced its numbers and the claim about large scales was not shown. Here the twins do not reproduce straight travel, and the reflections on unselected networks were not guaranteed in advance, although they were counted afterwards.

## Next experiment

Register scattering at defects on fresh open networks. Predict from the local links alone whether a particle is thrown back, passes or grows, with swapped tori and twins as rivals. Count all collision offsets.
