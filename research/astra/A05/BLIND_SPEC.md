# A05 follow-up | Elapsed time without the original state

Separate prospective test after 7f2d519. Primary overlap M compares with
a known start. Can an observer who lacks that start identify h?

## Observer and theorem to check

Know the graph, two candidate maps, probe j, direction of dynamics, disk
law and candidate durations (6,12,18). Hide the chosen map, duration,
source, original mass, initial state and other arms. Give the observer
a single forced reference immediately after the intervention. Use ONLY
the bipartition side containing j, dropping the three overwritten ports.
Discard the entire opposite side. Assume independent uniform duration and
map priors. Derive an exact likelihood by summing over the eight missing
assignments and the unknown source. Check whether each completion can be
reversed with the discarded side set to zero. Marginalize over maps for
duration, over duration for map. Derive exact non-identifiability for
a shuffled start at fixed mass. Also derive the zero expected G contrast
for that stationary ensemble under the primary design.

## Fresh test and controls

Use the same 15 fixed graphs and A05 RNG order with the root changed
from [20261228,105] to [20261228,1051]. For 128 fresh blocks per graph
generate the six uniform-prior alternatives for each of D and S. Score
them separately without cross-observation information. Exact tie credit
is the reciprocal of the number of maximizers when the truth is among
them, zero otherwise. On D predict mean duration accuracy above 2/3 and
mean map accuracy above 2/3 at each size. Four point comparisons, each
required. S evaluated with the disk decoder is a descriptive negative
control (include impossible observations as complete ties). A correct
S-model decoder must tie everywhere. No fitting or tuning. Save integer
likelihood scores and truth, with no reference to h or map inside the
decoder except through candidate enumeration. Stop on zero likelihood
for the true D hypothesis.

Weight blocks equally within graph, graphs equally within size. Provide
2,000 paired within-graph replicate percentile intervals as in A05 with
seed [1051,2026,N]. Flag threshold crossings. Test exact counts against
independent small-graph prior enumeration, invariance to erased input
changes and relabelling, and independent sample replay. This checks only
an externally supplied family of times, clock direction and preparation
law. It offers no automatic stage credit or physical time claim.
