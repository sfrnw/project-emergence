# Independent review of EXP-070b

30 December 2026 · [Frozen tests](../../experiments/EXP-070b/SPECIFICATION.md) at `246cc91` · [Implementation](../../experiments/EXP-070b/run_exp070b.py) at `1aecbb4` · [Archive](../../results/EXP-070b/) at `f80233e`

**Reject both success claims. Keep SPACE at 3/4.** Seven of sixteen runs finished with equal numbers of positive and negative spins in each arm. The only qualifying deliveries exchanged two walkers when the receiving slot already met all three conditions. Neither outcome supports a general mechanism for creating balanced states by exchange.

## Attempts to falsify the measurements

I reran the [independent audit](../verification/check_070b.py) without importing the experiment. It regenerated connected starting graphs by enumerating edge trials, checked paired signs, regenerated all slot seeds and exchange draws, and checked that untouched slots agreed between arms. All 18,000 recorded graphs were simple and connected. The signed sums, degree costs, frustrated edges and exact energy identity matched. A log-uniform comparison with integer ladder spacings reproduced all 15,600 exchange decisions, including the disabled arm. Endpoint visit histories gave zero complete cold–warmest–cold trips. A deliberately flipped final decision failed the synthetic audit.

Each arm scheduled 1,077,000 graph attempts and 61,424,000 spin picks. The valid proposals differed (922,659 ON and 921,216 OFF), as did accepted local changes (51,050 and 48,498). The archive bounds these counters against the schedule and net graph edits. It cannot certify every local move from snapshots. The [four reported seed-zero replays](../verification/replay_070b.py) compare every array using the original kernel and address repeatability. They share that kernel's potential errors.

## Frozen decisions

| Vertices | Balanced ON / OFF | Wins / losses / ties | One-sided tail | ON supply | ON delivery |
|---|---|---|---|---|---|
| 36 | 4 / 3 | 2 / 1 / 5 | 0.5000 | 1/8 | 1/8 |
| 48 | 3 / 4 | 1 / 2 / 5 | 0.8750 | 0/8 | 0/8 |

**H104a [REFUTED] under the registered rule.** The direction reversed at 48 vertices. The exact pooled upper tail is 42/64 = 0.65625, from three wins in six discordant pairs. The other ten pairs contribute no direction. The 95% interval for a common conditional win probability spans 0.1181 to 0.8819. Equal totals leave a wide range of effects plausible. The common probability assumption is especially uncertain given the opposite directions. The audit independently inverted binomial tails for all [reported intervals](../../results/EXP-070b/summary.json).

**H104b [REFUTED] as a descriptive threshold.** Neither size reached six runs with supply or four with delivery. The exact 95% intervals for each frequency run from 0.0032 to 0.5265 at 36 and from 0 to 0.3694 at 48. OFF had no delivery by design. Only one ON run supplied a qualifying state, so conditional transport efficiency remains poorly measured.

## Could the seven deliveries have fixed an imbalance?

No. In [36 vertices, seed 3](../../results/EXP-070b/36_3_on.npz), rounds 69 through 75 (one-based), walkers 5 and 3 alternated between slots zero and one. At every arrival, both incoming and outgoing states had zero signed sum, zero same-sign edges and degree cost eight. Both walkers had previously visited zero. The seven arriving graphs differ in their stored adjacency matrices. The seven events still represent one run.

I independently checked every field of the [exploratory decomposition](../verification/diagnose_070b.py) in all 32 archives. I decoded the packed edges and signs, inferred each arrival's source from the next round's walker identities, and applied the final round's exchanges separately. All fields agreed. Of 107 and 96 cold arrivals at 36 and 48 vertices respectively, only ten and one were balanced with no same-sign edges before applying the degree cutoff. The receiving slot gained that joint property three times and once, and lost it twice and zero times. These correlated events cannot be counted as independent trials.

A qualifying arrival can be a single hop. The cold link is attempted once per round and exchange preserves the graph and spins, so a qualifying arrival already counts as supply in that same round. The rule cannot establish survival across local updates or travel from the warmest slot. Even perfect swap acceptance can leave labels trapped under this schedule. With even and odd half-sweeps denoted by E and O, two consecutive rounds apply E, O, O, E. Under universal acceptance each half-sweep is its own inverse, so all labels return to their starting slots after two rounds. Actual acceptance was 1,486 of 7,800 ON attempts. This limiting example does not identify the cause of the missing full trips.

## Scope of a follow-up

After inspecting the archive, I also counted balanced cold endpoints without same-sign edges, ignoring the degree cutoff. ON had seven and OFF had two. This changed endpoint is exploratory and cannot rescue H104a. A fresh test could pre-register it and compare a constant half-sweep order with the alternating one. Keep independent seeds, count true same-walker trips and separate first repairs from repeated exchanges between qualifying states. No finding here establishes equilibrium, a flat surface or behavior at larger sizes.
