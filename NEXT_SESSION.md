# Session 40 | Can a random graph crystallize into a perfect sheet?

**Policy**: No additional weekly `GPT-6.3-Astra High` cross-model audit before `2026-12-30 17:32 UTC` (`logs/astra_weekly_audit_ledger.json`). Enforce all 5 Golden Library verification rules in `AGENTS.md`. Keep all public repository files 100% English. Publish each completed session to `origin/main` after routine independent Role 6 review and full verification.

Sessions 31 to 39 are complete. The ledger remains 12/28. Read the reports and reviews of Sessions 37 to 39 first.

What is settled for now:

1. Zero curvature action in degree four means a flat torus, a flat Klein bottle or a thin chain. Exact weights are known.
2. With a cost for third squares only flat surfaces remain. Most random flat tori are wide in the labelled measure.
3. Annealing with evenly spaced log beta freezes with defects at N = 100 to 400.

Next: hold random graphs at one temperature just below melting. Exploratory runs in experiments/EXP-017/pilot_hold.py formed a perfect torus at N = 64 and beta 3.2 within a million sweeps. Measure how often and how fast this happens, how the time grows with N, and how wide the resulting surfaces are compared with the exact counting law. Score damaged tori as a control for every gate.

Practical notes:

* Call `emergence.compute.full_speed()` in every worker. Windows otherwise throttles background processes to about 0.2 cores.
* The fast engine is experiments/EXP-014/fast_gas.py. Surface recognition is in experiments/EXP-015/tempering.py, exact lists in exact_shapes.py, the flat-block score in experiments/EXP-016/patch.py.
* Round trips do not prove mixing. Compare class frequencies with exact weights.
* Search prior work before each experiment. State which measure "typical" refers to.
