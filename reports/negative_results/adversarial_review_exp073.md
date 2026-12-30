# Independent review of EXP-073 | The gates pass, the large scale stays open

30 December 2026 · H114a, H114b and H114c accepted with scope · SCALE stays at 2/4 · 17/28

**Decision.** The three gates pass honestly between 64 and 144 dots. They do not test the claim about large scales. Distances grow almost as in a solid, flatness falls with size, and a rival that is not two-dimensional at large scale gives the same exponent.

## Checks by the reviewer

* The protocol, the code and the data were committed in that order. All chain seeds and all 72 twins regenerate exactly. Ten networks, three with 64 dots and seven with 144, grew again without a single difference.
* Seven ways of fitting give exponents between .825 and .903, all inside the registered band. A separate simulation of 18 networks per size gives .843, .829 and .832, against .848, .831 and .829 from the stored data for the same networks. The largest deviation is 3.5 standard errors.
* The first version of the comparator halved the deviation for the crystal, which has few repeats. The protocol did not mention this. Without halving the maximum is 3.15 in the reviewer's test, below the limit of 5. The halving is removed.

## Rivals outside the protocol

| Pair | Distance slope | y for Ising, majority, three states |
|---|---:|---|
| Grown networks, 64 to 144 | .361 | .857, .844, .837 |
| Compact diamond blocks | .33 to .37 | .72 to .81 |
| Simple cubic blocks, three pairs | .30 to .34 | .71 to .76 |
| Diamond slab, 2·4·4 to 2·6·6 cells | .448 | .847, .840, .840 |
| Diamond rod, 2·4·4 to 3·3·8 cells | .455 | .856, .867, .854 |
| Square torus, 2 swaps per 64 dots | .397 | .855, .841, .838 |
| Square torus, 4 swaps per 64 dots | .366 | .839, .824, .826 |

The exponent separates the grown networks from compact solid blocks. It does not separate them from a slab, which is two-dimensional at large scale, or from a rod. **Shortcuts are the serious rival.** At a fixed density they destroy flat distances in large networks. For such tori the distance slope between 144 and 576 dots is .32, against .50 without swaps, and y is still .849, .849 and .845.

## Drift with size

| Steps relative to the protocol | Flat links, 64 dots | Flat links, 144 dots | Two-colorable, 64 | Two-colorable, 144 |
|---|---:|---:|---:|---:|
| 1/4 | .818 | .711 | 14 of 20 | 2 of 20 |
| 1/2 | .877 | .750 | 18 of 20 | 8 of 20 |
| 1, archived | .893 | .781 | 35 of 36 | 28 of 36 |
| 2 | .943 | not run | 20 of 20 | not run |

At equal steps per dot the larger networks are always worse, and both sizes still improve with more steps. Size and quality of cooling are therefore mixed.

**A warning from 256 dots.** With a quarter of the steps the reviewer grew ten networks of 256 dots. Between 144 and 256 dots y falls to .766, .727 and .767, with 95% intervals .71 to .81, .67 to .78 and .72 to .80. The distance slope is .255. The same short schedule had given .841, .823 and .826 between 64 and 144, inside the registered band. That success did not carry over to the next size. These networks are poorly cooled and few, so this is no proof that well-cooled ones would fail.

## What a third check needs

Networks of 64, 144 and 256 dots or more under a series of longer schedules at each size, compared only at equal density of defects or after convergence. The distance slope and y should both be gates, and tori with a fixed density of shortcuts should be registered rivals. If the distance slope rises toward 1/2 with better cooling, credit becomes realistic. If it stays near 1/3, this growth law does not make large flat sheets.
