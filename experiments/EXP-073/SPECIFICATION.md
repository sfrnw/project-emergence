# EXP-073 · Can large-scale growth tell a self-grown network from a three-dimensional crystal?

30 December 2026 · Aleksandr Safronov, in collaboration with AI

Frozen before any evaluation network is grown. [EXP-072](../EXP-072/SPECIFICATION.md) passed its gates and earned no credit. Its [review](../../reports/negative_results/adversarial_review_exp072.md) showed that a three-dimensional diamond lattice passes the exponent gate between 36 and 64 dots. The review asked for a universal quantity that separates two from three dimensions, a registered three-dimensional rival, networks of matched proportions and fresh shapes at both sizes. This experiment supplies them at 64 and 144 dots.

## Networks

Grow 36 networks with 64 dots and 36 with 144. Use the rule `local_zsw_b8w_eta20` of EXP-048 without any change to its energy, moves or temperatures. Multiply the steps of every stage by N/64, rounded down. At 64 dots this is the original schedule. Starts and seeds come from SeedSequence([73073, 331]). **Keep every network.** No classifier selects and no draw is replaced. If a growth run ends in an error, stop and report it.

Each network gets a shuffled twin with the same number of links at every dot, made as in EXP-072.

**Three-dimensional rivals.** The diamond lattice also has four links per dot. Take periodic blocks of a × b × c cells with two dots each. The small blocks are 3·3·3, 2·4·4 and 3·3·4 cells (54, 64 and 72 dots). The large blocks are 4·4·4, 3·4·6, 3·5·5 and 4·4·5 (128, 144, 150 and 160 dots). All twelve pairs are rivals. **Flat references** are square tori 8 × 8 with 12 × 12, and 8 × 8 with 9 × 16.

## Rules and estimator

The three spin rules, their square-lattice couplings and the simulator are those of EXP-072. Run t = 0.70, 0.76, 0.82, 0.88, 0.94, 1.00 and 1.06, with 10,000 sweeps discarded and 100,000 measured in eight blocks. Lattices get four separate runs each.

Define U and X as in EXP-072 and average U and ln X over networks of one size. Fit quartics in t to the difference of U between the sizes and to the slope of ln X against ln N. At the single upward zero t* read the exponent y. Read U* from a quartic fit to the mean of the two U curves at t*.

| | two dimensions, this class | three dimensions, this class | random networks |
|---|---|---|---|
| y for large N | 7/8 = 0.875 | 0.655 | 0.5 |
| U* for a large torus of equal sides | 0.611 | 0.466 | 0.271 |

Both are universal for a given shape of the sample. The crossing t* is not universal. It is reported without a gate. Finite samples deviate, so the rivals are measured at the same sizes and not taken from the table. Uncertainty comes from 20,000 resamples of whole networks within each size.

## Criteria

* **H114a, exponent.** For each rule |y − 0.875| ≤ 0.06, and the lower end of the 95% interval lies above the largest y among all twelve three-dimensional pairs and above the y of the shuffled twins. A rival or twin without a single crossing sets no bar.
* **H114b, value at the crossing.** For each rule |U* − 0.611| ≤ 0.05, and the lower end of the 95% interval lies above U* of the three-dimensional pair with the same sizes, 2·4·4 with 3·4·6, and above U* of the shuffled twins. The highest U* among all twelve pairs is reported. The pilot shows that this stricter bar would often fail.
* **H114c, repeated shapes.** H114a and the bands on y and U* still hold when each distinct graph up to relabeling counts once, and graphs that appear in the finished networks of EXP-046, EXP-048 or EXP-071 are removed.

Fewer than three distinct new graphs at either size, or a missing or double crossing on the grown networks, makes the hypothesis fail.

## Reported without gates

* The crossings t*.
* Mean distance between dots at both sizes, and the slope of its logarithm against ln N. Flat sheets of fixed proportions give 1/2 and solid blocks 1/3. This tests whether the proportions match.
* The mean number of dots within 1, 2 and 3 steps. A square grid has 5, 13 and 25, the diamond lattice 5, 17 and 41.
* The share of flat links, and how many networks are closed flat surfaces.

## Calibration and power

The pilot used 12 finished networks of 64 dots from EXP-048 and grew six networks of 144 dots with other seeds. It gave y = .875, .873 and .858 and U* = .594, .595 and .581. The hardest of the twelve rivals gave y = .810, .804 and .781. Shuffled twins gave .677 and .657, and no crossing for the majority. The shuffles and the flat references behaved as expected. Resampling the pilot at 36 and 36 networks passed the exponent criterion in all of 60 repetitions and the band on U* in all of them. The strict bar on U* against all twelve pairs passed in 57%, which is why it is no gate. Six donors at 144 dots say little about rare shapes.

## Limits fixed in advance

A pass shows that growth of order on these finite networks is closer to two dimensions than to the registered three-dimensional rivals. It is no proof of a universality class. The growth law favors four links per dot, zero curvature and at most two common neighbors, so locally flat pieces are expected. Links stay fixed while spins move. Three rules on the same networks are not three independent samples. Agreement among rules alone is no evidence, as EXP-072 showed. Budget 20 minutes and 5 MB. A pass lets a separate reviewer consider SCALE 3/4.
