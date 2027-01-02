---
name: print-magazine-ui
description: "Maintains the light print retrofuturism of the public pages, topic-first organization, interactive figures drawn from recorded data, ascending Notebook archive, and reader-first plain-English clarity across README.md, START_HERE.md, docs/index.html, sub-pages, and assets/emergence-progress.png. Use when editing public pages, banners, or visualizations in Project Emergence. Do not use for formal AMS/LaTeX proof PDFs."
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

## 2. Light Print Retrofuturism (owner's choice, 30 December 2026)

The look comes from 1970s popular science magazines: flat inks, one large geometric figure, a big issue number, and no ornament. Pick the mode by what the figure has to do.

| Mode | Use it for | Means |
| --- | --- | --- |
| **Tiles** | Covers, recorded networks, first contact with an idea | Flat colors with ink outlines. Every recorded square is shared by its four dots, so a checkerboard appears only where the data are flat |
| **Drawing** | Proofs, schemes, exact structure, articles | Thin ink lines on paper with one or two spot colors |
| **Stripes** | Distances and waves, and only in motion | Bands of equal distance that visibly spread from a dot. A still stripe pattern explains too little |

- **Paper** `#FBF9F3`, ink `#1B1A18`, hairline `#CFC8B8`.
- **Color carries meaning.** Red `#D8402B` and blue `#1F56A5` are the two signs. Teal `#2F8F83` is a network without signs. Yellow `#F3C63F` is the thing to look at (a changed dot, a kept link, a path). Pink `#D6338A` and cyan `#1C8FCB` are two quantities being compared. Black dots are particles.
- **Type**: `Zilla Slab` bold italic for the wordmark and bold for the issue number, `Newsreader` for headings and prose, `IBM Plex Sans` 600 for the lead and 400 for captions, `IBM Plex Mono` for numbers.
- **Section heads** sit between two rules, red over blue on the front page and pink over cyan inside articles. Article text runs in two columns under the figure.
- **Never** dark backgrounds, glow, gradients, cards in cards, pills, KPI strips or a decorative pattern without data behind it.

## 3. Interactive Figures from Recorded Data

- **Every figure moves and answers.** Networks turn, play, pause, scrub and switch between Tiles and Drawing. Bars grow, round-by-round tables play. `reports/notebook/figures.js` is the only network engine. Do not add a second one.
- **Draw the data, never a film of it.** `src/emergence/film_data.py` turns an archived run into `docs/notebook/data/<name>.js`. A new study registers its panels there with plain titles. Positions may glide between snapshots for display. Links, signs and marks change only at a recorded moment, and the caption says what positions mean.
- **Clear before beautiful.** A tangle stays transparent, with dots and links in view. Tiles turn solid only as the links close into a sheet. Networks that carry particles always stay see-through, and particles and paths are drawn on top.
- **Smooth on a phone.** The graphics card does the turning, blending and lighting. A picture may cost the main thread about 10 ms on a processor slowed four times. Upload a snapshot once and prepare the next ones in idle time. Never rebuild geometry or page text for every picture.
- **Layouts** come from `python -m emergence.film_layouts <name>`, which uses the recorded links alone. Run it for each new film.
- **GIFs only where scripts cannot run**, such as the GitHub README. Film them from the same engine with `assets/film_figures.py`. Older GIFs stay in `assets/` as linked records.
- **Give every Notebook entry a figure** through `src/emergence/notebook_figures.py`. Hand-typed values belong in `reports/notebook/charts.json` and need an independent check. `tests/test_notebook.py` compares published figure data with the archives.
- Respect `prefers-reduced-motion`, keep text readable without scripts, and check a phone width of 390 px.
- Run `python research/astra/link_daily.py` after adding daily reports. Use relative links inside `docs/`.
- **Answer first, gloss jargon on the spot**: open every section with a concrete 1–2 sentence takeaway, translate technical terms at first use, pair every positive highlight with its honest audited catch, and link every claim to its spec, proof, or audit. Zero `...` truncation in `assets/emergence-progress.png`.

## 4. Verification Checklist

Keep the five newest notebook entries in descending order on both the home page and README. Build from the same numbered sources as the ascending archive. Place older editorial choices in a separate topic selection. A historical highlight must carry its scope. Run the recent-issue regression test after integration. Check that the newest title, summary and destination are current in both places and the full archive has no gaps.

1. `node tests/check_dashboard.cjs`
2. `pytest -q tests/test_dashboard.py` (enforces warm-paper backgrounds on all public GIFs and zero clipping)
3. Inspect rendered `assets/emergence-progress.png` and real browser screenshots of modified pages.
4. Confirm 100% English content across all modified files.
