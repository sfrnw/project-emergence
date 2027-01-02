# EXP-071d | Conditional variance after two neighboring errors

1 January 2027 · H112f · [OBSERVED] · TIME 3/4 · 18/28

The [test frozen at 1d44a3e](../../experiments/EXP-071d/SPECIFICATION.md) did **not reject** independent uniform shuffling within each color. The [archive](../../results/EXP-071d/summary.json) gives T = 0.98180017 and two-sided Monte Carlo p = .225. No stage credit.

The frozen header inherited RQ04 and RQ06 from the earlier protocol. In the current [question map](../../OPEN_QUESTIONS.md), the question about apparent irreversibility is RQ05. This indexing correction leaves the test unchanged.

## What varied

On each of the 22 selected 48-site graphs of [EXP-071](2026-12-30_exp071_technical.md), the [runner](../../experiments/EXP-071d/run.py) prepared 512 new starts with the nearest 24 vertices crowded. After 64 steps it flipped two incoming bits on neighboring vertices, then rewound 64 steps. Each archived row stores h, the number of near vertices of the center's color, the two particle counts K+ and K- immediately after the flips, and the recovered number X of particles in the near half. Counts exchanged colors exactly at each step. The unperturbed rewinds recovered every bit.

Group by graph, h, K+ and K-. There were 3,260 groups. The 1,312 singletons contain no information about spread within groups. The other 1,948 groups supplied 8,004 degrees of freedom, above the 7,500 planning level. No starts were replaced.

## Forecast and comparison

Each color has 96 slots. Under uniform placement, the count among its near slots has a hypergeometric distribution. The fractions of slots marked near are q = h/24 and 1 - q. Adding the two independent count variances gives

    V = q(1 - q) [K+(96 - K+) + K-(96 - K-)] / 95.

For each group, sum the squared deviations from its own mean X and divide by V. T is the sum of those contributions divided by 8,004. It weights groups by their degrees of freedom. Centering within groups removes common mean errors. No common mean was fitted across graphs.

| Quantity | Value |
|---|---:|
| Observed T | .981800 |
| Central 95% of the 1,999 shuffle statistics | .970473 to 1.031273 |
| Shuffle statistics below / above the observation | 224 / 1,775 |
| Two-sided p including the observation | .225 |
| Descriptive ratio with unrestricted shuffle variance | .891795 |

The reference interval describes simulated statistics under the model. It is not a confidence interval for the true ratio. Unrestricted shuffling replaces V by the hypergeometric variance for 96 of 192 slots at the combined count. For comparability the calculation keeps the same groups. There was no second hypothesis test.

## Verification and limits

The [independent program](../verification/check_071d.py) reversed the vertex labels, rebuilt directed edges and replayed all 11,264 starts with packed Boolean operations. It enumerated slot-count probabilities by binomial coefficients and computed scatter using pairwise differences in exact rational arithmetic. It reproduced every simulated statistic using the same NumPy generator and a different centering calculation. The [review](../negative_results/adversarial_review_exp071d.md) checked the gates separately.

The [power check](../../tests/test_exp071d.py) uses only previously published EXP-071c starts for the design count of 7,929 degrees of freedom. At 7,500, the Gaussian planning model gave about 85% power for a common 5% variance excess. Heterogeneous changes can cancel. Fixed graphs, repeated shapes and one preparation limit generalization. The experiment measures one conditional second moment and leaves spatial correlations open.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
