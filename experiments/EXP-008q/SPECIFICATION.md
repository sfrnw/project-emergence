# EXP-008q | Does a one-step perturbation leave a persistent change?

Session 28. RQ02 and RQ03. Predeclare before follow-up. This is a targeted conditional case study of one selected transition in one network. No stage credit or population inference.

## Design

Use only EXP-008p seed 4 and its four first-tick mutual witnesses (14,27,+), (14,47,-), (22,41,-), (41,47,+). They all removed (14,47) and added (41,47). Replay each from W100 with the specified single drive multiplied by exactly 101/100 or 99/100 for the first update only. Add sham (factor one) and directed-only (41,47,-) controls. Use the same exact rational state dynamics as EXP-008p at every step. Compare two arms following the identical first step.

1. F holds the nominal drive fixed forever after the pulse, even if the mask changes.
2. D recomputes K from the current mutual mask via EXP-008m regularized curvature and uses the same fixed EXP-008n long MI[8] with freshly evaluated binary64 drive as defined in EXP-008p. Cache by mask and require exact equality to archived coefficients for the original graph. Save every distinct mask and its drive. Numerical transport is input to an exact conditional calculation.

For all cases evaluate through tick 60 or stop earlier at a strict invariant certificate. A certificate requires strictly positive sixth-to-seventh weight gaps in the current state and strictly positive target separation for these exact directed memberships using the current arm's post-pulse rule. The convexity argument in EXP-008p then fixes all memberships forever for these coefficients. Report first certificate tick, minimum state and target gaps, every prior mutual change, final symmetric difference from baseline and whether the two switched edges still differ. Uncertified by tick 60 means unresolved.

## Predeclared decisions

- H052a requires reproduction of all six first-step directed and mutual outcomes, D and F identical at tick one, both sham and directed-only cases certified at the original mutual graph in both arms, and all four F witnesses certified back at the original graph. A control failure blocks H052b interpretation.
- H052b requires all four D witnesses to certify a persistent change retaining both original switched edge statuses (14,47 absent and 41,47 present). A certified counterexample refutes this conjunction. Any open cases must be reported. Additional edge changes are permitted and must be listed.

Independently replay exact rank decisions, post-pulse dynamics and terminal target inequalities using a separate implementation and check all distinct transport inputs with an independent solver (max K deviation 1e-8). The case selection precludes binomial confidence intervals. Single process under 180 seconds, 10 MB outputs, no extra starts. Do not extrapolate to ongoing noisy measurements or spontaneous memory.
