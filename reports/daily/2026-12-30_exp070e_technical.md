# Early versus late exchange in matched continuations

30 December 2026 · Aleksandr Safronov, in collaboration with AI

[Summary](2026-12-30_exp070e_summary.md) · [Specification](../../experiments/EXP-070e/SPECIFICATION.md) · [Runner](../../experiments/EXP-070e/run_exp070e.py) · [Archive](../../results/EXP-070e/) · [Independent review](../negative_results/adversarial_review_exp070e.md)

**Only H107b passed.** Enabling exchanges in the last ten rounds increased occupancy by 16.875 percentage points on average across the two early schedules. The sign test concerns direction across starts. Early exchanges had a larger mean effect but a less consistent direction.

## Intervention and provenance

The [earlier audit](../negative_results/adversarial_review_exp070d.md) found that differences at round 65 preceded most of the excess qualifying observations. Protocol `9879060` froze a paired two-by-two comparison. Commit `714af11` contains the runner and four synthetic checks. Archive `5a644bf` records 96 trajectories on 24 new matched starts. The [predecessor](../daily/2026-12-30_exp070c_technical.md) seed family [70072,153] supplied indices 20–31 at each size.

A denotes alternating exchange and O disabled exchange. The first letter covers rounds 1–65 and the second covers 66–75. Each early path was computed once and copied at its end, retaining adjacency order, cached costs, signs, labels and generator state. The branches shared local draws and edge uniforms. Each archived schedule represents 1,615,500 graph attempts and 92,136,000 spin picks across all starts. Counting prefixes once per archived path overstates physical work. Three single-thread workers completed the primary pass in 177.43 seconds. The archive occupies 3,750,433 bytes.

For each start and schedule, C counts the last ten rounds in which slot zero had zero signed sum and no same-sign links after exchange. Each contrast averages over the other intervention. In occupancy fractions, the early contrast is (C_AA + C_AO − C_OA − C_OO)/20 and the late contrast is (C_AA + C_OA − C_AO − C_OO)/20.

## Observations

| Vertices | AA | AO | OA | OO | Late after A | Late after O | Interaction |
|---|---:|---:|---:|---:|---:|---:|---:|
| 36 | 52.50% | 52.50% | 69.17% | 23.33% | 0.00 pp | +45.83 pp | −45.83 pp |
| 48 | 40.83% | 39.17% | 20.00% | 0.00% | +1.67 pp | +20.00 pp | −18.33 pp |
| Pooled | 46.67% | 45.83% | 44.58% | 11.67% | +0.83 pp | +32.92 pp | −32.08 pp |

The interaction is the late difference after A minus the late difference after O. These conditional contrasts and their difference are descriptive. No interaction test was registered.

| Contrast | Vertices | Wins / losses / ties | Mean effect | One-sided p | 95% interval |
|---|---:|---:|---:|---:|---:|
| Early | 36 | 5 / 7 / 0 | +6.25 pp | 0.80615 | 0.152–0.723 |
| Early | 48 | 7 / 2 / 3 | +30.00 pp | 0.08984 | 0.400–0.972 |
| Early | Pooled | 12 / 9 / 3 | +18.125 pp | 0.33181 | 0.340–0.782 |
| Late | 36 | 8 / 1 / 3 | +22.92 pp | 0.01953 | 0.518–0.997 |
| Late | 48 | 6 / 2 / 4 | +10.83 pp | 0.14453 | 0.349–0.968 |
| Late | Pooled | 14 / 3 / 7 | +16.875 pp | 0.00636 | 0.566–0.962 |

- **H107a [REFUTED].** The early sign contrast failed both the directional requirement at 36 and the pooled threshold. Larger gains can raise the mean even with fewer wins than losses at one size.
- **H107b [OBSERVED].** Both sizes had more wins than losses. The pooled fair-binomial upper tail for 14 wins in 17 discordances is 834/131072. The registered Bonferroni threshold is 0.025 for each hypothesis. The 48-vertex tail alone is above this threshold.

Every start contributes once per comparison. Ties are omitted from sign tails. Individual Clopper–Pearson intervals concern the conditional probability of a win among discordant starts. Pooled intervals assume a common conditional probability.

## Verification and limits

The [independent verifier](../verification/check_070e.py) checked 54,000 archived snapshots, 46,800 exchange offers and matching prefixes through the round-66 local updates. It found 64 distinct initial graphs and 36,000 distinct slot seeds across the three studies using one arm per start. The [unbranched replays](../verification/replay_070e.py) reproduced all 13 arrays on eight index-20 paths. Four more comparisons to the unchanged predecessor also matched for AA and OO. The [archive tests](../../tests/test_exp070e_archive.py) reconstruct each plotted status directly from packed edges, spins and walker labels.

The [independent review](../negative_results/adversarial_review_exp070e.md) found a potential difference in the supply of qualifying states outside the target before the first late exchange. It also found that no qualifying observation had degree four everywhere. The system-level question is whether a pre-existing qualifying state can reach the target. Timing and identities matter for that question. The matched sign comparison does not certify mixing, geometry or larger sizes. SPACE stays at 3/4 and the ledger at 16/28.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
