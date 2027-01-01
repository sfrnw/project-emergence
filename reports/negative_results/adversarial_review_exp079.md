# EXP-079 | Independent skeptical review

1 January 2027 · Role 6 · No stage credit

**Reject the frozen first-closure forecast.** One shape appeared in 49 of 100 fresh closures at 64 dots. The forecast expected 24.50. At 100 dots only 19 of 32 runs closed in time, too few to distinguish the forecast reliably from counting. I veto a claim that the measured exits explain the first shapes grown from hot starts. The stationary path-reversal identity survives this test.

## What was locked and what I checked

The [specification](../../experiments/EXP-079/SPECIFICATION.md) preceded the implementation. The [exit budget](../../experiments/EXP-079/EXIT_LOCK.md), [analysis](../../experiments/EXP-079/ANALYSIS_PLAN.md), [growth protocol](../../experiments/EXP-079/GROWTH_METHOD.md), [allocation](../../experiments/EXP-079/ALLOCATION.md) and [pause amendment](../../experiments/EXP-079/AMENDMENT_1.md) are in the history before the [final predictions](../../experiments/EXP-079/GROWTH_LOCK.md) at `aec161d`. The [growth archive](../../results/EXP-079/summary.json) follows at `6d6a875`. Some production exit counts were visible before the allocation lock. The lock appropriately treats the synthetic permutation comparison as exploratory.

I reviewed the design and code before inspecting the outcomes. For this audit I independently recomputed the following without importing the experiment's scoring code.

* I matched all 132 [final graphs and sign arrays](../../results/EXP-079/graphs.npz) to their reported status using canonical graph forms against A01 representatives, checked the automorphism counts, regenerated the signs and checked all run indices. The 17 and 25 templates are distinct within size. I used the A01 templates, so this check alone cannot establish completeness of that census.
* Across the [pilot](../../results/EXP-079/pilot.json), [production blocks](../../results/EXP-079/exits.json.gz) and growth starts I regenerated 169,748 distinct continuation or initial dynamics seeds. I checked the trial counts, outcomes, rate intervals, normalized weights and synthetic prefixes against the [forecast](../../results/EXP-079/forecast.json). All 328 production blocks are accounted for. The archived [pause prefixes](../../results/EXP-079/pauses.json) agree with the completed rows up to the unresolved outcomes, whose moves and seeds match.
* I recomputed both statistics for all three laws using relative entropy and differences of log scores, reproduced the Monte Carlo exceedance counts, checked their binomial intervals and reproduced the permutation counts and posterior sensitivity summaries. Matching the same random streams checks implementation and arithmetic. It provides no additional independent sample.
* With the original EXP-048 reference kernel one attempt at a time in the cold phase, I recovered the earliest 64-dot closure, seed index 1 at step 558,250, including the exact final adjacency matrix. I also replayed production trial 583 of `torus-100-7-1` from its archived first move and seed through the original pause to its first disorder hit at continuation step 3,708,250. This was a spot check. I did not replay every trajectory. The [tests](../../tests/test_exp079.py) include a restart case and comparisons of sparse and full updates. The [first-move comparator](../verification/check_doors_079.py) and [archive checker](../verification/check_079.py) give further reproducible checks.

## Where reversibility applies

For a prepared four-regular sheet with N vertices and m links, each legal global switch has proposal mass 0.035/[m(m−1)]. Each eligible shared center of the two anchor vertices contributes 2 × 0.96/(108N) through the two neighbor orders. Swapping the two outer ends gives the reverse choice with the same degrees. The addition and deletion acceptance ratios account for free pairs and removable links. I found no missing factor of two. The sparse update only uses the square shortcut on proper four-regular graphs when the switch preserves proper signs. There the distances between the two neighbor triples are one or three. Only changes of square membership can change their optimal matching.

A hold contributes zero. Any return to a signed sheet before disorder ends the excursion, including a different shape. The initial changed state is checked immediately. The raw counts below come from unequal numbers of trials per class and cannot themselves serve as shape weights.

| Dots | Changes | Same shape | Other shape | Disorder | Median continuation steps to another shape |
|---:|---:|---:|---:|---:|---:|
| 64 | 40,960 | 36,781 | 1,623 | 2,556 | 327 |
| 100 | 126,976 | 125,747 | 47 | 1,182 | 3,832 |

For example, `diagonal-16-4-0` had 336 conversions against 119 disorder hits. Counting every departure would conflate those processes. Four 100-dot trials exceeded the original pause. All began at `torus-100-7-1` and reached disorder. Trial indices 583, 1566, 2598 and 3880 took 3,708,250, 2,329,967, 5,158,405 and 2,540,950 continuation steps respectively. Dropping them would remove four of that shape's 35 successes.

In an ideal reversible stationary chain, reversing a passage with no intervening sheet or disorder visit equates the two directional fluxes. Equal energies and the common label factor then give the rate divided by the automorphism count. This says nothing by itself about the distribution of the first sheet after a hot start. A crossing of 11 or 16 bent links can retain memory of the shape. Mixing, repeated boundary crossings and competing long-lived states remain unresolved.

## Registered tests

Each entry is the Monte Carlo upper tail for deviance followed by the tail in the prespecified EXP-077 direction. The cutoff is 0.0125 per test, four tests per law across both sizes. There is no single 5% family across every law and supplementary analysis.

| Dots | Fresh closures | Doors | Counting | Equal shapes |
|---:|---:|---:|---:|---:|
| 64 | 100/100 | 0.000005, 0.000005 | 0.000005, 0.000005 | 0.000005, 0.000005 |
| 100 | 19/32 | 0.18014, 0.06584 | 0.28871, 0.17073 | 0.079165, 0.00152 |

At 64 all six tails had zero exceedances in 199,999 draws. The reported value includes the plus-one correction. The marginal 95% upper limit on each simulated tail is 0.00001845. The door deviance was 63.49. Besides the excess for `diagonal-8-8-0`, `diagonal-16-4-0` was absent against 7.85 expected. All three laws fail the two-size rule through the smaller size.

The log leads over counting and equal shapes were +5.83 and +64.31 at 64, then −0.68 and +3.22 at 100. Varying the exit fractions with the registered Beta draws gives central 95% ranges of [+1.53, +9.29] and [−2.30, +0.43] for the lead over counting at the respective sizes. Those ranges hold the fresh sample fixed. A better score than a rejected rival cannot rescue the 64-dot fit. The lead over counting also fails the positive gate at 100.

At 100, equal shapes fail only the directional test. The doors and counting laws remain unresolved. The [power grid](../../results/EXP-079/power.json) gives just 10.32% and 13.08% chances to reject doors under counting at 16 and 24 closures, the grid points bracketing 19. Thirteen censored runs leave the distribution of later hits unknown. EXP-077 inspected every 50,000 steps while the present experiment checks all accepted cold steps. Its empirical alternative is a useful fixed direction, with sampling noise and a different observation schedule.

## Can rate uncertainty account for the discrepancy?

The exploratory permutation tails were 0.000005 and 0.160015. Conditional exchangeability can fail when an allocation depends on exits also used in the comparison. I do not count these tails as a second confirmatory test.

**Post hoc sensitivity check.** I also compared separate exact binomial intervals for each of the 42 shapes in both samples. With a Bonferroni allowance of 0.05 across 84 intervals, each tail gets 0.05/168. Only `diagonal-8-8-0` has disjoint intervals. Its synthetic count of 154/653 gives [0.18162, 0.29677], while 49/100 fresh gives [0.31990, 0.66174].

For the synthetic sample, imagine unlimited independent lists of excursions. Drawing classes by first-change mass divided by automorphisms and retaining disorder hits yields the true rate law conditional on the number retained. The planned prefixes fit within the available lists at both sizes. Suppressing a comparison on exhaustion can only reduce the unconditional probability of reporting a false separation. This argument does not condition on non-exhaustion. The fresh intervals condition on the pre-growth design and closure count and assume independent runs with the same horizon within each size. A union bound needs no exchangeability between samples. These calculations are exploratory because this interval comparison was chosen after seeing the results. They make exit sampling noise alone a weak explanation, without identifying which assumption about first passage failed.

**Ruling.** Keep the negative finding for the fixed predictions. Leave the general kinetic mechanism open. A discriminating next test would compare returns after a disorder crossing with genuinely fresh starts while recording how much memory of the initial shape remains, under a new lock.
