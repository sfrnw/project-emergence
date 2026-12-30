# Does the two-component term itself remember divisibility?

29 December 2026. One follow-up to [the imposed penalty](../penalty/REPORT.md), restricted to exactly two components of the labelled zero-gap graph-spin assembly. Assume A01 (658b5f2). Use N=2m and the connected masses b_j and limiting mean A from [the previous proof](../penalty/PROOF.md). Define
$$
 U_m=\frac{1}{m}\sum_{j=1}^{m-1}b_j b_{m-j}.
$$
With penalty per extra component $s=\log m$, the two-component mass divided by $(2m)!$ equals $U_m/2$. No division by $b_m$ and no fit to connectivity probabilities.

**Predictions.** Challenge the smooth null $U_m\to A^2$. Test whether the limit along primes is strictly smaller than $A^2$ and the limit along factorials strictly larger. Seek a uniform arithmetic formula with vanishing absolute error and prove or refute that these limits are the global liminf and limsup. Require distinct certified intervals of width below $10^{-7}$ for both limits and the null. No inference from finite trends. Treat any failure to separate the limits, prove extremality or bound errors as an incomplete prediction.

**Independent checks.** Compare direct ordered convolution with exact assembly from unordered pairs including the equal-size symmetry factor through m=120, reusing the previous connected generator as one comparator. Check EXP-052 connected fractions for m=9..60. Compare the limiting series against independent finite double sums with explicit tails. Test constant masses, small sizes with zero two-component mass, and the influence of excluded short vectors. For k=5..9 compare k! with the largest prime strictly below it using a fast divisor calculation and an independently evaluated convolution at absolute tolerance $10^{-10}$. Report finite failures including any reversal of the predicted ordering relative to the null. Check the uniform analytic bound where applicable. These are deterministic calculations. No sampling, change to stage, full assembly rerun, additional component counts, extrapolation to kinetics or thermal ensemble. Budget 5 minutes per verifier, 5 MB archived. Require skeptical proof and code review.
