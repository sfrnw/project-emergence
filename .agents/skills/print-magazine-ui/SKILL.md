---
name: print-magazine-ui
description: "Maintains the warm uncoated-paper print-science magazine aesthetic, topic-first organization, volumetric 3D figures, animated GIFs, ascending Notebook archive, and reader-first plain-English clarity across README.md, START_HERE.md, docs/index.html, sub-pages, and assets/emergence-progress.png. Use when editing public pages, banners, or visualizations in Project Emergence. Do not use for formal AMS/LaTeX proof PDFs."
metadata:
  standard: agentskills-v1
  repository: sfrnw/project-emergence
---

# Print-Magazine Science UI & Reader-First Clarity

Keep every public surface of **Project Emergence** immediately clear to a curious 16-year-old while preserving full scientific honesty and clickable expert rigor.

## 1. Topic-First Public Organization (Zero Model Silos)

- Organize all public navigation, website sections, GitHub READMEs, reports, and replay galleries strictly by **scientific topic and stage** (`Metric`, `Space`, `Locality`, `Time`, `Objects`, `Scale`, `Reality`, `Proofs`)—never by which AI model implemented the code.
- Keep the chronological **Notebook № 1..N** archive accessible in the exact same print-magazine layout.
- Preserve legacy paths only as archival provenance / redirects so existing URLs never break.

## 2. Warm Uncoated-Paper Visual System

- **Palette**: paper `#FAF7F0`, warm tint `#F3EEE1`, plate `#F5F1E6`, hairline rules `#DCD4C2`, ink `#1C1A17` / `#4A453D` / `#6E685C`, vermilion `#C83E2B` (drop cap, section numbers, footnotes, defects/refutations), Prussian cobalt `#1B4D89` (links, inline glossary terms, flat torus edges, `+1` spins), pencil ochre `#C98A1E` (diagram highlights only).
- **Zero SaaS / dark-neon clichés**: no cards inside cards, no colored pill badges, no header KPI strips, and **zero dark `#0f172a` / `#080e1c` backgrounds** on any public HTML page or GIF.
- **Typography & tables**: editorial serif (`Newsreader` / `Georgia`) for headlines & prose, clean sans (`IBM Plex Sans` / `Segoe UI`) for UI/sidenotes, tabular monospace (`IBM Plex Mono`) for numbers, and LaTeX `booktabs` tables (horizontal rules only, zero vertical borders).

## 3. Show It Moving & Reader-First Prose

- **Volumetric open-air 3D figures & GIFs**: draw directly on `#FAF7F0` paper with translucent Lambert-lit 4-cycle plaquettes, soft radial ground shadow, depth-cued edges, shaded 3D nodes, and synchronized bottom telemetry sparklines (`2x` supersampling + TrueType fonts).
- **Embed new animations everywhere**: feature verified real-data GIFs in `README.md`, `docs/index.html`, and daily reports (run `python research/astra/link_daily.py` after adding daily reports). Use relative links inside `docs/` so deployment works portably across mirrors.
- **Give every Notebook entry a figure**: draw it from the archived run data in `src/emergence/notebook_figures.py`, or replay a recorded film prepared by `assets/notebook_films.py`. Hand-typed values belong in `reports/notebook/charts.json` and need an independent check against the original report. `tests/test_notebook.py` rejects an entry without a figure.
- **Answer first, gloss jargon on the spot**: open every section with a concrete 1–2 sentence takeaway, translate technical terms at first use, pair every positive highlight with its honest audited catch, and link every claim to its spec, proof, or audit. Zero `...` truncation in `assets/emergence-progress.png`.

## 4. Verification Checklist

1. `node tests/check_dashboard.cjs`
2. `pytest -q tests/test_dashboard.py` (enforces warm-paper backgrounds on all public GIFs and zero clipping)
3. Inspect rendered `assets/emergence-progress.png` and real browser screenshots of modified pages.
4. Confirm 100% English content across all modified files.
