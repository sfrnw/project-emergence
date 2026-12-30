# Pre-offer qualification and marked walker histories

30 December 2026 · Aleksandr Safronov, in collaboration with AI

[Summary](2026-12-30_exp070f_summary.md) · [Protocol](../../experiments/EXP-070f/SPECIFICATION.md) · [Runner](../../experiments/EXP-070f/run_exp070f.py) · [Archive](../../results/EXP-070f/) · [Independent review](../negative_results/adversarial_review_exp070f.md)

**H108a [OBSERVED] in the registered subgroup.** Fifteen pairs met the pre-offer rule. Twelve favored late exchange, none favored the disabled continuation and three tied. The pooled sign tail is 1/4096. The test addresses direction among discordant pairs in this selected population.

## Provenance and selection

The [earlier exploratory split](../negative_results/adversarial_review_exp070e.md) prompted protocol `e456677`. Four passing synthetic controls and the runner are at `0edf409`. Archive `e6ea695` uses the unchanged split function from EXP-070e, with fresh indices 32–47 at each size under [70072,153]. Both branches have exchanges off through round 65. The local block of round 66 is identical. Before the first exchange offer we require slot zero to fail and at least one other slot to qualify. Qualification means zero signed spin sum and no same-sign edges. All qualifying walker identities are marked once.

OA enables alternating exchange in rounds 66–75. OO keeps it disabled. Each start contributes one paired count of qualifying post-exchange rounds. Both archived arms represent 2,154,000 graph attempts and 122,848,000 spin picks each, with early work shared. OA accepts 506 of 2,080 enabled late offers. All 64 paths completed without replacement. The 2,499,162-byte archive fits the storage target. The runner recorded 6,435.79 seconds, exceeding the 1,500-second target. Host timestamps show long gaps including 08:47 to 10:00. The cause is undetermined. This elapsed figure is unsuitable as a CPU benchmark. No adjustment was made.

## Registered comparison

| Size | Eligible / all | OA | OO | Wins / losses / ties | One-sided p | 95% interval |
|---|---:|---:|---:|---:|---:|---:|
| 36 | 11/16 | 65/110 (59.09%) | 0/110 | 8 / 0 / 3 | 0.003906 | 0.631–1 |
| 48 | 4/16 | 38/40 (95.00%) | 5/40 (12.50%) | 4 / 0 / 0 | 0.06250 | 0.398–1 |
| Combined | 15/32 | 103/150 (68.67%) | 5/150 (3.33%) | 12 / 0 / 3 | 0.000244 | 0.735–1 |

Both sizes reached the four-pair minimum and had positive win margins. The pooled exact upper tail is below 0.05. Ties are omitted from this tail. The intervals are individual Clopper–Pearson intervals for a win given a discordance, assuming a common probability in the pooled row. The 48-vertex sample is exactly at the minimum. Its separate tail exceeds 0.05.

The excluded group was descriptive. At 36 vertices the remaining five pairs gave 10/50 versus 0/50 observations and two wins with three ties. At 48 the remaining twelve pairs gave 9/120 versus 2/120 and two wins with ten ties. Combined, 19/170 versus 2/170 gave four wins and thirteen ties. These figures do not test an interaction with eligibility.

## Identity and state

| Eligible OA starts | Mark reached zero | Arrived qualified | Exact graph and signs on entry | Marked / other successful observations | First success marked / other / absent |
|---|---:|---:|---:|---:|---:|
| 36 vertices | 8 | 8 | 3 | 65 / 0 | 8 / 0 / 3 |
| 48 vertices | 4 | 4 | 3 | 34 / 4 | 4 / 0 / 0 |
| Combined | 12 | 12 | 6 | 99 / 4 | 12 / 0 / 3 |

The [run records](../../results/EXP-070f/summary.json) give each first round and walker ID. The [review](../negative_results/adversarial_review_exp070f.md) found 21 marked entries, six with identical graph and signs, all six in round 66. A label survives changes in links or signs. No OO walker changed position. Only snapshots at the registered boundaries are observed.

## Verification and decision

The [independent verifier](../verification/check_070f.py) checked 36,000 archived snapshots, 31,200 exchange offers, the identical prefixes and 16,220 common-history comparisons. Registration across four related experiments identified 96 distinct starting graphs and 54,000 distinct slot seeds taking one condition per start. [Unbranched replays](../verification/replay_070f.py) matched all 13 arrays on both index-32 arms at both sizes. Two further comparisons to the original disabled trajectory matched. [Archive checks](../../tests/test_exp070f_archive.py) cover corrupted labels and all replay marks.

The physical model distinguishes movement of a walker from unchanged geometry. The statistical test uses starts as units. Computational and information checks validate the copied state and histories. The systems diagnosis tracks entry and subsequent qualification separately. Historical evidence is kept outside the fresh comparison. Independent review leaves SPACE at 3/4 and the ledger at 16/28. No flat-space, scaling or mixing claim follows.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
