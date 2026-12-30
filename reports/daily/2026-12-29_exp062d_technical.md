# EXP-062d · Two particles responding to local and neighboring curvature

The broader test failed despite frequent contact. Only H102a passed. The two failures were the distance calibration on a fixed flat network and the requirement to beat both site-only controls.

[Protocol](../../experiments/EXP-062d/SPECIFICATION.md) · [Runner](../../experiments/EXP-062d/run_exp062d.py) · [Seed rows](../../results/EXP-062d/runs.csv) · [Aggregates](../../results/EXP-062d/summary.json) · [Independent decision](../negative_results/adversarial_review_exp062d.md)

## Design

The protocol, code and archive were committed in sequence at 9f07027, 7626105 and 104746d. The 120 trajectories used seed family [62064, 317]. Archive runtime was 134.89 seconds. The 14 replicas exchanged states at a common temperature. The two-particle arm used weight 16, neighbor fraction 2/3, quadratic stiffness 5 and positive-curvature coefficient 3. All point comparisons used the same positive-curvature penalty. These contrasts cannot identify its separate causal contribution.

## Mean graph distances and contact fractions

Each cell averages per-run means over ten seeds at 36 and eight at 48. Contact means one graph edge. Occupation samples within a run are dependent.

| Condition | Distance 36 | Distance 48 | Contact 36 | Contact 48 |
|---|---:|---:|---:|---:|
| Neighborhood, 16 | 1.0100 | 1.2250 | 0.9900 | 0.9542 |
| Site only, 16 | 2.5133 | 3.4333 | 0.5767 | 0.4458 |
| Site only, 8 | 1.5867 | 1.2833 | 0.8200 | 0.9125 |
| Uncoupled | 2.8500 | 3.3042 | 0.1400 | 0.0708 |
| Frozen flat | 3.0833 | 3.8292 | 0.1367 | 0.0708 |

The mixed field gave shorter distances than the uncoupled arm, the frozen network and the weight-16 site-only arm in 18/18 pairs each. The two-sided sign probabilities are 0.00000763. The respective Wilcoxon probabilities were 7.62939e-06, 0.00019575 and 7.62939e-06. The registered pooled 95% bootstrap intervals for distance were coupled [1.0093, 1.2611], null [2.9166, 3.1963], flat [3.2000, 3.6259]. Single-particle radial profiles passed 10/10 and capture on fixed curved networks passed 10/10.

The 48-site fixed network had mean distance 3.8292 against 3.5745 expected, just outside the tolerance of 0.25. The mixed field beat the weight-8 control on distance in 8/18 comparisons. Both are failures under the original protocol.

## What was independently checked

The [terminal verifier](../verification/check_062d.py) examined 120 terminal graphs. The [full replay check](../verification/062de_replay/REPORT.md) subsequently compared the two selected runs byte for byte, including spins, adjacency, occupancy and both curvature fields. The [independent review](../negative_results/adversarial_review_exp062d.md) recomputed the statistical criteria from seed rows. The [three-configuration comparison](../verification/q4_review.md) concerns finite energies on specified graphs. Its disconnected competitor is unreachable from a connected initial state under the component-preserving moves.

Transport through the exchange ladder is a diagnostic. It does not establish equilibrium. Graph coordinates in the [viewer](../../docs/index.html#binding) come from terminal graph distances. No intermediate configurations are inferred. All claims concern these simulations.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
