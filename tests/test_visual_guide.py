"""Verify the 8-Plate Visual Guide PDF, PNG previews, warm-paper styling, and README links."""
from pathlib import Path
from PIL import Image
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]


def test_visual_guide_pdf_and_plates_integrity() -> None:
    pdf_repo = ROOT / "visual_guide" / "emergence_visual_guide.pdf"
    pdf_docs = ROOT / "docs" / "visual_guide" / "emergence_visual_guide.pdf"
    assert pdf_repo.is_file() and pdf_repo.stat().st_size > 50_000
    assert pdf_docs.is_file() and pdf_docs.read_bytes() == pdf_repo.read_bytes()
    guide = PdfReader(pdf_repo)
    assert len(guide.pages) == 9
    assert guide.metadata.author == "Aleksandr Safronov"
    cover = " ".join(guide.pages[0].extract_text().split())
    assert "Aleksandr Safronov" in cover and "in collaboration with AI" in cover

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for idx in range(1, 10):
        p = ROOT / "visual_guide" / "pages" / f"page-{idx}.png"
        assert p.is_file(), f"Missing visual guide plate {p}"
        assert f"visual_guide/pages/page-{idx}.png" in readme
        with Image.open(p) as im:
            rgb = im.convert("RGB")
            w, h = rgb.size
            corners = [rgb.getpixel((6, 6)), rgb.getpixel((w - 7, 6)), rgb.getpixel((6, h - 7))]
            avg_luma = sum(sum(px) / 3.0 for px in corners) / len(corners)
            assert avg_luma >= 230.0, f"Plate {idx} corner luma {avg_luma:.1f} not warm paper"
