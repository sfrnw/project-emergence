# A05 | Do recovery and damage peak at the same rewind time?

Freeze on d6ac5398ec2d4f206504869221e93a4be707aa0f before new code or draws.
The EXP-046 hit count and aggregate geometry are already known. This is
a timing study on selected fixed graphs, with no ledger change.

## Archive and panel

Extend the descriptive A02 singleton transfer to all 48 terminal graphs in
the committed EXP-046 final_graphs.npz. Verify 12 seeds per arm and size,
both N=36 and 48, fingerprint the archive, record all pulse efficiencies,
pairing fractions and graph-only A01 labels, including failures. Cross-check
by canonical graph comparison and direct walks. No pooling with earlier EXPs.

Run A05 on every graph-only surface from the local_zsw_8w_eta20 arm.
Require all 15 reported hits verified, connected, bipartite, fully paired.
Use raw archived integer labels. Fixed-panel means give each hit equal
weight within size, retaining repeated isomorphism classes. Report equal
class sensitivity. No inference to unobserved graphs or successful seeds.

## Design

For each hit and 256 independent replicates draw one common probe and
maps with NumPy default_rng([20261228,105,N,EXP_seed,rep]). Draw uniform
port j, independent uniform XOR pairing masks 1..3 at all sites, replacing
the probe site's mask with the intrinsic pairing. I uses A02 intrinsic
routing, R this quenched control. Keep coincidences. This samples every
site without matching global circuit statistics. Then draw a uniform
source, radius-one ball with independent .75 arrivals inside and zero
outside (D), then a uniform permutation of those bits (S).

For each start and h in {6,12,18} prepare h forward A02 ticks under
each of I and R. At the probe, force the A04 common split. Leave port j
alone and set (mate, cross, cross) to 100 and 011 in the reference and
changed copy. Use both maps to rewind each pair for every t=0..24.
Share all random choices across h, starts and arms. Archive the full
curves. Check genuine one-bit predecessors, individual masses, exact
inverses and the free three-bit control.

Analytic prediction: on a bipartite graph, a disturbance of a single
vertex cannot affect sites at the wrong distance parity after t ticks.
At t=h matched inversion must recover the entire initial configuration
on the complement of the distance <= h, parity-h set. Prove and check
this for both edited states. These guaranteed bits must not earn credit.

## Metrics and votes

Let W be the ports owned by vertices at distance <= h from the probe
and distance congruent to h modulo two. Use the same W at all t in
that preparation curve. Recovery O counts original occupied W ports
occupied now, averaged over both copies. No division by a random count.
Damage d is the full Hamming distance between the copies. For each
start, h and size define

    M(t) = (O_II + O_RR - O_IR - O_RI)/2
    G(t) = (d_IR + d_RI - d_II - d_RR)/2

First letter is preparation, second is rewind. Use even ticks including
0 and 24 for peak comparisons to avoid alternating parity as a cue.
For each metric the locking margin is its value at h minus the maximum
over other even ticks. Also report the complementary overlap contribution
to the unmasked M at h and the fraction of preparations with either
post-split copy exactly unedited. All arms must be present.

1. Memory. Predict M(h) >= 1 bit and strictly positive M locking margin
   in every size x h x start cell, including shuffled starts.
2. Protection. Predict G(h) > 0 in all six disk cells.
3. Timing. Predict strictly positive G locking margin in all six disk
   cells. This tests the sharp refocusing explanation behind A04.
   Shuffled G is descriptive.

One failure refutes each conjunction. No substitutions. Use raw point
gates and 2,000 paired within-graph replicate bootstrap draws per size
using [105,2026,N], graphs in ascending seed order. Recompute the maximum
inside each bootstrap draw. Report marginal percentile 95% limits and flag
threshold crossings. Intervals describe Monte Carlo uncertainty conditional
on these graphs. No simultaneous coverage or causal mediation claim.

## Validation and release

Check all time and parity bounds, rebuild graph labels with transported
maps and states, independent trajectory replay, exact support and local
transition checks. Release separate raw data, summaries, verification,
a report and animated recorded data with an offline and Pages player.
Default example is first N=48 hit by seed, replicate zero, disk, h=12,
intrinsic preparation. Show both growth maps. No hand-picked outcome.
One compute process per pass, 30 minutes per pass and 50 MB archive
limit. Independent Role 6 review before feature push.
