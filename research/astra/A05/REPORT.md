# Time and reversibility | When does a gas remember its start?

[All topics](../../README.md) | [Transport](../../transport/) | [Time](../../time/) | [Interactive replay](https://sfrnw.github.io/project-emergence/time/recovery.html)

**A05, 28 December 2026.** On 15 fixed surfaces from EXP-046, the advantage of rewinding with the correct routes peaked at the preparation duration in all 12 comparisons of memory. For damage reduction the corresponding prediction failed in five of six disk comparisons. The two signals tell different stories.

[![Rewind with two routing maps and compare the two measured curves](preview.gif)](https://sfrnw.github.io/project-emergence/time/recovery.html)

[Offline player](replay.html?raw=1) | [Chart data](series.csv) | [Primary protocol](SPECIFICATION.md) | [Single observation protocol](BLIND_SPEC.md)

By default both drawings use the first 48-vertex hit by seed (3), replicate zero, a disk evolved for 12 ticks on intrinsic routes. The two maps rewind the same edited pair. Each frame records differences at vertices. Curves average all blocks and graphs of the selected size, including both preparations. Display coordinates play no part in the dynamics. Select another graph to change the example.

## What transferred from surface formation?

We read the [terminal archive](https://github.com/sfrnw/project-emergence/blob/d6ac5398ec2d4f206504869221e93a4be707aa0f/results/EXP-046/final_graphs.npz) at the certified commit. We classified all 48 graphs before selecting any for the gas. Each directed port starts one three-step pulse. E is the mean distance efficiency defined in the [pulse experiment](../A02/REPORT.md).

| Rule | Vertices | Surfaces | Classes | Paired fraction | E |
| --- | ---: | ---: | ---: | ---: | ---: |
| Spin | 36 | 8/12 | 6 | .977 | .973 |
| Spin | 48 | 7/12 | 4 | .976 | .973 |
| Spin removed | 36 | 0/12 | 0 | .757 | .732 |
| Spin removed | 48 | 0/12 | 0 | .646 | .629 |

Every hit was connected, bipartite and fully paired. **Perfect pulse efficiency can give a false positive.** At 48 vertices, spin seed 1 has E = 1 and every port paired, yet a vertex link has minimum degree below two. We excluded it on the frozen surface criterion. See [all labels, rejections and hashes](transfer_046.csv), [arm means](transfer_046_arms.csv) and [the census](../A01/REPORT.md).

## Recovery and damage

The [protocol](SPECIFICATION.md) froze at 09cfedb with the hit counts already known. In 256 paired blocks per graph we compared intrinsic routing I with a random pairing R held fixed and matched at the probe vertex. Circuit lengths can differ. The disk D fills each port in a random radius-one ball independently with probability 3/4. The shuffled start S permutes the same bits. After h forward steps on either map, keep the probe bit and set the other three ports to 100 and 011 in the reference and changed copies, respectively, in mate-first order. Rewind both copies under each map for t = 0 through 24.

**Exclude guaranteed recovery.** Each inverse step sends information across exactly one edge with only local mixing. By induction the effect of an edit at v after t steps lies on endpoints of walks of length t from v. Bipartiteness forces their distance from v to have parity t and that distance is at most t. The unedited state returns exactly at h under the original map. Both edits therefore recover every bit outside W, the ports at distance at most h and parity h. We checked this for both copies and used the same W at all ticks on each curve. Including the complement would add 6.22 to 6.86 bits to the measured advantage at h. In 5.4% to 9.7% of preparations one edited copy was already identical to the unedited state. These blocks stay in the sample.

O counts initially occupied ports in W still occupied, averaged over both copies. d is their full Hamming distance. Subscripts give forward then rewind map.

    M = (O_II + O_RR - O_IR - O_RI) / 2
    G = (d_IR + d_RI - d_II - d_RR) / 2

The margin subtracts the best other even tick, including endpoints, from the value at h. The unit is bits.

| N | h | Disk M | M margin | Shuffled M | M margin | Disk G | G margin | G peak tick |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 36 | 6 | 4.964 | 4.084 | 5.278 | 3.958 | .583 | -.109 | 8 |
| 36 | 12 | 3.827 | 2.834 | 3.999 | 2.796 | .229 | .072 | 12 |
| 36 | 18 | 2.744 | 1.869 | 3.157 | 1.809 | .118 | -.034 | 20 |
| 48 | 6 | 5.453 | 5.092 | 5.786 | 5.427 | .595 | -.438 | 24 |
| 48 | 12 | 4.683 | 4.331 | 4.830 | 4.397 | 1.117 | -.066 | 18 |
| 48 | 18 | 3.745 | 3.423 | 3.847 | 3.544 | .922 | -.061 | 24 |

* **Memory passed 12/12.** M(h) exceeds one bit with positive margin throughout.
* **Protection passed 6/6 by point estimate.** At N = 36, h = 18 the marginal 95% interval for G(h) spans zero (from -.020 to .262).
* **Timing refuted, 1/6.** Even the lone positive margin has interval [-.010, .148]. The two h = 6 margins are negative throughout their intervals. Several peaks fall on the observation boundary. No extrapolation beyond tick 24 follows.

Equal weight per isomorphism class gives the same decisions. [All estimates and marginal intervals](summary.csv) use 2,000 paired within-graph bootstrap draws per size, recomputing the maxima, with equal graph weights for primary inference. They measure simulation uncertainty on this selected panel. They give neither simultaneous coverage nor uncertainty over new graphs.

## Can one observation reveal elapsed time?

After the primary archive at 7f2d519, a [separate protocol](BLIND_SPEC.md) froze at e2e9222. The observer knows the graph, two maps, direction, probe, disk law and uniform independent priors on map and duration (6, 12, 18). It sees only the probe side of the bipartition in one edited reference, excluding the three overwritten ports. It lacks the initial state, center, mass, other side and other observations.

**Exact likelihood.** At each tick all bits cross sides. Local collisions mix only bits arriving on the same side. For even durations the map factors into independent bijections of the two sides. Thus the missing side may be set to zero when inverting the observed side. For each of eight completions of the three erased bits, invert a candidate and count m occupied ports. Let a count possible centers on the observed side whose four ports contain that support. Let b count opposite centers whose four neighbors' sixteen ports contain it. For a uniform center and a disk of independent Bernoulli(3/4) bits the likelihood is

    sum over completions of 3^m (4^12 a + b) / (N 4^16).

Indeed a feasible center contributes probability 3^m / 4^k on this side with k = 4 or 16. The unseen side integrates to one. The disjoint completions include the empty support when possible. Sum over the nuisance map or duration, choose a maximum and split ties equally.

**Fresh observations.** We sampled 128 new blocks per graph, each with all six alternatives for each start. The decoder scores each observation in isolation. Blocks remain paired in the 2,000 resamples.

| N | Disk observations | Duration correct (95%) | Map correct (95%) | Unique feasible joint choice |
| ---: | ---: | ---: | ---: | ---: |
| 36 | 6,144 | 89.90% (88.93 to 90.82) | 98.66% (98.14 to 99.10) | 3,919 |
| 48 | 5,376 | 95.59% (94.61 to 96.51) | 98.05% (97.37 to 98.66) | 4,140 |

All four disk gates exceed two thirds. Every true disk hypothesis has positive likelihood. [Integer scores](blind_rows.csv) and [intervals](blind_summary.csv) expose ties and failed guesses.

**Shuffled control.** Conditional on mass, probe and maps, S is uniform on the mass shell. Each preparatory bijection preserves that law. The edit and observation are identical functions under all candidate histories. Therefore duration and map are unidentifiable, with optimal mean accuracy 1/3 and 1/2. For each fixed rewind map the edited pair has the same law under either preparation, so expected G is zero at every tick. M also uses the original state, so this cancellation need not hold for M.

The disk decoder assigned zero likelihood to every candidate for 5,914/6,144 and 5,256/5,376 shuffled cases. The prescribed full tie accounts for most of the near-chance control result. On just the 230 and 120 feasible shuffled observations, duration and map accuracy were 36.52% and 51.74%, then 31.67% and 50.00%. This subset is descriptive. The non-identifiability conclusion rests on stationarity.

## Verification and limits

Independent checks rebuilt the 48 graph classifications by isomorphism, 8,064 pulse walks and 3,840 primary blocks. Direct collision tables reproduced all 6,912,000 stored counts across 92,160 two-copy trajectories. A separate support-intersection calculation reproduced 138,240 likelihood numerators across 23,040 observations. Independent bootstrap differences were at most 1.78e-15. Tests include relabelling, exact inverse and parity bounds, free motion, exhaustive prior enumeration on the complete bipartite graph with four vertices per side, and every displayed frame.

Use a full Git checkout containing the pinned archive. Run the scripts in order from this study directory with NumPy, NetworkX, Numba, Pillow and pytest available. The writers check existing data for agreement.

    python -B archive.py
    python -B timed.py
    python -B summarize.py
    python -B blind.py
    python -B viewer.py
    python -B -m pytest -q -p no:cacheprovider --capture=sys .

[Raw curves](curves.npz) | [Block metadata](blocks.csv) | [Related physics probes](../../../reports/daily/2026-12-28_exp047_summary.md)

The gas runs on fixed graphs. We supplied a clock, its direction, a short list of durations and a preparation law. This evidence does not establish an autonomous arrow of time or change the ledger. A useful next test would hide the probe and ask whether timing survives uncertainty in the preparation law.

## Related replay | After the split

[![Identical starting differences with two routing rules](../A04/preview.gif)](https://sfrnw.github.io/project-emergence/transport/split.html)

[Compare preparation effects](../A04/REPORT.md) | [Signed currents](../A04/CURRENTS.md)
