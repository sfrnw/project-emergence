## What question did you test?
<!-- One plain-language sentence naming the hypothesis ID (e.g. H024) and Research Question (e.g. RQ03). -->

## Verdict & Epistemic Tag
- **Verdict**: `[SUPPORTED / REFUTED / PARTIAL / AUDIT VETO]`
- **Epistemic Tag**: `[ESTABLISHED / DERIVED / REPRODUCED / OBSERVED / REFUTED / UNKNOWN]`
- **Closest prior result**: <!-- Link to prior EXP-XXX or negative result -->

## Key Numbers (Beside Controls & Null Models)
| System / Condition | Main Metric | Control / Null | Pass? |
| :--- | :---: | :---: | :---: |
| | | | |

## Strongest Limitation or Rival Explanation
<!-- Be brutally honest: what could still confound this result? -->

## Exact Reproduction Commands
```powershell
.\.venv\Scripts\python.exe -m pytest -q tests
.\.venv\Scripts\python.exe experiments\EXP-XXX\run_expXXX.py
```

## Checklist
- [ ] Pre-registered `experiments/EXP-XXX/SPECIFICATION.md` before running
- [ ] Included null models and positive controls
- [ ] All unit tests pass (`pytest -q tests`)
- [ ] Negative results and counterexamples preserved transparently
- [ ] Updated `hypotheses/hypothesis_registry.json`, `RESEARCH_LOG.md`, and `assets/progress.json` (if a stage check changed)
- [ ] Zero fabricated citations (all new papers verified via Crossref/arXiv API)
