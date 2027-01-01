# Are the open networks closed surfaces with extra handles?

31 December 2026. Frozen before the networks of EXP-073 and EXP-074 are read this way.

[EXP-075](../../../../reports/daily/2026-12-31_exp075_technical.md) left 57 networks open. Their links are flat almost everywhere, and nobody has said what the flaws are. An exploratory look at those 57 suggests an answer. Around most dots with a flaw exactly one corner lacks its square. If the missing corners are joined into larger faces, the network is a closed surface. By Euler's formula such a surface has more handles or crosscaps than a torus or a Klein bottle.

## Statement to prove

Let a connected network with four links at every dot be drawn on a closed surface so that all faces are discs. If the faces have k(1), k(2), ... sides, then the sum of k − 4 equals −4 chi, where chi is dots minus links plus faces. Hence with no face shorter than four sides, a single face that is not a square forces chi below zero. A flaw cannot sit on a torus or a Klein bottle. **It is not a local tear. It costs a handle or a crosscap.**

## Reading

[read.py](read.py) reads links only. It keeps the largest set of squares with at most two at every link, at most one at every corner and no three links closing up at a dot, and then joins the missing corners into faces. Where dots or links allow several ways, it takes the most faces. This can only raise chi. The number of extra handles is h = −chi. A handle counts as two and a crosscap as one. Different choices of squares may change h. Every network is read once without and six times with random tie-breaking.

Any graph can be drawn on some surface, so chi below zero alone would say nothing. The content is in the share of dots whose circle of four links is dictated by squares.

## Networks

All final networks of EXP-073 (36 with 64 dots, 36 with 144) and the arms short, long, large short and large long of EXP-074 (24, 24, 36 and 36). A network is eligible if it is open, two-colorable and has four links at every dot. For each eligible network one shuffled twin with the same two colors is made by 20 accepted or refused switches per link (seed 98001).

## Criteria

* **Reading.** At least 90% of the eligible networks can be read with at most 5% doubtful dots, and in at least 90% of those the seven readings of h differ by at most 2. At most 10% of the twins can be read with at most 5% doubtful dots.
* **Shorter trips.** Among eligible networks of 144 dots in EXP-073 and separately of 100 dots in EXP-074, networks with more handles have a shorter mean distance between dots. Spearman's correlation is at most −0.4 with one-sided p below .01 in both groups.

Report without gates h by size and schedule, the number of large faces, the correlation of distance with the number of bent links, and h along the 36 fixed-sign runs of EXP-075, repeated from their seeds, once per million steps.

## Known in advance

On the 57 open networks of EXP-075 the reading worked for all 56 eligible ones, with at most 7% doubtful dots, and repeated readings mostly differed by at most 1. The correlation with distance was −.66 at 144 dots, −.33 and −.52 in the two arms of 100. The second criterion may therefore fail at 100 dots. A failure of the first would mean that these networks are not surfaces. No stage credit is at stake.
