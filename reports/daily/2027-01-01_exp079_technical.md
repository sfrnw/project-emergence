# EXP-079 | First shapes and the rate of escape

[REFUTED] The frozen rate-weighted prediction fails at 64 dots. The twisted
square diagonal-8-8-0 appears in 49 of 100 first closures against 24.50
predicted. At 100 dots the comparison with counting is inconclusive.
No stage change.

## What reversibility buys

Fix balanced signs. A perfect sheet S is a closed flat square surface with
proper alternating signs. For N dots the set D has at least ceil(0.16 N)
links with absolute curvature above 1e-9, hence 11 or 16. Define r(G) per
attempted step on a perfect sheet of shape G as the probability of reaching
D before the next visit to **any** S. A hold, quick repair or conversion
to another shape earns zero. Counting every accepted move or taking the
reciprocal of a mean melting time would measure something different.

[DERIVED] Under a stationary reversible kernel the path from S to D with
interior outside both has the same probability as its reverse. Summing
over paths starting in G gives the rate of entries into G on passages from D.
All these perfect sheets have equal energy. The two proper colorings give
2 ((N/2)!)² / |Aut G| compatible labelings, and relabeling or global sign
reversal preserves escape probability. Thus the stationary passage law has
weights r(G)/|Aut G|. This concerns the ideal chain. A hot start followed
by a finite wait needs extra assumptions. Disorder must mix across histories
before a rare closure, with negligible direct early hits and little shape bias
from censoring. Neither crossing D nor a constant temperature guarantees this.
Returns through D that retain memory could dominate stationary passages.

## Registration and estimation

The [initial lock](../../experiments/EXP-079/SPECIFICATION.md) was 393773d.
[Production](../../experiments/EXP-079/EXIT_LOCK.md) froze at 7108f15,
[analysis](../../experiments/EXP-079/ANALYSIS_PLAN.md) at f129817, and
[allocation](../../experiments/EXP-079/ALLOCATION.md) at d3bc252. The
[forecast and power lock](../../experiments/EXP-079/GROWTH_LOCK.md) at
aec161d precedes all growth. The 433 closures of EXP-077 supply the
development alternative only. No coefficients came from first closures.

Enumerate every accepted first change from each A01 shape with its exact
proposal and acceptance mass. Sample conditional on change, omitting only
the initial wait. Multiply total change mass by the fraction hitting D.
The .43 pilot saw 31/544 and 7/800 disorder hits. The .50 control saw
22/136 and 6/200. These unweighted pilot fractions are conditional on change,
with different rates of change at each temperature. Neither arm enters
the forecast. The [full table](../verification/shape_table_079.md) gives
raw rates per million steps, marginal binomial intervals and forecasts
with the locked half-count correction.

| Dots | Changed departures at .43 | D hits | Other perfect shapes | Raw rate range per million |
|---:|---:|---:|---:|---:|
|64|40,960|2,556|1,623|.0926 to .3224|
|100|126,976|1,182|47|.0135 to .0534|

Production paused at two million steps for two torus-100-7-1 excursions.
[Amendment 1](../../experiments/EXP-079/AMENDMENT_1.md) retained the seeds,
raised the pause to 100 million and preserved the two interrupted prefixes.
Four paths in all exceeded two million, all from that shape. All hit D,
after 2,329,967, 2,540,950, 3,708,250 and 5,158,405 further steps from
the changed state. No missing outcomes.

A [post hoc check](../verification/reciprocity_079.py) finds 1,617 of the
1,623 conversions at 64 within four shapes (diagonal-16-4-0, torus-16-4-4,
torus-32-14-2 and torus-64-15-1). Median continuation for conversions was
327 steps against 956 for D. Reversal also predicts equal opposing conversion
fluxes weighted by change mass divided by symmetry count. For all 436 pairs
the two Clopper-Pearson intervals with Bonferroni coverage across 872
directions overlap. Many pairs are empty. This weak diagnostic cannot
establish stationarity or mixing.

## Fresh test

Fixed balanced signs, EXP-077 hot start, then T = .43. Check every accepted
step and cold step zero, finer than the old 50,000-step sampling. All 100
runs at 64 closed within 40 million steps. At 100, 19/32 closed within
120 million. Keep the 13 censored runs in the archive. Tests condition
on the number closed. The total cold exposure was 941,046,257 and
2,723,127,789 attempted steps respectively.

| Dots | Candidate | Deviance tail | Direction toward EXP-077 | Log lead of doors over candidate |
|---:|---|---:|---:|---:|
|64|Doors|.000005|.000005|0|
|64|Counting|.000005|.000005|5.831|
|64|Equal shapes|.000005|.000005|64.310|
|100|Doors|.180140|.065840|0|
|100|Counting|.288710|.170730|−.681|
|100|Equal shapes|.079165|.001520|3.217|

Exact multinomial null sampled 199,999 times per law and size. Reject that
law if any of its four tails is at most .0125. The smallest displayed
value is the plus-one floor, zero exceedances with a 95% upper limit
.00001845 on the simulated tail. All three fail at 64. Only equal shapes
fail at 100. A better predictive score at 64 does not rescue doors.

If the raw EXP-077 frequencies were the law, prospective rejection power
at 64 was 10,000/10,000 at 100 closures. At 100 dots the locked grid gave
.7823 for 16 closures and .9316 for 24. Applying the same simulation at
the observed 19 afterwards gives .8504. Power against counting was only
.1689 and .1211 at the attained totals. This comparison cannot exclude small
differences or guarantee those frequencies repeat.

Varying rates under the registered independent Beta posteriors gives central
95% log-lead ranges against counting of [1.525, 9.291] and [−2.296, .427].
These cover calibration uncertainty only. The supplementary synthetic
samples have 653 and 163 D hits. Permuting labels against the fresh closures
gives .000005 and .160015. Treat this as exploratory. Some production counts
were visible while choosing the allocation, which could compromise conditional
exchangeability. The primary tests use independent first closures conditional
on the frozen vectors. Neither a failure of the forecast nor this diagnostic
refutes the stationary identity.

The independent review's post hoc check gives 154/653 synthetic twisted
squares versus 49/100 fresh at 64. Even simultaneous binomial intervals
over 84 cells separate those shares, [.18162, .29677] and [.31990, .66174].
Exit sampling noise alone looks insufficient to explain this discrepancy.

## Reproduction and limits

[Growth and exit programs](../../experiments/EXP-079/) |
[Raw and summary files](../../results/EXP-079/) |
[Independent review](../negative_results/adversarial_review_exp079.md)

Run doors.py first without arguments and then with production, followed by
forecast.py and run_exp079.py, in a clean output area. For read-only checking,
run [first changes](../verification/check_doors_079.py) and
[archive checks](../verification/check_079.py). The first enumerates ordered
local paths and solves transport by independent assignments. It matches all
336 masses to relative error below 3.3 × 10⁻¹³. The second checks every
first move and seed, 11 original-law excursions including the first delayed
one, the saved signs and shapes, rates, power and test statistics. It repeats
the shortest closure at each size under the original one-step kernel,
matching the links and first hits at 558,250 and 13,383,085 steps. The
growth law and initial census are shared in parts of verification.
The two sizes, temperature, fixed signs and single D threshold limit the
claim. The next discriminating measurement is whether two visits to D
lose the memory of the incoming shape before a first return.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
