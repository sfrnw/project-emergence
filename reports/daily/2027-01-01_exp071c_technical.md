# EXP-071c | Residual contrast from two conserved counts

1 January 2027 · H112e [OBSERVED] · TIME 3/4 · 18/28

**20 of 22** fixed batches passed the [protocol](../../experiments/EXP-071c/SPECIFICATION.md) frozen at 3dad03a. The target was 18. The study used every eligible 48-site draw from [EXP-071](2026-12-30_exp071_technical.md), covering ten distinct shapes. The earlier [paired error study](2027-01-01_exp071b_technical.md) informed the design only.

## Forecast

Each vertex has four ports. A local collision preserves particle number and a crossing exchanges the two colors. Immediately after toggling an incoming bit at the center and another at its neighbor on tick 64, record the two counts K+ and K-. Plus is the color of the center. Those counts must be the same after 64 reverse steps. Let h of the 24 designated near vertices be plus and M be the initial near minus far count.

Under uniform redistribution within each color, each plus particle contributes h/24 minus (24-h)/24 to expected near minus far, with the opposite weight for a minus particle. The predicted fraction of the starting contrast is therefore **P = (h - 12)(K+ - K-)/(12 M)**. Unrestricted redistribution among all ports predicts zero since the two halves have equal size. P uses the perturbed turn state before rewind. R divides the measured signed difference at the end by M.

## Changing the initial preparation

The [runner](../../experiments/EXP-071c/run.py) uses 512 fresh starts per draw. All arms share center, tie order, occupancy keys and flipped ports. The natural arm takes the nearest 24 vertices. The other arms take the nearest vertices within each color up to fixed quotas. Occupancy probabilities remain .95 inside and .05 outside. Each entry below averages per-start ratios within a batch first. The SD is across the 22 measured batch means. Errors use the absolute difference of forecast and measured batch means.

| Near selection | Mean P | Mean R | SD of R | Mean error | Largest error |
|---|---:|---:|---:|---:|---:|
| Nearest 24 | .051433 | .052421 | .014073 | .003200 | .010995 |
| 12 plus, 12 minus | 0 | .000697 | .003633 | .002672 | .010008 |
| 16 plus, 8 minus | .109096 | .109360 | .002688 | .002206 | .005120 |

[Draw 3](../../results/EXP-071c/A_48_3.json) failed on natural preparation, with P = .06115297 and R = .05015796. [Draw 18](../../results/EXP-071c/A_48_18.json) failed on balanced preparation, with R = .0100084215 against zero. Both exceed .010. The smallest improvements over the zero forecast were .02223 and .10135 in the natural and enriched arms, clearing .005 and .050 on every draw. On balanced starts both models predict zero.

## Checks and limitations

Every clean rewind was exact. The count exchange held at each step. The [independent replay](../verification/check_071c.py) reversed numeric labels, rebuilt directed edges and straight partners, and replaced the collision table by Boolean operations on packed bits. It reproduced every row and scored with rational arithmetic. Each file in the [archive](../../results/EXP-071c/summary.json) names the original draw. Rows store h, M, K+, K- and the recovered signed difference in that order. Run the comparator from the repository root using the project Python environment. The [tests](../../tests/test_exp071c.py) include the power calculation and synthetic failures.

The [planning calculation](../verification/power_071c.py) uses only older starts and reproduces the pre-run scenarios. The probability of 18 or more successes was .93787 at independent batch success .90, and at most .02659 if each probability was at most .60. The stronger planning bound .98357 assumed Gaussian mean errors, bias at most .002, specified variance and forecast floors. With a bias allowance of .005 the lower bound drops to .13384. The 33,792 preparations share graphs and random inputs across arms. Neither individual starts nor repeated shapes supply independent new growth draws.

A uniform shuffle within colors predicts these means well. Conservation fixes the counts, while the placement of particles remains a separate question. Quotas also change distances and spatial arrangement. The test establishes neither conditional uniformity nor an intrinsic direction of time. See the [review](../negative_results/adversarial_review_exp071c.md).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
