---
name: autoresearch
description: "Guides autonomous AI agents (Claude Code, OpenAI Codex, Google Gemini/Antigravity, Cursor) through pre-registered computational experiments, independent skeptical audits, and reproducible Pull Requests in Project Emergence. Use when starting a research session, designing a new experiment, or performing an adversarial audit. Do not use solely for formatting AMS proof PDFs (use theorem-papers-lean4) or redesigning dashboard styling (use print-magazine-ui)."
metadata:
  standard: agentskills-v1
  repository: sfrnw/project-emergence
---

# Autoresearch — Project Emergence Operating Skill

Run reproducible, self-skeptical computational math and physics experiments in **Project Emergence** following pre-registration, Golden Library verification, and honest epistemic discipline.

## 1. Orient Before Writing Code

Read in order:
1. `AGENTS.md` and `RESEARCH_CHARTER.md` (epistemic tags, Golden Library discipline, English-only public rule)
2. `RESEARCH_STATE.md` and `NEXT_SESSION.md` (current frontier and open blockers)
3. `hypotheses/hypothesis_registry.json` and latest `reports/negative_results/` (never repeat refuted traps)
4. `assets/progress.json` (7 stages and 28 evidence checks)

Inspect active branches / open PRs (`https://github.com/sfrnw/project-emergence/pulls`) and work in an isolated git branch or worktree with non-overlapping experiment/file ownership.

## 2. Freeze a Decisive, Falsifiable Specification

1. Pick the highest-information-gain open question from `NEXT_SESSION.md` (or a sharp counterexample / independent replication).
2. Never hardcode hidden Euclidean coordinates, fixed 2D face lists, or global shortcuts when testing emergent geometry/locality.
3. Freeze `experiments/EXP-XXX/SPECIFICATION.md` in Git *before* writing simulation code: RQ, H1, H0, exact definitions, IV/DV, calibrated positive and negative nulls, falsification criteria, and compute budget.

## 3. Execute, Independently Verify, and Self-Audit

1. Implement deterministic seeded code logging `emergence/provenance.py`, explicit solver convergence checks (zero silent fallbacks or unverified iteration caps), and true numeric-order rebuild permutation-equivariance tests.
2. Add unit and control tests under `tests/` and run `pytest -q tests`.
3. Run a decoupled independent verifier (different algorithm or exact LP/MILP comparator) and an explicit **Role 6 Skeptical Audit** hunting circularity, finite-size artifacts, autocorrelation, and prior art.
4. Preserve negative results and counterexamples as first-class outputs in `reports/negative_results/` and `hypotheses/rejected/`.

## 4. Publish Cleanly & Route Specialized Deliverables

1. Save raw primary outputs under `results/EXP-XXX/` (never overwrite archived primary data; write reanalyses to `reports/verification/`).
2. For major theorems, load `theorem-papers-lean4` (Lean 4 zero-`sorry` formalization + pure academic AMS/arXiv PDF).
3. For journal entries, figures, README updates and dashboard edits, load `print-magazine-ui`. Keep style values in that skill. Follow its motion and mobile checks.
4. Rebuild `knowledge/knowledge_graph.json`, `assets/emergence-progress.png`, and `docs/index.html`; verify live citations via `src/emergence/lit_verifier.py` and confirm 100% English content before opening a PR or syncing verified work.

## 5. Close the research cycle

Before starting, check the published revision, outstanding corrections, reserved work, [paper decisions](../../../reports/verification/paper_decisions.md) and current questions. Before handoff, record the following checks and carry unresolved items into NEXT_SESSION.md.

1. Attach the archive, independent verification, review and both daily reports. State the question, result, denominator, strongest failed comparison and limit. Record the assigned notebook entry or explain why it awaits coverage. Add a visible correction when later evidence changes a claim. Preserve dated reports, frozen protocols, archived results and prior reviews.
2. Update affected rows in **all three live maps** after each result. ROADMAP.md tracks completed work and next tests. OPEN_QUESTIONS.md tracks what remains unresolved. mathematics/FOUNDATIONAL_THEOREMS_MAP.md distinguishes prior art, independent derivations and new results. Link the evidence. Keep historical plans distinguishable and never advance a date without a substantive review.
3. Reconcile RESEARCH_STATE.md, RESEARCH_LOG.md, NEXT_SESSION.md, hypothesis registry, knowledge graph, reports index, stage scores, banner, README, reader guide and site. Check prose as well as headings. Count certified results, Lean statements, modules, published papers and statements included in the collection separately. Use the reviewed Lean inventory and the collection builder's PROOF_NOTE_MODULES boundary. Never count a draft as published.
4. For **every proof**, record a dated paper decision and the next step or reason to defer. Route the manuscript through `theorem-papers-lean4`. Summarize decisions and pending items daily. At 48 hours without a decision or progress, review the delay and record the blocker and next action. Do not infer publication approval from elapsed time.
5. After integration regenerate the **five newest entries**, newest first on both home and README, alongside a distinct topical selection. Keep the complete ascending archive. Test against the source records, including the newest entry. Verify links, captions, readable figures and mobile layout. Confirm that a rerun leaves generated files unchanged.
6. For each new or revised result, maintain `mathematics/evidence.psv`. Link a written argument, related notebook entries, any published paper or draft, and the exact Lean scope. Record entries without a separate mathematical source in `UNLINKED` in `src/emergence/proof_index.py`. Distinguish standalone research checks from library declarations. Update the paper builder's proof-note exclusions for new library modules outside the collection. Rebuild the dashboard and run the proof index tests. Check that the paper and Lean links open from both the notebook and GitHub.
7. Report the checked revision, tests, limitations and publication status. Respect branch ownership and the designated publisher. A local build, merge and deployed release are separate events.
