# EXP-008s | First observation after withdrawal

Session 30, RQ02/RQ03. Targeted stochastic challenge to the frozen-information condition of EXP-008q/r. No stage credit.

## Question and scope

Can the selected neighbor exchange still distinguish one pulsed state from its sham after one fresh observation window? Failure would limit transfer of the earlier conditional example. No population inference over networks or long-term claim. No new pulse search.

## Inputs and protocol

Use the single pre-intervention seed 4 of EXP-008p. Compare case 0 of EXP-008q (+1% on 14,27, first positive witness in lexicographic order) with its sham case 4. Construct the exact rational W1 for each using the archived coefficients and the EXP-008q recurrence, then convert each weight once to binary64. The pulse is now off. Verify the cast preserves each original post-pulse mutual graph. Compute one new update only, using the corresponding archived K of EXP-008q graph 1 for the pulse and 0 for sham. Use the existing EXP-008m update and L selector with original priorities. Hold the candidate support fixed.

For each of 32 independent stream indices s=0,...,31 take the first uint32 from SeedSequence([830,4,s]), require uniqueness. Pair the two states using the same random stream. Simulate the corrected Glauber kernel on each W1 with burn 50, 3500 samples and thinning 2 as in EXP-008n. Use the first 350 draws for short and all 3500 for long. Estimate binary pair MI in bits, update and select. Archive W1, priority, histories, MI, W2 and masks. Require symmetric weights, positivity exactly on candidates, zero diagonal, row sums <=0.85+1e-12 and max selected degree six. Abort on missing pairs or invalid states.

## Decisions

- H054a. The frozen original MI[8] of EXP-008n long seed 4 reproduces each full post-pulse graph at W2. Independent replay must check initial rational conversion, all ranks and both pair MI and updated weights to 1e-10, and independently regenerate at least the first and last paired histories. Failure blocks interpretation.
- H054b. In at least 24 of 32 long paired histories the pulse must retain edge (41,47) without (14,47) AND the sham must retain (14,47) without (41,47). Null is fewer than 24. This paired test measures immediate discrimination under shared noise. No relabeling cases with both or neither edge as successes.

Report joint successes, each arm's own edge-pattern retention, counts of both/neither and exact whole-mask retention for both lengths. Report exact two-sided 95% binomial intervals for paired success across streams conditional on these states, plus the paired long-minus-short difference and its sample SD. No inference from pooling edges or treating lengths as independent. Record all rows, provenance and failures. Budget one process, single-thread BLAS, 180 seconds including compilation, 40 MB primary storage.
