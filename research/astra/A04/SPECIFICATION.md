# A04 | Intervene after a split and cross the preparation and growth routes

Freeze before new draws. Base f168093 plus the separately frozen A02 transfer.
A03 found a preparation-dependent reversal even within recorded onset cells.
It conditioned on endogenous events. Here force the same initial differences
at time zero in both growth maps. No EXP runs and no change to the ledger.

## Panel and intervention

Use the A03 109-class stratum and within-size indices, with 32 fresh blocks
per class. NumPy default_rng([20261228,104,N,index,rep,stream]) with
stream 0 for maps, 1 for states, 2 for probes. Retain the A03 Euler merge
and uniform balanced split of a parent with antipodal visits. Redraw if the
parent is ineligible or the balanced map B and intrinsic I agree nowhere.
Stop unresolved at 10,000 attempts per block, fewer than two distinct B
per class or any length other than (N,N). Record both rejection counts.
Keep identical maps. Sample four ports independently with replacement
uniformly among all ports at vertices where I and B agree. Keep repeats.
Pair all twelve arms on graph, routes, disk and probe draws.

The three backgrounds are the same A02 random disk advanced H ticks with
I or B respectively, and a common uniform permutation S of the initial
disk bits. H = ceil(2 sqrt N). Radius floor(sqrt N / 4), iid .75 in the
ball around a uniform vertex, zero outside. Advance by clean A02 scattering
and streaming. Check unmodified inverse recovery. At each probe start
afresh. Denote the sampled port by j and its common mate by i.

- Primary F. Overwrite (i, cross, cross) with 100 in the reference and 011
  in its damaged copy. Leave j and all other bits unchanged. Derive and
  verify that these states can follow one genuine inverse split in either
  map. The difference is three bits and the mass difference is +1.
  Record the reference mass shift relative to the background. The clamp
  changes the original ensemble. Uniform S refers to the pre-clamp state.
- Sensitivity X. Leave the reference untouched and XOR the same three
  ports in its copy. Record signed mass difference. This probe need not
  be a possible single split. No point votes for X.

For each pair run both copies H further inverse ticks using the same
growth map (I or B). Both growth maps receive identical inputs within
each preparation and probe. Measure final Hamming distance in bits,
whether the copies ever returned to distance one, and whether distance
is one at the end. Verify parity, individual masses, unit-speed cones,
first local split and exact recovery. S and crossed arms have no obligation
to return to the disk. Use free streaming as a three-bit positive control.

## Predictions and uncertainty

Primary targets are N=240 and 480, where A03 gated excess damage.
Record results at all eight sizes, other sizes descriptive only. Write
PR for mean damage prepared with P and grown with R. For F predict

1. D. II / BB <= .80 at both targets.
2. S. SI / SB > 1 at both targets.
3. C. IB - II > 0 and BI - BB > 0 at both targets. Each preparation
   predicts less damage under its own reverse map.

A failure at either size refutes that conjunction. Compare sensitivity
X and report the two fixed-background growth contrasts II - IB and
BI - BB explicitly. Decompose II - BB into their average and the
remaining preparation term. No causal inference outside this design.

Mean over probes then replicates, class weights proportional to 1/Aut
within size. Bootstrap whole paired blocks independently within class,
2,000 draws using [104,2026,N], percentile 95% marginal limits. Flag
intervals containing thresholds. Zero denominator unresolved. No pooling,
multiple-test guarantee or changes after observing outcomes.

## Checks and outputs

Save replicate data, maps, aggregates, tests, report and local offline
trajectories for the first 48-vertex key and first probe including block 0.
Require independent replay, permutation rebuild, local enumeration,
free control, rejection accounting and independent skeptical review.
One compute process per pass, 30 min per pass, 50 MB archive cap.
The A02 transfer uses immutable EXP-040 and its own earlier protocol.
Verify it separately by graph canonicalization and direct pulse walks.
