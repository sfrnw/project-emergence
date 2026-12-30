# Sign qualification throughout the final stage

30 December 2026 · Aleksandr Safronov, in collaboration with AI

[Summary](2026-12-30_exp070d_summary.md) · [Specification](../../experiments/EXP-070d/SPECIFICATION.md) · [Runner](../../experiments/EXP-070d/run_exp070d.py) · [Archive](../../results/EXP-070d/) · [Review](../negative_results/adversarial_review_exp070d.md)

**H106a [OBSERVED].** Alternating exchanges won twelve pairs and lost one on the number of qualifying rounds. Eleven pairs tied. The one-sided exact tail was 14/8192 = 0.001708984375. The measured difference in mean occupancy was 36.67 percentage points. The test addresses direction among discordant pairs. The magnitude is descriptive.

## Design

The [earlier timing check](../negative_results/adversarial_review_exp070c.md) motivated a full-stage comparison. The protocol at `b03a5a7` preceded the runner and three synthetic checks at `548070a`. The [unchanged trajectory implementation](../../experiments/EXP-070c/run_exp070c.py) used indices 8–19 at each size under [70072,153]. Earlier observations did not enter the test. Each pair shares its initial state, local slot seeds and edge uniforms. ALT alternates the order of exchanges. OFF disables them throughout. Both scheduled 1,615,500 graph attempts and 92,136,000 spin picks per arm. Three workers completed 48 trajectories in 869.40 seconds. The 1,891,802-byte archive and verifier are at `efc9d33`.

The scored slot was zero, with the strongest penalty for joining like signs. Qualification required zero signed sum and no like-sign edge. The score is the fraction of rounds 66–75 qualifying after the exchange step. This includes the temperature change after round 70. There is no degree cutoff or quench. We compare paired counts with a one-sided sign test, requiring more wins than losses at each size and a pooled p at most 0.05. Repeated observations of one run contribute to one score.

| Size | ALT | OFF | Difference | Wins / losses / ties | p | 95% interval |
|---|---:|---:|---:|---:|---:|---:|
| 36 | 78.33% | 25.83% | +52.50 pp | 7 / 0 / 5 | 0.007813 | 0.590–1 |
| 48 | 24.17% | 3.33% | +20.83 pp | 5 / 1 / 6 | 0.109375 | 0.359–0.996 |
| Pooled | 51.25% | 14.58% | +36.67 pp | 12 / 1 / 11 | 0.001709 | 0.640–0.998 |

Intervals are individual two-sided Clopper–Pearson intervals for a win given a discordance. The pooled interval assumes a common conditional probability. The larger size alone gives weak evidence. The two sizes had markedly different mean scores.

## Boundary observations

Each row aggregates 12 runs. Pre and post count observations before and after the exchange step out of 120. Longest and final are mean lengths of consecutive qualifying post-step observations, including zero-length streaks. The final column counts round-75 successes by the last recorded gain since round 65. Carried means qualification at every recorded boundary throughout the window.

| Size and arm | Pre / post | Longest / final | Local gains / losses | Swap gains / losses | Carried / local / swap |
|---|---:|---:|---:|---:|---:|
| 36 ALT | 94 / 94 | 7.67 / 7.17 | 0 / 0 | 2 / 2 | 8 / 0 / 1 |
| 36 OFF | 31 / 31 | 2.58 / 2.58 | 1 / 0 | 0 / 0 | 3 / 1 / 0 |
| 48 ALT | 25 / 29 | 2.25 / 2.00 | 1 / 0 | 6 / 2 | 1 / 1 / 4 |
| 48 OFF | 4 / 4 | 0.33 / 0.33 | 1 / 0 | 0 / 0 | 0 / 1 / 0 |

At round 65, ALT already led 10 to 3. The [post hoc split](../negative_results/adversarial_review_exp070d.md) attributes 67 of 88 excess qualifying observations to seven pairs already discordant at that point. Treatment began before that boundary, so conditioning on it cannot isolate the effect of the last ten exchange steps. Qualification belongs to a slot and its occupant can change. Fifteen ALT and five OFF runs ended qualified.

## Verification and limits

The [independent audit](../verification/check_070d.py) reconstructed the sign and edge criteria from 27,000 packed states and checked all 23,400 offers. It independently reconstructed incoming slot identities, stage boundaries, streaks and paired tails. It checked 355 common-history snapshots, 40 distinct initial graphs and 22,500 distinct slot seeds across this study and its predecessor, taking one arm per start. [Four replays](../verification/replay_070d.py) at index eight matched all 13 arrays per trajectory bit for bit. [Archive checks](../../tests/test_exp070d_archive.py) cover corruption and plotted frames.

The mathematical comparison uses starts as independent units. The physical interpretation is confined to this spin model. Computational and information checks preserve the histories. The systems diagnosis separates gains from persistence. The historical comparison preserves the prior endpoint criterion. The independent review and decision keep SPACE at 3/4 and the ledger at 16/28. No continuous-time persistence, equilibration or crystallization is inferred.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
