# Circuit lengths, first splits and the reversal of echo damage

[All research topics](../../README.md) | [Transport and locality](../../transport/README.md) | A03

28 December 2026 | Fixed graph study | No shared ledger change

## What survived the stronger control

Equalizing both circuit lengths leaves the A02 reversal intact. For a gas
prepared near one source on 480 vertices, a single flipped bit leaves
**15.88 changed bits** on the graph's intrinsic routes against **52.74**
on balanced random routes. Uniformly shuffle the very same particles and
the figures become **79.07 versus 48.80**.

The disk effect cannot be explained by fewer first splits at this size.
The error branches more often on the intrinsic routes, then
leaves less damage on average among branches. Even when comparing the same
class and tick of onset, the sign persists in a descriptive reanalysis.

![A03 animated replay. One flipped bit becomes three on intrinsic routes and seventeen on balanced routes.](preview.gif)

[Play A03 in your browser](https://sfrnw.github.io/project-emergence/transport/circuits.html) | [Download the offline viewer](replay.html?raw=1) | [All animations](../README.md)

The preview shows replicate zero on 48 vertices. The player shows the first sampled toggle for every
replicate of the first 48-vertex class, starting at replicate zero.
The selectors preserve the source draw, mass and toggle across comparisons.
The graph is static. Its positions approximate graph distances for display.
Each frame shows the measured vertex counts of differing arrival bits.

A separate [derivation and counterexample](SURVIVAL.md) connects geometry
to the exact first-split law. On a unique shortest path, the probability
of no split in k steps in an iid stationary gas of density p is
$(1-p(1-p))^k$. For a square with two competing routes, the correction
can be zero or strictly positive depending on port pairing. This constrains
early propagation. It leaves the later reversal open.

## Design and provenance

- [Protocol](SPECIFICATION.md) frozen at 0a26c97 on c1f7cae, implementation
  d48527a, [primary rows](replicates.csv) and [summary](summary.csv) at 53df1ee.
- All 109 A02 bipartite classes with two intrinsic circuits. Each gets
  48 fresh paired replicates, with 8 uniform distinct toggles each,
  3 maps and 2 starts. This gives 5,232 blocks and 251,136 simulated
  damaged rewinds. First-split tests cover all 33,619,968 port cases
  across clean trajectories. These cases are correlated.
- Each of 4N arrivals holds one bit. Local opposite ports minimize the
  A02 common-neighbor pairing score. A matched pair of arrivals alone
  scatters onto the other pair, otherwise arrivals follow their mates.
  The clock alternates local collision and edge exchange. At
  T = ceil(2 sqrt N) toggle one port, rewind T steps and measure final
  Hamming distance in bits. Each toggle has its own damaged copy.
- D starts with independent .75 occupancy inside a graph ball of radius
  floor(sqrt N / 4) and zero outside. S permutes these bits uniformly.
  Conditional on particle count, S is stationary because each map is a
  mass-preserving bijection. The two starts have the same total mass.
  Individual current values can differ between maps and preparations.
- Class weights within size are proportional to 1/Aut from A01. Point
  predictions are conjunctions with no pooling across sizes. Intervals
  use paired 2,000-draw within-class percentile resampling, keeping each
  replicate intact. They quantify Monte Carlo error on this fixed panel
  and have no simultaneous coverage guarantee.

### The two cuts

I uses the intrinsic map. Both unoriented circuits have length N.
For B, start with iid random local matchings, then merge circuits in
random vertex order at shared vertices by a random cross-pairing.
A merge joins two circuits. Previously skipped vertices cannot become
eligible later, and connectivity guarantees one Euler tour at the end.
Accept the tour only if some vertex has its visits N edges apart.
Choose one such vertex uniformly and split there. Cutting the two local
transitions leaves two paths, and exactly one alternative closes each
separately. This gives B lengths (N,N) and the same number of independent linear
invariants as I (three) by the A02 argument.

U splits the same accepted tour at a uniform unrestricted vertex.
B and U differ at most at the two cuts. Both inherit conditioning on
the parent. The split site varies with length. B/U is a sensitivity
check, with no claim to isolate a length intervention.

The balanced sampler has full support. Any target map can be the initial
draw with probability $3^{-N}$. Its circuits meet at some vertex by
connectivity. After the first merge that vertex is eligible and splitting
there restores the target with probability at least 1/N. This argument
gives no uniform weights or useful mixing bound.

The 5,232 accepted tours required 10,921 proposals, maximum 19 per draw.
Every class had 48 distinct B maps. No B equalled I. Mean local agreement
by size ranged from .340 to .347. U was balanced 67 times, including
43 identical B/U maps. We retained all of them. The CSV encodes each
map by one digit per vertex, the XOR mask on four neighbor ports sorted
by numeric label. The graph generator and seed index are inherited from A01.

## Primary results [OBSERVED]

Ratios divide mean damage in I by mean damage in B. Brackets give marginal
95% intervals. The last two columns compare B to U descriptively.

| N | Classes | Disk I/B | Shuffled I/B | Disk B/U | Shuffled B/U |
|---:|---:|---:|---:|---:|---:|
|36|2|.766 [.701,.834]|1.109 [1.019,1.202]|.993|1.025|
|48|6|.673 [.626,.725]|1.030 [.966,1.094]|.969|.985|
|64|6|.734 [.706,.764]|1.092 [1.049,1.137]|1.003|1.037|
|72|7|.518 [.493,.545]|1.084 [1.035,1.133]|.968|1.006|
|96|10|.557 [.525,.591]|1.059 [1.003,1.117]|.967|.992|
|144|14|.439 [.415,.464]|1.214 [1.172,1.258]|1.018|1.023|
|240|24|.361 [.342,.381]|1.288 [1.234,1.340]|.993|.990|
|480|40|.301 [.287,.317]|1.620 [1.580,1.664]|1.011|.992|

**D passes 8/8** point comparisons at I/B <= .80. The 36 interval crosses
.80. **S passes 3/3** at I/B > 1 for the prespecified 64, 240 and 480
replications. The other five S comparisons are descriptive. A02 informed
the selection of these three sizes. A03 used fresh draws.

### Branching and later damage

Let P be the probability over clean draws and a uniform toggle that the
difference ever exceeds one bit. A toggle with no split ends at one.
Thus $(E[d]-1)/P$ measures expected excess bits among split cases,
including zeros after recombination. We estimate the numerator from eight
sampled toggles per block and P from all ports. The quotient uses
aggregated means and differs from averaging per-block conditional means.

| N | Start | P I | P B | Excess I | Excess B | I minus B [95%] |
|---:|:---|---:|---:|---:|---:|---:|
|240|D|.740|.679|8.29|27.66|-19.37 [-20.61,-18.16]|
|240|S|.897|.889|22.71|17.56|5.16 [4.25,6.02]|
|480|D|.772|.681|19.28|75.97|-56.69 [-59.62,-53.68]|
|480|S|.978|.974|79.87|49.06|30.81 [29.13,32.55]|

**M passes 4/4** directional comparisons. The early split probability
and later excess can move in opposite directions. The estimator does
not distinguish repeated scattering, reunion of differences, available
growth time or spatial correlations in the background.

## Separate onset analysis [EXPLORATORY]

[Plan](TIMING.md) frozen at a005c58 after seeing the primary results.
[Timing table](timing.csv) at 977ca97. Only the eight sampled trajectories
per block enter this decomposition. Within each graph class and positive
onset tick, retain both observed means at the smaller of the two event
counts. This gives exactly the same weighted distribution of graph and
first-split tick to both arms on their overlap. The original unconditional
gap equals the common-mass contribution plus an unmatched residual.

At 480 the standardized disk excess is **23.08 vs 72.20**, covering
62.4% of I branches and 70.7% of B branches. The overlap contributes
-23.66 bits to the original -36.86 gap. With shuffled starts the excess
is **82.58 vs 51.54**, covering 83.9% and 84.2%. The overlap contributes
+25.32 bits to the +30.27 gap. All eight sizes retain these directions
on overlap. This is a sample decomposition. Selecting on a split can
select different backgrounds. No causal interpretation or new gate follows.

## Verification and release

Independent Role 6 review accepted the finite gates. It rebuilt all
109 graphs and checked the 5,232 rows, all route lengths, cut sites
and bootstrap endpoints, with maximum numerical discrepancy 5.69e-14.
Full circuit retracing and bit-packed evolution of every damaged copy on
28 rows matched 108,480 toggle cases, including all 1,344 sampled endpoint
counts and first times. Separate rational reweighting verified all 16
timing rows. The reviewer also accepted the survival law and both extensions
after independent enumeration. The original single-bend test had zero
discrepancy. The second construction was frozen separately after that
outcome.

Local tests independently replay every viewer frame, check all local
patterns and small fixed-mass cases, direct trajectories, route draws,
mass, parity, cone bounds, onset times, timing weights and polynomial
coefficients. The offline Chrome check exercises reduced motion, playback,
scrubbing and all four comparisons. A03 reuses the A02 viewer and A01
graph generator. It changes no shared dashboards or central files.

### Reproduce from the repository root

Use the A02 project environment with Python 3.13.2, NumPy 2.5.5,
Numba 0.68.1 and Node 24.6 for the optional browser smoke test.

~~~powershell
$py = '..\project-emergence\.venv\Scripts\python.exe'
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$dir = 'research\astra\A03'
& $py -B "$dir\study.py"
& $py -B "$dir\timing.py"
& $py -B "$dir\survival.py"
& $py -B "$dir\replay.py"
& $py -B -m pytest -q -p no:cacheprovider --capture=sys research\astra\A01\test_a01.py research\astra\A02 $dir
node "$dir\check_replay.mjs" 'C:\Program Files\Google\Chrome\Application\chrome.exe'
~~~

The primary writers check existing files and refuse replacements.
Role coverage included physical modeling, mathematical proof, numerical
implementation, information propagation, system response, independent
review, provenance and research direction. This document serves as the
scoped daily report and handoff.

**Next test.** To separate initiation from later growth experimentally,
prepare the same three departing differences at a fixed time on both
route maps. Couple the clean background and time budget, then measure
growth and recombination. Conditioning on naturally occurring splits
alone cannot answer that question. See the [forced split](../A04/REPORT.md) and the [archive check](../A04/TRANSFER_040.md). The clock and graph remain supplied. A03 makes no claim
of autonomous emergence or change to 13/28.

## Related animation from A04

How does a change travel on a surface from the census? In this later
experiment both panels start with the same three differences. The graph
stays fixed while the camera rotates. This example uses 48 vertices.

![A04 rewind with intrinsic and balanced routes](../A04/preview.gif)

[Play A04](https://sfrnw.github.io/project-emergence/transport/split.html) |
[A04 report](../A04/REPORT.md) | [All animations](../README.md)
