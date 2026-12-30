# Independent review of EXP-062e

**Approve REALITY 1/4 for a finite-model effect.** Under the [frozen follow-up protocol](../../experiments/EXP-062e/SPECIFICATION.md), H103a, H103b and H103c passed all ten numerical checks. The measured effect is reduced two-particle distance and increased contact with curvature feedback in this specific graph model. The evidence supports only the first project milestone. A common origin for space, time and particles remains open.

[Runner](../../experiments/EXP-062e/run_exp062e.py) · [Data](../../results/EXP-062e/runs.csv) · [Summary](../../results/EXP-062e/summary.json) · [Independent replays](../verification/062de_replay/REPORT.md) · [Earlier review](adversarial_review_exp062d.md)

## Why the qualification matters

The protocol was frozen at aa7753f after the previous results were known. Implementation and tests followed at 6a92533 and the data at ff87a79. The seed family changed from (62064, 317) to (62065, 353). The flat control used 120 observations eight rounds apart, up from 30 four rounds apart. The follow-up retained the weight-16 point model as a primary comparator and relegated the weight-8 point model to exploration. These are substantive changes.

The weight-8 comparison would fail again under the earlier rule. The coupled model had 12 strict distance wins out of 18 with four ties. The old minimum was 14. The contact gain at 48 vertices was 0.1917 against an old requirement greater than 0.25. Both arms include the same positive-curvature penalty. These runs cannot estimate the independent contribution of adding that penalty.

## Recalculation from seed means

I checked 120 distinct arm, size and seed combinations. For paired tests I aligned ten seeds at 36 and eight at 48 by those indices. Each seed contributes one mean. The 30 or 120 observations within it are dependent. The coupled and dynamic comparison arms share starting configurations and have separate random streams after initialization.

| Condition | Distance at 36 | Distance at 48 | Contact at 36 | Contact at 48 |
|---|---:|---:|---:|---:|
| Neighbor mixture, weight 16 | 1.0833 | 1.0292 | 0.9533 | 0.9708 |
| Dynamic, weight 0 | 2.8600 | 3.2750 | 0.1433 | 0.0958 |
| Fixed flat graph | 3.0133 | 3.5479 | 0.1317 | 0.0906 |
| Point, weight 16 | 2.7500 | 3.5917 | 0.5400 | 0.4083 |
| Point, weight 8 | 2.5300 | 1.8875 | 0.5767 | 0.7792 |

**H103a passed.** All 82 dynamic endpoints were connected and conserved particle count. The largest recorded incremental discrepancy was 2.274 × 10⁻¹³ at the checked snapshots. In size order, the degree-four fractions were 1.000 and 0.9948, mean occupied degrees both 4, bulk RMS curvatures 0.1230 and 0.1384, triangle ratios 0.0147 and 0.0172 and mean positive-curvature sums 2.3021 and 2.7852. Occupied-site curvature means were 0.8431 and 1.1602 with contrasts over the bulk of 1.0399 and 1.4276. All 18 paired comparisons with the dynamic null favored the coupled arm. All ten single-particle profiles passed the ordering check with a mean center of 0.500 and a mean drop from the first ring to the outer region of 0.3023.

**H103b passed.** Both probes used the same saved graph and spins from the paired single-particle trajectory in all ten cases. Mean raw probe curvature was 0.520. Mean distance to the effective-field peak was 0.0233 against 2.8233 for the uncoupled probe. All ten pairs favored the active probe on both registered measures. At both sizes flat-graph distance errors were below 0.073 and contact errors below 0.018. The [pre-data test](../../tests/test_exp062e.py) evaluated the primary 48-vertex flat seed 0 after the protocol freeze. The 120 records cannot all be described as unseen. Removing that seed as a sensitivity check leaves distance 3.5571 and contact 0.09286 for the remaining seven at this size. Both still pass. The original decision uses all eight.

**H103c passed.** Against each of the dynamic null and the fixed flat control, all 18 pairs favored the coupled arm on distance, contact and probability of distance at most two. The latter probability was 0.9867 and 1.0000 at the two sizes. Against the weight-16 point comparator there were 18 distance wins and contact gains of 0.4133 and 0.5625. Each of these seven paired tests gave a two-sided sign p of 0.00000763. The largest two-sided Wilcoxon p was 0.000197 or less. Bootstrap 95% intervals for mean distance were [1.0130, 1.1241] for the coupled arm, [2.9111, 3.1870] for the dynamic null and [3.1259, 3.3769] for the fixed flat graph, using 10,000 resamples of the pooled 18 seed means and random seeds 620641 through 620643.

All runs recorded positive graph activity in the target slot during sampling, particle activity across replicas and accepted exchanges. The archived trip statistic counts half of all endpoint crossings. It is not a literal tally of complete returns. For a walker with h crossings, at least floor(h/2) disjoint round trips in either direction occurred. With 14 walkers and H total crossings, a lower bound is max(0, ceil((H−14)/2)). Applying the bound per run and then averaging gives at least 2.3 and 2.5 complete trips at the two sizes, clearing the required mean of two. This includes burn-in and does not establish equilibration.

## What was independently checked

The [original verifier](../verification/check_062e.py) performs terminal transport checks, checks three win counts and compares four replay fields. It reads the aggregate gate flag from the summary. I independently recalculated the criteria above from the CSV and verified the paired graph assignments. For all 9,606 terminal edges I solved the transport problem by matching equal-mass atoms using integer shortest-path costs, then summed exact rational curvatures. Both vertex fields agreed within 4.45 × 10⁻¹⁶ and the greatest energy difference was below 1.14 × 10⁻¹³. The additional byte comparison covers the two selected runs, their ten final arrays and all recoverable numerical summary fields except runtime. No verifier mismatch remains for these checks.

The accompanying [finite comparison](../verification/q4_review.md) is admissible in its corrected scope. The native Lean comparator accepted all seven rational statements with the default kernel and permitted axioms. The Windows comparison ran without Linux sandbox isolation. The graph examples and transport arguments require separate checks. The three configurations jointly apply at 36 vertices. The algebra neither proves a unique minimizing graph nor establishes a universal pair force.

## Limits on credit

The graph updates preserve connectedness by construction. The disconnected hypercube competitor cannot be reached from these starts. No coupled terminal graph at 48 vertices was bipartite, so the exact bipartite comparison cannot explain all observed outcomes. The field is local as a mathematical function. The implementation scans the occupancy array to sum it and uses global distances for measurement. Frozen-arm zeros in the bulk and error columns are unused placeholders. The dynamic incremental-energy check samples the first and last measurement, not every proposal.

The verdict covers the observed finite-run contrast and the corrected mathematical scope. It does not certify the stronger comparison in EXP-062d, strict locality of the entire implementation, a thermal equilibrium law, a physical theory of gravity or a higher project stage.
