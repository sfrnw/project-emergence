# How the preparation changes the spread of a forced error

[All research topics](../../README.md) | [Transport and locality](../../transport/README.md) | A04

28 December 2026 | Fixed graph study | 13/28 unchanged

## Main result

At 480 vertices, take two copies of a gas differing at three ports and
rewind for 44 ticks. Use exactly the same two copies to compare two
routing maps. **Which map limits damage depends on how the background
was made.** On an intrinsic background the intrinsic map leaves 32.60
changed bits against 67.77 for the control. On a control background the
control wins, 69.19 against 94.69 for intrinsic routing. When the initial
particles are shuffled, the control wins again, 73.26 against 112.53.

Both maps have two circuits of length N. Both receive the same forced
split at the same time within each comparison. Neither circuit lengths
nor a difference in first-split time explains the reversal here. Changing
the background can reverse the preferred growth map. The model still
supplies a static graph and a clock.

![A04 animated replay. Three starting differences become three on intrinsic routes and five on balanced routes.](preview.gif)

[Play A04 in your browser](https://sfrnw.github.io/project-emergence/transport/split.html) | [Download the offline viewer](replay.html?raw=1) | [All animations](../README.md)

The preview shows one 48-vertex run. In the player, switch the background
while keeping the graph, two maps and probe fixed. The first 48-vertex
class, first probe and all 32 blocks are available. Each panel shows the
distance between two copies evolved with its indicated map. Coordinates
are for drawing only. The first block is displayed by default.

**Separate A02 transfer completed.** The [EXP-040 report](TRANSFER_040.md)
confirms ten exact surfaces across five classes and all 48 terminal graphs.
Three additional graphs have perfect three-step displacement and fail
the surface test. The transfer and A04 have separate samples and protocols.

## Design

[Specification](SPECIFICATION.md) at 9af766a, implementation at 5758738,
[replicates](replicates.csv) and [estimates](summary.csv) at 9bdec35.
The parent commit is f168093. A03 suggested a reversal even among cases
matched by observed first-split time. A04 intervenes directly at that time.

Use the 109 bipartite two-circuit classes of A03 and 32 fresh blocks
per class. The intrinsic map I continues straight through the local
all-square link. The balanced control B is the A03 random Euler merge
and balanced cut. It has a specific nonuniform distribution. Both maps
have two unoriented circuits of length N and three independent linear
invariants. Sample four ports with replacement where the matchings agree,
so the local challenge has the same interpretation in both maps.

The 3,488 blocks required 7,482 Euler proposals. We rejected 3,994 parents
with no admissible balanced cut and zero maps for disjoint local matches.
The maximum number of proposals in a block was 17. All classes had 32
distinct B maps. No B equalled I, and the smallest agreement set had six
vertices. We retained the 144 blocks containing a repeated probe. These
results apply at locally agreeing sites. They do not measure an average
over every vertex. The local rule is label invariant under transported
routes and state. Reusing the same random seed on a relabelled graph
need not produce the transported realization.

### Preparation and intervention

Let H = ceil(2 sqrt N). Prepare a random disk as in A02 with independent
.75 occupancy inside radius floor(sqrt N / 4) and zero elsewhere.
Backgrounds I and B are the same disk advanced H ticks under the indicated
map. S is a common uniform permutation of the original bits, stationary
at fixed mass before intervention. There are three backgrounds, two
growth maps, two interventions and four probes per block. The archive
therefore contains 167,424 paired trajectories.

For a sampled port j, let i be its mate. The other two ports are called
cross ports. At time zero F sets (i, cross, cross) to 100 in one copy
and 011 in the other, keeping j unchanged. Both maps receive this same
pair. The mass difference is +1. One forward tick gives a one-bit
predecessor for the inverse collision under either growth map. Indeed,
if j is empty, the lone i arrival is routed to j while the cross pair
scatters to i and j. If j is occupied, the i,j pair scatters to the
cross pair while the three-particle pattern routes to i and the cross
pair. In both cases the outputs differ only at i before edge exchange.
This proves local admissibility. It does not imply the predecessor
occurred in the original preparation.

F edits the reference background. The change in reference mass ranges
from -2 to +1. In 10,617 of 13,952 intrinsic preparations, 10,110 balanced
ones and 10,126 shuffled ones it is +1, counting probes. In sensitivity
arm X the reference remains intact and its copy flips the same three bits.
X can have a mass difference of three and need not be a genuine split.

Evolve both copies for H inverse ticks with growth map I or B.
The endpoint is their Hamming distance in bits. PR denotes preparation
P and growth route R. In particular II versus BB changes both factors.
II versus IB and BI versus BB change only the growth map. Unmodified
matching runs recover the disk exactly. The edited reference need not.

### Estimation

First average the four probes in each block, then the 32 blocks per
class. Weight classes within size in proportion to 1/Aut from A01.
Divide these weighted means for ratios. The 2,000 paired within-class
bootstrap resamples preserve the entire block. Intervals are marginal
95% percentile limits for Monte Carlo uncertainty on this fixed panel.
The two target sizes came from A03. No pooled significance or
simultaneous coverage claim is made.

## Primary results [OBSERVED]

Each entry is a mean number of changed bits after a forced split.
Only 240 and 480 enter the prespecified decisions.

| N | II | IB | BI | BB | SI | SB |
|---:|---:|---:|---:|---:|---:|---:|
|36|8.87|10.09|10.26|9.96|9.60|9.91|
|48|7.23|10.40|10.27|10.35|9.08|9.28|
|64|18.55|22.62|23.58|21.89|24.61|23.80|
|72|12.58|21.50|21.27|20.01|22.35|22.52|
|96|13.32|20.48|22.72|20.04|21.71|19.31|
|144|21.96|38.15|43.73|36.10|45.82|39.06|
|240|16.51|27.03|37.12|31.31|39.19|29.47|
|480|32.60|67.77|94.69|69.19|112.53|73.26|

| Prediction | 240 [95%] | 480 [95%] | Decision |
|---|---:|---:|---|
|D, II / BB <= .80|.528 [.498,.560]|.471 [.447,.499]|Pass|
|S, SI / SB > 1|1.330 [1.296,1.366]|1.536 [1.502,1.570]|Pass|
|C, IB - II > 0|10.52 [9.15,11.80]|35.17 [31.97,38.48]|Pass|
|C, BI - BB > 0|5.81 [4.38,7.23]|25.51 [22.71,28.57]|Pass|

All eight point comparisons pass and no marginal interval contains its
cutoff. The pattern is size dependent. At 48 the balanced-background
growth contrast is slightly negative, and the shuffled ratio is below
one at 36, 48 and 72. These smaller sizes were descriptive from the start.

For disk backgrounds the difference II - BB has a symmetric decomposition.
The growth term is the average of II - IB and BI - BB. The preparation
term is the average of II - BI and IB - BB.

| N | II - IB | BI - BB | Growth [95%] | Preparation [95%] | II - BB |
|---:|---:|---:|---:|---:|---:|
|240|-10.52|5.81|-2.35 [-3.14,-1.55]|-12.44 [-13.88,-11.06]|-14.79|
|480|-35.17|25.51|-4.83 [-6.58,-3.16]|-31.76 [-35.14,-28.24]|-36.59|

The small average growth term hides two large effects with opposite
signs. This decomposition averages the two orders of changing factors.
It cannot assign a unique mechanistic share to preparation in the
presence of interaction. All arithmetic uses unrounded values.

## Sensitivity, returns and limits

With X the corresponding (D, S, IB - II, BI - BB) estimates are
(.536, 1.333, 10.65, 6.09) at 240 and (.477, 1.528, 36.17, 26.76)
at 480. The directions persist with the original background intact.
X is descriptive and uses the same probes. The change of mass distribution
prevents treating it as an exchangeable independent replication.

[Current bound and counts](CURRENTS.md) give the separate post-hoc check.
Only 29 of 83,712 F trajectories reached distance one and seven ended
there. Among X trajectories a mass gap of three rules out 61,930 returns
and conserved signed currents exclude 12,167 additional ones. Only four
of the 9,615 remaining trials reached one. A large reduction in average
damage need not involve total recombination down to a single difference.

The study tests response to a local challenge under two supplied fixed
maps. It leaves local agreement selection, time budget, winding, background
correlations and the particular balanced sampler in scope as limitations.
The shuffled comparison uses a stationary background before F edits it.
There is no evidence here of a preferred time direction, graph feedback
or an independent stage promotion.

## Verification and handoff

The independent skeptic accepted the primary study. Without project
imports the reviewer reconstructed all 109 graphs, checked the 3,488
balanced maps and 13,952 probe agreements, and reproduced all estimates
and bootstrap endpoints to 1.14e-13. Full circuit retracing in place of
union-find and a 16-pattern update table reproduced 10,464 endpoint
distances and return flags on 218 blocks, including the first and last
block of each class. Independent orbit reconstruction also confirmed
all 192 occupied current bins.

The local suite checks all local inputs, label rebuilds, three-bit free
motion, individual masses, reversal, parity, light cones, signed currents,
rejections, archive transfer and every displayed frame. The offline Chrome
test covers live playback, reduced motion, scrubbing and all six panels.
All 86 tests across A01 through A04 passed. No edits to central files.

### Reproduce from the repository root

Use the project Python environment and Node 24.6 for the browser check.

~~~powershell
$py = '..\project-emergence\.venv\Scripts\python.exe'
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$dir = 'research\astra\A04'
& $py -B research\astra\A02\transfer.py --exp040 f1680937103ccb883d5bbecddf84c3fddd71c159
& $py -B "$dir\forced.py"
& $py -B "$dir\aggregate.py"
& $py -B "$dir\currents.py"
& $py -B "$dir\viewer.py"
& $py -B -m pytest -q -p no:cacheprovider --capture=sys research\astra\A01\test_a01.py research\astra\A02 research\astra\A03 $dir
node "$dir\check_replay.mjs" 'C:\Program Files\Google\Chrome\Application\chrome.exe'
~~~

Writers refuse to replace differing archives. This scoped daily report
covers physical interpretation, mathematical bounds, numerical work,
information flow, system response, independent skeptical review, archive
history and research direction.

**Next discriminating test.** Vary preparation duration independently
of the growth horizon. Keep the two initial copies identical across
growth maps and compare full damage curves. A peak in the matching
advantage tracking the preparation duration would support refocusing
during reversal. A broad advantage independent of that duration would
motivate a test of longer-lived background correlations.
