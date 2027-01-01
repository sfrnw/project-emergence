# Independent review of EXP-077 | Loops fit, shapes do not

31 December 2026 · H118a and H118b pass as registered · pure counting is rejected · no stage credit · 18/28

**Decision.** Both gates pass, and they were too weak to notice that counting fails for individual shapes. The result may not be reported as growth choosing shapes by counting.

## Checks by the reviewer

* The protocol, the code and the data were committed in that order. All 440 part files equal the archive. A separate classifier finds the same closures, the same 17 and 25 classes and the same weights, distances, leads and gates. Twelve replays match exactly.
* The equilibrium statement is right. Every connected two-colorable shape with equal classes has exactly two proper colorings, so fixed balanced signs give the same factor to all. Swap proposals and the connectivity rule are symmetric, and the Hastings factors are correct.
* The exact test rejects counting. None of a million draws is as extreme as the sheets of 64 dots, and 13 of a million are at 100.

## The gates were too weak

| Law used to simulate data | Passes at 64 | Passes at 100 |
|---|---:|---:|
| The observed shares taken as the law | 100% | 95.5% |
| Only the commonest shape of each loop length | 100% | 75% |
| Weight 1/Aut² | 99% | 0% |

A fair gate uses the exact test over shapes. Counting recovers 63% and 68% of the log-likelihood between equal shapes and a perfect fit.

## Which shapes miss the prediction?

These groups were chosen after seeing the data. Let s be the square root of N.

| Group | 64 dots, seen / expected | 100 dots, seen / expected |
|---|---:|---:|
| The twisted square, diagonal-s-s-0 | 107 / 48.6 | 54 / 28.2 |
| Shapes with a slanted loop (s/2, s/2) | 5 / 48.6 | 13 / 28.2 |
| Shapes with straight closed lines of s steps | 27 / 45.6 | 36 / 54.9 |

With coefficients fixed at 64 dots, the first and the third feature improve the prediction at 100. The second keeps its direction there and loses its size. In older sheets of 100 dots that group is not depleted.

## A door that is hard to leave is hard to enter

The reviewer held all 17 shapes of 64 dots at T = .50 for 1,143 million steps in total. Shapes with a slanted loop fall apart at .027 per million steps, against .124 for the others (6 and 71 exits, p = 2 × 10⁻⁵). Only 4 of 69 entries lead into that group, where counting gives 20%.

Detailed balance links the two. In equilibrium a shape is entered as often as it is left. A first closure therefore samples weight times exit rate and not weight alone. Weight times the measured exit rates lowers the distance over shapes at 64 dots from .31 to .22. This favors a kinetic cause. It was measured at T = .50, many single rates rest on few exits, and part of the excess of the twisted square stays unexplained.

## Large sizes

Nothing follows for large sheets. The kinetic factors reach about ten at 64 dots, and their trend with size is unknown. Even pure counting has no simple limit at accessible sizes. The share of shapes with a loop below .75 √N is .67 at 10,000 dots and .35 at 20,014, because it depends on the divisors of N. Such a loop can still grow with N, so these shapes are not all tubes.

## Next experiment

Fix the kinetic law first. The first sheet has shape G with probability proportional to exit rate(G) / |Aut G|. Measure the exit rates at T = .43 from prepared sheets of every shape, then predict first closures on fresh seeds and gate the comparison over shapes against counting. Long runs with many closures should test separately whether occupancy returns to 1/|Aut|.
