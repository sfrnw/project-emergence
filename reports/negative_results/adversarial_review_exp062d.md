# Independent review of EXP-062d

**Reject promotion.** The coupled pair spent 99.0% and 95.4% of its recorded snapshots in contact at 36 and 48 vertices. Two required comparisons failed. H102a passed its four numerical checks, H102b failed the flat control and H102c failed the comparison with both point couplings. Eight of ten checks passed. REALITY earns no credit from this run.

[Protocol](../../experiments/EXP-062d/SPECIFICATION.md) · [Code](../../experiments/EXP-062d/run_exp062d.py) · [Rows](../../results/EXP-062d/runs.csv) · [Summary](../../results/EXP-062d/summary.json) · [Tests](../../tests/test_exp062d.py)

## What decided the outcome

| Condition | Distance at 36 | Distance at 48 | Contact at 36 | Contact at 48 |
|---|---:|---:|---:|---:|
| Neighbor mixture, weight 16 | 1.0100 | 1.2250 | 0.9900 | 0.9542 |
| Dynamic, weight 0 | 2.8500 | 3.3042 | 0.1400 | 0.0708 |
| Fixed flat graph | 3.0833 | 3.8292 | 0.1367 | 0.0708 |
| Point, weight 8 | 1.5867 | 1.2833 | 0.8200 | 0.9125 |
| Point, weight 16 | 2.5133 | 3.4333 | 0.5767 | 0.4458 |

**H102b.** For two distinct uniformly chosen sites on the 6 by 8 torus, mean distance is 168/47. The observed absolute error was 0.25470 against the limit of 0.25. Its origin is undetermined. The two fixed curved probes used the same terminal graphs and spins as the corresponding single-particle runs. Capture passed all ten pairs. Mean probe curvature was 0.775 and mean distance to the peak was 0.010 against 3.063 for free diffusion.

**H102c.** At weight 8 the pure point model matches the coupling energy of the particular adjacent configuration in the comparison proof. The mixed model achieved a shorter distance in only eight of 18 pairs, with six ties. Fourteen strict wins were required. Two-sided Wilcoxon p = 0.09143 exceeded 0.01. The absolute contact gains of 0.1700 and 0.0417 each fell short of the required 0.25. At weight 16 the point comparison passed with 18 wins. That comparison matches the response to a constant field.

I aligned the ten 36-vertex and eight 48-vertex runs by size and seed. The coupled model beat both the dynamic null and the fixed flat control in all 18 pairs on each of distance, contact and probability of distance at most two. The two-sided sign p was 0.00000763 in each case and the largest Wilcoxon p was 0.000196. Pooled bootstrap 95% intervals for mean distance were [1.0093, 1.2611], [2.9166, 3.1963] and [3.2000, 3.6259] respectively. I resampled seed means 10,000 times per arm using the three recorded seeds 620641 through 620643. These intervals describe the pooled finite runs.

**H102a.** All 82 dynamic endpoints were connected and conserved particle count. The largest energy discrepancy at the sampled checks was 2.28 × 10⁻¹³ or less. Mean bulk RMS curvature was 0.1211 and 0.1351. Mean summed positive curvature was 2.2942 and 1.8544. The occupied-site curvature beat the null in 18/18 pairs. All ten single-particle profiles had the required ordering. The graph proposals preserve components by construction. A deletion keeps its alternate path, and the two-edge switch keeps the middle path through the common neighbor. Disconnection was inaccessible from these starts. No causal inference about the penalty preventing disconnection follows.

## Verification and limitations

The protocol and challenge were frozen at 9f07027, the code and tests at 7626105 and the archive at 104746d. The recorded runtime was 134.89 seconds, within budget. I independently checked all 120 terminal records. At each edge I expanded the two lazy measures to equal atoms with denominator twice the least common multiple of the endpoint degrees. Minimum-cost integer assignments on graph distances give exact rational curvatures. Across 9,603 edges the maximum absolute discrepancy in either vertex field was below 4.45 × 10⁻¹⁶. Recomputed terminal energies agreed at CSV precision.

The [original verifier](../verification/check_062d.py) checks selected statistics. Its replay comparison covers three floats within tolerance and one integer. The [additional byte comparison](../verification/062de_replay/REPORT.md) verifies all retained arrays and recoverable numerical fields except elapsed time on the two selected runs. The full trajectories were never stored.

The pre-data test suite did not enforce every promised tolerance. Repeating the 50 arithmetic trials with seed 20261229 gave 32 floating-point errors at least 10⁻¹³, with maximum 1.066 × 10⁻¹². The test permitted 10⁻¹¹. The exact cancellation identity still holds. The five-vertex sampling test uses absolute tolerances without a 3.5-standard-error calculation. Several incremental checks permit 10⁻¹¹ where the protocol specified 10⁻¹². These deviations survive any subsequent passing rerun.

The recorded round-trip statistic divides pooled end-to-end crossings by two. It gives 6.30 and 13.8125. A conservative lower bound on mean complete same-walker trips in either direction gives 1.0 and 8.125. The 36-vertex aggregate alone cannot certify two actual full returns. Occupation sums scan the whole vertex array inside graph proposals. Freeze-only zero entries for bulk curvature and incremental error are unused placeholders. They provide no independent evidence of flatness or numerical accuracy.

I accept the seven rational statements checked by Lean for the supplied numbers within the [finite three-configuration comparison](../verification/q4_review.md). The joint graph comparison is documented at 36 vertices. The disconnected competitor is outside the simulated connected sector. Vanishing curvature characterizes a class of minimizers, and positive energy leaves positive Boltzmann weight at finite temperature. The two failures above remain on record irrespective of the [follow-up](adversarial_review_exp062e.md).
