# EXP-076 · Can a particle live on a sheet that wired itself?

31 December 2026 · Aleksandr Safronov, in collaboration with AI

Frozen before this rule runs on any network of EXP-075. [EXP-007l](../../reports/daily/2026-12-24_session23_technical.md) earned OBJECTS 2/4 with moving patterns on supplied grids. The [review](../../reports/negative_results/adversarial_review_session23.md) capped the score there. This experiment uses the 96 archived networks of [EXP-075](../../reports/daily/2026-12-31_exp075_technical.md), which grew without coordinates. Of these 39 are closed flat sheets and 57 are open, with links that are not flat.

## The rule

Every dot is live or dead. Two dots are **close** if a link joins them, or if they are not linked and share at least two neighbors. On a flat sheet these are the four neighbors and the four dots across a square. Let c be the number of live close dots. The next state is

next = (dead now and c in {2, 3, 5, 6, 7}) XOR previous.

The rule reads links only. It has no directions, no coordinates and no list of squares. It undoes itself when the last two states are swapped.

**The particle.** Take a square u, x, y, v with links u–v and x–y. If u and x were live one tick ago and v and y are live now, the pair moves one link per tick from (u, x) to (v, y) and straight on. Straight on from u through v is the neighbor of v that shares only v with u. We call this pattern a domino.

The rule was chosen on a square grid. A search of 65,536 rules of this form with no birth from 0 or 1 found moving patterns in 18,845. A survey of 1,439 of them ranked collisions of the commonest pattern. Four rules tied for the best share of surviving pairs. This one has the fewest births from live dots, namely none. It was then tried on networks of EXP-074 and on pilot sheets.

## Measurements

**Motion.** On every network start each domino alone, in every place and direction, and follow it for 200 ticks. It lives as long as the live dots are exactly those of the predicted domino.

**Collisions.** Thirteen classes are fixed by their course on an infinite grid. Ten are head-on, with sideways offset −2 to 2 and starting gap 4 or 5. Three are crossings with offset −1 to 1. In each class both particles survive on the grid and separate after 4 to 10 ticks, some at right angles to their old path. On each closed sheet use every start frame, that is every dot, first direction and side. Unroll the sheet from the frame by following links and squares, place the two dominoes, and run the rule on the sheet. The outcome is **right** if the live dots of both states equal the grid prediction at the tick of separation. A placement has **room** if all dots that are live at some tick up to separation, and all their close dots, stand for different grid places.

**Rivals.** Open networks as they are. For each closed sheet a shuffled twin with the same degrees, made as in EXP-072.

## Criteria

* **H117a, motion.** On all 39 closed sheets every domino lives for 200 ticks.
* **H117b, collisions.** Every placement with room is right. At least 10 sheets have room for all thirteen classes. Averaged over the 39 sheets, at least 75% of all head-on placements are right, with or without room.
* **H117c, the sheet is needed.** Averaged over the 57 open networks at most 25% of the dominoes live for 40 ticks. On the shuffled twins at most 1% do. In open networks at least 95% of the deaths within 40 ticks happen where a link that is not flat touches a live dot of the domino, a dot it is about to enter, or a dot close to one of these.

Report without gates the median life, the share by shortest closed loop, and what remains after a death.

## What is known in advance

On a flat sheet the first and second criteria can be proved. A sheet looks like a grid as long as nothing meets itself around a loop, so a pattern with room must follow the grid. The run checks that the grown sheets offer that room and that code and argument agree. The third criterion is empirical. In trials on EXP-074 the dominoes lived for 40 ticks on all 17 closed sheets. On 19 open networks between 0 and 27% did, with median lives of 2 to 4 ticks, and none did on shuffled twins. On nine pilot sheets of 100 and 144 dots 76% to 100% of head-on placements were right.

**No particle without the diagonal.** Rules of the same kind that count only linked neighbors have no moving finite pattern on a grid. If a dot with one live neighbor stays unchanged, no pattern leaves its bounding rectangle. If it is born, look at the top row of the live dots. It either rises by one row in every later tick or falls by at least one row in every tick. The same holds for the sides. A moving pattern would thus travel at least one row and one column per tick, while influence crosses one link per tick. The full argument goes into the report.

## Limits fixed in advance

The network does not change while the particles move, and the particles do not act on it. The rule for the particles is chosen by us and is different from the rule that grew the sheet. Closed sheets are selected by a surface test. A pass lets a separate reviewer consider OBJECTS 3/4. Seeds for the twins come from SeedSequence([76076, 349]). Budget 30 minutes and 5 MB.
