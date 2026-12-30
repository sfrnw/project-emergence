# EXP-071 · Does time get a direction on a surface that grew by itself?

30 December 2026 · Aleksandr Safronov, in collaboration with AI

Frozen before any new surface is grown. [EXP-020c](../EXP-020c/SPECIFICATION.md) earned TIME 2/4 on a supplied square grid. The [review of EXP-022b](../../reports/negative_results/adversarial_review_exp022b.md) refused a third check because its surfaces came from a rule that puts flat geometry in by hand. SPACE 3/4 now rests on surfaces from the rule of [EXP-046](../../reports/negative_results/adversarial_review_exp046.md) and [EXP-048](../EXP-048/SPECIFICATION.md), which passed the check for hidden geometry. This experiment repeats the time question on fresh surfaces of that kind.

## Surfaces

Use the unchanged rule and schedule `local_zsw_b8w_eta20` of EXP-048 at commit cff9025. Draw new starts from SeedSequence([71071, 311]), 12 runs with 36 dots, 24 with 48 and 48 with 64. Keep every terminal graph. A graph enters the dynamics if and only if the strict classifier of EXP-048 calls it a closed flat surface and every dot has a unique straight partner for each link. Report every exclusion and its reason. No replacement draws. The test needs at least 5, 10 and 5 surfaces at 36, 48 and 64 dots. Fewer at any size makes the result inconclusive.

## Motion

Each dot has four ports, one per link, and each port holds a particle or none. The adjacency matrix alone defines the motion. Two links u–v–w continue straight if v is the only common neighbor of u and w. One tick has two parts.

1. **Meet.** Exactly two particles at a dot, on straight partner ports, move to the other two ports. Exactly two on ports that are not partners turn back. In all other cases every particle goes straight on.
2. **Move.** Every particle crosses its link.

Both parts are bijections, so the tick has an exact inverse. Controls on the same graphs and starts are **free motion** (no meeting rule) and the **line rule**, where only the first of the two meeting cases acts. The line rule conserves the signed current along every straight closed route ([Theorem 21](../../mathematics/proofs/coordinate_free_emergent_surface_reversibility_theorem.md)). The main rule breaks this conservation.

## Start and measurement

For each surface draw 64 starts from the same seed sequence. Choose a random dot and order all dots by graph distance from it with random ties. Ports in the near half are filled with probability 0.95 and ports in the far half with probability 0.05. The coarse quantity m is the mean filling of the near half minus that of the far half. It starts near 0.9 and is zero when the two halves are mixed. No coordinates enter.

Run 96 ticks. From tick 64 rewind 64 ticks with the exact inverse in three versions, untouched, after flipping one random port at the chosen dot, and after flipping a second random port at a random neighbor of that dot. The return is m at the end of the rewind divided by m at the start. Also run 96 ticks of the inverse directly from the start.

**Prediction from two-coloring.** On a bipartite surface the particles split into two classes that never meet. A change of one port stays in one class. One flip can therefore spoil half of the return at most, and two flips on neighboring dots can spoil all of it.

## Criteria

All sizes must pass separately. Averages over starts come first, then over surfaces.

* **H111a, exact law.** Zero errors in every untouched rewind, in particle number, in the cone (no difference farther than t links after t ticks), in the class separation, and under a random relabeling with a full rebuild from the relabeled matrix.
* **H111b, one-way mixing from a special start.** For the main rule the largest |m| over ticks 33 to 96, averaged over starts, has a mean of at most 0.30, and the start-averaged m stays at or below 0.18 in absolute value on every surface and tick of that window. Running the inverse law from the same starts meets the same two limits, and the two means of the largest |m| differ by at most 0.05. Free motion exceeds 0.80 in the same maximum, because it revives.
* **H111c, the return is fragile and comes in halves.** The mean return after one flip lies between 0.42 and 0.58, and after two flips between −0.10 and 0.12. With free motion the mean return after one flip is at least 0.97. On every surface the ordering free > one flip > two flips holds for the main rule and the free control.

Failure of any part rejects that hypothesis. The line rule is descriptive.

## Development data and power

All limits were chosen on the 29 archived surfaces of EXP-046 and EXP-048 that satisfy the straight-partner condition (8, 18 and 3 by size). There the main rule gave means of 0.22, 0.21 and 0.15 for the largest |m|, worst single-surface averages of 0.05, 0.14 and 0.04, returns of 0.50, 0.52 and 0.51 after one flip and 0.00, 0.05 and 0.00 after two. The spread between surfaces is at most 0.02 for the returns. If fresh surfaces resemble these, five per size give a power above 0.99 for each limit. A failure would then mean that the effect does not transfer.

## Claims and limits

If all three hypotheses pass and an independent review agrees, TIME may be considered for the check against hidden geometry. The motion runs on a finished surface and does not act back on it. The direction of time comes from the special start, since the inverse law mixes in the same way. A random network could show the same behavior, so no claim is made that flat space is needed for it. Finite systems only. Budget 15 minutes and 15 MB.
