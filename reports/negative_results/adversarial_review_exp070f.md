# Independent review of EXP-070f

30 December 2026 | [Protocol](../../experiments/EXP-070f/SPECIFICATION.md) at `e456677` | [Runner](../../experiments/EXP-070f/run_exp070f.py) at `0edf409` | [Archive](../../results/EXP-070f/) at `e6ea695`

**Accept H108a [OBSERVED] for the registered subgroup and window. Keep SPACE at 3/4.** Late exchange won 12 of 15 eligible pairs. Three tied. Every first success in the exchange arm involved a walker already marked before the first offer. Exact graph and sign matches occurred only during that first exchange round.

## Attempts to falsify the result

The [earlier observation](adversarial_review_exp070e.md) supplied the question. The new test used disjoint starts 32 through 47 at each size. Both schedules disabled exchanges in rounds 1 through 65. OA enabled exchanges in rounds 66 through 75. OO kept them disabled. A network qualified when the signed sum and number of like-sign links were both zero.

I reran the [independent verifier](../verification/check_070f.py). It checked 36,000 archived slot snapshots and 31,200 offer records, including duplicated common prefixes. Scheduled draws matched. Each pair agreed through the local updates in round 66, before the first offer. Across EXP-070c through EXP-070f, counting one arm per start, all 96 starting graphs and 54,000 slot seeds were distinct. The [replay](../verification/replay_070f.py) log showed all 13 arrays matching on four unbranched index-32 paths and both predecessor OO runs.

I separately unpacked each graph, checked spin balance and tested whether the sum of spin products over directed edges equaled minus twice the edge count. Starting with the original identity order at round 66, I applied each half sweep as disjoint transpositions, preserving the odd-first order in that round. The resulting occupants, marked identities, first successes and raw graph and spin comparisons agreed with the [reported rows](../../results/EXP-070f/summary.json).

## Selection and inference

All 32 target slots failed just before the first offer. In this sample, eligibility therefore depended on whether at least one other slot qualified. The rule selected 11 of 16 starts at 36 vertices and 4 of 16 at 48. The larger size exactly met the minimum. Neither the earlier exploratory starts nor the 17 excluded starts entered the test.

| Vertices | OA qualifying rounds | OO qualifying rounds | Wins / losses / ties | Exact upper tail | 95% interval for a win given a discordance |
|---|---:|---:|---:|---:|---:|
| 36 | 65/110 | 0/110 | 8 / 0 / 3 | 0.00390625 | 0.631-1 |
| 48 | 38/40 | 5/40 | 4 / 0 / 0 | 0.0625 | 0.398-1 |
| Combined | 103/150 | 5/150 | 12 / 0 / 3 | 0.000244140625 | 0.735-1 |

The independent units were 15 starts. Twelve supplied a direction. The fair-sign tail is 1/4096. Both sizes had more wins than losses. The four pairs at 48 vertices alone could not reach 0.05 even with four wins. The pooled Clopper-Pearson interval assumes a common conditional win probability. The ten observations per trajectory are dependent.

Six eligible OA runs qualified in all ten rounds, four in eight, one in seven, one in four and three in none. The only qualifying OO observations came from [48 vertices, start 41](../../results/EXP-070f/48_41_OO.npz), in rounds 71 through 75. The 17 excluded pairs yielded 19/170 OA versus 2/170 OO observations and four wins with thirteen ties. These descriptive counts support no test of differences between subgroups.

## What moved

Twelve eligible OA starts saw a marked walker arrive. In all twelve a marked walker arrived while qualifying and supplied the first successful observation. Three starts never qualified. First successes occurred six times in round 66, once in round 67, four times in round 68 and once in round 72. OO had no arrivals.

There were 21 marked entries, including repeat visits. Six matched both the marked graph and signs byte for byte. All six occurred in round 66, two from slot one and four from slot two through slot one. No local update intervened between marking and those entries. All 15 later entries retained the original signs but had changed adjacency matrices. A walker label tracks a history even as links change.

Marked occupants supplied 99 of 103 qualifying OA observations. The other four came from the original target walker in [start 39](../../results/EXP-070f/48_39_OA.npz) and [start 41](../../results/EXP-070f/48_41_OA.npz) at 48 vertices. Only six of the 99 marked observations matched the full marked state. None of the 103 successful OA or five successful OO observations had degree four at every vertex.

An exploratory breakdown by initial slot suggests a limit on reach. All 13 walkers marked in slots one through three reached the target, compared with one of five marked in slot five. All three unsuccessful eligible starts had just one mark, in slot five. Starting distance covaries with the slot's energy weighting. These dependent counts cannot identify the cause of the difference, establish continuous survival, or justify claims about geometry or other sizes.

## Compute overrun

The recorded 6,435.79 seconds exceeded the 1,500-second target by 4,935.79 seconds. Local output timestamps have long gaps between writes. Their cause is unknown, and I retained the full recorded elapsed time. All 64 paths are present. The 2,499,162-byte archive stayed under the 300 MB target.
