# Independent review of EXP-070d

30 December 2026 · [Protocol](../../experiments/EXP-070d/SPECIFICATION.md) at `b03a5a7` · [Runner](../../experiments/EXP-070d/run_exp070d.py) at `548070a` · [Archive](../../results/EXP-070d/) at `efc9d33`

**Accept H106a [OBSERVED] for occupancy in the registered window. Keep SPACE at 3/4.** Alternating exchange (ALT) produced more qualifying rounds in 12 matched pairs and fewer in one. Eleven pairs tied. Much of the advantage was already visible before the window opened. This comparison cannot isolate the effect of exchanges during the final ten rounds.

## Provenance and reconstruction

The frozen protocol precedes the implementation and archive in Git. I found no changes since `7fd4bd5` in the EXP-070c trajectory code or the earlier EXP-070b, EXP-070 and EXP-064 experiment directories. The [previous trial](adversarial_review_exp070c.md) motivated the question. It supplied no outcomes to the current test. Taking one arm per start across the two studies gave 40 distinct initial graphs and 22,500 distinct slot seeds.

I reran the [independent comparator](../verification/check_070d.py). It checked all 48 archives, 27,000 graph and sign snapshots and 23,400 exchange decisions, including disabled offers. Starting states and scheduled draws matched within pairs. All 355 comparisons with matching slot histories agreed. Each arm scheduled 1,615,500 graph attempts and 92,136,000 spin picks. The observed proposal counts differed, as allowed. The recorded [kernel replay](../verification/replay_070d.py) log showed exact agreement of 13 arrays in each of four seed-eight reruns. This is a separate reproducibility check. Boundary snapshots alone cannot verify each individual local update.

I also reconstructed the histories directly from unpacked adjacency matrices and signs. Balance requires exactly half the signs to be positive. Every link joins opposite signs exactly when the sum of spin products over directed edges equals minus the number of directed edges. For the post-exchange occupant of slot zero I used the original occupant if the first edge did not swap. Otherwise I used slot one, except when the odd edges went first and the next edge also swapped, sending slot two through slot one. All 480 before and 480 after statuses in the [saved rows](../../results/EXP-070d/summary.json) agreed.

## Statistical decision

| Vertices | ALT qualifying rounds | OFF qualifying rounds | Wins / losses / ties | Exact upper tail | 95% interval for a win given a discordance |
|---|---:|---:|---:|---:|---:|
| 36 | 94/120 | 31/120 | 7 / 0 / 5 | 0.0078125 | 0.590–1 |
| 48 | 29/120 | 4/120 | 5 / 1 / 6 | 0.109375 | 0.359–0.996 |
| Combined | 123/240 | 35/240 | 12 / 1 / 11 | 0.001708984375 | 0.640–0.998 |

The independent units are the 24 starts. Only 13 pairs supplied a direction. The fair-sign tail is (13 + 1)/8192. Both sizes had more wins than losses, and the pooled tail clears 0.05. The 48-vertex comparison alone remains uncertain. The pooled Clopper–Pearson interval assumes a common conditional win probability. The observed mean occupancy difference of 36.67 percentage points is descriptive. The test addresses direction among discordant pairs. Treating the 240 rounds per arm as independent trials would inflate precision.

## Timing and rival explanations

The following split is exploratory. Immediately after round 65, ALT qualified in ten runs and OFF in three. The three OFF successes were also ALT successes. The seven pairs with only ALT qualified at that point all favored ALT during the window, accounting for 67 of the 88 excess qualifying rounds. The other 17 pairs contributed five wins, one loss, eleven ties and a net 21 rounds. The round-65 states already reflect the interventions. Conditioning on their status does not recover an unbiased comparison of late exchange effects.

Before the exchange step ALT met both criteria in 119 of 240 observations. Eight gains and four losses during exchange brought the total to 123. OFF had 35 before and 35 after. The local blocks contributed one gain in ALT and two in OFF, with no observed local losses in either arm. A gain can persist across several observations. The net four immediate gains cannot measure the total contribution of exchange to later states.

Nine ALT and three OFF runs qualified at every recorded boundary from round 65 onward. In [36 vertices, start 8](../../results/EXP-070d/36_8_alt.npz) and [48 vertices, start 19](../../results/EXP-070d/48_19_alt.npz), the occupant changed while the slot continued to qualify. Slot persistence therefore need not imply persistence of the same network. Temporary failures between observations could also go unseen.

Only five of 123 qualifying ALT snapshots and four of 35 qualifying OFF snapshots had degree four everywhere. These came from [one ALT run](../../results/EXP-070d/36_11_alt.npz) and [one OFF run](../../results/EXP-070d/36_15_off.npz). The joint sign criterion alone establishes no flat geometry, mixing or behavior beyond the tested sizes.

A future test could branch identical full replica states after round 65 and vary only the remaining exchange decisions with matched local draws. A crossed design varying both earlier and later exchange would separate inherited differences from gains during the final stage.
