# EXP-071 | Reversible mixing on self-grown surfaces

30 December 2026 · [OBSERVED] · TIME 3/4 · 17/28 overall

On all 40 eligible graphs, the gas rewound exactly without a perturbation. Under the collision rule, an error left roughly half the initial density contrast on average. The inverse law mixed a specially prepared distribution just as readily. The result is conditional on the surface and preparation.

## What was locked

The [protocol](../../experiments/EXP-071/SPECIFICATION.md) at f518494 and [pre-run clarification](../../experiments/EXP-071/ADDENDUM.md) at 5e6f029 set the gates. The registry calls them H112a–c because EXP-070i had already used H111a. The raw report retains local labels H111a–c. The clarification resolves a disagreement between the prose and the first implementation. We average per-start ratios, then average the 64-start surface means with equal weight. The original ratio of means also passes. Both are in the [archive](../../results/EXP-071/summary.json) at 7e42897.

[Calibration](../verification/power_071.py) used only older draws. The original power claim above 99% overlooked sample shortfall. In the predictive scenario of the clarification, the chance of enough surfaces was 86.17%. The conditional resampling model inherits the limited diversity of the development set. No significance test was used for these fixed performance gates.

## Surface selection

The [runner](../../experiments/EXP-071/run_exp071.py) called the unchanged EXP-048 growth law with disjoint seeds, including its extension to 36 sites. The initial graphs were connected random networks. The growth law used neither coordinates nor a square list. The flatness classifier and unique straight-partner test **select** where the gas can run. They never guide growth. A network passed only if the classifier recognized a closed flat surface and each incident link had exactly one straight continuation. The 44 exclusions all failed flatness. No draws were replaced.

| Sites | Eligible / attempted | Distinct graphs up to relabeling | Draws matching a development shape |
|---|---:|---:|---:|
| 36 | 12 / 12 | 5 | 12 |
| 48 | 22 / 24 | 10 | 13 |
| 64 | 6 / 48 | 3 | 4 |

At 64 sites the exact binomial 95% interval for eligibility is 4.7% to 25.3% assuming independent identically distributed draws. The [shape audit](../verification/diversity_071.py) compared canonical unlabelled adjacencies. New draws often share a shape with earlier graphs. The result tests fresh seeds and preparations, with limited evidence for new geometries.

## Motion and results

All 40 selected surfaces were bipartite. For each of 64 starts per surface, a random center and graph distances determined near and far halves with random ties. Initial port occupancies had probabilities .95 and .05 respectively. Their filling difference is m. The comparator used the very same starts for the main, line and free rules. Only the main rule sends two non-opposite arrivals back along their incoming edges. All laws move every particle across one link per tick.

**H112a passed.** Every unperturbed 64-step rewind was exact for all three laws. No forward particle counts changed. No one-flip difference escaped its distance cone or crossed its parity class during the rewind. The original main-rule relabeling test covered eight starts per surface for 24 ticks, rebuilding from the permuted matrix. The [review](../negative_results/adversarial_review_exp071.md) extended permutation checks to 96 ticks. These are finite checks.

**H112b passed.** Peak means the mean over starts and surfaces of the maximum absolute contrast during ticks 33–96. Drift means the largest absolute start-averaged contrast over any one eligible surface and tick in the same window. Inverse runs began at the initial configuration.

| Sites | Main peak | Inverse peak | Worst forward / inverse drift | Free peak | Line peak |
|---|---:|---:|---:|---:|---:|
| 36 | .2182 | .2193 | .0436 / .0493 | .9025 | .3653 |
| 48 | .2082 | .2065 | .0856 / .0837 | .8999 | .3678 |
| 64 | .1544 | .1546 | .0475 / .0442 | .9003 | .3819 |

Main and inverse peaks are at most .30 and differ by less than .05. Both worst drifts stay below .18. Free motion exceeds .80. The [interactive curves](../../docs/notebook/083.html) show signed averages at each tick, which can be much smaller than the average of individual peaks.

**H112c passed.** At tick 64, flip one port at the center or that port and one at a random neighbor. Apply 64 inverse ticks. Return is the signed final contrast divided by initial contrast. Brackets give descriptive 95% percentile bootstrap intervals conditional on eligibility, resampling whole growth draws within each size 20,000 times. With six draws and three shapes at 64 sites, they give little assurance about other shapes.

| Sites | Main one flip | Main two flips | Free one flip | Line one flip |
|---|---:|---:|---:|---:|
| 36 | .5047 [.4997, .5103] | .0037 [−.0022, .0093] | .9861 | .6265 |
| 48 | .5254 [.5211, .5293] | .0519 [.0446, .0584] | .9897 | .6465 |
| 64 | .5002 [.4945, .5055] | −.0015 [−.0074, .0030] | .9924 | .6265 |

All size means meet the bands [.42, .58] and [−.10, .12] and the .97 free floor. Free one-flip return exceeds main one-flip return, which exceeds main two-flip return, on every surface. The line rule is descriptive.

## A failed prediction and a dependent control

The original individual half-return bound is false. The [post-hoc parity check](../verification/parity_071.py) counts 351/768, 443/1,408 and 183/384 returns below half. At 36 sites, draw 0, start 27 (zero based), the numerator of the filling contrast fell from 62 to 19. One unaffected class cannot prevent a negative contribution by the other class.

A second-only replay tested dependence. Starting on opposite colors, each error stays on its own alternating class. A local collision never reads both errors together. Thus at each site the jointly disturbed state agrees with the single intervention that can reach it. Since the contrast is a sum with fixed signs and all returns use the same denominator, **R₁₂ = R₁ + R₂-only − 1**. Integer counts and disjoint damage masks agree in all 2,560 cases. The double intervention gives no independent replication of the single-flip result.

## Scope and reproducibility

The gas requires a finished surface. The experiment neither tests whether such surfaces are necessary for the effect nor establishes monotone entropy growth, asymptotic equilibration, an intrinsic time arrow or feedback on the graph. The third TIME check applies only to the absence of a supplied geometry in this conditional experiment. We prepare a special start. A reversible system then mixes in both directions of time. [Arrighi, Dowek and Durbec 2023](https://arxiv.org/abs/2306.07121) show a growing graph in which entropy rises without such a start.

The [graphs](../../results/EXP-071/graphs.npz) include all terminal adjacencies and spins. [Curves](../../results/EXP-071/curves.npz) hold all 97 signed averages per surface and rule. To verify without writing to the archive, run from the project root.

```powershell
.\.venv\Scripts\python.exe -B reports\verification\check_071.py
.\.venv\Scripts\python.exe -B reports\verification\parity_071.py
.\.venv\Scripts\python.exe -B reports\verification\diversity_071.py
.\.venv\Scripts\python.exe -B reports\verification\power_071.py
```

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
