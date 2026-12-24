# Session 29 | Which curvature terms preserve the switch?

**Policy**: No additional weekly `GPT-6.3-Astra High` cross-model audit before `2026-12-30 17:32 UTC` (`logs/astra_weekly_audit_ledger.json`). Enforce all 5 Golden Library verification rules in `AGENTS.md`. Keep all public repository files 100% English. Publish each completed session to `origin/main` after routine independent Role 6 review and full verification.

Session 28 complete, ledger 12/28. Read the Session 27 and 28 daily reports and skeptical reviews. EXP-008q stores two graphs in graphs.npz, with 33 changed drives and one common neighbor swap. The four paths are selected interventions on a single state. No extrapolation to new histories.

The [EXP-008r specification](experiments/EXP-008r/SPECIFICATION.md) is frozen. No hybrid results yet. Start by confirming the spec commit and checking git status, then implement the eight permission sets for the removed edge, added edge and remaining 31 drives. Use the original seed 4 and compare 000 and 111 against EXP-008q before interpreting the other arms. Preserve third-graph exits as unresolved. A separate independent verifier must check all 48 paths. A later test with fresh histories is needed for noisy persistence.

From the repository root set PYTHONPATH to src and both OPENBLAS_NUM_THREADS and MKL_NUM_THREADS to 1. Run python reports/verification/check_008q.py and python -m pytest -q. Do not overwrite any primary archives. The dashboard reads both EXP-008m masks and EXP-008q paths. Refresh build_kg.py, build_public_dashboard.py and assets/progress_bar.py after the next audited decision.
