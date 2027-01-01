# EXP-071b | Paired errors during a reversible rewind

1 January 2027 · H112d [OBSERVED] · TIME 3/4 · 18/28

**39 of 40** batches cleared the [joint gate](../../experiments/EXP-071b/SPECIFICATION.md) frozen at 4dc0473. The target was 30. The [archive](../../results/EXP-071b/summary.json) and [runner](../../experiments/EXP-071b/run.py) are at 579ad2f.

## Measurements

We reused exactly the 40 eligible terminal graphs of [EXP-071](2026-12-30_exp071_technical.md). There were 18 distinct shapes. A batch contains 64 fresh starts with identical bits and error locations across the three laws. For each law we ran a clean rewind, three individual flips and two paired flips. A_36_2.json, for instance, holds the 64 rows per law for draw 2 at size 36. Each row gives the signed particle count difference between the near and far halves at clean return, then after center, neighbor, distance-two, center plus neighbor and center plus distance-two flips. The last integer counts bits where the distance-two pair disagrees with the XOR of clean and the two corresponding single returns.

Divide each signed count by its clean count before averaging. G is the difference of the two paired return means, same color minus opposite. I is that final disagreement count divided by four times the number of vertices and averaged. Each surface draw has equal weight. The last column gives the sample standard deviation of G across draws, including repeated shapes.

| Sites | Pairing | Opposite | Same | G | I | SD of G |
|---|---|---:|---:|---:|---:|---:|
| 36 | Intrinsic | -.00091 | .49516 | .49608 | .25119 | .0205 |
| 36 | Random | -.00113 | .49952 | .50065 | .25063 | .0181 |
| 48 | Intrinsic | .04996 | .52749 | .47753 | .25040 | .0165 |
| 48 | Random | .05254 | .52540 | .47286 | .24965 | .0173 |
| 64 | Intrinsic | -.00160 | .49868 | .50029 | .25092 | .0152 |
| 64 | Random | -.00526 | .49759 | .50286 | .25183 | .0065 |
| All | Intrinsic | .02696 | .51347 | .48651 | .25072 | .0199 |
| All | Random | .02777 | .51347 | .48570 | .25027 | .0216 |
| All | Free | .97787 | .97771 | -.00016 | 0 | .0009 |

A negative return means the originally emptier side is fuller at the end. The higher residual at 48 needs a separate test. G exceeded .30 and I exceeded .15 under both collision rules in every batch. The [miss](../../results/EXP-071b/A_36_2.json) had G of .46804 and .53475, a difference of .06671 against .05 allowed. Pass counts were 11/12, 22/22 and 6/6.

## Controls and interpretation

A single change travels one edge each tick because the collision is local. Opposite colors therefore remain disjoint. Two changes on one color leave the other class untouched, but the disturbed class can depart from the prediction made by combining separate errors. All clean rewinds were exact. Every step passed the count, parity and adjacent XOR checks applicable to it. Free motion is a permutation of bits and had zero interaction.

The [comparator](../verification/check_071b.py) rebuilds the adjacency in reversed numeric order. It packs 64 starts on each directed edge and swaps straight partners, complementing all four outputs on exactly two arrivals. For opposite arrivals this exchanges the occupied and empty axes. For corner arrivals it cancels the partner swap. This logical computation reproduced all integer rows and the exact rational decisions. Run from the repository root with the project interpreter and reports/verification/check_071b.py. The independent [review](../negative_results/adversarial_review_exp071b.md) also tested fresh permutations.

The planned probabilities of reaching 30 passes were .0352, .8392 and .9701 at independent common batch success rates .60, .80 and .85. These are design scenarios. The finite target passed on fixed draws with one random map per draw. We cannot isolate parity from distance or infer that flatness is unnecessary. The effect survived changing local directions here. No claim about asymptotic mixing or a preferred time direction follows.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
