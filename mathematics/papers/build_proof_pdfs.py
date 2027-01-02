"""Build publication-grade AMS/arXiv-style Computer Modern academic PDFs from the
clean mathematical manuscripts in `mathematics/papers/manuscripts/*.md`, plus the
collected monograph `mathematics/papers/project_emergence_theorems.pdf`.

All generated papers follow standard academic mathematics conventions (first-person
plural exposition, formal Theorem/Proposition/Proof structure, zero internal lab
process jargon such as Role 6, Session numbers, agent notes, or experiment IDs).
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parents[2]
PAPERS_DIR = ROOT / "mathematics" / "papers"
MANUSCRIPTS_DIR = PAPERS_DIR / "manuscripts"
DOCS_PAPERS_DIR = ROOT / "docs" / "papers"
GH_BLOB = "https://github.com/sfrnw/project-emergence/blob/main"
AUTHOR = "Aleksandr Safronov"
CREDIT = "in collaboration with AI"
BYLINE = f'<div class="paper-author">{AUTHOR}<br><em>{CREDIT}</em></div>'

CHROME_CANDIDATES = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]

# Strict academic-hygiene blacklist checked automatically during build and in pytest
FORBIDDEN_ACADEMIC_PATTERNS = [
    (r"\bRole\s*6\b", "Role 6"),
    (r"\bSession\s+\d+\b", "Session N"),
    (r"\bEXP-\d+", "EXP-NNN"),
    (r"\bH0\d\d[a-z]?\b|\bH10\d[a-z]?\b", "H-ID"),
    (r"\badversarial_review", "adversarial_review"),
    (r"\b(Astra|Neon|Opus)\b", "model name"),
    (r"\bthe\s+agent\b|\bAI\s+agent\b|\bsubagent\b", "agent self-reference"),
    (r"\bHostile\b|\bSkeptical\s+Reviewer\b", "internal review jargon"),
    (r"\bEvidence\s+Ledger\b|\b15/28\b|\b14/28\b", "internal scoreboard"),
    (r"\bCERTIFIED\s*\[DERIVED\]\b|\bProposed\s+Theorem\b", "internal epistemic tag"),
    (r"\bProvenance\s*&\s*Scope\b", "internal provenance box"),
]

PAPERS_SPEC: list[dict[str, str]] = [
    {
        "file": "paper_01_symmetric_binary_metric.md",
        "num": "I",
        "topic": "Information Metric",
        "lean": "SymmetricBinaryMetric.lean",
        "lean_count": "2",
    },
    {
        "file": "paper_02_pure_edge_substitution_nogo.md",
        "num": "II",
        "topic": "Graph Rewriting Obstruction",
        "lean": "PureEdgeNoGo.lean",
        "lean_count": "5",
    },
    {
        "file": "paper_03_square_counting_and_gauss_bonnet.md",
        "num": "III",
        "topic": "Discrete Gauss–Bonnet Topology",
        "lean": "ClosedSurfaceGaussBonnet.lean & LocalityAndSquareBounds.lean",
        "lean_count": "8",
    },
    {
        "file": "paper_04_margolus_line_invariants.md",
        "num": "IV",
        "topic": "Reversible Lattice Gas",
        "lean": "MargolusLineInvariants.lean",
        "lean_count": "5",
    },
    {
        "file": "paper_05_wedge_ricci_quantization.md",
        "num": "V",
        "topic": "Ollivier–Ricci Quantization",
        "lean": "WedgeRicciQuantization.lean",
        "lean_count": "5",
    },
    {
        "file": "paper_06_strictly_local_conservation.md",
        "num": "VI",
        "topic": "Strictly Local Graph Dynamics",
        "lean": "StrictlyLocalConservation.lean",
        "lean_count": "6",
    },
    {
        "file": "paper_07_coordinate_free_reversibility.md",
        "num": "VII",
        "topic": "Coordinate-Free Reversibility",
        "lean": "CoordinateFreeReversibility.lean",
        "lean_count": "5",
    },
    {
        "file": "paper_08_all_to_all_locality_separation.md",
        "num": "VIII",
        "topic": "Expander–Manifold Separation",
        "lean": "LocalityAndSquareBounds.lean",
        "lean_count": "5",
    },
    {
        "file": "paper_09_continuous_plaquette_locality.md",
        "num": "IX",
        "topic": "Continuous Plaquette Self-Wiring",
        "lean": "ContinuousPlaquetteLocality.lean",
        "lean_count": "6",
    },
    {
        "file": "paper_10_discrete_einstein_hilbert_backreaction.md",
        "num": "X",
        "topic": "Discrete Curvature Backreaction",
        "lean": "DiscreteEinsteinHilbert.lean & GHremdCancellation.lean",
        "lean_count": "10",
    },
    {
        "file": "paper_11_magnetization_energy_gap.md",
        "num": "XI",
        "topic": "Magnetization Energy Gaps",
        "lean": "BipartiteMagnetizationBound.lean & MagnetizationEnergyGap.lean",
        "lean_count": "9",
    },
    {
        "file": "paper_12_replica_exchange.md",
        "num": "XII",
        "topic": "Replica Exchange",
        "lean": "LambdaScaleHremdPumping.lean",
        "lean_count": "7",
    },
    {
        "file": "paper_13_positive_curvature_stabilization_emergent_gravity.md",
        "num": "XIII",
        "topic": "Curvature Averaging",
        "lean": "Q4PinchOffNoGo.lean",
        "lean_count": "7",
    },
    {
        "file": "paper_14_travelers_of_reversible_counting_rules.md",
        "num": "XIV",
        "date": "January 2027",
        "topic": "Travelers of Reversible Rules",
        "lean": "SecondOrderTravelers.lean, DominoRuns.lean & HistoryReversal.lean",
        "lean_count": "18",
    },
    {
        "file": "paper_15_connected_q4_handle_and_crossed_stabilization.md",
        "num": "XV",
        "date": "January 2027",
        "topic": "Connected Hypercube Handles",
        "lean": "ConnectedQ4Handle.lean",
        "lean_count": "10",
    },
    {
        "file": "paper_16_moving_links_and_fixed_cells.md",
        "num": "XVI",
        "date": "January 2027",
        "topic": "Moving Links",
        "lean": "",
        "lean_count": "0",
    },
]

LEAN_COUNT = sum(int(spec["lean_count"]) for spec in PAPERS_SPEC)
# These modules belong to the proof notes in mathematics/proofs, outside the collected papers.
PROOF_NOTE_MODULES = {"ShapeCounting", "FlatSheetLocalBarrier", "FlatSurfaceDistanceBound", "SynapticInertiaFlatBarrier", "L1RicciFunnelGap"}

AMS_CSS = """
@page {
  size: letter;
  margin: 0.92in 0.93in 0.94in 0.93in;
  @bottom-center {
    content: counter(page);
    font-family: 'KaTeX_Main', 'Latin Modern Roman', Georgia, serif;
    font-size: 10pt;
    color: #111;
  }
}
* { box-sizing: border-box; }
body {
  font-family: 'KaTeX_Main', 'Latin Modern Roman', 'Computer Modern', Georgia, serif;
  font-size: 10.6pt;
  line-height: 1.44;
  color: #111;
  margin: 0;
  /* Slanted letters lean past the end of a line. The page area would cut them off without this room. */
  padding: 0 0.07in;
  text-rendering: optimizeLegibility;
}
h1.paper-title {
  text-align: center;
  font-size: 16.8pt;
  font-weight: 700;
  line-height: 1.24;
  margin: 4pt 0 8pt 0;
  color: #111;
}
.paper-author {
  text-align: center;
  font-size: 11pt;
  color: #111;
  margin-bottom: 3pt;
  line-height: 1.28;
  break-after: avoid;
}
.paper-author em { font-size: 9.5pt; color: #444; }
.paper-date {
  text-align: center;
  font-size: 10.4pt;
  color: #333;
  margin-bottom: 14pt;
}
.abstract-box {
  width: 84%;
  margin: 0 auto 18pt auto;
  font-size: 9.5pt;
  line-height: 1.43;
  text-align: justify;
}
.abstract-title {
  text-align: center;
  font-weight: 700;
  font-size: 9.8pt;
  margin-bottom: 4pt;
}
h2 {
  font-size: 12.2pt;
  font-weight: 700;
  margin: 16pt 0 6pt 0;
  color: #111;
  page-break-after: avoid;
  break-after: avoid;
}
h3 {
  font-size: 10.9pt;
  font-weight: 700;
  margin: 12pt 0 4pt 0;
  color: #111;
  page-break-after: avoid;
  break-after: avoid;
}
p {
  margin: 0 0 7pt 0;
  text-align: justify;
  hyphens: auto;
}
p:has(code), li:has(code) { text-align: left; }
ul, ol {
  margin: 4pt 0 8pt 0;
  padding-left: 20pt;
}
li {
  margin-bottom: 3.5pt;
  text-align: justify;
}
a {
  color: #1B445B;
  text-decoration: none;
}
code {
  font-family: 'Cascadia Mono', 'Consolas', 'Courier New', monospace;
  font-size: 8.7pt;
  color: #1B445B;
}
.math-disp {
  margin: 9pt 0;
  text-align: center;
  page-break-inside: avoid;
  break-inside: avoid;
}
.math-disp .katex-display { margin: 0; }
.katex { font-size: 1.01em; }
/* End of proof. A small filled mark at the right margin cannot be mistaken for a missing character. */
.qed { float: right; margin-left: 1.2em; font-size: 0; }
.qed::after { content: ""; display: inline-block; width: 5.2pt; height: 5.2pt; background: #111; margin-top: 4.6pt; }
.hold { white-space: nowrap; }
.katex-error { color: #b91c1c; font-weight: bold; }
table {
  width: 100%;
  border-collapse: collapse;
  margin: 10pt 0 12pt 0;
  font-size: 8.9pt;
  line-height: 1.26;
}
thead { display: table-header-group; }
tr { page-break-inside: avoid; break-inside: avoid; }
th {
  border-top: 1.3pt solid #111;
  border-bottom: 0.7pt solid #111;
  padding: 4.5pt 5pt;
  text-align: left;
  font-weight: 700;
}
td {
  padding: 2.45pt 4pt;
  border-bottom: 0.35pt solid #d9dee3;
  vertical-align: top;
}
tbody tr:last-child td {
  border-bottom: 1.3pt solid #111;
}
.chapter-break {
  page-break-before: always;
  break-before: page;
}
.chapter-num {
  text-align: center;
  font-size: 9.5pt;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #A34222;
  font-weight: 700;
  margin-bottom: 3pt;
}
.chapter-title {
  text-align: center;
  font-size: 14.5pt;
  font-weight: 700;
  line-height: 1.25;
  margin: 0 0 10pt 0;
  color: #111;
}
"""


def find_browser() -> Path:
    for p in CHROME_CANDIDATES:
        if p.exists():
            return p
    found = shutil.which("chrome") or shutil.which("msedge")
    if found:
        return Path(found)
    raise FileNotFoundError("Could not locate Chrome or Edge executable for PDF rendering.")


def assert_academic_hygiene(text: str, label: str) -> None:
    for pat, desc in FORBIDDEN_ACADEMIC_PATTERNS:
        m = re.search(pat, text, flags=re.I)
        assert m is None, f"Academic hygiene violation ({desc}: {m.group(0)!r}) in {label}"


def split_manuscript(md_text: str) -> tuple[str, str, str]:
    """Extract (title, abstract_md, body_md) from a clean academic manuscript."""
    lines = md_text.splitlines()
    idx = 0
    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    assert idx < len(lines) and lines[idx].startswith("# "), "Manuscript must begin with `# Title`"
    title = lines[idx][2:].strip()
    idx += 1
    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    assert lines[idx].strip() == f"**{AUTHOR}** · *{CREDIT}*", f"Check byline in {title}"
    idx += 1
    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    abstract = ""
    if idx < len(lines) and lines[idx].strip().startswith("**Abstract.**"):
        abs_lines = [lines[idx].strip()[len("**Abstract.**"):].strip()]
        idx += 1
        while idx < len(lines) and lines[idx].strip():
            abs_lines.append(lines[idx].strip())
            idx += 1
        abstract = " ".join(abs_lines)
    assert abstract, f"Missing abstract in {title}"
    body = "\n".join(lines[idx:]).strip()
    return title, abstract, body


def md_to_html_with_math(
    md_text: str,
    math_store: list[tuple[bool, str]],
    heading_offset: int = 0,
) -> str:
    """Convert clean academic Markdown to AMS HTML with JSON-protected KaTeX math."""
    def _stash_disp(m: re.Match[str]) -> str:
        i = len(math_store)
        math_store.append((True, m.group(1).strip()))
        return f"\n@@MATHDISP_{i}@@\n"

    text = re.sub(r"\$\$(.+?)\$\$", _stash_disp, md_text, flags=re.S)

    def _stash_inl(m: re.Match[str]) -> str:
        i = len(math_store)
        math_store.append((False, m.group(1).strip()))
        return f"@@MATHINL_{i}@@"

    text = re.sub(r"(?<!\\)\$(?!\$)([^\n$]+?)(?<!\\)\$", _stash_inl, text)

    def _fmt_inline(s: str) -> str:
        inlines: list[str] = []

        def _sc(m: re.Match[str]) -> str:
            inlines.append(html.escape(m.group(1)))
            return f"@@ICODE_{len(inlines) - 1}@@"

        s = re.sub(r"`([^`]+)`", _sc, s)
        links: list[tuple[str, str]] = []

        def _sl(m: re.Match[str]) -> str:
            links.append((m.group(1), m.group(2).strip()))
            return f"@@LINK_{len(links) - 1}@@"

        s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _sl, s)
        s = html.escape(s)

        s = re.sub(r"\*\*(?!\s)(.+?)(?<!\s)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"(?<!\*)\*(?!\s)([^*\n]+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", s)

        for idx, (lbl, url) in enumerate(links):
            lbl_h = html.escape(lbl)
            s = s.replace(f"@@LINK_{idx}@@", f'<a href="{html.escape(url)}">{lbl_h}</a>')
        for idx, c_v in enumerate(inlines):
            s = s.replace(f"@@ICODE_{idx}@@", f"<code>{c_v}</code>")

        s = re.sub(
            r"@@MATHINL_(\d+)@@",
            lambda m: '<span class="qed"></span>' if math_store[int(m.group(1))][1] == r"\square"
            else f'<span class="math-inl" data-m="{m.group(1)}"></span>',
            s,
        )
        # Keep brackets and punctuation on the same line as the short formula they belong to.
        def _hold(m: re.Match[str]) -> str:
            left, span, idx, right = m.groups()
            if not (left or right) or len(math_store[int(idx)][1]) > 34:
                return m.group(0)
            return f'<span class="hold">{left}{span}{right}</span>'

        s = re.sub(r'([(\[]?)(<span class="math-inl" data-m="(\d+)"></span>)([)\].,;:?!]*)', _hold, s)
        return s

    out: list[str] = []
    lines = text.splitlines()
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue

        m_dm = re.fullmatch(r"@@MATHDISP_(\d+)@@", stripped)
        if m_dm:
            out.append(f'<div class="math-disp" data-m="{m_dm.group(1)}"></div>')
            i += 1
            continue

        m_h = re.match(r"^(#{2,4})\s+(.*)$", stripped)
        if m_h:
            lvl = min(4, max(2, len(m_h.group(1)) + heading_offset))
            out.append(f"<h{lvl}>{_fmt_inline(m_h.group(2).strip())}</h{lvl}>")
            i += 1
            continue

        m_ul = re.match(r"^(\s*)[-*]\s+(.*)$", line)
        m_ol = re.match(r"^(\s*)(\d+)\.\s+(.*)$", line)
        if m_ul or m_ol:
            tag = "ul" if m_ul else "ol"
            ol_start = int(m_ol.group(2)) if m_ol else 1
            items: list[str] = []
            while i < n:
                cur = lines[i]
                cs = cur.strip()
                if not cs:
                    j = i + 1
                    while j < n and not lines[j].strip():
                        j += 1
                    if j < n and (
                        (tag == "ul" and re.match(r"^\s*[-*]\s+", lines[j]))
                        or (tag == "ol" and re.match(r"^\s*\d+\.\s+", lines[j]))
                        or re.fullmatch(r"@@MATHDISP_\d+@@", lines[j].strip())
                    ):
                        i += 1
                        continue
                    break
                if re.fullmatch(r"@@MATHDISP_(\d+)@@", cs):
                    dm_id = re.fullmatch(r"@@MATHDISP_(\d+)@@", cs).group(1)
                    if items:
                        items[-1] += f'<div class="math-disp" data-m="{dm_id}"></div>'
                    i += 1
                    continue
                if tag == "ul":
                    mu = re.match(r"^(\s*)[-*]\s+(.*)$", cur)
                    if mu:
                        items.append(_fmt_inline(mu.group(2).strip()))
                        i += 1
                        continue
                else:
                    mo = re.match(r"^(\s*)\d+\.\s+(.*)$", cur)
                    if mo:
                        items.append(_fmt_inline(mo.group(2).strip()))
                        i += 1
                        continue
                if cur.startswith("  ") and items:
                    sub_u = re.match(r"^\s+[-*]\s+(.*)$", cur)
                    if sub_u:
                        items[-1] += f"<br>&bull;&nbsp;{_fmt_inline(sub_u.group(1).strip())}"
                    else:
                        items[-1] += " " + _fmt_inline(cs)
                    i += 1
                    continue
                break
            li_html = "".join(f"<li>{it}</li>" for it in items)
            open_tag = f'<ol start="{ol_start}">' if (tag == "ol" and ol_start != 1) else f"<{tag}>"
            out.append(f"{open_tag}{li_html}</{tag}>")
            continue

        plines: list[str] = []
        while i < n:
            cur = lines[i]
            cs = cur.strip()
            if (
                not cs
                or cs.startswith("#")
                or re.fullmatch(r"@@MATHDISP_\d+@@", cs)
                or re.match(r"^\s*[-*]\s+", cur)
                or re.match(r"^\s*\d+\.\s+", cur)
            ):
                break
            plines.append(cs)
            i += 1
        if plines:
            out.append(f"<p>{_fmt_inline(' '.join(plines))}</p>")

    return "\n".join(out)


def wrap_ams_html(doc_title: str, body_html: str, math_store: list[tuple[bool, str]]) -> str:
    math_json = json.dumps(math_store).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="author" content="{AUTHOR}">
<title>{html.escape(doc_title)}</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<style>{AMS_CSS}</style>
</head>
<body>
<div id="math-status">MATHRENDERFAILED</div>
{body_html}
<script>
const __MATH__ = {math_json};
function renderAllMath() {{
  if (typeof katex === 'undefined') return;
  document.querySelectorAll('[data-m]').forEach(el => {{
    const idx = parseInt(el.getAttribute('data-m'), 10);
    const [disp, tex] = __MATH__[idx];
    katex.render(tex, el, {{
      displayMode: disp,
      throwOnError: false,
      strict: false,
      trust: true
    }});
    if (disp) {{
      const inner = el.querySelector('.katex-display');
      if (inner && inner.scrollWidth > el.clientWidth && el.clientWidth > 0) {{
        const scale = Math.max(0.62, (el.clientWidth - 2) / inner.scrollWidth);
        inner.style.fontSize = (scale * 100).toFixed(1) + '%';
      }}
    }}
  }});
  if (!document.querySelector('.katex-error') &&
      document.querySelectorAll('[data-m] .katex').length + document.querySelectorAll('.qed').length === __MATH__.length) {{
    document.getElementById('math-status').remove();
  }}
}}
if (document.readyState === 'loading') {{
  document.addEventListener('DOMContentLoaded', renderAllMath);
}} else {{
  renderAllMath();
}}
</script>
</body>
</html>
"""


def render_html_to_pdf(browser: Path, html_path: Path, pdf_path: Path, work_dir: Path) -> None:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    raw_pdf = work_dir / f"{pdf_path.stem}.raw.pdf"
    prof_dir = work_dir / f"prof_{pdf_path.stem}"
    prof_dir.mkdir(parents=True, exist_ok=True)
    file_url = "file:///" + str(html_path.resolve()).replace("\\", "/")
    cmd = [
        str(browser),
        "--headless=new",
        "--disable-gpu",
        "--disable-extensions",
        "--no-pdf-header-footer",
        f"--user-data-dir={prof_dir}",
        "--virtual-time-budget=8000",
        f"--print-to-pdf={raw_pdf.resolve()}",
        file_url,
    ]
    # A busy computer can make one browser start fail. The checks below decide whether the file is complete.
    for _ in range(3):
        raw_pdf.unlink(missing_ok=True)
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if res.returncode == 0:
            break
    if res.returncode != 0 or not raw_pdf.exists() or raw_pdf.stat().st_size < 1000:
        raise RuntimeError(f"PDF render failed for {pdf_path.name}: rc={res.returncode}\n{res.stderr}")
    reader = PdfReader(raw_pdf)
    fonts = [font.get_object().get("/BaseFont", "") for page in reader.pages
             for font in page["/Resources"]["/Font"].get_object().values()]
    if not any("KaTeX" in font for font in fonts):
        raise RuntimeError(f"Missing math fonts in {pdf_path.name}")
    if "MATHRENDERFAILED" in reader.pages[0].extract_text():
        raise RuntimeError(f"Incomplete math rendering in {pdf_path.name}")
    writer = PdfWriter(clone_from=reader)
    writer.add_metadata({"/Author": AUTHOR, "/Subject": CREDIT})
    writer.write(pdf_path)


def build_single_paper(spec: dict[str, str]) -> tuple[str, str, str]:
    src = MANUSCRIPTS_DIR / spec["file"]
    raw = src.read_text(encoding="utf-8")
    assert_academic_hygiene(raw, spec["file"])
    title, abstract, body = split_manuscript(raw)
    math_store: list[tuple[bool, str]] = []

    title_h = md_to_html_with_math(title, math_store).replace("<p>", "").replace("</p>", "")
    abs_h = md_to_html_with_math(abstract, math_store).replace("<p>", "").replace("</p>", "")
    body_h = md_to_html_with_math(body, math_store)

    full_body = f"""
<h1 class="paper-title">{title_h}</h1>
{BYLINE}
<div class="paper-date">{spec.get("date", "December 2026")}</div>
<div class="abstract-box">
  <div class="abstract-title">Abstract</div>
  {abs_h}
</div>
{body_h}
"""
    assert_academic_hygiene(full_body, f"HTML:{spec['file']}")
    return title, wrap_ams_html(title, full_body, math_store), src.stem


def build_monograph() -> str:
    math_store: list[tuple[bool, str]] = []
    parts: list[str] = []

    parts.append(f"""
<h1 class="paper-title">Mathematical Foundations of Emergent Geometry,<br>Locality, Reversibility, and Discrete Curvature Backreaction</h1>
{BYLINE}
<div class="paper-date">January 2027</div>
<div class="abstract-box">
  <div class="abstract-title">Abstract</div>
  We collect {len(PAPERS_SPEC)} papers on metric geometry, flat surfaces, spatial locality, reversible dynamics, curvature coupling and replica exchange on finite graphs. We verify {LEAN_COUNT} algebraic and combinatorial statements in Lean 4.37.1. Each paper specifies which parts of its argument are formalized.
</div>
""")

    # Clean academic Contents & Lean 4 Verification Table
    toc_rows = []
    for spec in PAPERS_SPEC:
        src = MANUSCRIPTS_DIR / spec["file"]
        title, _, _ = split_manuscript(src.read_text(encoding="utf-8"))
        lean_cell = f"<code>{html.escape(spec['lean'])}</code> ({spec['lean_count']})" if spec["lean"] else "Proofs in prose"
        title_h = md_to_html_with_math(title, math_store).replace("<p>", "").replace("</p>", "")
        pdf_link = f"{GH_BLOB}/mathematics/papers/{src.stem}.pdf"
        toc_rows.append(
            f"<tr><td><strong>{spec['num']}</strong></td>"
            f"<td><a href='{pdf_link}'>{title_h}</a></td>"
            f"<td>{html.escape(spec['topic'])}</td>"
            f"<td>{lean_cell}</td></tr>"
        )
    parts.append(
        "<h2>Contents and Formal Verification Index</h2>"
        "<p>Each chapter is available separately in <code>mathematics/papers/</code>. Counts refer to the specific statements audited by <code>CheckAxioms.lean</code> in <code>mathematics/lean/</code>. The remaining arguments are mathematical proofs in prose.</p>"
        "<table><thead><tr><th style='width:6%'>No.</th><th style='width:48%'>Paper Title</th><th style='width:18%'>Subject</th><th style='width:28%'>Lean 4 Module (Theorems)</th></tr></thead>"
        f"<tbody>{''.join(toc_rows)}</tbody></table>"
    )

    for spec in PAPERS_SPEC:
        src = MANUSCRIPTS_DIR / spec["file"]
        raw = src.read_text(encoding="utf-8")
        title, abstract, body = split_manuscript(raw)
        title_h = md_to_html_with_math(title, math_store).replace("<p>", "").replace("</p>", "")
        abs_h = md_to_html_with_math(abstract, math_store).replace("<p>", "").replace("</p>", "")
        body_h = md_to_html_with_math(body, math_store, heading_offset=1)
        parts.append(
            f'<div class="chapter-break">'
            f'<div class="chapter-num">Paper {spec["num"]} &middot; {html.escape(spec["topic"])}</div>'
            f'<div class="chapter-title">{title_h}</div>'
            f'{BYLINE}'
            f'<div class="abstract-box"><div class="abstract-title">Abstract</div>{abs_h}</div>'
            f'{body_h}</div>'
        )

    joined = "\n".join(parts)
    assert_academic_hygiene(joined, "monograph")
    return wrap_ams_html(
        "Mathematical Foundations of Emergent Geometry, Locality, Reversibility, and Discrete Curvature Backreaction",
        joined,
        math_store,
    )


def write_papers_readme() -> None:
    lines = [
        "# Mathematical Papers & Collected Monograph (PDF)",
        "",
        f"**{AUTHOR}** · *{CREDIT}*",
        "",
        f"Mathematical papers with {LEAN_COUNT} statements formally verified in **Lean 4.37.1** ([`mathematics/lean/`](../lean/)).",
        "",
        "## Collected Monograph",
        "",
        f"- **[`project_emergence_theorems.pdf`](project_emergence_theorems.pdf)** ([GitHub Pages](https://sfrnw.github.io/project-emergence/papers/project_emergence_theorems.pdf)) — *Mathematical Foundations of Emergent Geometry, Locality, Reversibility, and Discrete Curvature Backreaction* (all {len(PAPERS_SPEC)} papers + Lean 4 verification index).",
        "",
        "## Individual Papers",
        "",
        "| No. | Title | PDF | Lean 4.37.1 Module |",
        "| :---: | :--- | :---: | :--- |",
    ]
    for spec in PAPERS_SPEC:
        src = MANUSCRIPTS_DIR / spec["file"]
        title, _, _ = split_manuscript(src.read_text(encoding="utf-8"))
        lean_cell = f"`{spec['lean']}` ({spec['lean_count']})" if spec["lean"] else "Proofs in prose"
        lines.append(
            f"| **{spec['num']}** | {title} | [`PDF`]({src.stem}.pdf) | {lean_cell} |"
        )
    lines.extend([
        "",
        "## Rebuilding",
        "",
        "```bash",
        "python mathematics/papers/build_proof_pdfs.py",
        "```",
        "",
    ])
    (PAPERS_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8")


def build_drafts() -> None:
    """Papers that await review. They stay outside the collection, its index and its counts."""
    for src in sorted((PAPERS_DIR / "drafts").glob("*.md")):
        with tempfile.TemporaryDirectory(prefix="emergence_drafts_", ignore_cleanup_errors=True) as tmp:
            page = Path(tmp) / f"{src.stem}.html"
            page.write_text(build_single_paper({"file": f"../drafts/{src.name}", "date": "Draft, January 2027"})[1], encoding="utf-8")
            render_html_to_pdf(find_browser(), page, src.with_suffix(".pdf"), Path(tmp))
        print(f"Built draft {src.stem}.pdf")


def main(only: list[str] | None = None) -> None:
    """Build every paper and the collection. With names, build the matching papers and the collection."""
    browser = find_browser()
    PAPERS_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_PAPERS_DIR.mkdir(parents=True, exist_ok=True)

    disk_files = sorted(p.name for p in MANUSCRIPTS_DIR.glob("*.md"))
    spec_files = sorted(s["file"] for s in PAPERS_SPEC)
    assert disk_files == spec_files, f"Manuscript mismatch: {set(disk_files)^set(spec_files)}"
    audit = (ROOT / "mathematics/lean/CheckAxioms.lean").read_text(encoding="utf-8")
    audited = set(re.findall(r"^#print axioms (\S+)", audit, re.M))
    in_notes = {name for name in audited if name.split(".")[1] in PROOF_NOTE_MODULES}
    assert LEAN_COUNT == len(audited - in_notes)

    with tempfile.TemporaryDirectory(prefix="emergence_papers_", ignore_cleanup_errors=True) as tmp:
        tmp_dir = Path(tmp)
        jobs: list[tuple[Path, Path]] = []

        for spec in PAPERS_SPEC:
            _, h_txt, stem = build_single_paper(spec)
            if only and not any(name in stem for name in only):
                continue
            h_path = tmp_dir / f"{stem}.html"
            h_path.write_text(h_txt, encoding="utf-8")
            jobs.append((h_path, PAPERS_DIR / f"{stem}.pdf"))

        mono_html = build_monograph()
        mono_h = tmp_dir / "project_emergence_theorems.html"
        mono_h.write_text(mono_html, encoding="utf-8")
        mono_pdf = PAPERS_DIR / "project_emergence_theorems.pdf"
        jobs.append((mono_h, mono_pdf))

        def _run(pair: tuple[Path, Path]) -> tuple[str, int]:
            hp, pp = pair
            render_html_to_pdf(browser, hp, pp, tmp_dir)
            return pp.name, pp.stat().st_size

        with ThreadPoolExecutor(max_workers=4) as ex:
            results = list(ex.map(_run, jobs))

        shutil.copy2(mono_pdf, DOCS_PAPERS_DIR / "project_emergence_theorems.pdf")
        write_papers_readme()

    total_kb = sum(sz for _, sz in results) / 1024.0
    print(f"Built {len(results)} clean academic AMS/arXiv PDFs ({total_kb:.1f} KB total):")
    for name, sz in results:
        print(f"  {name:56s} {sz:8,d} bytes")


if __name__ == "__main__":
    build_drafts() if sys.argv[1:] == ["--drafts"] else main(sys.argv[1:])
