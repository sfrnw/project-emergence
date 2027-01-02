# EXP-083 | Eight low modes help, but grid shape can imitate a shortcut signal

1 January 2027 · SCALE 2/4 · Development only · [Reader summary](2027-01-01_exp083_summary.md) · [Independent review](../negative_results/adversarial_review_exp083.md)

**Decision.** Defer registration. The growing networks have an eight-mode slope of 0.8780. A compact diamond pair gives 0.7216, but lightly switched sheets give 0.8933 or 0.8883. On the additional short schedule the slope falls by 0.1508 at larger sizes. A drop can arise on a grid with no switched links at all. No single score considered here separates the five families reliably.

## What was fixed, and when

The [development plan](../../research/geometry/spectrum/SPECIFICATION.md) at ddccbeb preceded implementation. A preliminary eight-mode calculation and the [EXP-073 review](../negative_results/adversarial_review_exp073.md) were already known. The [numbering and supplementary controls](../../experiments/EXP-083/SPECIFICATION.md) at 96e6230 followed the first feature calculation and preceded local controls and power. The [quarter-schedule](../../experiments/EXP-083/QUARTER.md) and [rounding](../../experiments/EXP-083/ROUNDING.md) checks were fixed separately at f46aa69 and 84b1433 **after** the primary results. All calculations are exploratory. There is no new registered hypothesis, theorem, credit or publication decision beyond retaining this report.

## What was measured

For an undirected adjacency matrix A with degree matrix D, let L = D − A. Average the first eight positive eigenvalues of L, keeping multiplicities. Call the mean of this quantity over a size bin M. The slope from a to b is log(Ma/Mb) divided by log(b/a). For mean shortest-path distance over different vertices, reverse the sign. We compare means first and then take logs. In the spring picture the eigenvalues are squared angular frequencies for unit masses and springs with scalar displacement. This comparison uses no supplied coordinates on the grown graphs.

The [primary measurements](../../results/EXP-083/features.csv) include 384 archived graph instances, 11 fixed grids or blocks and 1,536 switched grids. The archive comprises 72 EXP-073 graphs and 72 paired shuffles, 48 at 64 dots from EXP-071 and their 48 EXP-072 shuffles, and 144 from the five EXP-074 arms. No disconnected cases were dropped. The [additional controls](../../results/EXP-083/local.csv) contain 1,152 local switches on separate grids and seven grid fixtures, some deliberately repeated. Each switch exchanges two links while preserving degrees. A switch may undo an earlier one. A global switch need not be long. Parity-preserving switches maintain a checkerboard coloring. The two nominal rates use 2, 3, 4, 8 and 4, 6, 9, 16 accepted switches at 64, 100, 144, 256 respectively. See the rounding check below.

The solid uses conventional diamond cells of eight sites, 2 by 2 by 2 and 2 by 3 by 3. This is a fixed pair with a change of proportions. Other block definitions in earlier reviews need not give the same numbers. The fixed tube has circumference four. The second thin comparison keeps side ratio four (4 by 16 to 6 by 24). These are different scaling questions.

## What the slopes distinguish

The last two columns give [planning power](../../results/EXP-083/power.csv) for the contrast against the grown group, out of 10,000 simulated repetitions with 36 draws per random group and size. The [slopes](../../results/EXP-083/slopes.csv) use the observed means.

| 64 to 144 | Eight modes | Distance | Mode rejections | Distance rejections |
| --- | ---: | ---: | ---: | ---: |
| Grown, all starts | 0.8780 | 0.3612 | — | — |
| Degree-matched shuffles | 0.3752 | 0.2534 | 10000 | 10000 |
| Tube of circumference four | 1.8491 | 0.8439 | 10000 | 10000 |
| Thin grid of fixed proportions | 0.8954 | 0.4892 | 7143 | 10000 |
| Diamond pair | 0.7216 | 0.3928 | 10000 | 9418 |
| Square grid | 0.9645 | 0.4892 | 10000 | 10000 |
| Two switches | 0.8933 | 0.4205 | 4500 | 10000 |
| Two preserving parity | 0.8883 | 0.4186 | 2348 | 10000 |
| Four switches | 0.8061 | 0.3690 | 10000 | 1200 |
| Four preserving parity | 0.8162 | 0.3722 | 10000 | 1956 |

The [prior magnetic estimates](../negative_results/adversarial_review_exp073.md) for three rules were 0.857, 0.844, 0.837 on grown networks, 0.855, 0.841, 0.838 at two switches and 0.839, 0.824, 0.826 at four. Those earlier switched samples differ from ours. We did not remeasure magnetism. At four switches the low modes add discrimination where distance slopes and magnetic estimates were close. At two, distance performs better. This supports using both measurements. It does not establish a joint classifier or improved precision at fixed magnetic response. Distance at a *single* size already ranks the four-switch sample well.

Of 36 primary graphs at each size, 32 and 20 were exactly degree four. Restricting to those gives mode slope 0.8866 and distance slope 0.3651. Only 3 and 0 were closed. The main comparison therefore concerns time-limited growth, with no estimate of a slope for perfect self-grown sheets alone. The six closed EXP-071 networks and 17 closed long runs of EXP-074 at 64 dots supply separate checks. In EXP-074 the mean for eight modes changed from 0.9478 to 0.9401 at 64 and 0.6394 to 0.6264 at 100 under longer cooling. No 100-dot network ended closed. [All means](../../results/EXP-083/means.csv) keep schedules and the 24 unsigned controls separate.

## Why adjacent spacings fail

We used the middle half of the adjacency spectrum. For successive gaps use the smaller divided by the larger. Count a single zero as zero, skip a double zero, and record skips and tie fraction with tolerance 1e-9. We also collapsed repeated levels in that same band. A collapsed band can be too short to give a ratio. Graphs are the units. Repeated levels are structure, so adding artificial noise would answer another question.

The raw mean ratios on the grown samples were 0.4173 and 0.5358, versus 0.5346 and 0.5253 on shuffles. At 144 the probability that a grown graph scores higher than a shuffle, counting ties by halves, was 0.541. At 64 both the square torus and the diamond have mean ratio zero. Removing repeated levels gives 0.805 and 1.000, respectively. Few distinct levels remain. The six closed EXP-071 graphs give zero before collapsing and 0.612 after. The square grid tie fraction at 144 is 0.887, against 0.005 on the unfiltered grown sample.

The [rank table](../../results/EXP-083/auc.csv) contains all 45 pairs of groups at both sizes. No diagnostic reaches 0.90 in a consistent direction for every required cross-family comparison. For example, against the two-switch grids the eight-mode mean gives 0.843 and 0.855, while distance changes from 0.822 to 0.292. As a local check, the fraction of edges on exactly two simple squares gives 0.980 and 0.273. Against four switches that local score gives 1.000 and 0.998, while the tie fraction gives 0.221 and 0.019. Collapsing levels gives 0.469 and 0.679 against two switches. These are sample rankings, without a fitted threshold. A closed grid of circumference four has extra winding squares.

## Does the slope fall only with shortcuts?

Define the drop as the 64–144 slope minus the 144–256 slope. The [trend calculations](../../results/EXP-083/trends.csv) compare the following constructions.

| Network | First slope | Second slope | Drop | One-sided rejections |
| --- | ---: | ---: | ---: | ---: |
| Square | 0.9645 | 0.9826 | −0.0180 | Fixed |
| Circumference four | 1.8491 | 1.9644 | −0.1153 | Fixed |
| Square, square, then 8 by 32 | 0.9645 | 0.6383 | +0.3262 | Fixed |
| Two switches | 0.8933 | 0.8253 | +0.0680 | 10000 |
| Two preserving parity | 0.8883 | 0.8146 | +0.0737 | 10000 |
| Four switches | 0.8061 | 0.7384 | +0.0677 | 9958 |
| Four preserving parity | 0.8162 | 0.7294 | +0.0868 | 9998 |

With replacements confined to disjoint rectangles, new edges span two or three original steps. All four mean drops were negative, from −0.0362 to −0.0136. This also changes the placement of switches. Changing shape alone can make the slope fall more than global rewiring did. This establishes non-uniqueness. It does not identify a cause in any grown run.

**Rounding matters.** At 144 sites, two switches per 64 calls for 4.5 switches. Rounding down exaggerates the decline. The [equal mixture](../../results/EXP-083/rounding.json) of 96 four-switch and 96 five-switch grids gives mean drops 0.03255 and 0.04463, with 7,894 and 9,428 rejections. The first is just below 80%. The first slopes become 0.87860 and 0.87625, very close to the grown 0.87802. At the lower rate, even the direction is unstable across short windows. From 64–100 to 100–144 the drops were +0.0099 and −0.0187. The four-switch series uses integral counts throughout.

**Short cooling.** The [additional review archive](../verification/networks_073.npz) contains 20, 20 and 10 runs at a quarter of the original steps. The [post hoc replay](../../results/EXP-083/quarter.json) gives mode slopes 0.8620 and 0.7113, drop 0.1508 (descriptive 95% resampling range 0.0937 to 0.2052). Distance slopes fall from 0.3468 to 0.2553. The edge fraction with exactly two squares falls from 0.840 through 0.735 to 0.668. Structure and size change together. We cannot assign the fall to distant links or infer a similar decline under the original schedule. There is no comparable 256-dot primary sample.

## Power and limits

The simulation resamples whole graphs with replacement within each size. Each bin enters a log contrast with coefficient c. The influence for value x and empirical mean m is c(x/m − 1). Sum influences within a paired draw before taking the empirical variance. Add variances of independent bins divided by 36. The shared middle log mean enters the drop once with coefficient −1/log(144/64) − 1/log(256/144). Use this fixed planning standard error with normal cutoffs 1.960 for two-sided slope differences and 1.645 for one-sided drops. The two regular-grown self-comparisons in the power file are independent null draws (519 and 542 rejections), separate from the sensitivity slopes. Fixed shapes carry no sampling variation. Monte Carlo standard error is at most 0.005. Sampling uncertainty in the development populations is additional. These are marginal powers. No familywise test or significance claim is made.

A future registration would require unselected, comparably cooled sizes including 256, enough draws for both densities, explicit shape controls, and a joint distance and mode decision fixed before fresh growth. Compare each grown sheet with a flat sheet of its own shape, including its proportions and twist. Specify in advance how to treat ambiguous or unfinished cases and retain failures to close. Counting successful closures alone would remove the hardest cases.

## Literature boundaries

The [manuscript overview](https://github.com/openai/math/blob/main/overview.tex) lists families 219, 218 and 211. The [repository warning](https://github.com/openai/math) motivates treating them as leads only. No result here relies on their correctness.

- For 219, [bulk statistics for random regular graphs](https://arxiv.org/abs/1505.06700) establishes a growing-degree regime. [Consecutive spacing ratios](https://arxiv.org/abs/1212.5611) motivate the spacing diagnostic. Neither supplies a finite test for nearly regular, constrained growth or a torus with exact degeneracies. [Spectra of discrete tori](https://arxiv.org/abs/0806.2014) motivate checking aspect explicitly.
- For 218, [critical energy correlations with weak finite-range interactions](https://arxiv.org/abs/1204.4040) concern a perturbed planar lattice in a scaling limit. That theory cannot certify our finite ordering exponents or justify arbitrary long shortcuts.
- For 211, [finite-volume FK encodings](https://arxiv.org/abs/1510.06346) and [the infinite-map tree limit above four](https://doi.org/10.1007/s00440-025-01424-2) concern specific random maps. Our link rule samples neither law. A thin periodic grid need not be a tree.

## Reproduction and checks

Use the repository Python environment with src on the import path and one BLAS thread. Run the scripts by their repository locations from an empty scratch directory. The scripts need write access there. Preserve the [archive](../../results/EXP-083/).

1. [Measure](../../research/geometry/spectrum/measure.py) and [local controls](../../experiments/EXP-083/local.py) write features.csv and local.csv. [Analysis](../../experiments/EXP-083/analyze.py) reads both and writes means, AUC, slopes, power, trends and [environment](../../results/EXP-083/provenance.json). Seeds 790731 to 790733 cover the primary controls, power and local controls.
2. [Short cooling](../../experiments/EXP-083/quarter.py) uses seed 790734. [Rounding](../../experiments/EXP-083/rounding.py) reads the archived features and uses seeds 790735 and 790736.
3. The separately written [verifier](../verification/check_083.py) uses singular values of an incidence matrix, explicit cycle enumeration, path checks and analytic grids. All 72 primary grown graphs and nine regular fixtures agree, with maximum mode-mean error below 5.67 × 10⁻¹⁵. The [tests](../../tests/test_exp083.py) also check relabeling, placement, arithmetic and scope.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
