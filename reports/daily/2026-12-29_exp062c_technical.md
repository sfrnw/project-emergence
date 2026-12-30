# Curvature exchange on finite graphs

**Two of three preregistered criteria passed.** Occupied sites had elevated curvature, and a probe found the curvature peaks on fixed networks. Adjacency increased in the joint runs. The required distance comparison against the uncoupled control failed. No stage promotion follows.

[Specification](../../experiments/EXP-062c/SPECIFICATION.md) · [Runner](../../experiments/EXP-062c/run_exp062c.py) · [Runs](../../results/EXP-062c/runs.csv) · [Aggregates](../../results/EXP-062c/summary.json) · [Review](../negative_results/adversarial_review_exp062c.md)

## Protocol and evidence

The original history records the protocol and exchange algebra at bff6f6d, implementation at 6dab693, primary outputs at 3ff8648 and review at dee1a1c. Integration at f2bef4c preserved that history. The primary run took 127.03 seconds. The five replicas used temperature 0.32 and couplings 4.75, 3.6, 2.5, 1.3 and 0. Common energy terms cancel from the exchange ratio. This algebra gives no mixing-time certificate. [Paper X](../../mathematics/papers/paper_10_discrete_einstein_hilbert_backreaction.pdf) distinguishes the algebraic identities from the transport and Markov chain arguments.

The sampling unit is the paired seed. Each two-particle arm used ten seeds at 36 and eight at 48 vertices. The 30 snapshots per seed are repeated observations. The table gives arm averages, with contact defined by graph distance one.

| Vertices | Condition | Mean distance | Contact fraction |
|---:|---|---:|---:|
| 36 | Coupled | 2.270 | 0.683 |
| 36 | Uncoupled | 2.910 | 0.133 |
| 36 | Frozen flat | 3.050 | 0.110 |
| 48 | Coupled | 2.375 | 0.654 |
| 48 | Uncoupled | 3.104 | 0.113 |
| 48 | Frozen flat | 3.504 | 0.117 |

- **H098a passed.** All four checks passed. Occupied-site curvature beat the null in 18/18 pairs. The single-mass profile passed in 10/10. Bulk edge RMS curvature was 0.130 and 0.154 at the two sizes, both below the 0.16 ceiling.
- **H098b passed.** All ten paired probes passed the joint peak and distance comparison (two-sided sign p = 0.001953). The frozen flat control had no curvature force.
- **H098c failed.** Shorter distances occurred in 13/18 pairs against the null (sign p = 0.09625, Wilcoxon p = 0.10706) and 14/18 against frozen flat (0.03088 and 0.04740). The registered bootstrap intervals for mean distance were [1.633, 3.085], [2.870, 3.131] and [3.113, 3.400] respectively. Contact improved in 14/18 comparisons against each control (sign p = 0.03088). The coevolution check passed. Neither success replaces the missing distance result.

## Independent checks and interpretation

The [verifier](../verification/check_062c.py) reproduced all 84 terminal states' diagnostics using independent transport LPs, 138 aggregate entries and two bit-exact seed replays. Maximum scalar-curvature discrepancy was 4.45 × 10⁻¹⁶ or less. Four separate movie replays at 36 vertices and seed 0 reproduced all 72 frame records and their terminal arrays. Distances are shortest paths in each graph. The drawing coordinates have no physical units.

The registered metrics support curvature feedback in this finite model. They do not identify a force law, prove global equilibration, or establish which attractors dominate at other sizes. The [later archive analysis](../verification/062d_screen/README.md) tests a proposed change to the energy. Its evidence is conditional on selected terminal graphs and cannot alter the primary verdict.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
