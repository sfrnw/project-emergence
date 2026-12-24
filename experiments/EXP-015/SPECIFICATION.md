# EXP-015 | Which shapes have zero curvature action, and how often?

Session 38, RQ02/RQ08/RQ15. Numerical test of a derived classification. No stage credit without a separate cross-model audit.

## Why this experiment

EXP-014 found that slower annealing moves degree-four graphs away from a square sheet. It could not say whether long shapes are typical or an effect of the dynamics. The [classification](../../mathematics/proofs/zero_action_sheets_or_chains.md) lists all connected graphs of action zero for N > 24. They are flat tori, flat Klein bottles and thin chains. It also gives the exact weight of each if all labelled graphs are equally likely. For N divisible by 4 chains have weight 5/32 + 1/N at every size.

## Predictions

| N | Classes | Chain | Klein bottle | Torus |
|---:|---:|---:|---:|---:|
| 28 | 6 | 0.843 | 0 | 0.157 |
| 36 | 14 | 0.530 | 0.240 | 0.230 |

## Design

Parallel tempering samples the Gibbs distribution of the action with connected graphs. Eight temperatures are spaced evenly in log beta from 0.8 to 3.2, with 10 sweeps between exchange attempts. At any temperature all graphs of action zero are equally likely, so visits from all replicas can be pooled. Each visited graph is identified by its spectrum, which separates all classes at these sizes. The first eleventh of each run is discarded.

| N | Ladders | Rounds | Seeds |
|---:|---:|---:|---|
| 28 | 6 | 40,000 | 100 to 105 |
| 36 | 6 | 40,000 | 100 to 105 |
| 32, 40 | 2 each | 16,000 | 100, 101 |

Pilot runs with seeds 0 and 1 at N = 28 and 36 looked compatible with the predictions and fixed the run lengths. They are not pooled.

## Hypotheses

- **H062a.** Every visited graph of action zero, at all four sizes, belongs to the exact list.
- **H062b.** At N = 28 the mean over ladders of each of the six class frequencies lies within 4 standard errors of its exact value, and the total variation distance between pooled and exact frequencies is at most 0.08.
- **H062c.** At N = 36 the pooled share of chains lies between 0.43 and 0.63, and it exceeds the pooled share of tori.

Standard errors come from the spread over the six ladders. Report all class frequencies, exchange rates and round trips.

## Exact checks

The exhaustive search must end without reaching its size limit. The torus weight must equal a direct sum over isomorphism classes at N = 24, 28 and 32. Symmetry orders of Klein bottles must match direct counts. Every enumerated chain with N > 24 must satisfy the ball bound 16 r + 12. An independent verifier repeats the search with a different vertex order and different data structures.

Budget: six processes, 1,800 seconds, 5 MB.

## What this cannot show

The classification covers action exactly zero. States with small positive action are far more numerous at large N and may look different.

## Amendment 1, before any result

The first launch was stopped after 27 minutes with an empty results folder and an empty log. Windows had put the background processes into an energy saving mode at about 0.2 cores each. The workers now opt out of that mode, and the wall limit is raised to 3,600 seconds. Seeds, run lengths, hypotheses and thresholds are unchanged.
