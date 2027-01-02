# Independent review of EXP-071d | One spread is compatible with a shuffle

1 January 2027 · Approve publication of the non-rejection only · TIME 3/4 · 18/28

The independent reviewer recomputed the two variances from slot indicator covariances and grouped all 11,264 observations using exact arithmetic. The 1,948 repeated groups give 8,004 degrees of freedom. The pooled ratio .9818001748, the descriptive unrestricted ratio .8917948236 and the rank of the observation all agree. There were 224 smaller references and no ties. The two-sided p is 2 times 225 divided by 2,000. The reviewer also recovered the 7,929 development degrees of freedom and checked both Gaussian power scenarios.

**Withhold a uniformity or equilibrium claim.** The draw ratios run from .8778 on draw 14 to 1.0680 on draw 8. This pooled test allows departures to cancel and removes group mean errors by construction. The alternative variance retains the same count grouping. Its ratio has no registered decision threshold. The [comparator](../verification/check_071d.py) checks the conditional draws with a shared random generator, while its raw replay, dispersion algorithm and variance enumeration are independent. The [result](../daily/2027-01-01_exp071d_technical.md) does not distinguish all possible configurations with the same near count.
