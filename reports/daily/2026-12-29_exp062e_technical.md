# EXP-062e · Two particles responding to local and neighboring curvature

All ten checks passed under the narrower protocol. The independent reviewer approved only the first REALITY check for an observed finite-model effect.

[Protocol](../../experiments/EXP-062e/SPECIFICATION.md) · [Runner](../../experiments/EXP-062e/run_exp062e.py) · [Seed rows](../../results/EXP-062e/runs.csv) · [Aggregates](../../results/EXP-062e/summary.json) · [Independent decision](../negative_results/adversarial_review_exp062e.md)

## Design

The protocol, code and archive were committed in sequence at aa7753f, 6a92533 and ff87a79. The 120 trajectories used seed family [62065, 353]. Archive runtime was 153.82 seconds. The 14 replicas exchanged states at a common temperature. The two-particle arm used weight 16, neighbor fraction 2/3, quadratic stiffness 5 and positive-curvature coefficient 3. All point comparisons used the same positive-curvature penalty. These contrasts cannot identify its separate causal contribution.

## Mean graph distances and contact fractions

Each cell averages per-run means over ten seeds at 36 and eight at 48. Contact means one graph edge. Occupation samples within a run are dependent.

| Condition | Distance 36 | Distance 48 | Contact 36 | Contact 48 |
|---|---:|---:|---:|---:|
| Neighborhood, 16 | 1.0833 | 1.0292 | 0.9533 | 0.9708 |
| Site only, 16 | 2.7500 | 3.5917 | 0.5400 | 0.4083 |
| Site only, 8 | 2.5300 | 1.8875 | 0.5767 | 0.7792 |
| Uncoupled | 2.8600 | 3.2750 | 0.1433 | 0.0958 |
| Frozen flat | 3.0133 | 3.5479 | 0.1317 | 0.0906 |

The mixed field gave shorter distances than the uncoupled arm, the frozen network and the weight-16 site-only arm in 18/18 pairs each. The two-sided sign probabilities are 0.00000763. The respective Wilcoxon probabilities were 0.000196093, 0.000196093 and 7.62939e-06. The registered pooled 95% bootstrap intervals for distance were coupled [1.0130, 1.1241], null [2.9111, 3.1870], flat [3.1259, 3.3769]. Single-particle radial profiles passed 10/10 and capture on fixed curved networks passed 10/10.

The new protocol increased the fixed flat arm from 30 snapshots every four rounds to 120 snapshots every eight rounds. Weight 8 became a secondary comparison. The mixed field beat it on distance in 12/18 pairs. The contact difference at 48 vertices was 0.1917, short of the former threshold of 0.25. One 48-vertex fixed-control seed was exercised by a test after protocol freeze and before archival. Excluding that seed leaves the control inside both margins.

## What was independently checked

The [terminal verifier](../verification/check_062e.py) examined 120 terminal graphs. The [full replay check](../verification/062de_replay/REPORT.md) subsequently compared the two selected runs byte for byte, including spins, adjacency, occupancy and both curvature fields. The [independent review](../negative_results/adversarial_review_exp062e.md) recomputed the statistical criteria from seed rows. The [three-configuration comparison](../verification/q4_review.md) concerns finite energies on specified graphs. Its disconnected competitor is unreachable from a connected initial state under the component-preserving moves.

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
