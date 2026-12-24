# EXP-007h supplementary detector and collision checks

This diagnostic follows inspection of the original data. It cannot change a registered gate or count as a new independent confirmation of H041b.

* Use 30 new 64 × 64 droplet histories per benchmark (Critters and Life), one shuffle per history. Use the original 20 × 20 patch, 140 ones, 180 steps and 40–180 detector window. Use independent SeedSequence entropy [717, 17, 1, rule index, run, purpose] with rule order Critters then Life and purpose 0 for initial conditions, 1 for permutations.
* Count raw and vacuum-verified tracks on original and shuffled frames. A single raw shuffled detection falsifies a zero-false-positive claim for this check. Verify unique sources. Keep the 60 original white-noise observations separate.
* For each benchmark use its most frequent verified family among the 30, ties by family ID, first exemplar in seed and detection order. Replay the existing 90° and 180° sweep with no changes to offsets or timing. Report actual early contacts, any late mobile detection, two same-family detections, off-path controls and mass error. If a family is missing, report unavailable. Distinguish a surviving moving pattern from a surviving pair. Treat deterministic placements as descriptive cases. Do not compute a new significance claim, reuse the confirmation sample to supply templates or change the stage ledger.
* Preserve original CSVs, specifications and summaries. Reproduce from the project root with `.\.venv\Scripts\python.exe experiments\EXP-007h\verify_exp007h.py`. Estimated CPU time under two minutes.

### Execution note added after the initial check

The files directly beside this protocol record the first exploratory check, which exposed phase-dependent losses in unperturbed pairs. The current script uses the repaired detector and writes to `corrected/independent_sources`. It reuses the same 60 initial conditions and shuffle streams. The subsequent full-orbit diagnostic in `check_outgoing.py` is a post hoc cross-check on the main sweep.
