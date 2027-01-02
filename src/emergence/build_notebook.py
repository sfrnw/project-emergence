"""Static, source-linked editions of the research notebook in ledger order."""
from __future__ import annotations

from collections import defaultdict
from datetime import date
from html import escape as h
import json
import re
from pathlib import Path

from emergence.film_data import script
from emergence.notebook_figures import illustration

HOME_FILMS = ("cover", "a04-split", "a05-recovery", "exp048-n64-burgers-scaling", "exp026-highq-fragmentation",
              "exp022-3d-causal-wave", "exp020b-disk-echo")
ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT / "reports/notebook"
OUT = ROOT / "docs/notebook"
GH = "https://github.com/sfrnw/project-emergence/blob/main/"
EXPERIMENTS = """020+020b+020c 022b 024 026 028 030 032 034 036 038
040 042 044 046 019 047 048 050 052 054 056 058 060 062 064 062b 068 066 066b 070 062c 062d 062e 070b 070c 070d 070e 070f 070g 070h 070i 071 072 073 070j session87 session88 074 session90 session91 session92 075 session94 076 session96 077 071b session99 078 079 071c+071d 081 066c session105 083 080 084 085 066d 086""".split()


ISSUES = dict(enumerate(EXPERIMENTS, start=42))


def sources(n):
    links = []
    def add(label, rel):
        if not (ROOT / rel).is_file():
            raise FileNotFoundError(rel)
        links.append((label, GH + rel))

    if n <= 6:
        add("Research log", "RESEARCH_LOG.md")
    record = f"session{n}" if n < 42 else ISSUES[n]
    ids = [record] if record.startswith("session") else ["exp"+s for s in record.split("+")]
    day = date(2026, 12, 23)
    for key in ids:
        suffix = "" if len(ids) == 1 else " · "+key.replace("exp", "EXP-")
        if n > 6:
            report, = (ROOT / "reports/daily").glob("*_"+key+"_technical.md")
            day = date.fromisoformat(report.name[:10])
            summary = report.with_name(report.name.replace("_technical", "_summary"))
            if summary.exists():
                add("Original summary"+suffix, summary.relative_to(ROOT).as_posix())
            add("Technical report"+suffix, report.relative_to(ROOT).as_posix())
        add("Independent review"+suffix, f"reports/negative_results/adversarial_review_{key}.md")
        if key.startswith("exp"):
            spec = f"experiments/EXP-{key[3:]}/SPECIFICATION.md"
            if (ROOT / spec).exists():
                add("Protocol"+suffix, spec)
            for gif in sorted((ROOT / "assets").glob(key+"-*.gif")):
                add("Recorded animation"+suffix, "assets/"+gif.name)
    if n in (4, 5, 7):
        add("Week one review", "reports/negative_results/cross_model_audit_astra_week1.md")
    if n in (15, 16, 17):
        add("Numerical corrections", "reports/verification/README.md")
    if n == 96:
        base = "research/astra/valence/oneadd/"
        for label, file in (("Frozen test", "SPECIFICATION.md"), ("Full comparison", "REPORT.md"),
                            ("Degree allocation", "scan.py"), ("Independent check", "check.py"), ("Raw sweep", "raw.py")):
            add(label, base + file)
        add("Earlier classes", "research/astra/valence/paired/REPORT.md")
    if n == 94:
        for folder, title in (("anycut", "All locations"), ("balance", "Multiple deletions")):
            base = "research/astra/valence/" + folder + "/"
            add(title + " protocol", base + "SPECIFICATION.md")
            add(title + " proof", base + "PROOF.md")
            add(title + " checks", base + "REPORT.md")
    if n == 92:
        for folder, title in (("lift", "Construction"), ("forced", "Optimality")):
            base = "research/astra/valence/" + folder + "/"
            add(title + " protocol", base + "SPECIFICATION.md")
            add(title + " proof", base + "PROOF.md")
            add(title + " checks", base + "REPORT.md")
        add("Ten final moves", "research/astra/valence/paired/route.json")
    if n == 91:
        base = "research/astra/valence/paired/"
        for label, file in (("Frozen test", "SPECIFICATION.md"), ("Calculation", "REPORT.md"),
                            ("Search", "scan.py"), ("Independent check", "check.py"),
                            ("Route finder", "route.py"), ("All moves", "route.json")):
            add(label, base + file)
    if n == 90:
        base = "research/astra/valence/squares/"
        for label, file in (("Frozen test", "SPECIFICATION.md"), ("Proof", "PROOF.md"),
                            ("Compatibility filter", "screen.py"), ("Independent recursion", "verify.py"),
                            ("Parity in Lean", "Parity.lean"), ("Remaining patterns", "checked.json")):
            add(label, base + file)
    if n == 88:
        base = "research/astra/valence/shell/"
        for label, file in (("Frozen target", "SPECIFICATION.md"), ("Proof", "PROOF.md"),
                            ("Enumeration", "bound.py"), ("Transport comparator", "compare.py"),
                            ("Arithmetic in Lean", "Exterior.lean"), ("All counts", "bounds.json")):
            add(label, base + file)
    if n == 87:
        base = "research/astra/valence/curvature/"
        for label, file in (("Frozen questions", "SPECIFICATION.md"), ("Proof", "PROOF.md"),
                            ("Both solvers", "verify.py"), ("Arithmetic in Lean", "Gap.lean"),
                            ("Curvatures", "checked.json")):
            add(label, base + file)
    if ids == ["exp070j"]:
        add("Every trajectory", "results/EXP-070j/summary.json")
        add("Independent comparator", "reports/verification/check_070j.py")
        add("Complete paired replay", "reports/verification/replay_070j.py")
    if ids == ["exp062e"]:
        add("Later crossed comparison", "reports/daily/2027-01-02_exp062f_summary.md")
        add("Curvature and averaging apart", "reports/daily/2027-01-02_exp062f_technical.md")
        add("Review of the crossed comparison", "reports/negative_results/adversarial_review_exp062f.md")
    if n == 85:
        add("Later comparison of network vibrations", "reports/daily/2027-01-01_exp083_summary.md")
        add("Spectra and shortcut controls", "reports/daily/2027-01-01_exp083_technical.md")
        add("Review of the spectral comparison", "reports/negative_results/adversarial_review_exp083.md")
    if n == 83:
        add("Individual returns", "reports/verification/parity_071.py")
        add("Pre-run clarification", "experiments/EXP-071/ADDENDUM.md")
        add("Independent replay", "reports/verification/check_071.py")
        add("All draws and exclusions", "results/EXP-071/summary.json")
    if n == 105:
        base = "research/astra/valence/limit/"
        for label, file in (("Frozen test", "SPECIFICATION.md"), ("Amendment", "AMENDMENT.md"), ("Forecast", "FORECAST.md"), ("Full report", "REPORT.md"), ("Proof", "PROOF.md"),
                            ("Separate check", "check.py"), ("All numbers", "judged.json")):
            add(label, base + file)
    if n == 99:
        base = "research/astra/valence/handles/"
        for label, file in (("Frozen test", "SPECIFICATION.md"), ("Full report", "REPORT.md"), ("Proof", "PROOF.md"), ("Reading a surface", "read.py"),
                            ("Separate check", "check.py"), ("Every network", "measured.json")):
            add(label, base + file)
    if n == 98:
        add("Independent replay", "reports/verification/check_071b.py")
        add("All forty comparisons", "results/EXP-071b/summary.json")
        add("Rewind code", "experiments/EXP-071b/run.py")
    if n == 104:
        add("All 80 runs", "results/EXP-066c/summary.json")
        add("Independent verifier", "reports/verification/check_066c.py")
        add("Local barrier note", "mathematics/proofs/flat_sheet_local_barrier_theorem.md")
        add("Lean arithmetic bounds", "mathematics/lean/EmergenceProofs/FlatSheetLocalBarrier.lean")
    if n == 102:
        add("Spread replay", "reports/verification/check_071d.py")
        add("Every reference statistic", "results/EXP-071d/summary.json")
        add("Spread test code", "experiments/EXP-071d/run.py")
        add("Mean replay", "reports/verification/check_071c.py")
        add("All 22 comparisons", "results/EXP-071c/summary.json")
        add("Run code", "experiments/EXP-071c/run.py")
    if n == 106:
        add("First development plan", "research/geometry/spectrum/SPECIFICATION.md")
        add("Measured slopes", "results/EXP-083/slopes.csv")
        add("Grids and networks", "results/EXP-083/features.csv")
        add("Short cooling check", "results/EXP-083/quarter.json")
        add("Switch counts", "results/EXP-083/rounding.json")
        add("Separate check", "reports/verification/check_083.py")
        add("Follow-up with matched sheets", "reports/daily/2027-01-02_exp084_summary.md")
        add("Matched measurements and power", "reports/daily/2027-01-02_exp084_technical.md")
        add("Review of the matched comparison", "reports/negative_results/adversarial_review_exp084.md")
    if n == 111:
        add("Separate verifier", "reports/verification/check_086.py")
        add("All 128 network metrics", "results/EXP-086/runs.csv")
        add("Slopes, spin curves and gates", "results/EXP-086/summary.json")
        add("L1 curvature funnel note", "mathematics/proofs/l1_ricci_funnel_gap_theorem.md")
        add("Lean 4 curvature funnel lemmas", "mathematics/lean/EmergenceProofs/L1RicciFunnelGap.lean")
    if n == 110:
        add("Separate verifier", "reports/verification/check_066d.py")
        add("All 120 runs", "results/EXP-066d/runs.csv")
        add("Aggregates, tests and gates", "results/EXP-066d/summary.json")
        add("Synaptic-inertia barrier note", "mathematics/proofs/synaptic_inertia_flat_barrier_theorem.md")
        add("Lean 4 ceiling bounds", "mathematics/lean/EmergenceProofs/SynapticInertiaFlatBarrier.lean")
    if n == 109:
        add("Separate verifier", "reports/verification/check_085.py")
        add("All 240 network metrics", "results/EXP-085/runs.csv")
        add("Slopes, exponents and gates", "results/EXP-085/summary.json")
        add("Universal flat-2D floor note", "mathematics/proofs/flat_surface_universal_distance_bound.md")
        add("Lean 4 distance floor", "mathematics/lean/EmergenceProofs/FlatSurfaceDistanceBound.lean")
    if n == 108:
        add("Development plan", "research/geometry/matched/DEVELOPMENT.md")
        add("Later challenges", "research/geometry/matched/STRESS.md")
        add("Shape recovery", "research/geometry/matched/data/recovery.csv")
        add("Power by comparison", "research/geometry/matched/data/power.csv")
        add("Separate replay", "reports/verification/check_084.py")
    if n == 107:
        add("Proofs", "mathematics/proofs/links_or_cells.md")
        add("Review of Moving Links and Fixed Cells", "reports/negative_results/adversarial_review_paper15.md")
        add("Independent simulator", "reports/verification/paper15_check.py")
        add("Separate check", "reports/verification/check_080.py")
        add("The fixed sheet with marks", "reports/verification/bits_080.py")
        add("Every pair", "results/EXP-080/summary.json")
    if n == 103:
        add("Proof", "mathematics/proofs/head_on_lines_rewind.md")
        add("Separate check", "reports/verification/check_081.py")
        add("Every crash", "results/EXP-081/summary.json")
    if n == 101:
        add("Separate check", "reports/verification/check_079.py")
        add("Every shape", "reports/verification/shape_table_079.md")
        add("Every run", "results/EXP-079/summary.json")
    if n == 100:
        add("Separate check", "reports/verification/check_078.py")
        add("The rule", "experiments/EXP-078/SPECIFICATION.md")
        add("Every walker", "results/EXP-078/summary.json")
    if n == 97:
        add("Later escape test", "reports/daily/2027-01-01_exp079_summary.md")
        add("Escape rates and limits", "reports/daily/2027-01-01_exp079_technical.md")
        add("Review of the later prediction", "reports/negative_results/adversarial_review_exp079.md")
        add("Separate check", "reports/verification/check_077.py")
        add("The census", "research/astra/A01/REPORT.md")
        add("Every run", "results/EXP-077/summary.json")
    if n == 95:
        add("Separate check", "reports/verification/check_076.py")
        add("What happens at bent links", "reports/verification/lost_076.py")
        add("Every particle", "results/EXP-076/summary.json")
    if n == 93:
        add("Separate check", "reports/verification/check_075.py")
        add("Every run", "results/EXP-075/summary.json")
    if n == 89:
        add("Later replay of the temporary closure", "reports/negative_results/adversarial_review_exp075.md")
        add("Separate check", "reports/verification/check_074.py")
        add("Every run", "results/EXP-074/summary.json")
    if n == 85:
        add("Separate check", "reports/verification/check_073.py")
        add("Every estimate", "results/EXP-073/summary.json")
    if n == 84:
        add("Separate simulation", "reports/verification/check_072.py")
        add("Every estimate", "results/EXP-072/summary.json")
    if n == 40:
        add("Recorded animation", "assets/closing-torus.gif")
    if n == 43:
        add("Wave animation", "assets/exp022-3d-causal-wave.gif")
    if n == 72:
        add("Fixed-weight controls", "reports/verification/062d_screen/README.md")
    for number, (anchor, caption) in {
        40: ("watch-space", "Watch the surface close"),
        52: ("crystalLinks", "Turn the measured graphs"),
        71: ("exchange", "Explore all 46 graphs"),
        72: ("gravity", "Replay the particle runs"),
        73: ("binding", "Compare the final networks"),
        74: ("binding", "Explore both studies"),
        75: ("transport", "Watch all 16 pairs"),
        76: ("orders", "Compare the two exchange orders"),
        77: ("occupancy", "Follow the final ten rounds"),
        78: ("crossed", "Compare early and late exchanges"),
        79: ("marked", "Follow the marked copies"),
        80: ("passage", "Explore the exact probabilities"),
        81: ("walker", "Watch all 64 paths"),
    }.items():
        if n == number:
            links.insert(0, (caption, "../index.html#" + anchor))
    return day, links, ", ".join(key.replace("exp", "EXP-").replace("session", "Session ") for key in ids)


def entries(count):
    notes = []
    for path in sorted(SOURCES.glob("[0-9]*.json")):
        notes.extend(json.loads(path.read_text(encoding="utf-8")))
    if [r["n"] for r in notes] != list(range(1, count+1)):
        raise ValueError(f"Notebook must cover each number from 1 through {count} in order")
    charts = json.loads((SOURCES/"charts.json").read_text(encoding="utf-8"))
    movies = json.loads((SOURCES/"films.json").read_text(encoding="utf-8"))
    for r in notes:
        day, links, ref = sources(r["n"])
        r.update(day=day, links=links, ref=ref)
        r['figure'] = illustration(r, GH, charts, movies)
    return notes


def link(n):
    return f"{n:03}.html"


def page(title, description, body, *, nav="", folio=""):
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{h(title)} · Project Emergence</title>
<meta name="author" content="Aleksandr Safronov">
<meta name="description" content="{h(description)}">
<link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;0,6..72,700;1,6..72,400;1,6..72,600&amp;family=IBM+Plex+Sans:wght@400;500;600;700&amp;family=IBM+Plex+Mono:wght@400;500&amp;family=Zilla+Slab:ital,wght@0,700;1,700&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="notebook.css">
</head><body>
<header class="mast-wrap"><div class="mast">
<a class="brand" href="../index.html">emergence</a>{folio}
<nav class="nav-links" aria-label="Primary">
<a href="index.html">Notebook</a><a href="../proofs/index.html">Proofs &amp; papers</a><a href="../index.html#scoreboard">Scoreboard</a>
<a href="../papers/project_emergence_theorems.pdf">Monograph</a></nav>
</div></header>
<main class="page">{body}
{nav}
<footer>Research by <b>Aleksandr Safronov</b> <em>in collaboration with AI</em> · <a href="../index.html">Project home</a></footer>
</main></body></html>
"""


def article(note, notes):
    from emergence.proof_index import sidebar
    n, title, lead = note["n"], note["title"], note["lead"]
    prev = f'<a rel="prev" href="{link(n-1)}">← № {n-1} <span>{h(notes[n-2]["title"])}</span></a>' if n > 1 else "<span></span>"
    nxt = f'<a rel="next" href="{link(n+1)}">№ {n+1} → <span>{h(notes[n]["title"])}</span></a>' if n < len(notes) else "<span></span>"
    nav = f'<nav class="turn" aria-label="Read in order">{prev}<a href="index.html#n{n}">All entries</a>{nxt}</nav>'
    evidence = "".join(f'<li><a href="{h(url)}">{h(label)}</a></li>' for label, url in note["links"])
    paragraphs = [f'<p class="{"opening" if i == 0 else "text"}">{h(p)}</p>' for i, p in enumerate(note["body"])]
    scripts = '<script src="figures.js"></script><script>openFilms();</script>' if 'class="film"' in note["figure"] else ""
    body = f"""<div class="spread">
<article>
<div class="rubric"><a href="index.html#n{n}">Notebook № {n}</a> &nbsp;·&nbsp; {note["day"].day} {note["day"]:%B %Y}</div>
<h1>{h(title)}</h1>
<p class="deck">{h(lead)}</p>
<p class="credit"><b>Aleksandr Safronov</b> <em>in collaboration with AI</em></p>
{note["figure"]}
<div class="columns">{"".join(paragraphs)}</div>
<h2>Where the evidence ends</h2>
<p>{h(note["limit"])}</p>
</article>
<aside>
<div class="rubric">Field notes &nbsp; / &nbsp; {n:03}</div>
{sidebar(n)}
<h3>{h(note["ref"])}</h3>
<ul>{evidence}</ul>
<p>Retrospective account based on the original records. The date belongs to the research session.</p>
<a href="{GH}reports/notebook/README.md">How entries are numbered ↗</a>
</aside></div>
<script src="notebook.js"></script>{scripts}"""
    return page(f"Notebook № {n} · {title}", lead, body, nav=nav, folio=f'<a class="folio-no" href="index.html#n{n}">{n}</a>')


def anchor(day):
    """Old links use day23 to day31 for December 2026. Later months carry the full date."""
    return f"day{day.day}" if (day.year, day.month) == (2026, 12) else f"day{day.isoformat()}"


def archive(notes):
    groups = defaultdict(list)
    last = date.min
    for r in notes:
        n = r["n"]
        # A study may be finished before one with a lower number. The archive keeps the numbers in order.
        last = max(last, r["day"])
        groups[last].append(f"""<li id="n{n}" data-ref="{h(r['ref'])}">
<a class="entry" href="{link(n)}"><span class="folio">№ {n}</span>
<span><strong>{h(r["title"])}</strong><span class="lead">{h(r["lead"])}</span></span>
<span aria-hidden="true" class="arrow">→</span></a></li>""")
    jumps = "".join(f'<a href="#{anchor(day)}">{day.day} {day:%b}</a>' for day in groups)
    dated = "".join(f'<section id="{anchor(day)}"><h2><span class="sec-num">{day.day}</span>{day:%B %Y}</h2><ol>{"".join(rows)}</ol></section>'
                    for day, rows in groups.items())
    body = f"""<div class="rubric">Project Emergence &nbsp; / &nbsp; The complete notebook</div>
<div class="spread"><div><h1>The research notebook</h1>
<p class="deck">Can simple bits build a space? Follow the experiments in order, from the first measurement to the latest test.</p>
<p class="credit"><b>Aleksandr Safronov</b> <em>in collaboration with AI</em></p></div>
<aside><div class="rubric">№ 1 — {len(notes)}</div>
<p>Each entry retells one research session and links to the original evidence. Some sessions include several experiments.</p>
<a href="{link(1)}">Start at № 1</a> &nbsp; · &nbsp; <a href="{link(len(notes))}">Latest entry →</a></aside></div>
<div class="tools"><nav aria-label="Jump to date">{jumps}</nav>
<label hidden id="find">Find an entry <input type="search" placeholder="Number, word or EXP code"></label></div>
<output aria-live="polite"></output>
{dated}
<script src="notebook.js"></script>"""
    return page("The research notebook", "All research entries in order, with the original measurements and reviews.", body)


def build(count, dashboard_html, out=OUT):
    notes = entries(count)
    out.mkdir(exist_ok=True, parents=True)
    # Share the actual masthead, paper, fonts, columns and type scale with the dashboard.
    styles = dashboard_html.split("<style>", 1)[1].split("/* Clickable inline glossary", 1)[0].strip()
    if "</style>" in styles or ".spread" not in styles:
        raise ValueError("Check shared magazine styles")
    (out/"notebook.css").write_text(styles + "\n" + (SOURCES/"film.css").read_text(encoding="utf-8") + (SOURCES/"notebook.css").read_text(encoding="utf-8"), encoding="utf-8")
    for name in ("notebook.js", "figures.js"):
        (out/name).write_text((SOURCES/name).read_text(encoding="utf-8"), encoding="utf-8")
    (out/"data").mkdir(exist_ok=True)
    wanted = {name for note in notes for name in re.findall(r'data-film="(.*?)"', note["figure"])} | set(HOME_FILMS)
    for old in (out/"data").glob("*.js"):
        if old.stem not in wanted:
            old.unlink()
    for name in sorted(wanted):
        (out/"data"/f"{name}.js").write_text(script(name), encoding="utf-8", newline="\n")
    (out/"index.html").write_text(archive(notes), encoding="utf-8")
    for note in notes:
        (out/link(note["n"])).write_text(article(note, notes), encoding="utf-8")
    print(f"Built {count} numbered research entries and index")
