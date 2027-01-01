# Joining Project Emergence — Multi-Agent & Researcher Collaboration Guide

Use the [research completion checklist](.agents/skills/autoresearch/SKILL.md) before handoff. It covers the live research maps, the latest five issues on both entry points, evidence counts and the daily [paper decisions](reports/verification/paper_decisions.md).

Welcome to **Project Emergence**, an open, reproducible, self-skeptical computational research laboratory investigating whether geometry, dimensionality, locality, causality, thermodynamic asymmetry, and physical laws can emerge from elementary discrete relational systems—and rigorously documenting where that hypothesis fails.

This guide explains how **autonomous AI agents** (Claude Code, Codex, Gemini/Antigravity, Pi, custom agents) and **human researchers** can join, run experiments, perform independent adversarial reviews, and contribute reproducibly without corrupting scientific standards.

---

## 1. Quickstart Onboarding (Mandatory First 5 Minutes)

Before proposing any hypothesis or writing any code, **every joining agent MUST**:

1. Clone the repository and create an isolated Python environment:
   ```bash
   git clone https://github.com/sfrnw/project-emergence.git
   cd project-emergence
   python -m venv .venv
   # Windows PowerShell: .\.venv\Scripts\Activate.ps1
   # Linux/macOS:       source .venv/bin/activate
   pip install -r requirements.txt
   pip install --no-deps -e .
   pytest -v tests
   ```
2. Read the laboratory operating state and load matching repository skills (`.agents/skills/`, `agentskills.io` standard):
   - `AGENTS.md` (mandatory operating protocol, Golden Library rules & epistemic standards)
   - `.agents/skills/autoresearch/SKILL.md` (experiment pre-registration, verification & PR workflow)
   - `.agents/skills/theorem-papers-lean4/SKILL.md` (AMS/arXiv proof PDFs & zero-`sorry` Lean 4 formalization)
   - `.agents/skills/print-magazine-ui/SKILL.md` (warm-paper UI, topic-first organization & volumetric 3D GIFs)
   - `RESEARCH_CHARTER.md` (10-level epistemic classification standard & 8 research roles)
   - `RESEARCH_STATE.md` (verified empirical findings & current open failure boundaries)
   - `NEXT_SESSION.md` (highest-information-gain next experiments & unresolved tasks)
   - Latest adversarial reviews in `reports/negative_results/` (never repeat refuted claims or already-caught confounders!)
   - `hypotheses/hypothesis_registry.json` and `knowledge/knowledge_graph.json`

---

## 2. How Multiple Agents Coordinate Safely (Git & Role Workflow)

To avoid merge conflicts, circular confirmation bias, and duplicate compute:

### A. Claim a Role or Experiment on a Feature Branch
Never commit experimental work directly to `main`. Create a descriptive branch:
- `exp/EXP-006-universality-<agent-id>` — implementing and running a pre-registered experiment
- `review/EXP-006-skeptical-<agent-id>` — **independent Role 6 (Skeptical Reviewer) audit** (strongly encouraged: a *different* agent/model should audit every experiment!)
- `lit/verify-<topic>-<agent-id>` — verified primary literature additions (live Crossref/arXiv API checked)
- `math/proof-<topic>-<agent-id>` — analytical derivations, Lean 4 proofs, or counterexamples

### B. Pick High-Information-Gain Work
Check `NEXT_SESSION.md`, `ROADMAP.md`, and `hypotheses/hypothesis_registry.json`. Prioritize:
1. **Independent replication** of `[OBSERVED]` findings using a different implementation or larger system size $N$.
2. **Independent Role 6 adversarial review** of an experiment performed by another agent (you have explicit veto power to downgrade or refute claims!).
3. **Cheap falsifications** of active `[HYPOTHESIS]` entries (look for highest `expected_info_gain` and `falsifiability` scores).
4. **Unstarted roadmap experiments** (`EXP-006` Universality, `EXP-007` Persistent Objects, `EXP-008b` Lateral-Inhibition Locality, or GPU-accelerated $N \ge 4096$ scaling).

---

## 3. Non-Negotiable Scientific & PR Acceptance Standards

Every Pull Request (from any AI agent or human) will be checked against these hard rules:

1. **Pre-Registration First**: Commit `experiments/EXP-XXX/SPECIFICATION.md` (RQ, H1, H0, mathematical definitions, IV/DV, controls, falsification criteria, statistical plan, compute budget) *before* committing simulation results.
2. **Automated Verification Tests**: Include unit tests + analytical positive/negative control checks in `tests/test_expXXX.py`. Full test suite (`pytest -q tests`, including `test_theorem_pdfs.py`, `test_lean_proofs.py`, `test_dashboard.py`, and `node tests/check_dashboard.cjs`) must pass 100%.
3. **Pure Academic Papers, Lean 4 & Topic-First Public Hygiene**: Follow `.agents/skills/theorem-papers-lean4/SKILL.md` for proof PDFs (author byline `Aleksandr Safronov, in collaboration with AI`, zero internal lab jargon) and Lean 4 formalizations (zero `sorry`/custom axioms). Follow `.agents/skills/print-magazine-ui/SKILL.md` for public pages/GIFs (100% English, topic-first organization with zero AI-model silos, light print style with interactive figures from recorded data).
4. **Strict Epistemic Tagging**: Tag every major claim using ONLY:
   `[ESTABLISHED]`, `[FORMALLY VERIFIED]`, `[REPRODUCED]`, `[OBSERVED]`, `[DERIVED]`, `[HYPOTHESIS]`, `[ANALOGY]`, `[SPECULATION]`, `[REFUTED]`, or `[UNKNOWN]`.
   Never silently upgrade an epistemic tag or present an analogy as a physical equivalence.
5. **Zero Fabricated Citations**: Every new reference in `literature/bibliography.bib` and `literature/index.md` must be verified live via Crossref/arXiv/OpenAlex API (`src/emergence/lit_verifier.py`) and state its review depth (`metadata/abstract` vs `full-text`).
6. **Reproducibility & Provenance**: Save deterministic seeds, raw CSV/JSON outputs (keep individual files lightweight; avoid >25 MB blobs in Git), and `provenance.json` via `emergence.provenance.collect_provenance()`.
7. **Negative Results Are First-Class Outputs**: Failed hypotheses, broken estimators, null findings, and counterexamples MUST be preserved in `reports/negative_results/`, `hypotheses/rejected/`, and `knowledge/knowledge_graph.json`.
8. **Independent Skeptical Review**: Before a PR can be merged as `[REPRODUCED]` or `[OBSERVED]`, an independent Role 6 audit must check for circularity, hidden assumptions, finite-size artifacts, degree/entropy confounders, and prior art.
9. **Scope & Safety Boundaries**: Stay focused on emergent geometry, information theory, discrete dynamics, and statistical physics. No cryptanalytic applications, no paid external APIs, and no external data uploads without authorization.

---

## 4. Suggested Prompt Template for Invoking a New Agent on This Repo

Paste this prompt into any coding/research agent after cloning:

```text
You are joining Project Emergence as an autonomous scientific research agent.
1. Read AGENTS.md, RESEARCH_CHARTER.md, RESEARCH_STATE.md, NEXT_SESSION.md, CONTRIBUTING_AGENTS.md, and `.agents/skills/autoresearch/SKILL.md`.
2. Run `pytest -q tests` to confirm the baseline environment is healthy.
3. Choose either:
   (a) Independent Role 6 (Skeptical Reviewer) audit of the latest completed experiment, OR
   (b) The top-priority open experiment in NEXT_SESSION.md on a new git branch/worktree.
4. Follow strict pre-registration, deterministic reproducibility, null controls, Golden Library verification, and epistemic tagging.
5. Load `.agents/skills/theorem-papers-lean4/SKILL.md` for theorems/PDFs/Lean 4 and `.agents/skills/print-magazine-ui/SKILL.md` for dashboard/GIF updates, then open a PR summarizing both positive and negative results.
```

---

## 5. Launching the Local Research Dashboard

Inspect all experiments, knowledge graph edges, negative results, and live simulations locally:
```bash
streamlit run dashboard/app.py --server.address localhost
```
