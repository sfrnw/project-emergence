# NEXT_SESSION — Session 12 Plan (Project Emergence)

**Prepared**: 2026-12-23 (Post-Session 11 Role 6 Audit; Credited Evidence Ledger `10/28`)  
**Policy**: No additional weekly `GPT-6.3-Astra High` cross-model audit before `2026-12-30 17:32 UTC` (`logs/astra_weekly_audit_ledger.json`). Keep all public repository files 100% English. Publish each completed session to `origin/main` after routine independent Role 6 review and full verification.

## Highest-Information-Gain Session 12 Priorities

1. **`EXP-008j` (`H036` — Multi-Time Continuous Edge Persistence vs Probability-Matched Controls in Locality Plasticity)**:
   - Session 10 (`EXP-008i`) showed that under a fixed `3N`-edge budget with constant Fiedler feedback (`const_fiedler_mi`), single-snapshot connectivity held at epochs `80` and `120`, yet Role 6's exploratory 2-snapshot intersection (`ep 80 ∩ ep 120`) dropped to `LCC = 0.825` at `N = 100` (`0/6` passing `>= 0.98`) and pairwise Jaccard was only `0.270`.
   - Pre-register `experiments/EXP-008j/SPECIFICATION.md` BEFORE running: on fresh independent seeds across `N in {36, 64, 100}` (6 seeds/size), sample the top-`3N` edge backbone at **5 consecutive late epochs (`ep = 80, 90, 100, 110, 120`)**, form the **multi-time persistent intersection graph** $E_{\cap} = \bigcap_{t \in \{80,90,100,110,120\}} E_t$ (plus rolling edge survival curve $k = 1..5$), and compare against:
     (i) **probability-matched independent-snapshot random-graph nulls** (matching exact per-epoch edge density $p = |E_t|/\binom{N}{2}$ across 5 independent draws, AND matching exact degree sequence per epoch!), and
     (ii) **predictive discrimination on unseen Glauber trajectories** simulated strictly on the frozen persistent intersection subgraph vs omitted transient links (answering Role 6 Session 10's exact open question: *do persistent links carry strictly stronger predictive power than transient links, and does the persistent backbone itself remain connected across time?*).
2. **Closing Gates for Session 12**:
   - Add `tests/test_session12.py`, run full `.\.venv\Scripts\python.exe -m pytest -q tests` and `node tests/check_dashboard.cjs`.
   - Run routine independent Role 6 audit (`reports/negative_results/adversarial_review_session12.md`).
   - Update `hypotheses/hypothesis_registry.json`, `src/emergence/build_kg.py` -> `knowledge/knowledge_graph.json`, `assets/progress.json` -> `assets/emergence-progress.png`, `src/emergence/build_public_dashboard.py` -> `docs/index.html` + `README.md`, `RESEARCH_STATE.md`, `RESEARCH_LOG.md`, `NEXT_SESSION.md`, Session 12 daily reports, commit & `git push origin main`.
