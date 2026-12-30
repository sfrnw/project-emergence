"""Integrity and academic-hygiene tests for AMS/arXiv proof PDFs (`mathematics/papers/`)."""

from __future__ import annotations

import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
PAPERS_DIR = ROOT / "mathematics" / "papers"
MANUSCRIPTS_DIR = PAPERS_DIR / "manuscripts"
DOCS_MONOGRAPH = ROOT / "docs" / "papers" / "project_emergence_theorems.pdf"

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


def _assert_valid_pdf(path: Path, min_bytes: int = 10_000) -> None:
    assert path.exists(), f"Missing PDF: {path}"
    data = path.read_bytes()
    assert len(data) >= min_bytes, f"PDF too small ({len(data)} bytes): {path}"
    assert data.startswith(b"%PDF-"), f"Invalid PDF header in {path}"
    assert b"%%EOF" in data[-1024:], f"Truncated PDF (missing %%EOF) in {path}"
    document = PdfReader(path)
    assert document.metadata.author == "Aleksandr Safronov"
    assert document.metadata.subject == "in collaboration with AI"
    text = " ".join(" ".join(page.extract_text() for page in document.pages).split())
    assert "MATHRENDERFAILED" not in text
    count = 1 + len(list(MANUSCRIPTS_DIR.glob("paper_*.md"))) if path.name.startswith("project_") else 1
    assert text.count("Aleksandr Safronov") == count
    assert text.count("in collaboration with AI") == count
    assert "Project Emergence Collaboration" not in text
    for pattern, kind in FORBIDDEN_ACADEMIC_PATTERNS:
        assert not re.search(pattern, text, re.I), f"{kind} in {path.name}"


def test_manuscripts_strictly_academic_and_have_valid_pdfs() -> None:
    md_files = sorted(MANUSCRIPTS_DIR.glob("paper_*.md"))
    assert len(md_files) >= 13
    for md in md_files:
        txt = md.read_text(encoding="utf-8")
        assert "**Abstract.**" in txt, f"Missing Abstract in {md.name}"
        assert "**Aleksandr Safronov** · *in collaboration with AI*" in txt
        assert "## References" in txt
        for pat, desc in FORBIDDEN_ACADEMIC_PATTERNS:
            m = re.search(pat, txt, flags=re.I)
            assert m is None, f"Academic hygiene violation ({desc}: {m.group(0)!r}) in {md.name}"
        _assert_valid_pdf(PAPERS_DIR / f"{md.stem}.pdf", min_bytes=20_000)


def test_collected_monograph_pdf_and_docs_copy() -> None:
    mono = PAPERS_DIR / "project_emergence_theorems.pdf"
    _assert_valid_pdf(mono, min_bytes=250_000)
    _assert_valid_pdf(DOCS_MONOGRAPH, min_bytes=250_000)
    assert mono.read_bytes() == DOCS_MONOGRAPH.read_bytes(), "docs/papers monograph copy is out of sync"
    assert (PAPERS_DIR / "README.md").exists()
    assert not (PAPERS_DIR / "proofs").exists(), "Legacy raw proof dump directory should stay removed"


def test_no_missing_characters_and_proofs_end_with_a_filled_mark():
    """An empty box after a sentence reads as a broken character. Proofs close with a drawn mark instead."""
    import importlib.util

    from pypdf import PdfReader

    folder = Path(__file__).resolve().parents[1] / "mathematics/papers"
    for path in folder.glob("*.pdf"):
        assert all("\ufffd" not in page.extract_text() for page in PdfReader(path).pages), path.name
    spec = importlib.util.spec_from_file_location("build_proof_pdfs", folder / "build_proof_pdfs.py")
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)
    for paper in (folder / "manuscripts").glob("*.md"):
        math = []
        parts = build.split_manuscript(paper.read_text(encoding="utf-8"))
        page = "".join(build.md_to_html_with_math(part, math) for part in parts)
        marks = [tex for _, tex in math if tex == r"\square"]
        assert len(marks) == page.count('class="qed"') > 0, paper.name
        for _, tex in math:
            # The box stays legal as a subscript for the number of squares and as a graph product.
            assert tex == r"\square" or not tex.rstrip().endswith(r"\square") or tex.rstrip().endswith(r"_\square"), tex
