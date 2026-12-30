# Exchange order and the joint endpoint on fresh starts

30 December 2026 · Aleksandr Safronov, in collaboration with AI

[Summary](2026-12-30_exp070c_summary.md) · [Frozen tests](../../experiments/EXP-070c/SPECIFICATION.md) · [Runner](../../experiments/EXP-070c/run_exp070c.py) · [Archive](../../results/EXP-070c/) · [Independent review](../negative_results/adversarial_review_exp070c.md)

**One of two tests passed.** The alternating exchange schedule improved the joint endpoint over disabled exchanges on this sample. The fixed schedule failed the full-trip criterion. SPACE remains at 3/4 and the overall ledger at 16/28.

## Frozen design

The [previous reviewer](../negative_results/adversarial_review_exp070b.md) identified two possibilities. Universal acceptance with reversed sweep order restores all labels after two rounds. Separately, seven alternating runs and two disabled runs had balanced signs without like-sign edges at the end. That exploratory count motivated a new endpoint. The original balance-only result remains a tie.

Commit `dadf6ef` froze the new tests and Bonferroni thresholds. Commit `b9d6499` recorded the runner and four passing pre-data controls. Commit `7fd4bd5` archived the 48 trajectories and verification code. Fresh SeedSequence family [70072,153] supplied eight matched triples per size. Each triple shares a connected start, signs, all slot seeds and one uniform per edge per round. Each arm used 1,077,000 graph attempts and 61,424,000 spin picks. Runtime was 348.20 seconds using three workers. The archive totals 1,870,567 bytes. All runs completed once.

ALT reverses the order of the two half sweeps every round. FIX starts with even edges every round. OFF disables exchanges. The joint endpoint requires zero signed spin sum and no same-sign edges in slot zero after 75 rounds. We used no quench, degree cutoff, best-copy choice or pooling with prior experiments.

## Decisions

Each comparison needed more wins than losses at each size and a pooled one-sided exact paired sign tail at most 0.025. Reported 95% Clopper–Pearson intervals concern the probability of a win given a discordance. They are individual intervals, with a common conditional probability assumed for the pooled row. The empty case uses [0,1] by convention.

| Test | Size | Wins / losses / ties | p | 95% interval |
|---|---:|---:|---:|---:|
| Trips, FIX vs ALT | 36 | 1 / 0 / 7 | 0.5000 | 0.025–1 |
| | 48 | 0 / 0 / 8 | 1 | 0–1 |
| | pooled | 1 / 0 / 15 | 0.5000 | 0.025–1 |
| Joint endpoint, ALT vs OFF | 36 | 6 / 2 / 0 | 0.14453125 | 0.349–0.968 |
| | 48 | 5 / 0 / 3 | 0.03125 | 0.478–1 |
| | pooled | 11 / 2 / 3 | 0.01123046875 | 0.546–0.981 |

- **H105a [REFUTED].** FIX made one complete cold–warmest–cold trip at 36 vertices. ALT made none. Neither produced a trip at 48. Only one pair informed the sign test. The result leaves the magnitude and direction uncertain.
- **H105b [OBSERVED].** ALT achieved the joint endpoint in 6/8 and 5/8 runs versus 2/8 and 0/8 under OFF. The absolute difference across the 16 pairs was 9/16. The exact pooled upper tail is (78 + 13 + 1)/8192. Only the pooled tail was used for the test. Neither individual size clears 0.025 on its own.

## Descriptive counts

| Arm | Accepted swaps / offers | Balanced | Joint | Qualifying entries | Repairs | Runs with a repair |
|---|---:|---:|---:|---:|---:|---:|
| ALT | 1,486 / 7,800 | 12 | 11 | 22 | 7 | 4 |
| FIX | 1,582 / 7,800 | 7 | 5 | 12 | 3 | 2 |
| OFF | 0 / 7,800 | 4 | 2 | 0 | 0 | 0 |

An entry requires an incoming state meeting both checks. A repair additionally requires that the displaced state failed one or both. The new definition omits the earlier degree threshold. Seven ALT repairs were distributed across only four runs. At least seven of the eleven ALT successes therefore occurred without a direct repair. This limits a simple delivery explanation. The experiment cannot separate the effects of earlier swaps on subsequent local updates. Neither the balance-only contrast nor FIX endpoint performance was a third confirmatory test.

The [timing audit](../negative_results/adversarial_review_exp070c.md) found 9 wins, 2 losses and 5 ties at round 72 (p = 0.0327). Two gains during local updates in round 73 at 48 vertices changed the decision. The registered counts held through round 75. This timing check was post hoc. All eleven successful ALT networks still had positive degree cost (W between 4 and 32).

## Verification and limits

The [independent verifier](../verification/check_070c.py) checked 27,000 graph and sign snapshots and 23,400 exchange decisions. It reconstructed the initial draws, signs, costs and connectivity, used log uniforms and integer ladder spacings, checked half-round walker histories, and independently inverted exact tails. Matching whole slot histories imply identical local outcomes. These checks covered 483 ALT–FIX, 243 ALT–OFF and 201 FIX–OFF snapshot comparisons. Local counters are bounded by graph edits and scheduled steps. [Seed-zero replays](../verification/replay_070c.py) in all six size and arm combinations reproduced the 13 saved arrays in each archive bit for bit. [Archive tests](../../tests/test_exp070c_archive.py) also compare every plotted frame with the raw states.

The theoretical schedule limit and mathematical sign tests address different questions. Computational replay and information checks preserve matched histories. The systems diagnosis tracks repeated arrivals separately from repairs. Historical comparison keeps the two endpoint definitions distinct. The independent review and decision leave the stage score unchanged. No equilibrium, crystal, size 64 or physical inference follows.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
