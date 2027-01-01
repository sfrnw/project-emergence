# EXP-079 | Doors into a shape

1 January 2027. Stage one frozen before implementation. A second lock will publish
the predictions, power, sampling budget, tests and new seeds before growing even
one evaluation network. No credit at stake. EXP-077 is development only.

## Question and prediction

At the first perfect sheet, is shape G drawn with probability proportional to
r(G)/|Aut G|? Rivals are 1/|Aut G| and equal shapes. Use all 17 and 25 A01
bipartite classes at 64 and 100 dots, respectively. Use EXP-077 fixed balanced
signs and moves at T = 0.43. Observe every step at this temperature. A sheet S
passes the closed flat square surface test with all signs properly alternating.
D means at least ceil(0.08 times 2N) bent links (11 or 16), absolute curvature
above 1e-9. D is an operational boundary near the observed 10% open plateau.
Neither its mixing nor loss of memory is assumed proved.

r(G) is the probability per step on a perfect sheet that the next excursion hits
D before ANY visit to S, including a return to G. A hold scores zero. In a
reversible stationary chain, reverse each path from S to D with interior outside
both sets. This equates its stationary flux with that of D to S ending in G.
All perfect properly signed sheets have equal energy. Their compatible label
counts are 2 ((N/2)!)^2 / |Aut G|. Relabeling and global sign reversal give
the same r throughout each class. Thus the formula is exact for entries from D
in the stationary sequence of such passages. For first hits from a hot start
we additionally hypothesize one rapidly mixing disordered basin, rare closures
relative to mixing, negligible direct early hits and negligible distortion by
censoring. Fast conversions before disorder invalidate counting every departure.
Rapid recrossings of D with shape memory, long lived disordered subpopulations
or entrance biases can defeat the first-hit prediction even with reversibility.

## Exit measurement

For each prepared A01 representative with fixed checkerboard signs enumerate
all legal first changes. Sum proposal probability times Metropolis-Hastings
acceptance, including adds, deletes, global and local switches. Sample from
these masses conditional on change. Continue independently with the original
law until D or S, recording elapsed steps and outcome (including other shapes).
Multiply the fraction reaching D by the total mass. Give binomial intervals.
No weights inferred from growth. Verify first-step masses independently and
check permutations and continuation against reference moves.

Feasibility pilot, seed namespace [79079,1,N,temperature in hundredths,
zero-based lexicographic shape index,trial]. Start with 32 changed departures
per class at .43 and 8 at .50 as a temperature control. Save partial results.
If a continuation reaches 2 million steps without either boundary, pause and
report it, never count it as a failure. Pilot cost ceiling 4 worker-hours,
six workers at most. Use pilot timing and uncertainty to fix independent
production effort in a further lock. The .50 arm cannot supply .43 rates.
The previous .50 estimate around 0.1 exits per million steps would cost about
4,200 million attempts for just ten exits per class even at that rate.
EXP-077 took 183,215 summed seconds for 29,606 million cold steps plus starts.

## Falsification

Gate a multinomial goodness-of-fit test over individual shapes at each size
with exact null sampling, reporting Monte Carlo uncertainty. Require predictive
advantage over both rivals for positive evidence. Separate rejection of the
frozen probabilities from uncertainty about true rates. Assess power against
both rivals and the EXP-077 empirical law before the growth lock. No changing
D or merging classes in response to results. Archive all sizes and failures.
