---
name: theorem-papers-lean4
description: "Authors pure academic AMS/arXiv-style proof manuscripts, rebuilds individual theorem PDFs and the collected monograph, assigns honest prior-art labels, and formalizes core theorems in Lean 4 without sorry or custom axioms. Use when creating or updating mathematics/papers/ or mathematics/lean/. Do not use for plain-English website prose or dashboard layout."
metadata:
  standard: agentskills-v1
  repository: sfrnw/project-emergence
---

# Academic Proof Papers & Lean 4 Formalization

Package proved mathematical results in **Project Emergence** into referee-ready AMS/arXiv-style PDFs and axiom-clean Lean 4 modules.

## 1. Pure Academic Manuscripts & Authorship (`mathematics/papers/`)

- **Author byline**: **`Aleksandr Safronov, in collaboration with AI`**.
- **Voice & structure**: Standard mathematical prose (Title, `**Abstract.**`, Introduction & Prior Art, Definitions, Main Results & Proofs, Sharpness Remarks, Lean 4 Verification, References).
- **Zero internal lab jargon** (enforced automatically by `tests/test_theorem_pdfs.py`): never mention `Role 6`, `Session N`, `EXP-NNN`, `H0xx`/`H10x`, `adversarial_review`, model names (`Astra`, `Neon`, `Opus`), `AI agent`/`subagent`, `Skeptical Reviewer`, `Evidence Ledger`, scoreboard counts (`14/28`, `15/28`), or internal tags (`CERTIFIED [DERIVED]`, `Provenance & Scope`).
- **Honest prior-art attribution**: Cite verified primary literature (`src/emergence/lit_verifier.py`) for known results and label them accurately as `Lemma`, `Proposition`, or `Confirmation`, reserving `Theorem` for genuinely new or self-contained results with explicit scope boundaries.

## 2. Lean 4 Zero-`sorry` Formalization (`mathematics/lean/`)

- Formalize flagship algebraic, combinatorial, curvature, reversibility, and energy-gap theorems under `mathematics/lean/EmergenceProofs/<Module>.lean`.
- Register every audited theorem in `mathematics/lean/CheckAxioms.lean`.
- Forbid all escape hatches outside comments: `sorry`, `admit`, custom `axiom`, `unsafe`, `implemented_by`, and `native_decide`.
- Only the three standard Lean 4 kernel axioms (`propext`, `Classical.choice`, `Quot.sound`) may appear in `#print axioms` output.
- Reserve `[FORMALLY VERIFIED]` strictly for machine-checked Lean 4 claims.

## 3. Build & Verification Checklist

For each proof, update the [paper decisions](../../../reports/verification/paper_decisions.md) with its evidence, date, and route to a new paper, an existing paper or a reasoned deferral. Include all pending work in the daily digest. Review any delay reaching 48 hours from submission or last substantive progress. Preserve the clock when merely repeating a status. Record a blocker and a next step. Publication requires independent review of the prose, assumptions, originality and precise correspondence with the formal statements. Inspect rendered pages for missing glyphs. Separate drafts from the numbered series. Compare the collection's coverage with the full Lean inventory after each change.

Run from repository root using `.venv/Scripts/python.exe` (or active venv `python`):
1. Rebuild PDFs and sync monograph copy (`mathematics/papers/project_emergence_theorems.pdf` == `docs/papers/project_emergence_theorems.pdf`):
   `python mathematics/papers/build_proof_pdfs.py`
2. Verify academic hygiene and non-truncated PDFs:
   `pytest -q tests/test_theorem_pdfs.py`
3. Verify Lean 4 build and axiom audit:
   `pytest -q tests/test_lean_proofs.py`
4. Confirm 100% English content (zero non-ASCII Cyrillic or private notes).
