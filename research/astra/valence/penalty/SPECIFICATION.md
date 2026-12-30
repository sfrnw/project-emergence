# When does a component penalty restore connectivity?

29 December 2026 · SPACE and LOCALITY · Follow-up to [largest sheet](../giant/REPORT.md) and Theorem 18 part 4 at 63f1681. Only the exact labelled zero-gap graph-spin ensemble is considered, with a weight $\exp[-s_m(r-1)]$ on r connected components. Here $N=2m$, each component admits two proper colorings, $s_m=\beta\alpha(N)\ge0$, and $x_m=m e^{-s_m}$. No full thermal partition function, dynamical rule, stage credit or finite-size optimization.

**Predictions to challenge**

1. $s_m-\log N\to+\infty$ suffices for the probability of one component to tend to one. For an eventually nondecreasing penalty exponent, it is also necessary. Attempt to falsify necessity without monotonicity.
2. With the arithmetic single-component mass $b_m$ and its Cesàro mean A as defined in the previous derivation, put $F(x)=\sum_{r\ge2}A^r x^{r-1}/(r!(r-1)!)$. Test the stronger criterion for arbitrary size sequences. Connectivity tends to one iff $F(x_m)/b_m\to0$, and tends to zero iff this ratio diverges to infinity. Do not silently replace coefficient comparisons by asymptotic equality.
3. At $s_m=\log m$, test for a single limiting connectivity across all m. Seek an analytic obstruction using primes and sizes with many small divisors. Distinguish oscillations from evidence for or against the preceding criterion.

**Checks**

Use pointed assembly recurrence at fixed final-size penalty, independent convolution by component count and exact integer partitions at small orders. Check connected weights against A01 at 658b5f2 or the EXP-052 table at 63f1681. Check both spin multiplicity and repeated components. Include the unpenalized limit, forced connectivity for m<18 when feasible, and monotonicity at fixed size. At every even N from 18 to 120 require agreement of the three exact calculations at $x=1$ and unpenalized. At m=149,150,239,240,479,480,503,504,509 compute connectivity for $x=1/m,1,4,16,m$, and compare the two regular recurrences, exact or with a documented error target 10^-12. Report any failed checks. Check the divisor moment and cumulative bounds and challenge the nonconstant $b_m$ assumption. Numerical results are deterministic fixtures. No fit or inference from a finite sequence. Budget 5 minutes per verifier, 10 MB saved. Require independent skeptical review.

Prior background checked at abstract level in [Cluster Statistics in Expansive Combinatorial Structures](https://arxiv.org/abs/2208.00925). Derive the varying-weight criterion directly. No priority claim. Do not regenerate other experiments.
