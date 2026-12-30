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
3. For animations, GIFs, README updates, or dashboard edits, load `print-magazine-ui` (warm `#FAF7F0` paper system, topic-first organization with zero AI-model silos, clickable provenance).
4. Rebuild `knowledge/knowledge_graph.json`, `assets/emergence-progress.png`, and `docs/index.html`; verify live citations via `src/emergence/lit_verifier.py` and confirm 100% English content before opening a PR or syncing verified work.
