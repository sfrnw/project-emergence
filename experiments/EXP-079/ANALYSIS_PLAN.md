# EXP-079 | Analysis before production rates or fresh growth

Primary target is the fixed plug-in forecast in EXIT_LOCK.md. Estimate exact
multinomial tails on ungrouped shapes by 199,999 null draws, adding one to
numerator and denominator and including ties within 1e-9. Per size test both
the saturated log likelihood ratio (deviance) and a directional log likelihood
ratio for a specified alternative, EXP-077 counts plus 1/2 per shape normalized.
This second test targets the previously seen discrepancy without fitting new
closures. Use the same two tests against pure counting and equal shapes.
For each proposed law reject if any of the four tails across both sizes is
at most .0125 (Bonferroni). Compare predictive log likelihoods as well. A
non-rejection alone earns no support. Tabulate power under the point law,
both rivals and raw EXP-077 frequencies. Use pilot timing and simulated power
to choose the fresh budget before its own lock. Also draw rates from the
specified Beta posteriors and summarize sensitivity of the log leads.

Separate check of rate uncertainty. Generate one synthetic sample per size
using the production excursions in their original trial order. Draw K iid
shape indices with probabilities w proportional to exact first change mass
divided by |Aut|, with K the floor of 0.85 times min_i(trials_i / w_i).
For each shape take as many independent trials from its prefix as its count.
If any is exhausted, report no check, without redrawing. Keep only D hits.
Without the cap this is rejection sampling from the unknown true rate law.
Couple to infinite lists. Suppressing any rejection when exhausted can only
reduce unconditional size. Conditional on the two sample sizes, under that
law the successful indices and first closures would be exchangeable. Compare
them by permuting labels conditional on pooled counts, using as statistic
the sum among fresh closures of log(smoothed EXP-077 probability / counting
probability). Score fixed from development and census alone. Upper tail,
199,999 draws as above, .025 at each size as a separate two-size family. No
combining evidence with the point gate. This checks only one direction of
discrepancy. Seed namespaces [79079,3,N] for synthetic sampling, [79079,4,N,m]
for power at m closures, [79079,5,N] for evaluation in the order doors, counting,
equal shapes, permutation, posterior. Machine budget for analysis under one
worker-hour. See the growth lock for final power, gates and seeds.
