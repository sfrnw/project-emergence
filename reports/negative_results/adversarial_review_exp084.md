# Independent review of EXP-084 | Can extra travel reveal a shortcut?

2 January 2027 · Skeptical review · Development only · SCALE stays at 2/4

**Decline registration on this evidence.** Distant switches usually save more travel than nearby damage. Against the 100-vertex growth sample, even the most favorable choice among nearest sheets misses the planned 80% power at 24 pairs. The eight-mode comparison fails by a wider margin. Neither finding identifies the dimension of a grown network.

I reviewed the [development plan](../../research/geometry/matched/DEVELOPMENT.md), [panel](../../research/geometry/matched/panel.py), [power calculation](../../research/geometry/matched/power.py) and [later stress checks](../../research/geometry/matched/STRESS.md). I independently grouped the saved control and growth rows, counted strict travel wins, and summed binomial tails using integer combinations. This review concerns inference from the tables. It does not certify the underlying graph matrices. The stress plan discloses results at two sizes before the additional comparisons.

## What survives a change of reference?

The distance match minimizes the sum of absolute differences between cumulative pair counts. The common diagonal cancels, and dividing by the number of ordered distinct pairs gives the stated distance. Exact graph membership takes precedence. The panel separates 444 archived observations from 96 paired follow-ups in EXP-075. The primary comparisons each use 36 starts. At 64 vertices three starts match a catalog graph exactly. At 100 and 144 none do.

Across both distant switch counts and both parity policies, the selected reference is the known parent in only 99/1,632, 123/2,400 and 155/6,240 cases in increasing size order. Even accepting any tied minimum gives only 102, 129 and 1,140 recoveries. Allowing the full catalog changes 16, 18 and 32 of 36 primary growth matches. The controls cover only the two-colorable parent bank, so this broader match sensitivity cannot by itself establish robustness of the growth comparison.

With one unrestricted distant switch at 144 vertices, the blind eight-mode discrepancy beats its nearby comparator in 73.4% of cases. Using the true synthetic parent raises this to 99.7%. Against the grown sample the distant controls win zero of 864 comparisons under either calculation. The true parent is available only on the synthetic side. More repetitions cannot rescue a directional sign test at that fitted win rate.

## How much travel do the edges save?

The score measures how much shorter trips are before removing all edges outside simple squares. It uses no reference directly. Matching still determines which damaged sheets are compared with a grown graph. All three diamond fixtures lose every edge, so their score of one comes entirely from disconnected pairs. A single fixed fixture per size provides a structural check only. No primary growth graph or distant control fragments in this calculation.

The original parallel one-switch controls all score zero. The [broader stress test](../../research/geometry/matched/stress.py) allows nearby exchanges in other orientations. The table gives mean score differences in percentage points and paired strict wins. Each comparison uses one switch per graph and the same parent and replicate index.

| Vertices | Distant minus length two | Wins | Distant, parity preserved, minus length three | Wins |
|---|---:|---:|---:|---:|
| 64 | +1.81 | 363/408 | +3.13 | 403/408 |
| 100 | +2.43 | 570/600 | +3.37 | 597/600 |
| 144 | +3.36 | 1,541/1,560 | +4.17 | 1,550/1,560 |

Nearby damage alone produces positive scores in 2,302/2,568 length-two and 879/2,568 length-three cases. At 64 vertices the weakest parent gives just 13/24 wins against length two. The average advantage is real in these tables, but a positive score cannot diagnose a distant edge. Orientation, parity constraints and lost square support can also vary. These comparisons do not isolate a causal effect of distance.

## The narrow failure and the tie rule

For one distant parity-preserving switch, I compared each start with its 24 controls using the specified tolerance of 1e-9. The 864 comparisons per size share starts and often share the entire bank of controls.

| Vertices | Lexical wins | Power at 24 | Fewest wins choosing separately per start | Power at 24 |
|---|---:|---:|---:|---:|
| 64 | 830/864 | 1.0000 rounded | 830/864 | 1.0000 rounded |
| 100 | 685/864 | 0.7853 | 684/864 | 0.7809 |
| 144 | 722/864 | 0.9141 | 681/864 | 0.7678 |

At 144 vertices, 34 starts share the same 11-way tie. Grouping by the complete tie set and choosing a single member consistently gives 654 to 694 wins for those starts, plus 40 from the other two. Thus **every fixed ordering** gives 694–734 wins overall and power of 0.8222–0.9420 for this contrast. The lower 681 comes from minimizing after seeing each start's comparisons. It is a conservative sensitivity bound. At 100 vertices even maximizing separately gives only 685 wins. The decision stands under either interpretation.

## What sample size would buy

At one-sided level 0.025 the first rejecting count is 18/24, with null tail 0.011328. Power reaches 80% at a strict-win probability of 0.79687146. For the weakest travel rate under per-start tie choices, 681/864, the first common budget reaching 80% **per contrast** is 23 independent pairs (17 wins required, power 0.8016). At 24 it fails. At 25 it passes again (18 wins required, power 0.8591). Choosing a favorable count after looking cannot repair the planned result.

These are conditional projections for independent, identically sampled new pairs. An equal-parent average describes a uniform random draw of parents. Fixed allocations with different rates require a different count distribution. The growth average weights starts, and its reported minimum is over starts. Reusing the same controls does not create independent trials. The 5,000 resamples correctly share a resampled bank across starts with the same lexical match. Their central 95% range for the 100-vertex win rate is 0.659–0.911, spanning the planning threshold. It excludes uncertainty about the matching rule and the growth schedule.

Requiring every contrast to pass within each of two candidates supports the proposed error allocation for a future fixed test. Eighty percent marginal power does not imply 80% probability of passing all contrasts together. Before registration, specify fresh independent starts and controls, a tie rule, comparable cooling and defect burdens, realistic nearby damage, and a joint power target allowing for uncertainty in the rates. One or two switches replace a decreasing fraction of edges as networks grow. No minimum vertex count or scaling law follows from these three samples.
