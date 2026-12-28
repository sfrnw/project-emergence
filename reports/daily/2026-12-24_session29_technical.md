# Session 29 | Factorial intervention on a single selected transition

24 December 2026 | RQ02 and RQ03 | [Frozen specification](../../experiments/EXP-008r/SPECIFICATION.md) at 3c4d4f8 | [Primary decisions](../../results/EXP-008r/summary.json) | [Skeptical review](../negative_results/adversarial_review_session29.md)

**H053a and H053b [OBSERVED]** on the registered two-graph domain. LOCALITY remains 2/4. The four active cases are interventions on one state selected in EXP-008p, so no binomial inference is appropriate.

## Design and complete results

Each path starts with an exact one-step pulse or control from EXP-008q. Vertex 47 exchanges 14 for 41 in the four active cases. At the switched graph we independently enable the new drive on the removed edge (R), the added edge (A), and the other 31 changed entries (C). All calculations use the original drive array at the baseline graph. Updating a drive changes both endpoint normalizations. Thus the comparison concerns inputs to the full map.

| RAC | Four active paths, final neighbor of 47 | First certificate tick | Sham tick | Directed-only tick |
|---|---:|---:|---:|---:|
| 000 | 14 | 3 | 1 | 3 |
| 001 | 14 | 2 | 1 | 3 |
| 010 | 41 | 1 | 1 | 3 |
| 011 | 41 | 1 | 1 | 3 |
| 100 | 41 | 1 | 1 | 3 |
| 101 | 41 | 1 | 1 | 3 |
| 110 | 41 | 1 | 1 | 3 |
| 111 | 41 | 1 | 1 | 3 |

The controls always end at the original graph. All twelve anchor trajectories reproduce the original paths and terminal gaps. No case exited the two-graph domain or remained open. The joint update 110 suffices and removing both permissions from 111 eliminates persistence. The two inclusion-minimal successful sets are 010 and 100. Each is sufficient and neither is individually necessary. C changes return time and cannot be discarded for transient predictions. Of the 33 drive differences under exact binary comparison, three are below 1e-12.

## Arithmetic and verification

For each endpoint the six selected weights strictly exceed all four excluded weights at certification. The same strict inequalities hold for the capped target. Their positive convex combination preserves the selection. This fixes the next mutual graph and therefore the next target, closing induction. The [integer replay](../verification/check_008r.json) checked all 48 paths and 96 terminal margins. The minimum margin was above 7.50e-8. The guarantee begins with stored binary coefficients and assumes subsequent rational arithmetic and frozen information.

The evidence chain is EXP-008m (local training), n (paired histories), o (frozen information), p (witness selection), q (pulse withdrawal), and r (group interventions). The [Plasma AI Collatz repository](https://github.com/plasma-ai/collatz) documents a useful distinction between repository validation and executable evidence. We consulted the repository overview for this methodological distinction. No Collatz theorem enters the experiment.

From the project root, run the following with the project environment active.

~~~powershell
python reports/verification/replay_switch.py --structure-only
python reports/verification/replay_switch.py
python -m pytest -q tests/test_session29.py
~~~

The first command checks file presence and dependency links. The second runs six independent archive verifiers in fresh processes and checks selected outputs against their contracts. It does not retrain the networks or prove the underlying physical interpretation. The replay completed for all six suites. Remaining obligations include perturbations from new observations and replication across independently selected networks.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
