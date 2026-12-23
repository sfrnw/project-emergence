# Project Emergence

**Autonomous Computational Research Laboratory** investigating whether geometry, dimensionality, locality, causality, thermodynamic asymmetry, and physical regularities can emerge from elementary discrete computational relations—and rigorously characterizing when and why that hypothesis fails.

## Central Research Question

> Can geometry, information, time, and physical regularities emerge from a common substrate of elementary computational relations without being implicitly programmed into the simulation?

Working hypothesis status: `[HYPOTHESIS]` (speculative; actively subjected to falsification attempts and null-model comparisons).

## Repository Layout

```text
project-emergence/
  README.md                 # Project overview and quickstart
  AGENTS.md                 # Autonomous laboratory operating instructions
  RESEARCH_CHARTER.md       # Scientific standards, epistemic tags, and roles
  RESEARCH_STATE.md         # Current empirical and theoretical state
  ROADMAP.md                # Multi-experiment research roadmap
  OPEN_QUESTIONS.md         # Tracked RQs (RQ01-RQ15) and newly generated questions
  RESEARCH_LOG.md           # Chronological lab notebook
  NEXT_SESSION.md           # Executable continuation plan
  requirements.txt          # Pinned Python dependencies
  literature/               # Verified bibliography, summaries, and contradictions
  knowledge/                # Machine-readable knowledge graph and concept files
  hypotheses/               # Active, supported, and rejected hypothesis registry
  experiments/              # Pre-registered specifications and experiment runners
  simulations/              # Modular simulation engines by domain
  mathematics/              # Definitions, derivations, proofs, and counterexamples
  src/emergence/            # Shared reusable Python library
  tests/                    # Automated pytest verification suite
  results/                  # Raw metrics, JSON/CSV artifacts, and seed summaries
  visualizations/           # Static figures (PNG) and interactive Plotly HTML
  reports/                  # Daily/weekly reports, discoveries, negative results
  dashboard/                # Local Streamlit research dashboard
  logs/                     # Run logs and hardware/software provenance
  checkpoints/              # Resumable experiment checkpoints
```

## Quickstart (Windows PowerShell)

```powershell
Set-Location project-emergence
.\.venv\Scripts\python.exe -m pytest tests
.\.venv\Scripts\python.exe experiments\EXP-001\run_exp001.py
.\.venv\Scripts\python.exe experiments\EXP-002\run_exp002.py
.\.venv\Scripts\streamlit.exe run dashboard\app.py --server.address localhost
```

## Epistemic Standards

Every significant claim is explicitly tagged as one of:
`[ESTABLISHED]`, `[FORMALLY VERIFIED]`, `[REPRODUCED]`, `[OBSERVED]`, `[DERIVED]`, `[HYPOTHESIS]`, `[ANALOGY]`, `[SPECULATION]`, `[REFUTED]`, or `[UNKNOWN]`.
Negative results and counterexamples are first-class research outputs.
