# A03 | Does matching the circuit lengths remove the echo reversal?

Freeze before code or new draws. Base c1f7cae. This is a fixed-graph
mechanism test prompted by A02. No EXP data, ledger or theorem updates.

## Design

Use all 109 A02 two-circuit bipartite classes at the same eight sizes,
original indices from the full 526-class list and 48 fresh replicates each.
Use NumPy default_rng with [20261228,103,N,index,rep,stream]. Stream 0
for routes, 1 for states. Keep the A02 collision, T=ceil(2 sqrt N),
disk of radius floor(sqrt N / 4) at a uniform vertex with independent .75
arrival occupancy, and its uniform permutation S at fixed mass. Sample
eight distinct uniform midpoint ports without replacement for paired echoes.
Use the same eight ports across the three maps and both starts.

- I is the intrinsic pairing. Require lengths (N,N).
- Generate an Euler circuit by the A02 random local pairing and random-order
  merge, each merge choosing one of two cross-pairings uniformly. Enumerate
  vertices whose visits are exactly N edges apart around the 2N cycle.
  If none, redraw from scratch. Stop as unresolved on 10,000 attempts for
  any draw. Uniformly choose one eligible vertex and split the circuit there
  by closing both paths. This yields B with lengths (N,N).
- U splits the SAME accepted Euler circuit at a uniform unrestricted vertex.
  Retain coincidences and report them. This near-identical comparator helps
  check whether the split location matters. U is conditioned on eligibility
  of the parent. Neither null claims uniformity on two-circuit maps.
  Record proposal attempts, eligible counts, local matching agreement,
  distinct B maps per class, actual lengths and routes. Require at least
  two distinct B maps and at least one B different from I per class or
  declare the panel unresolved. Never reject based on an echo outcome.

## Tests

Damage is final Hamming distance in bits after T forward ticks, one toggle
and T inverse ticks. Average within replicate then class, weight by 1/Aut
within size. Ratios divide these means. No pooling across sizes.

1. D. Predict I/B <= .80 on disk at every size. One failure refutes.
2. S. Predict I/B > 1 on shuffled at each of 64, 240 and 480, the three
   sizes where A02 shuffled intervals lay above one. One failure refutes.
   Show all sizes. This is a targeted replication on fresh streams.
3. M. At 240 and 480 predict that, on disk, excess damage per first split
   is lower in I than B, and on shuffled it is higher. Require all four
   inequalities. Excess per split is (mean damage - 1) divided by the
   probability of ever branching, estimated over ALL 4N toggles for that
   probability. Count first branching as the first inverse step with
   Hamming distance > 1. Include branches that subsequently recombine.
   Zero probability or undefined ratio leaves a comparison unresolved.
   Also report the probability itself and the B/U damage ratio descriptively.

Use point gates and paired percentile 95% intervals from 2,000 within-class
replicate resamples with seed [103,2026,N]. Preserve all arms, starts and
the eight-toggle block. Flag intervals containing the threshold. No claim
of independence across toggles, simultaneous coverage or causal mediation.
Archive per-replicate counts and summaries. No adjustments after outcomes.

## Checks and analytic predictions

Derive the exact first-split rule using the three other bits and a freely
propagating toggle. Derive the stationary one-tick probability at fixed
mass for a uniform toggle. Verify exhaustively on local inputs and compare
the all-toggle algorithm to direct damaged copies. Verify circuit lengths,
clean inverse, mass, damage parity and light cones. Use independent review,
tests and a local real trajectory replay for the first N=48 key, replicate
and toggle, including both starts. Fail on any check mismatch. Limit to
one compute process, 30 min per pass, 50 MB of archived outputs.
