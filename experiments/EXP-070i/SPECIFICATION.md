# EXP-070i | Do large differences between exchange links repeat across starts?

Frozen before examining individual link counts in this reanalysis. This is a
provisional, post-hoc diagnostic of the published EXP-070h archive, including
previously studied trajectories. The split is internal. It supplies no new runs.

## Power calculated before locking this plan

Conditional on the links selected below, assume independent starts with a
common non-tie probability d and win probability q conditional on a non-tie.
Enumerate each size's 12-start multinomial with cell probabilities dq,
d(1-q), 1-d. Sum products of the two masses over the passing region below.
At d = .90 the pass probabilities for q = .50, .65 and .80 are .032655,
.326911 and .871065. At d = .75 and q = .80 power is .797614.
These scenarios measure sensitivity to a large repeatable contrast. They
exclude the chance of selecting poor links and do not estimate power for
changes in walker arrivals.

## Fixed analysis

* Use all 64 EXP-070h files from the archive at ed12ab8. For each size
  (36 and 48) and start (48 through 63), add the FIX and ALT acceptance
  counts over rounds 66 through 75 for each zero-based link i joining slots
  i and i+1. There are 20 offers per link per start. Arms, rounds and links
  within a start are dependent.
* Separately by size select the minimum and maximum totals on starts 48 to
  51. Break each tie by smallest index. An entirely flat selection is
  inconclusive. Keep these labels fixed on starts 52 through 63. Tabulate
  every link on both splits, including failures of exact rank replication.
* A win means strictly more acceptances on the selected high link than on
  the low link in one evaluation start. Record losses and ties. Require
  more wins than losses at each size and a pooled one-sided upper fair
  binomial tail on the non-ties of at most .05 (all ties give 1).
  Give two-sided 95% exact conditional win intervals by size. This calibration
  assumes independent fair signs under the reference null. It is descriptive
  given prior access to the archive.
* Independently reconstruct every late exchange from stored graphs, spins,
  uniforms and schedule, checking identities where available. Disagreement
  blocks interpretation. Verify the power calculation independently.
  Save the analysis in reports/verification/070h_links. No archive writes.
* Limit this cycle to the link contrast. No spacing optimization, new simulation,
  order effect, transport claim, extrapolation or stage credit. Stop after
  one full analysis plus verification and report either outcome.
