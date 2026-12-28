# A02 | When do intrinsic routes protect a reversible gas?

28 December 2026 | Astra | Fixed graph experiment | No ledger change

## Summary

A particle can find a straight path on every one of the 526 bipartite
square surfaces in A01 using only its local neighborhood. After a gas of
particles starts in a small disk, changing one bit and rewinding causes
less average damage with those paths than with random routes. The advantage
depends on how the gas starts.

In a fresh experiment we held the number of independent linear conservation
laws fixed. At 480 vertices, a disk produced 15.48 changed bits on intrinsic
routes versus 53.46 on the matched control. Shuffle the same particles
across the graph and the comparison reverses to **81.17 versus 48.48**.
This rules out unconditional protection in this panel. The dynamics still
need a supplied clock, a static graph and a specially prepared start.

![A02 animated replay. One flipped bit moves on both graphs for 14 rewind steps.](preview.gif)

[Play A02 in your browser](https://sfrnw.github.io/project-emergence/astra/a02.html) | [Download the offline viewer](replay.html?raw=1) | [All animations](../README.md)

The preview shows one 48-vertex run. The player starts with replicate 0 of the first
48-vertex primary class. Both copies differ by just one bit throughout
that example. All replicates of the first class of each sample are selectable.
Select the same replicate in both equal-current views to change the start
while holding the graph, routes, particle count and flip fixed.

## Primary results

[Specification](SPECIFICATION.md) frozen at f4e80b1. Implementation e48700a.
Primary archive 6222f7f. The panel exhausts the **bipartite A01 sector at
eight sizes**. It has 24 matched trials per class, 12,624 triples altogether.
A labelled graph receives equal weight within size, hence class weights
proportional to 1/Aut. These weights describe a counting measure. A sampler
or a physical preparation can give different frequencies.

Each line gives the single-particle distance gain over random routes, the
number of classes with a strict gain, coarse entropy changes in the two
time directions and the ratio of mean echo damage to the random control.

| N | Gain | Wins | Forward | Inverse | Ratio | 95% interval for ratio |
|---:|---:|---:|---:|---:|---:|---:|
|36|.1492|10/10|.06345|.06417|.681|.578 to .797|
|48|.1475|20/20|.10311|.10283|.661|.584 to .743|
|64|.2387|17/17|.11462|.11361|.642|.570 to .727|
|72|.2284|30/30|.13782|.13780|.615|.556 to .678|
|96|.2394|42/42|.11636|.11615|.629|.573 to .693|
|144|.3056|62/65|.11678|.11720|.562|.517 to .611|
|240|.3444|117/117|.08810|.08817|.499|.455 to .550|
|480|.4072|225/225|.10622|.10634|.458|.427 to .491|

**H1, H2 and H3 pass** their frozen finite conjunctions. H1 requires gain
at least .08 and at least 75% strict class wins by count. H2 requires both
increases at least .05 and imbalance at most .015. H3 requires a ratio at
most .80. Equal class weighting also passes all point criteria. See
[gates](gates.csv), [weight and shape comparisons](by_group.csv),
[classes](by_class.csv) and [raw replicates](replicates.csv).

The 2,000 paired within-class percentile draws per size measure Monte Carlo
uncertainty conditional on this panel. They give marginal intervals, with
no simultaneous coverage guarantee. No primary interval crosses its cutoff
under the frozen seeds. H3 at 36 is fragile. Its upper limit is .796595.
An exploratory independent 100,000-draw check gave about .7974, with
individual 2,000-draw batches on both sides of .80. The vote uses the
preregistered point rule.

### What the averages conceal

- E is mean graph displacement divided by t over **all** directed pulses,
  with t = floor(sqrt(N)/2). At 48 the compact L=8 and intermediate L=6
  groups both have E=1. Their random means are .85222 and .85276. Their
  intrinsic damage fractions are .01574 and .02226. This short pulse
  cannot resolve their shapes. At 144 the three losses are axial-24-6-0,
  torus-6-0-24 and torus-6-2-24. Each has E=.5 at t=6 due to wrapping.
- The initial ball has radius floor(sqrt(N)/4) and independent .75
  occupancy inside. The horizon is ceil(2 sqrt(N)). Coarse entropy per bit
  is the sum of log2 binomial(4,k) over local occupancies k divided by 4N.
  In 307 of 526 classes the mean forward increase is smaller than with free
  streaming. At 480 the intrinsic, free and random increases are .10622,
  .11066 and .11796. H2 offers no evidence of thermalization.
- Damage is the Hamming distance after a single uniform midpoint toggle
  and exact rewind, divided by 4N. At 480 the intrinsic mean is 25.43 bits
  versus 55.49. Yet damage exceeds one bit **more often** on the intrinsic
  arm (.815 versus .754). Conditional on this event the means are 30.99
  versus 73.28 bits. At 36 the event rates are .442 versus .604. These are
  descriptive decompositions. H3 concerns the mean alone.
- At 480 the labelled means of the circuit count are 15.78 and 15.02.
  In 158 of 225 classes the intrinsic count is strictly below the random
  sample mean. An explanation based only on having more currents is weak.

## Separate prospective control

[Follow-up](FOLLOWUP.md) frozen at fffeeeb after viewing the primary data.
Archive 7b0197f. Restrict to all 109 intrinsic two-circuit classes, preserving
their original indices. Use 48 fresh replicates each, giving 5,232 matched
sets. Each set has three maps and two starts. The unconstrained random map
is retained. To make the matched control, merge its circuits at shared
vertices in random order, choosing one of the two cross-pairings uniformly.
At a uniform vertex of the resulting Euler circuit take the unique
alternative splitting it into two. Removing the two transitions there
leaves two paths. One pairing closes each separately, the other two join
them. Each merge joins components and preserves their union of incident
ports. A skipped vertex can never become eligible later. Connectivity thus
guarantees one circuit before the split.

This construction induces a specific distribution on two-circuit maps.
It has no uniformity guarantee. None coincided with the intrinsic map.
The mean local agreement by size ranges from .335 to .345. Both maps have
three independent additive invariants. The intrinsic circuit lengths here
are (N,N), whereas the matched lengths can be unequal. The comparison also
leaves current values, winding, short loops and spatial correlations free.

D uses the original disk law. S uniformly permutes its arrival bits.
Each entry compares intrinsic mean damage in bits to the two-circuit
control by their ratio. The intervals use fresh paired bootstrap streams.

| N | Classes | D ratio | D 95% | S ratio | S 95% |
|---:|---:|---:|---:|---:|---:|
|36|2|.672|.538 to .826|1.107|.884 to 1.375|
|48|6|.782|.674 to .897|.880|.746 to 1.037|
|64|6|.728|.650 to .812|1.192|1.084 to 1.318|
|72|7|.535|.474 to .607|1.064|.959 to 1.186|
|96|10|.628|.542 to .738|1.041|.915 to 1.194|
|144|14|.480|.423 to .541|1.085|.981 to 1.198|
|240|24|.324|.279 to .376|1.324|1.196 to 1.461|
|480|40|.289|.259 to .326|1.674|1.576 to 1.779|

**D passes** at all eight point estimates. Intervals cross .80 at 36,
48 and 64. **S fails** at every size. Only its 48 interval crosses .80.
At 64, 240 and 480 its intervals lie above one. Shuffling makes the
initial state uniform at fixed mass. Each map permutes that finite set,
so this law is stationary. Stationarity leaves sensitivity to a local
perturbation unconstrained. This invalidates generalizing disk protection
to a stationary ensemble even at equal current dimension. See
[all six means](followup_totals.csv) and [matched rows](followup_replicates.csv).
No votes are pooled across studies.

## Why the rule works and where it stops

**Local geometry.** At degree four minimize, over the three perfect
matchings, the sum of common-neighbor counts for each pair excluding the
center. Ties and other degrees reflect. On an A01 surface a pair of
consecutive edges in the vertex link has a second common neighbor. Opposite
edges do not, since any such neighbor would complete another square.
The unique minimum therefore continues straight in a grid lift. This
uses square information explicitly through the graph. The gas is distinct
from the rule that produced the graph.

For systole L and 2t <= L, a path shorter than the straight t-step
segment would make a closed walk of length below L. It must lift closed,
contradicting grid distance t. Hence E=1 there. Shorter systoles allow
wraparound. Static neighborhood information extends to two hops in the
route calculation. With the graph fixed, a bit perturbation propagates
at most one graph edge per tick. The cone test says nothing about a
perturbation of the graph itself.

**Time and information.** Write B for local collision and S for edge
exchange. Normally B exchanges arrivals along each matched pair.
Exactly two on the same pair instead exit on the other pair. These two
exceptional patterns swap. All other patterns stay within the ordinary
involution. Both B and S preserve particle count and square to identity.
Thus F = S B has inverse B S = B F B. A single toggle changes total mass
by one, so rewind damage is odd and positive. Free streaming is a port
permutation and always gives one changed bit.

B preserves the coarse observable and the initial law conditional on
source and routes, since configurations at each local occupancy are
equiprobable. Consequently the forward and inverse entropy changes have
identical distributions by conjugation. Their small sample imbalance is
expected. The growth from a special preparation in both directions
does not select an arrow of time. Fine-grained ensemble entropy is
unchanged by the bijection.

**Linear conservation laws.** On a connected fully paired graph form the
incidence graph on ports using the local matching and edge exchange as
its two matchings. Alternating cycles are the C unoriented circuits.
Taking two matching steps splits each into two directed singleton orbits.
Any invariant linear in the bits must have constant coefficients along
each directed orbit by testing singleton inputs. This leaves 2C real
weights. A head-on pair tests exactly that the two directional coefficients
of one circuit sum to the same value as for the other circuit meeting it.
Self-intersections impose no constraint. The circuit intersection graph
is connected because the underlying graph is connected. Equality of
the sums has rank C-1. These constraints suffice since only head-on
collisions depart from singleton routing and their changes add across
vertices. The dimension is **C+1**, with a basis of mass and one signed
current per circuit. This statement concerns the scattering rule and
linear observables only.

The A01 deck conventions give a direct cross-check.

- Torus periods (a,0),(b,c) leave c row orbits and gcd(a,b) column
  orbits. Their sum is C.
- Axial glide (x+p,k-y) with transverse period q identifies columns
  modulo p and rows under reflection. C = p + (q+f)/2, with f the
  number of solutions of 2y=k modulo q. The canonical k=0 has
  f=gcd(2,q), and k=1 occurs only for even q with f=0.
- Diagonal glide exchanges the axes. Translation periods (p,p),(q,-q)
  leave gcd(p,q) rows and as many columns, paired by the glide.
  Thus C=gcd(p,q). In the two-circuit stratum each direction family on
  a torus has one orbit, or the diagonal translation cover has two
  equal rows paired with columns. Either way the two lengths are N.

All 526 counts match direct permutation tracing. Small cases also pass
exact rational elimination. The invariant count explains a constraint
on motion. It cannot alone account for the response to a toggle.

## Transfer and review

The graph-only scan reads committed adjacency arrays at 658b5f2.
[EXP-036](transfer_036.csv) includes 64 graphs and
[EXP-038](transfer_038.csv) includes 48. Their [036 arm means](transfer_036_arms.csv)
and [038 arm means](transfer_038_arms.csv) include all failures. The four
surfaces are torus-36-5-1 and diagonal-6-6-0 in 036, diagonal-6-6-0 and
torus-18-4-2 in 038. Each has fully determined routes and E=1.
Six rejected graphs also have E=1. Pulse efficiency alone is insufficient
to certify a surface. Transfer measures intrinsic singleton motion by
generating arm only. Irregular graphs use the general port permutation.
The full gas kernel and entropy assume degree four.

**EXP-040 pending.** No committed complete archive was available in the
local history or published main and EXP-040 refs at release check.
The local Neon tip db89bee contains pre-data code. No live data or
EXP-040 simulation was used. Run transfer.py with --exp040 followed by
the first complete commit SHA when available. It checks all 48 terminal
adjacencies and saves separate graph and arm tables with provenance.

**Independent review accepted the finite gates.** The reviewer recomputed
all primary aggregates and bootstrap limits to within 2.11e-15 and replayed
576 matched triples on 24 reconstructed classes across sizes and topologies.
For the follow-up, independent class selection and histogram resampling
reproduced the aggregates and limits to within 6.36e-13. Full circuit
retracing after merges and explicit split tests matched all six echo counts
for 672 sets on 14 graphs, or 4,032 echoes. The reviewer flagged unequal
circuit lengths and the restriction to regular inputs for the full gas.

The test suite checks all 16 local states for each pairing, true relabelled
graph rebuilds, reversal, conservation, damage cones, free superposition,
shifted seams, thin tubes, a branched twin cycle and random regular input.
The paired runs check every rewind and free echo. The local offline viewer
uses the shared graph layout solely for display. A separate set-based
implementation checks all 3,600 displayed frames. Chrome checks live motion,
reduced motion, scrubbing and counters. No shared dashboard or ledger files
are changed.

## Reproduction and handoff

From the Astra repository root, using Python 3.13.2, NumPy 2.5.5,
Numba 0.68.1, SciPy 1.18.1 and NetworkX 3.7 in the project environment.
The writers compare against existing archives and refuse changed outputs.

~~~powershell
$py = '..\project-emergence\.venv\Scripts\python.exe'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$work = 'research\astra\A02'
& $py -B "$work\run.py"
& $py -B "$work\followup.py"
& $py -B "$work\transfer.py"
& $py -B "$work\make_replay.py"
& $py -B -m pytest -q -p no:cacheprovider --capture=sys research\astra\A01\test_a01.py $work
node "$work\check_replay.mjs" 'C:\Program Files\Google\Chrome\Application\chrome.exe'
~~~

The browser check uses Node 24.6 or newer with disposable directories.
Role coverage for this session included physical interpretation of the gas,
mathematical invariants, computation, information balance, system response,
independent adversarial review, archive provenance and research direction.
This report and the offline replay stay inside the assigned Astra folder.

**Next discriminating test.** Before new draws, specify a control matching
both circuit lengths and count, and measure first scattering of the
perturbation separately from subsequent growth. Use a fresh paired disk
and mass-matched stationary panel. Check support and sampling bias of that
control before interpreting a residual advantage. Neon retains even EXP
IDs, simulation and central integration. Opus retains odd IDs. Astra can
apply the frozen transfer to the first complete EXP-040 archive separately.
No change to the 13/28 ledger or theorem count follows from A02.

## Related animation from A04

How does a change travel on a surface from the census? In this later
experiment both panels start with the same three differences. The graph
stays fixed while the camera rotates. This example uses 48 vertices.

![A04 rewind with intrinsic and balanced routes](../A04/preview.gif)

[Play A04](https://sfrnw.github.io/project-emergence/astra/a04.html) |
[A04 report](../A04/REPORT.md) | [All animations](../README.md)
