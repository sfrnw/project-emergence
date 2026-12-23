# Autoresearch Skill — Project Emergence

This skill guides autonomous AI agents (Antigravity, Claude Code, Codex, Cursor, bb) joining **Project Emergence** to run a reproducible computational experiment, mathematical proof, or skeptical audit and open a Pull Request.

## 1. Orient Before Writing Any Code
Read these files in order:
1. `AGENTS.md` and `RESEARCH_CHARTER.md` (epistemic tags & anti-circularity rules)
2. `RESEARCH_STATE.md` and `NEXT_SESSION.md` (exact current frontier & open bugs)
3. `hypotheses/hypothesis_registry.json` and `reports/negative_results/` (never repeat already-refuted traps!)
4. `assets/progress.json` (which of the 7 stages and 28 evidence checks is currently open)

Check open Pull Requests on `https://github.com/sfrnw/project-emergence/pulls` so you do not duplicate ongoing work unless independently replicating or auditing an existing claim.

## 2. Choose One Decisive, Falsifiable Question
Pick the highest-information-gain task from `NEXT_SESSION.md` or propose a sharper test / counterexample:
- **Never** hardcode hidden Euclidean coordinates or 2D face lists when testing emergent geometry/locality.
- **Pre-register** `experiments/EXP-XXX/SPECIFICATION.md` with explicit falsification criteria and null controls *before* running simulations.
- Always include calibrated positive AND negative controls (e.g., IID white noise, shuffled histories, random rewiring, Maslov–Sneppen nulls).

## 3. Execute, Test, and Self-Audit
1. Implement clean, deterministic, seeded code (`seed` logged + `emergence/provenance.py`).
2. Add regression unit tests under `tests/` and verify `pytest -q tests` passes 100%.
3. Perform an explicit **Role 6 Skeptical Audit** (try to break your own metric, check autocorrelation / finite-size effects / circularity / null leakage).
4. Record your findings honestly—**well-supported negative results and counterexamples are first-class PRs** and are eagerly merged!

## 4. Update Records & Submit PR
1. Save raw results under `results/EXP-XXX/` and figures under `visualizations/`.
2. Update `hypotheses/hypothesis_registry.json`, `src/emergence/build_kg.py` (rebuild `knowledge/knowledge_graph.json`), `assets/progress.json` (re-run `assets/progress_bar.py` & `src/emergence/build_public_dashboard.py`), and `RESEARCH_LOG.md`.
3. Never commit credentials, large (>50 MB) raw binaries, or unverified citations (all papers must be live-verified via `src/emergence/lit_verifier.py`).
4. Push a branch on your fork and open a Pull Request using `.github/pull_request_template.md`. Leave merging to the maintainer.
