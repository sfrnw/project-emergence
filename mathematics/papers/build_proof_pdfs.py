"""Build publication-grade AMS/arXiv-style Computer Modern PDFs for all certified
theorems in `mathematics/proofs/*.md`, plus the collected monograph
`mathematics/papers/project_emergence_theorems.pdf` and `mathematics/papers/README.md`.

Uses Chrome Headless + KaTeX (`KaTeX_Main` Computer Modern serif + full vector math)
with JSON-protected math strings so HTML never mangles `<`, `>`, `&`, or LaTeX macros.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import html
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROOFS_DIR = ROOT / "mathematics" / "proofs"
PAPERS_DIR = ROOT / "mathematics" / "papers"
INDIV_DIR = PAPERS_DIR / "proofs"
DOCS_PAPERS_DIR = ROOT / "docs" / "papers"
GH_BLOB = "https://github.com/sfrnw/project-emergence/blob/main"

CHROME_CANDIDATES = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]

# Metadata mapping each proof file to its Stage, short paper label, Lean 4 module, and theorem count
PROOF_META: list[dict[str, str]] = [
    # Stage 1: METRIC
    {
        "file": "symmetric_binary_correlation_metric_theorem.md",
        "stage": "Stage 1 · METRIC",
        "id": "Theorem 2",
        "lean": "SymmetricBinaryMetric.lean (2)",
        "compendium": "1",
    },
    # Stage 2: SPACE
    {
        "file": "pure_edge_confluent_nogo_theorem.md",
        "stage": "Stage 2 · SPACE",
        "id": "Theorem 1",
        "lean": "PureEdgeNoGo.lean (5)",
        "compendium": "1",
    },
    {
        "file": "bits_count_squares.md",
        "stage": "Stage 2 · SPACE",
        "id": "Square-Counting Limit",
        "lean": "LocalityAndSquareBounds.lean (3)",
        "compendium": "0",
    },
    {
        "file": "bits_make_closed_surfaces.md",
        "stage": "Stage 2 · SPACE",
        "id": "Discrete Gauss–Bonnet",
        "lean": "ClosedSurfaceGaussBonnet.lean (5)",
        "compendium": "1",
    },
    {
        "file": "zero_action_sheets_or_chains.md",
        "stage": "Stage 2 · SPACE",
        "id": "Zero-Action Classification",
        "lean": "—",
        "compendium": "0",
    },
    {
        "file": "cubic_curvature_ground_states.md",
        "stage": "Stage 2 · SPACE",
        "id": "Cubic Curvature Ground States",
        "lean": "—",
        "compendium": "0",
    },
    {
        "file": "flat_sheets_need_growing_beta.md",
        "stage": "Stage 2 · SPACE",
        "id": "Fixed-Temperature Breakdown",
        "lean": "—",
        "compendium": "0",
    },
    {
        "file": "flat_torus_shape_law.md",
        "stage": "Stage 2 · SPACE",
        "id": "Flat Torus Shape Law",
        "lean": "—",
        "compendium": "0",
    },
    {
        "file": "saturation_capacity_and_dimension_obstruction.md",
        "stage": "Stage 2 · SPACE",
        "id": "Dimension Obstruction",
        "lean": "—",
        "compendium": "0",
    },
    {
        "file": "ccm_hastings_and_flat_ricci.md",
        "stage": "Stage 2 · SPACE",
        "id": "CCM Clique Instability",
        "lean": "—",
        "compendium": "0",
    },
    {
        "file": "coevolving_spin_graph_fragmentation.md",
        "stage": "Stage 2 · SPACE",
        "id": "Spin-Graph Fragmentation",
        "lean": "—",
        "compendium": "0",
    },
    {
        "file": "cn2_hypercube_fragmentation.md",
        "stage": "Stage 2 · SPACE",
        "id": "Hypercube Fragmentation",
        "lean": "—",
        "compendium": "0",
    },
    {
        "file": "cn2_ricci_flat_surface_theorem.md",
        "stage": "Stage 2 · SPACE",
        "id": "Ricci-Flat Ground States",
        "lean": "—",
        "compendium": "0",
    },
    {
        "file": "ricci_flat_quantization_and_k23_nonmanifolds.md",
        "stage": "Stage 2 · SPACE",
        "id": "Odd-(3,5)-Free Quantization",
        "lean": "—",
        "compendium": "0",
    },
    {
        "file": "unconstrained_flat_surface_fission_theorem.md",
        "stage": "Stage 2 · SPACE",
        "id": "Theorem 18",
        "lean": "—",
        "compendium": "0",
    },
    {
        "file": "dimension_free_wedge_ricci_quantization_theorem.md",
        "stage": "Stage 2 · SPACE",
        "id": "Theorem 19",
        "lean": "WedgeRicciQuantization.lean (5)",
        "compendium": "1",
    },
    {
        "file": "strictly_local_topological_conservation_theorem.md",
        "stage": "Stage 2 · SPACE",
        "id": "Theorem 20",
        "lean": "StrictlyLocalConservation.lean (6)",
        "compendium": "1",
    },
    {
        "file": "barrier_free_wedge_local_dynamics_theorem.md",
        "stage": "Stage 2 · SPACE",
        "id": "Theorem 24",
        "lean": "BipartiteMagnetizationBound.lean (2)",
        "compendium": "1",
    },
    {
        "file": "universal_magnetization_gap_pt_theorem.md",
        "stage": "Stage 2 · SPACE",
        "id": "Theorem 25",
        "lean": "MagnetizationEnergyGap.lean (7)",
        "compendium": "1",
    },
    # Stage 3: LOCALITY
    {
        "file": "all_to_all_emergent_locality_theorem.md",
        "stage": "Stage 3 · LOCALITY",
        "id": "Theorem 22",
        "lean": "LocalityAndSquareBounds.lean (5)",
        "compendium": "1",
    },
    {
        "file": "continuous_plaquette_locality_theorem.md",
        "stage": "Stage 3 · LOCALITY",
        "id": "Theorem 26",
        "lean": "ContinuousPlaquetteLocality.lean (6)",
        "compendium": "1",
    },
    # Stage 4 & 5: TIME & OBJECTS
    {
        "file": "margolus_gas_line_invariants.md",
        "stage": "Stage 4 · TIME",
        "id": "Margolus Line Invariants",
        "lean": "MargolusLineInvariants.lean (5)",
        "compendium": "1",
    },
    {
        "file": "coordinate_free_emergent_surface_reversibility_theorem.md",
        "stage": "Stage 4–5 · TIME / OBJECTS",
        "id": "Theorem 21",
        "lean": "CoordinateFreeReversibility.lean (5)",
        "compendium": "1",
    },
    # Stage 7: REALITY
    {
        "file": "discrete_einstein_hilbert_backreaction_theorem.md",
        "stage": "Stage 7 · REALITY",
        "id": "Theorem 23",
        "lean": "DiscreteEinsteinHilbert.lean (4)",
        "compendium": "1",
    },
]

AMS_CSS = """
@page {
  size: letter;
  margin: 0.90in 0.98in 0.92in 0.98in;
  @bottom-center {
    content: counter(page);
    font-family: 'KaTeX_Main', 'Latin Modern Roman', Georgia, serif;
    font-size: 9.8pt;
    color: #222;
  }
}
@page :first {
  @bottom-center {
    content: counter(page);
    font-family: 'KaTeX_Main', 'Latin Modern Roman', Georgia, serif;
    font-size: 9.8pt;
    color: #222;
  }
}
* { box-sizing: border-box; }
body {
  font-family: 'KaTeX_Main', 'Latin Modern Roman', 'Computer Modern', Georgia, serif;
  font-size: 10.4pt;
  line-height: 1.44;
  color: #121212;
  margin: 0;
  padding: 0;
  text-rendering: optimizeLegibility;
}
h1.paper-title {
  text-align: center;
  font-size: 16.5pt;
  font-weight: 700;
  line-height: 1.24;
  margin: 0 0 8pt 0;
  color: #0e1726;
}
.paper-meta {
  text-align: center;
  font-size: 10.3pt;
  color: #2b3440;
  margin-bottom: 11pt;
  line-height: 1.45;
}
.badge-strip {
  text-align: center;
  margin: 0 auto 14pt auto;
  font-size: 8.6pt;
  color: #1B445B;
}
.badge {
  display: inline-block;
  border: 0.7pt solid #1B445B;
  border-radius: 2pt;
  padding: 1.5pt 6pt;
  margin: 0 3pt 3pt 3pt;
  background: #f5f8fa;
  font-family: 'KaTeX_Main', Georgia, serif;
}
.badge-lean {
  border-color: #14532d;
  color: #14532d;
  background: #f2faf5;
}
.abstract-box {
  width: 86%;
  margin: 0 auto 16pt auto;
  font-size: 9.4pt;
  line-height: 1.42;
  text-align: justify;
  border-top: 0.5pt solid #d4d8de;
  border-bottom: 0.5pt solid #d4d8de;
  padding: 8pt 4pt;
}
.abstract-title {
  text-align: center;
  font-weight: 700;
  font-size: 9.6pt;
  margin-bottom: 4pt;
  letter-spacing: 0.02em;
}
h2 {
  font-size: 12.2pt;
  font-weight: 700;
  margin: 15pt 0 5.5pt 0;
  color: #0e1726;
  page-break-after: avoid;
  break-after: avoid;
}
h3 {
  font-size: 10.9pt;
  font-weight: 700;
  margin: 11pt 0 4pt 0;
  color: #1B445B;
  page-break-after: avoid;
  break-after: avoid;
}
h4 {
  font-size: 10.4pt;
  font-weight: 700;
  font-style: italic;
  margin: 9pt 0 3pt 0;
  page-break-after: avoid;
  break-after: avoid;
}
p {
  margin: 0 0 6.5pt 0;
  text-align: justify;
  hyphens: auto;
}
ul, ol {
  margin: 3pt 0 7pt 0;
  padding-left: 19pt;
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
  font-size: 8.6pt;
  background: #f3f4f6;
  padding: 0.5pt 2.5pt;
  border-radius: 1.5pt;
  color: #1f2937;
}
pre {
  background: #f6f7f9;
  border-left: 2pt solid #1B445B;
  padding: 6pt 9pt;
  font-size: 8.2pt;
  line-height: 1.35;
  overflow-x: auto;
  white-space: pre-wrap;
  word-break: break-word;
  margin: 7pt 0;
}
pre code { background: none; padding: 0; font-size: inherit; }
blockquote {
  margin: 7pt 0 7pt 10pt;
  padding: 3pt 0 3pt 10pt;
  border-left: 2pt solid #A34222;
  color: #2d3748;
  font-size: 9.7pt;
}
hr {
  border: none;
  border-top: 0.6pt solid #cbd5e1;
  margin: 12pt 0;
}
.math-disp {
  margin: 8pt 0;
  text-align: center;
  overflow-x: visible;
  page-break-inside: avoid;
  break-inside: avoid;
}
.math-disp .katex-display {
  margin: 0;
}
.katex { font-size: 1.01em; }
.katex-error { color: #b91c1c; font-weight: bold; }
table {
  width: 100%;
  border-collapse: collapse;
  margin: 9pt 0 11pt 0;
  font-size: 8.7pt;
  line-height: 1.32;
  page-break-inside: auto;
}
thead { display: table-header-group; }
tr { page-break-inside: avoid; break-inside: avoid; }
th {
  border-top: 1.3pt solid #111;
  border-bottom: 0.7pt solid #111;
  padding: 4.5pt 5pt;
  text-align: left;
  font-weight: 700;
  color: #0e1726;
}
td {
  padding: 3.8pt 5pt;
  border-bottom: 0.35pt solid #e2e8f0;
  vertical-align: top;
}
tbody tr:last-child td {
  border-bottom: 1.3pt solid #111;
}
.chapter-break {
  page-break-before: always;
  break-before: page;
}
.chapter-kicker {
  font-size: 8.8pt;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: #A34222;
  font-weight: 700;
  margin-bottom: 2pt;
}
.chapter-title {
  font-size: 14pt;
  font-weight: 700;
  color: #0e1726;
  margin: 0 0 6pt 0;
  padding-bottom: 4pt;
  border-bottom: 1pt solid #1B445B;
}
.provenance-bar {
  font-size: 8.5pt;
  color: #374151;
  background: #f8fafc;
  border: 0.6pt solid #cbd5e1;
  border-left: 2.5pt solid #1B445B;
  padding: 4.5pt 8pt;
  margin: 0 0 10pt 0;
}
.figure-block {
  margin: 10pt 0 12pt 0;
  text-align: center;
  page-break-inside: avoid;
  break-inside: avoid;
}
.figure-block img {
  max-width: 96%;
  max-height: 4.0in;
  border: 0.5pt solid #d1d5db;
}
.figure-caption {
  font-size: 8.7pt;
  color: #374151;
  margin-top: 4pt;
  text-align: justify;
  width: 92%;
  margin-left: auto;
  margin-right: auto;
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


def resolve_repo_url(href: str, base_rel_dir: str) -> str:
    if href.startswith(("http://", "https://", "mailto:", "#")):
        return href
    combined = Path(base_rel_dir) / href
    norm = os.path.normpath(str(combined)).replace("\\", "/")
    while norm.startswith("../"):
        norm = norm[3:]
    return f"{GH_BLOB}/{norm}"


def extract_title_and_meta(md_text: str) -> tuple[str, list[str], str]:
    """Pull leading `# Title` and consecutive `**Key**: ...` metadata lines from markdown."""
    lines = md_text.splitlines()
    title = "Untitled Proof"
    idx = 0
    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    if idx < len(lines) and lines[idx].startswith("# "):
        title = lines[idx][2:].strip()
        idx += 1
    meta_lines: list[str] = []
    while idx < len(lines):
        s = lines[idx].strip()
        if not s:
            idx += 1
            if meta_lines:
                break
            continue
        if s.startswith(("**Status", "**Date", "**Related", "**Companion", "**Linked", "**Classification", "**Epistemic", "**Research", "Status:")):
            meta_lines.append(s)
            idx += 1
        elif s == "---":
            idx += 1
            break
        else:
            break
    body = "\n".join(lines[idx:])
    return title, meta_lines, body


def md_to_html_with_math(
    md_text: str,
    math_store: list[tuple[bool, str]],
    base_rel_dir: str = "mathematics/proofs",
    heading_offset: int = 0,
) -> str:
    """Convert proof Markdown to clean AMS HTML while isolating every TeX math span into `math_store`."""
    code_blocks: list[str] = []

    def _stash_code(m: re.Match[str]) -> str:
        code_blocks.append(m.group(1))
        return f"\n@@CODEBLOCK_{len(code_blocks) - 1}@@\n"

    text = re.sub(r"```[^\n]*\n(.*?)```", _stash_code, md_text, flags=re.S)

    # Protect display math $$...$$ (both multiline and inline-style $$...$$)
    def _stash_disp(m: re.Match[str]) -> str:
        tex = m.group(1).strip()
        i = len(math_store)
        math_store.append((True, tex))
        return f"\n@@MATHDISP_{i}@@\n"

    text = re.sub(r"\$\$(.+?)\$\$", _stash_disp, text, flags=re.S)

    # Protect inline math $...$ (avoiding escaped \$ and currency)
    def _stash_inl(m: re.Match[str]) -> str:
        tex = m.group(1).strip()
        i = len(math_store)
        math_store.append((False, tex))
        return f"@@MATHINL_{i}@@"

    text = re.sub(r"(?<!\\)\$(?!\$)([^\n$]+?)(?<!\\)\$", _stash_inl, text)

    def _fmt_inline(s: str) -> str:
        # Stash inline code `...` before escaping
        inlines: list[str] = []

        def _sc(m: re.Match[str]) -> str:
            inlines.append(html.escape(m.group(1)))
            return f"@@ICODE_{len(inlines) - 1}@@"

        s = re.sub(r"`([^`]+)`", _sc, s)
        # Convert markdown links [label](url) before escaping
        links: list[str] = []

        def _sl(m: re.Match[str]) -> str:
            lbl = m.group(1)
            url = resolve_repo_url(m.group(2).strip(), base_rel_dir)
            links.append((lbl, url))
            return f"@@LINK_{len(links) - 1}@@"

        s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _sl, s)
        s = html.escape(s)

        # Bold & italic (never treat spaced multiplication `* ... *` as italics)
        s = re.sub(r"\*\*(?!\s)(.+?)(?<!\s)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"(?<!\*)\*(?!\s)([^*\n]+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", s)

        # Restore links (with recursive bold/italic/code inside label)
        for idx, (lbl, url) in enumerate(links):
            lbl_h = html.escape(lbl)
            lbl_h = re.sub(r"\*\*(?!\s)(.+?)(?<!\s)\*\*", r"<strong>\1</strong>", lbl_h)
            lbl_h = re.sub(r"(?<!\*)\*(?!\s)([^*\n]+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", lbl_h)
            for c_i, c_v in enumerate(inlines):
                lbl_h = lbl_h.replace(f"@@ICODE_{c_i}@@", f"<code>{c_v}</code>")
            s = s.replace(f"@@LINK_{idx}@@", f'<a href="{html.escape(url)}">{lbl_h}</a>')

        for idx, c_v in enumerate(inlines):
            s = s.replace(f"@@ICODE_{idx}@@", f"<code>{c_v}</code>")

        # Restore inline math spans
        s = re.sub(
            r"@@MATHINL_(\d+)@@",
            lambda m: f'<span class="math-inl" data-m="{m.group(1)}"></span>',
            s,
        )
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

        # Horizontal rule
        if stripped in ("---", "***", "___"):
            out.append("<hr>")
            i += 1
            continue

        # Code block placeholder
        m_cb = re.fullmatch(r"@@CODEBLOCK_(\d+)@@", stripped)
        if m_cb:
            code_txt = html.escape(code_blocks[int(m_cb.group(1))])
            out.append(f"<pre><code>{code_txt}</code></pre>")
            i += 1
            continue

        # Display math placeholder
        m_dm = re.fullmatch(r"@@MATHDISP_(\d+)@@", stripped)
        if m_dm:
            out.append(f'<div class="math-disp" data-m="{m_dm.group(1)}"></div>')
            i += 1
            continue

        # Headings
        m_h = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m_h:
            lvl = min(4, max(2, len(m_h.group(1)) + heading_offset))
            out.append(f"<h{lvl}>{_fmt_inline(m_h.group(2).strip())}</h{lvl}>")
            i += 1
            continue

        # Markdown table
        if "|" in stripped and i + 1 < n and re.match(r"^\s*\|?[\s:\-|]+\|[\s:\-|]*$", lines[i + 1]):
            def _split_row(r: str) -> list[str]:
                r = r.strip()
                if r.startswith("|"):
                    r = r[1:]
                if r.endswith("|"):
                    r = r[:-1]
                return [c.strip() for c in r.split("|")]

            hdr = _split_row(lines[i])
            i += 2
            body_rows: list[list[str]] = []
            while i < n and "|" in lines[i] and lines[i].strip():
                body_rows.append(_split_row(lines[i]))
                i += 1
            t_html = ["<table><thead><tr>"]
            for h_cell in hdr:
                t_html.append(f"<th>{_fmt_inline(h_cell)}</th>")
            t_html.append("</tr></thead><tbody>")
            for brow in body_rows:
                t_html.append("<tr>")
                for c_idx in range(len(hdr)):
                    cell = brow[c_idx] if c_idx < len(brow) else ""
                    t_html.append(f"<td>{_fmt_inline(cell)}</td>")
                t_html.append("</tr>")
            t_html.append("</tbody></table>")
            out.append("".join(t_html))
            continue

        # Blockquote
        if stripped.startswith(">"):
            qlines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                qlines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append(f"<blockquote>{_fmt_inline(' '.join(qlines))}</blockquote>")
            continue

        # Lists (unordered or ordered, preserving explicit start number and nested sub-items)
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
                    # Look ahead: continue list only if next non-empty line is same list type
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
                # Continuation line or indented sub-bullet belonging to previous item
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

        # Standard paragraph
        plines: list[str] = []
        while i < n:
            cur = lines[i]
            cs = cur.strip()
            if (
                not cs
                or cs in ("---", "***", "___")
                or cs.startswith(("#", ">"))
                or re.fullmatch(r"@@(MATHDISP|CODEBLOCK)_\d+@@", cs)
                or re.match(r"^\s*[-*]\s+", cur)
                or re.match(r"^\s*\d+\.\s+", cur)
                or ("|" in cs and i + 1 < n and re.match(r"^\s*\|?[\s:\-|]+\|[\s:\-|]*$", lines[i + 1]))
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
<title>{html.escape(doc_title)}</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<style>{AMS_CSS}</style>
</head>
<body>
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
    prof_dir = work_dir / f"prof_{pdf_path.stem}"
    prof_dir.mkdir(parents=True, exist_ok=True)
    file_url = "file:///" + str(html_path.resolve()).replace("\\", "/")
    cmd = [
        str(browser),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--user-data-dir={prof_dir}",
        "--virtual-time-budget=8000",
        f"--print-to-pdf={pdf_path.resolve()}",
        file_url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if res.returncode != 0 or not pdf_path.exists() or pdf_path.stat().st_size < 1000:
        raise RuntimeError(f"PDF render failed for {pdf_path.name}: rc={res.returncode}\n{res.stderr}")


def build_individual_paper_html(meta: dict[str, str]) -> tuple[str, str, str]:
    """Return (title, full_html, pdf_stem) for one proof file."""
    src_path = PROOFS_DIR / meta["file"]
    raw = src_path.read_text(encoding="utf-8")
    title, meta_lines, body = extract_title_and_meta(raw)
    math_store: list[tuple[bool, str]] = []

    title_html = md_to_html_with_math(title, math_store).replace("<p>", "").replace("</p>", "")
    lean_badge = (
        f'<span class="badge badge-lean">Lean 4.37.1 Verified: {html.escape(meta["lean"])}</span>'
        if meta["lean"] != "—"
        else '<span class="badge">Audited Prose Proof [DERIVED]</span>'
    )
    meta_block = ""
    if meta_lines:
        ml_html = "<br>".join(
            md_to_html_with_math(m, math_store).replace("<p>", "").replace("</p>", "")
            for m in meta_lines
        )
        meta_block = f'<div class="abstract-box"><div class="abstract-title">Provenance &amp; Scope</div>{ml_html}</div>'

    body_html = md_to_html_with_math(body, math_store, base_rel_dir="mathematics/proofs")
    full_body = f"""
<h1 class="paper-title">{title_html}</h1>
<div class="paper-meta">Project Emergence · {html.escape(meta["stage"])} · {html.escape(meta["id"])}<br>December 2026</div>
<div class="badge-strip">
  <span class="badge">Source: <a href="{GH_BLOB}/mathematics/proofs/{meta['file']}">{meta['file']}</a></span>
  {lean_badge}
</div>
{meta_block}
{body_html}
"""
    return title, wrap_ams_html(title, full_body, math_store), src_path.stem


def build_compendium_html() -> str:
    """Build the Collected Flagship Monograph PDF containing the Master Index (24 papers /
    26 certified theorems / 60 Lean 4 proofs) plus full typeset proofs of all 12 Lean-verified
    flagship papers and embedded real-data figures."""
    math_store: list[tuple[bool, str]] = []
    parts: list[str] = []

    parts.append("""
<h1 class="paper-title">Certified Mathematical Results of Project Emergence:<br>26 Audited Theorems and 60 Lean 4 Machine-Verified Core Proofs</h1>
<div class="paper-meta">Project Emergence Open Research Monograph · Audited Evidence Ledger: 15/28<br>December 2026 · <a href="https://github.com/sfrnw/project-emergence">github.com/sfrnw/project-emergence</a></div>
<div class="badge-strip">
  <span class="badge">26 Certified Theorems [DERIVED]</span>
  <span class="badge badge-lean">60 Pure Lean 4.37.1 Proofs (12 Modules, 0 sorry, 0 Custom Axioms)</span>
  <span class="badge">77 Independent Hostile Audits</span>
</div>
<div class="abstract-box">
  <div class="abstract-title">Abstract</div>
  This monograph collects the formally audited mathematical theorems and machine-verified Lean 4.37.1 proofs produced by Project Emergence while investigating whether geometry, spatial locality, macroscopic time asymmetry, persistent objects, and curvature-mediated gravity can arise from coordinate-free binary substrates. Every theorem is independently audited against counterexamples, finite-state exact checks, and strict scope boundaries, and 60 core algebraic, combinatorial, and dynamical results across 12 flagship modules are kernel-verified in pure Lean 4.37.1 with zero <code>sorry</code> and zero custom axioms. Standalone PDFs for all 24 proof documents are archived in <code>mathematics/papers/proofs/</code>.
</div>
""")

    # Master Theorem-to-Lean-4 Cross-Reference Table
    rows_html = []
    for m in PROOF_META:
        src = PROOFS_DIR / m["file"]
        t, _, _ = extract_title_and_meta(src.read_text(encoding="utf-8"))
        # Strip redundant leading prefixes like "Theorem 26: " or "Proposition: " for crisp table cells
        clean_t = re.sub(r"^(Theorem\s+\d+(\s*\([^)]*\))?|Proposition|Lemma)\s*:\s*", "", t)
        title_cell = md_to_html_with_math(clean_t, math_store).replace("<p>", "").replace("</p>", "")
        pdf_link = f"{GH_BLOB}/mathematics/papers/proofs/{src.stem}.pdf"
        md_link = f"{GH_BLOB}/mathematics/proofs/{m['file']}"
        lean_cell = html.escape(m["lean"])
        if m["lean"] != "—":
            mod_file = m["lean"].split(" ")[0]
            lean_cell = f'<a href="{GH_BLOB}/mathematics/lean/EmergenceProofs/{mod_file}">{lean_cell}</a>'
        rows_html.append(
            f"<tr><td><strong>{html.escape(m['id'])}</strong><br><span style='color:#4b5563;font-size:7.6pt'>{html.escape(m['stage'])}</span></td>"
            f"<td>{title_cell}</td>"
            f"<td><a href='{pdf_link}'>PDF</a> · <a href='{md_link}'>MD</a></td>"
            f"<td>{lean_cell}</td></tr>"
        )
    parts.append(
        "<h2>Master Index of Audited Proofs &amp; Lean 4 Verification</h2>"
        "<p>The table below indexes all 24 proof documents (26 certified <code>[DERIVED]</code> results) across Project Emergence's 7 stages, linking each standalone PDF paper, Markdown source, and pure Lean 4.37.1 kernel-verified module (audited by <code>mathematics/lean/CheckAxioms.lean</code>).</p>"
        "<table><thead><tr><th style='width:20%'>Result / Stage</th><th style='width:46%'>Title</th><th style='width:12%'>Paper</th><th style='width:22%'>Lean 4.37.1 Module</th></tr></thead>"
        f"<tbody>{''.join(rows_html)}</tbody></table>"
    )

    # Full chapters for all Lean-4-verified flagship papers
    flagship_figs = {
        "continuous_plaquette_locality_theorem.md": (
            ROOT / "assets" / "exp066b-locality-3of4.png",
            "Figure: Empirical confirmation of Theorem 26 in EXP-066b (H100a/b/c 3/3 PASS, 22/22 checks, 48/48 certified-optimal symmetric HiGHS MILP, promoting Stage 3 LOCALITY 2/4 -> 3/4).",
        ),
        "universal_magnetization_gap_pt_theorem.md": (
            ROOT / "assets" / "exp068-frust-hremd-space.png",
            "Figure: Empirical verification of Theorem 25 in EXP-068 (42/42 compliance with the non-bipartite magnetization gap, 14/14 exact zero-slack saturation, and first zero-target-4 zero-Wolff N = 48 flat 2D crystal).",
        ),
        "discrete_einstein_hilbert_backreaction_theorem.md": (
            ROOT / "assets" / "exp062b-pt-emergent-gravity.png",
            "Figure: Empirical verification of Theorem 23 in EXP-062b (10/10 monotonic M = 1 curvature halos, 10/10 Direction-2 geodesic captures, exact frozen-flat zero force, and 6/8 bound N = 48 dimers).",
        ),
    }

    chap_num = 0
    for m in PROOF_META:
        if m["compendium"] != "1":
            continue
        chap_num += 1
        src = PROOFS_DIR / m["file"]
        raw = src.read_text(encoding="utf-8")
        title, meta_lines, body = extract_title_and_meta(raw)
        title_h = md_to_html_with_math(title, math_store).replace("<p>", "").replace("</p>", "")
        lean_mod = m["lean"].split(" ")[0]
        prov = (
            f"<strong>Standalone PDF:</strong> <a href='{GH_BLOB}/mathematics/papers/proofs/{src.stem}.pdf'>{src.stem}.pdf</a> &nbsp;·&nbsp; "
            f"<strong>Lean 4.37.1:</strong> <a href='{GH_BLOB}/mathematics/lean/EmergenceProofs/{lean_mod}'>{html.escape(m['lean'])}</a>"
        )
        body_h = md_to_html_with_math(body, math_store, base_rel_dir="mathematics/proofs", heading_offset=1)
        fig_html = ""
        if m["file"] in flagship_figs:
            fig_path, fig_cap = flagship_figs[m["file"]]
            if fig_path.exists():
                fig_url = "file:///" + str(fig_path.resolve()).replace("\\", "/")
                fig_html = (
                    f'<div class="figure-block"><img src="{fig_url}" alt="{html.escape(fig_cap)}">'
                    f'<div class="figure-caption">{html.escape(fig_cap)}</div></div>'
                )
        parts.append(
            f'<div class="chapter-break">'
            f'<div class="chapter-kicker">Chapter {chap_num} · {html.escape(m["stage"])} · {html.escape(m["id"])}</div>'
            f'<div class="chapter-title">{title_h}</div>'
            f'<div class="provenance-bar">{prov}</div>'
            f'{body_h}{fig_html}</div>'
        )

    return wrap_ams_html(
        "Certified Mathematical Results of Project Emergence (26 Theorems & 60 Lean 4 Proofs)",
        "\n".join(parts),
        math_store,
    )


def write_papers_readme() -> None:
    lines = [
        "# Formal Proof Papers & Collected Theorem Monograph (PDF)",
        "",
        "Publication-grade AMS/arXiv-style Computer Modern PDFs compiled directly from our audited proofs in [`mathematics/proofs/`](../proofs/) and cross-referenced against our **60 pure Lean 4.37.1 kernel-verified core proofs** in [`mathematics/lean/`](../lean/).",
        "",
        "## Collected Flagship Monograph",
        "",
        "- **[`project_emergence_theorems.pdf`](project_emergence_theorems.pdf)** ([GitHub Pages copy](https://sfrnw.github.io/project-emergence/papers/project_emergence_theorems.pdf)) — Master index of all 24 audited proof documents (26 certified `[DERIVED]` theorems, 60 Lean 4.37.1 core proofs across 12 modules) plus complete typeset proofs and embedded real-data figures for all 12 Lean-verified flagship theorems.",
        "",
        "## Standalone Proof PDFs (All 24 Proof Documents)",
        "",
        "| Result | Stage | Standalone PDF | Markdown Source | Lean 4.37.1 Verification |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for m in PROOF_META:
        src = PROOFS_DIR / m["file"]
        stem = src.stem
        lean_str = m["lean"]
        if lean_str != "—":
            mod = lean_str.split(" ")[0]
            lean_str = f"[`{lean_str}`](../lean/EmergenceProofs/{mod})"
        lines.append(
            f"| **{m['id']}** | {m['stage']} | [`{stem}.pdf`](proofs/{stem}.pdf) | [`{m['file']}`](../proofs/{m['file']}) | {lean_str} |"
        )
    lines.extend([
        "",
        "## Rebuilding All PDFs",
        "",
        "```bash",
        "python mathematics/papers/build_proof_pdfs.py",
        "```",
        "",
    ])
    (PAPERS_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    browser = find_browser()
    PAPERS_DIR.mkdir(parents=True, exist_ok=True)
    INDIV_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_PAPERS_DIR.mkdir(parents=True, exist_ok=True)

    # Verify every proof file in mathematics/proofs/ is accounted for
    disk_files = sorted(p.name for p in PROOFS_DIR.glob("*.md"))
    meta_files = sorted(m["file"] for m in PROOF_META)
    assert disk_files == meta_files, f"PROOF_META mismatch!\nOn disk only: {set(disk_files)-set(meta_files)}\nIn meta only: {set(meta_files)-set(disk_files)}"

    with tempfile.TemporaryDirectory(prefix="emergence_pdfs_") as tmp:
        tmp_dir = Path(tmp)
        jobs: list[tuple[Path, Path]] = []

        for m in PROOF_META:
            _, h_txt, stem = build_individual_paper_html(m)
            h_path = tmp_dir / f"{stem}.html"
            h_path.write_text(h_txt, encoding="utf-8")
            jobs.append((h_path, INDIV_DIR / f"{stem}.pdf"))

        comp_html = build_compendium_html()
        comp_h_path = tmp_dir / "project_emergence_theorems.html"
        comp_h_path.write_text(comp_html, encoding="utf-8")
        comp_pdf = PAPERS_DIR / "project_emergence_theorems.pdf"
        jobs.append((comp_h_path, comp_pdf))

        def _run_job(pair: tuple[Path, Path]) -> tuple[str, int]:
            hp, pp = pair
            render_html_to_pdf(browser, hp, pp, tmp_dir)
            return pp.name, pp.stat().st_size

        with ThreadPoolExecutor(max_workers=4) as ex:
            results = list(ex.map(_run_job, jobs))

        shutil.copy2(comp_pdf, DOCS_PAPERS_DIR / "project_emergence_theorems.pdf")
        write_papers_readme()

    total_kb = sum(sz for _, sz in results) / 1024.0
    print(f"Built {len(results)} AMS/arXiv proof PDFs ({total_kb:.1f} KB total):")
    for name, sz in results:
        print(f"  {name:62s} {sz:8,d} bytes")


if __name__ == "__main__":
    main()
