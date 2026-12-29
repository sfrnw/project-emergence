"""Integrity test for publication-grade AMS/arXiv theorem proof PDFs (`mathematics/papers/`)."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROOFS_DIR = ROOT / "mathematics" / "proofs"
PAPERS_DIR = ROOT / "mathematics" / "papers"
INDIV_DIR = PAPERS_DIR / "proofs"
DOCS_MONOGRAPH = ROOT / "docs" / "papers" / "project_emergence_theorems.pdf"


def _assert_valid_pdf(path: Path, min_bytes: int = 10_000) -> None:
    assert path.exists(), f"Missing PDF: {path}"
    data = path.read_bytes()
    assert len(data) >= min_bytes, f"PDF too small ({len(data)} bytes): {path}"
    assert data.startswith(b"%PDF-"), f"Invalid PDF header in {path}"
    assert b"%%EOF" in data[-1024:], f"Truncated PDF (missing %%EOF) in {path}"


def test_all_proof_markdown_files_have_valid_standalone_pdfs() -> None:
    md_files = sorted(PROOFS_DIR.glob("*.md"))
    assert len(md_files) >= 24, f"Expected >=24 proof markdown files, found {len(md_files)}"
    for md in md_files:
        _assert_valid_pdf(INDIV_DIR / f"{md.stem}.pdf", min_bytes=20_000)


def test_collected_monograph_pdf_and_docs_copy() -> None:
    mono = PAPERS_DIR / "project_emergence_theorems.pdf"
    _assert_valid_pdf(mono, min_bytes=500_000)
    _assert_valid_pdf(DOCS_MONOGRAPH, min_bytes=500_000)
    assert mono.read_bytes() == DOCS_MONOGRAPH.read_bytes(), "docs/papers monograph copy is out of sync"
    assert (PAPERS_DIR / "README.md").exists()
