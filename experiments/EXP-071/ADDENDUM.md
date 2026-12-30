# EXP-071 | Pre-run clarification after handoff

30 December 2026. The original [protocol](SPECIFICATION.md) at f518494 and
the implementation at 679698f remain traceable. No EXP-071 outcomes existed at
handoff. Preserve the seed tree, 84 draws, minimum counts, thresholds and budget.

* The labels H111a–c in that protocol are local. H111a is already taken by
  EXP-070i. Use **H112a–c** in the project registry, in the same order.
* The text defines a return per start, then averages. The code used the ratio
  of means. Evaluate both. Use the mean of individual ratios as primary, retain
  the ratio of means as a sensitivity check and withhold a positive return
  conclusion if they disagree on a gate. An undefined ratio blocks evaluation.
  Only strict flatness or absent unique partners can exclude a draw.
* Check bipartiteness explicitly. Do not exclude a non-bipartite surface on this
  basis. The parity inference applies on bipartite surfaces only. Keeping one
  class intact does **not** bound a signed contrast to half its initial value.
  The affected class can have negative contrast. Treat the stated bands as
  empirical criteria. The exact checks concern the sampled paths, including
  one-flip cones and the main rule's eight relabeled starts over 24 steps.
* No independent confirmation of the original power claim above .99.
  [Calibration](../../reports/verification/power_071.py) found 8/12, 18/24,
  3/12 eligible development draws, all bipartite. Under independent draws at
  those fixed probabilities the product of exact binomial eligibility tails
  is .977986. With independent uniform priors on the three rates, the product
  of beta-binomial predictive tails is .861719. This is a feasibility ceiling
  in that scenario. In 50,000 predictive draws with whole-surface resampling
  from the development bank, 43,065 met the size requirement and all of those
  met both original numerical gates (ratio of means). This optimistic model
  cannot generate new failure types or establish power for unseen geometries.
  The 36-site proxy and part of the 48-site bank come from EXP-046. Only three
  eligible examples inform the largest size. Do not treat this calculation
  as a guarantee or as a test of the exact implementation.
* Require independent reconstruction of all used paths and exclusions, with a
  mismatch blocking publication of a positive claim. No automatic stage credit.
