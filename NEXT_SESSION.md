# Session 31 | How much does a new measurement move the decision?

**Policy**: No additional weekly `GPT-6.3-Astra High` cross-model audit before `2026-12-30 17:32 UTC` (`logs/astra_weekly_audit_ledger.json`). Enforce all 5 Golden Library verification rules in `AGENTS.md`. Keep all public repository files 100% English. Publish each completed session to `origin/main` after routine independent Role 6 review and full verification.

Sessions 29 and 30 complete. The [latest report](reports/daily/2026-12-24_session30_technical.md) limits the earlier switch result to frozen observations. Start with the [independent review](reports/negative_results/adversarial_review_session30.md). The ledger remains 12/28. No new weekly cross-model audit before the date above.

Recheck the linked evidence from the project root using python reports/verification/replay_switch.py and python reports/verification/check_008s.py. Set PYTHONPATH to src and both OPENBLAS_NUM_THREADS and MKL_NUM_THREADS to 1. Never overwrite primary archives.

The [EXP-008t sensitivity specification](experiments/EXP-008t/SPECIFICATION.md) is frozen locally. No interior conditions have been calculated. Confirm git status and inspect results before starting. Use the archived inputs and controls. All 2,048 conditions are one-step restarts. The primary condition is the long paired contrast at 1% MI replacement. Check nonmonotone recoveries and independently replay all decisions. This is an analysis of reused data. A later prospective replication will require fresh streams and independently selected states.
Quota checkpoint. A draft runner experiments/EXP-008t/run_exp008t.py is saved locally. It has not been run or tested. Review against d7abe42 before execution. No primary EXP-008t data yet.
