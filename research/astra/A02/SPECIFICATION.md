# A02 | Can a graph supply directions for a reversible interacting gas?

Preregistered on the A01 branch tip 658b5f2 before A02 code and measurements.
A01 established the exact sector and its shapes. No A02 gate is an EXP gate.
No update to the shared ledger. This is a fixed-graph transport experiment.

## Rule and admissibility

Each directed edge carries one arrival bit. At v of degree four score the
three pairings of its neighbors by the sum over their two pairs of the number
of other common neighbors. Select the unique minimum. If tied, or at another
degree, reflect all incoming bits back along their incident edges. No spins,
colors, coordinates, surface label, external orientation or matching history
enter that choice. Geometry is static. A tick performs one collision and one
edge crossing. At a paired vertex map every arrival to its paired exit,
except that exactly two arrivals on a paired line exit along the other pair.
A null draws one independent uniform pairing at each degree-four vertex,
quenched per replicate. A free control disables scattering. All use the same
state space and graph. The intrinsic score is a local square-sensitive bias.

## Frozen panel and seeds

- Census panel is the 526 bipartite A01 classes at 36,48,64,72,96,144,240,480
  rebuilt by A01 from their canonical keys. Aggregate within size with weight
  1/Aut from A01. Also report equal-class sensitivity. Use a fixed integer
  vertex order from the A01 generator. Each class gets 24 independent matched
  replicates, NumPy default_rng with SeedSequence([20261227,102,N,sorted
  zero-based within-size key index,replicate index]). Each replicate draws
  a quenched null, a uniform source vertex, initial disk occupancies and a
  uniform directed-edge toggle. Pair all three arms on the same initial bits,
  source and toggle. No selection by results.
- Transfer panel scans every terminal adjacency of the first committed complete
  EXP-040 archive available before A02 release, if present. Record the immutable
  SHA. Never read a live results folder or run EXP-040. If unavailable, publish
  a runnable separate transfer procedure and leave this panel explicitly pending.
  Always include all 112 EXP-036/038 graphs. Report graph-only classification,
  uniquely paired vertex fraction, and all-singleton transport by arm without
  dropping irregular or disconnected failures. Transfer is descriptive only.
  No pooling with the census. Regression controls include shifted seams,
  rectangular tubes, a branched twin cycle and a random 4-regular graph.

## Observables and primary conjunctions

- A02-H1. For t=floor(sqrt(N)/2), measure geodesic efficiency E, the mean
  distance from arrival vertex at time zero to arrival vertex after t ticks
  divided by t, over all directed singletons. Compare intrinsic E to the
  replicate-averaged null. Predict a labelled-weight advantage >=0.08 at
  every size, and a strictly positive advantage for at least 75% of classes
  by count at each size. Include E split by A01 shape and systole at N=48.
- A02-H2. With vertex-ball radius floor(sqrt(N)/4) around the source, set
  arrival bits there independently at probability .75, others zero. Compare
  forward and inverse evolutions from that same low-entropy start at
  T=ceil(2 sqrt(N)). Coarse entropy per bit is the sum of log2 binomial(4,k)
  over vertices with k arrivals divided by 4N. Predict labelled mean intrinsic
  increases >=.05 bits per bit in both directions and absolute difference
  <=.015 at every size. Compare free and null arms descriptively.
- A02-H3. At T toggle one arrival bit in the forward state, invert T steps
  and count Hamming distance to the initial state, divided by 4N. Predict
  intrinsic mean echo damage <=80% of the quenched-null mean at every size.
  A zero denominator is unresolved. A free echo must change exactly one bit.
  This tests a proposed suppression by organized channels. Measure the number
  of unoriented single-particle circuits and derive the dimension of real
  additive conserved observables, explicitly testing the proposed mechanism
  against the null. Do not equate correlation with causality.
- Every conjunction fails on one counterexample. Evaluate raw point thresholds
  with no tuning. Give 95% paired percentile intervals from 2,000 resamples of
  replicate indices independently within each class (seed [102,2026,N]).
  The exhaustive class set is fixed. These intervals address Monte Carlo error
  only. Flag any threshold crossing. No claim of an arrow of time or autonomous
  emergence from the supplied two-stage clock.

## Correctness, deliverables and cost

Require all 16 local inputs bijective for each pairing, exact inverse,
particle conservation, superposition of noninteracting streams, unit-speed
damage bound, and full numerical-order reconstruction with transported state.
Check every single-site pulse on the panel, all reversal endpoints and free
echo counts, explicit two-particle head-on scattering, exact linear-rank
checks on small controls and independent scalar replay on representative
cases. Review before release. Save raw replicate metrics, per-class and
per-size tables, archive summaries, a real-data trajectory visualization
inside A02 only, tests and a report. Cap at one compute process, 30 min per
pass and 50 MB. Stop on mismatch. Use no other experiment's ID or output path.
