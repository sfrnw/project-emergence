# EXP-008r | Which changed drives sustain the pulse switch?

Session 29. RQ02 and RQ03. Prospective conditional mechanism test. Freeze before computing any hybrid outcome. No stage promotion. This is a follow-up to the single, deliberately selected switch in EXP-008q. All interventions share one graph and measured information array.

## Question

The full curvature refresh changed 33 candidate drives when (14,47) was removed and (41,47) added. Are updates on these two candidates alone sufficient to keep vertex 47 with 41 after the pulse, and does holding them at the old values remove that effect?

Use three disjoint groups of changed candidates. R is the removed edge, A the added edge, C the other 31. Evaluate the full factorial of binary update permissions (R,A,C). All other candidates remain at baseline. This tests the dependence on drive entries including their effects on both endpoint denominators. It does not isolate a universal law of curvature.

## Locked inputs and dynamics

1. Reconstruct the six EXP-008q first-step states from EXP-008p seed 4 by exact rational arithmetic. Use case numbers 0 through 5 in the same order. Only cases 0 to 3 are active witnesses. Case 4 is sham. Case 5 affects a directed choice only. All arms within a case must start at the identical W1.
2. Use graph indices 0 (original) and 1 (switched) from EXP-008q graphs.npz. Require the exact two-edge difference, 33 distinct changed undirected drives including R and A, identical support, and positive symmetric coefficient values on every candidate. Treat stored binary64 values as exact rationals. Preserve the carried ranking priorities and mutual top six.
3. At each post-pulse step read the current mutual graph. For graph 0 use all original drives. For graph 1 use graph-1 drives in permitted groups and graph-0 drives elsewhere. This includes the support effect of losing or gaining a curvature multiplier. No intervention on the observation array, weights, or ranking itself. If any third graph occurs, report that first tick and its edge differences. Stop that path as outside this two-graph intervention. Do not silently substitute either drive array.
4. For every candidate compute the minimum of the two incident proposals (17/20 times its drive divided by the sum of ten candidate drives there) and 17/80. Let this target be B. Update W by (13 W + 7 B)/20. Stop at the first positive certificate, checking ticks 1 through 60 inclusive before each update. Require the current directed selections to have strictly positive included-versus-excluded gaps in both W and B at every vertex, as in EXP-008q. This fixes the current mask and target indefinitely by convexity. At tick 60 without certification report unresolved. No unregistered graph extrapolation.

## Decisions and controls

- H053a requires exact replay of EXP-008q paths, certificate times and rational terminal margins for 000 and 111. Both controls must certify graph 0 for all eight arms. Missing arms or control failures block interpretation.
- H053b predicts joint sufficiency and necessity of the exchanged pair as a group for the four selected pulses. For every active case, 110 must certify graph 1 and 001 must certify graph 0. A certified opposite result refutes the conjunction. An uncertified or out-of-domain path leaves the affected predicate unresolved. Report sufficiency and necessity separately, even on failure. Necessity here concerns removing the joint update from 111, without asserting that each entry is necessary.
- Secondary comparisons 100, 010, 101 and 011 must be reported for every case. List inclusion-minimal permission sets certifying graph 1 in all four active cases, marking minimality unresolved if a strict subset lacks a decision. Do not assume monotonicity.

Save all 48 paths, terminal graph, exact margins, tick, changed links, group membership and provenance. Report cases as a finite census. No confidence interval across repeated interventions on a single state. Verify by a separate arithmetic implementation and check all support and denominator assumptions. Preserve all failures. Budget one process, 180 seconds, 10 MB outputs. No additional seeds.
