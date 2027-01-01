# EXP-079 | Final growth lock

Before any evaluation growth. All earlier locks stand, with the documented
[continuation amendment](AMENDMENT_1.md) and [allocation](ALLOCATION.md).
The two p vectors in [forecast.json](../../results/EXP-079/forecast.json)
in sorted class order are the sole door predictions. Their sources are
2,556 disorder hits in 40,960 changed departures (64) and 1,182 in 126,976
(100). The unweighted totals are not themselves rate estimates.

[Power](../../results/EXP-079/power.json) is conditional on the point
forecasts, using 49,999 simulated null draws per size and sample count and
10,000 independent draws per alternative. Entries below give rejection
fractions for the union of the two .0125 tests at that size.

| Dots | Closed | If forecast | If counting | If equal | If empirical EXP-077 |
|---:|---:|---:|---:|---:|---:|
|64|80|.0240|.1271|.9868|1.0000|
|64|100|.0220|.1689|.9985|1.0000|
|100|12|.0235|.0848|.3930|.6427|
|100|16|.0255|.1032|.4778|.7823|
|100|24|.0253|.1308|.5935|.9316|

Expect strong sensitivity to a repetition of the 64-dot discrepancy and
weaker sensitivity at 100. Poor discrimination from counting means no
general endorsement from a failure to reject. The empirical alternative
contains sampling noise and exact zeros, so this is not power against
every plausible kinetic effect. The primary tests, K and supplementary
permutation comparison are in [the plan](ANALYSIS_PLAN.md), with the latter
downgraded to exploratory. Report the two sizes individually even if the
joint gate fails. No change of limits, replacement of censored seeds or
stage credit.
