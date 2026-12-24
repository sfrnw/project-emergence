# Session 38 | What could select the global shape?

**Policy**: No additional weekly `GPT-6.3-Astra High` cross-model audit before `2026-12-30 17:32 UTC` (`logs/astra_weekly_audit_ledger.json`). Enforce all 5 Golden Library verification rules in `AGENTS.md`. Keep all public repository files 100% English. Publish each completed session to `origin/main` after routine independent Role 6 review and full verification.

Sessions 31 to 37 are complete. The ledger remains 12/28. Read the reports of [Session 33](reports/daily/2026-12-24_session33_technical.md), [Session 35](reports/daily/2026-12-24_session35_technical.md) and [Session 37](reports/daily/2026-12-24_session37_technical.md) with their reviews first.

What is settled for now:

1. Judge persistence on saturated edges, never on the top-six graph.
2. The plasticity rule of EXP-008 gives cliques or random-like graphs. Measured information is not needed for the connected case.
3. A total curvature action does not fix the global shape. Sheets, tubes and closed cubes can all have action zero.
4. Weakly coupled equilibrium bits reward squares without a cap and favor closed pieces.

Open questions, in order of expected information:

* Count the zero-action graphs of degree four exactly. Is a connected one typically a round torus, a thin tube or a surface with handles? A uniform count over lattices would predict round tori, while annealing finds long shapes. This separates what is typical from what the dynamics reaches.
* Which local or bit-based term removes tubes without naming a dimension? Test candidates against tubes of circumference 4, 6 and 8 as explicit negative controls. Any gate must reject the circulant graph with steps 1 and 7 and separate a square torus from a 10 by 40 torus. Measure circumferences directly.
* Degree six with the fast engine in experiments/EXP-014/fast_gas.py. Pilot runs up to N = 1,000 stayed far from action zero.

Before any new positive claim, look at the spread over vertices and not only at means, repeat at several annealing times, and search for prior work before the experiment. Gorsky and Valba (2021) had already reported the phases of EXP-013.

Set PYTHONPATH to src and both OPENBLAS_NUM_THREADS and MKL_NUM_THREADS to 1. Verifiers are reports/verification/check_011.py to check_014.py.
