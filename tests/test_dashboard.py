"""The public page must build its panels, animate them, and keep all public GIFs in the warm print-magazine palette."""
import shutil
import subprocess
from pathlib import Path

from PIL import Image
import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is not installed")
def test_public_dashboard_renders_and_moves():
    done = subprocess.run(["node", str(Path(__file__).with_name("check_dashboard.cjs"))], capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr[-2000:]
    assert "smoke test passed" in done.stdout


def test_all_public_gifs_use_warm_print_magazine_paper():
    """Guard against dark-neon (#0f172a) regressions from new experiment visualizers."""
    gifs = sorted(
        list((ROOT / "assets").glob("*.gif"))
        + list((ROOT / "research" / "astra").glob("*/preview.gif"))
    )
    assert gifs, "Expected public GIF assets"
    dark = []
    for path in gifs:
        with Image.open(path) as im:
            rgb = im.convert("RGB")
            w, h = rgb.size
            # Sample corner pixels to verify warm paper background (#FAF7F0 / #F3EEE1)
            corners = [rgb.getpixel((4, 4)), rgb.getpixel((w - 5, 4)), rgb.getpixel((4, h - 5))]
            avg_luma = sum(sum(px) / 3.0 for px in corners) / len(corners)
            if avg_luma < 210.0:
                dark.append(f"{path.relative_to(ROOT)} (corner luma={avg_luma:.1f}, px={corners[0]})")
    assert not dark, "Dark-background GIFs violate the warm print-magazine standard: " + ", ".join(dark)


def test_readme_evidence_table_has_no_broken_pipe_columns():
    """Ensure no unescaped pipe characters inside cell text split README scoreboard rows."""
    import re

    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "<!-- evidence:start -->" in text and "<!-- evidence:end -->" in text
    block = text.split("<!-- evidence:start -->", 1)[1].split("<!-- evidence:end -->", 1)[0]
    rows = [ln.strip() for ln in block.splitlines() if ln.strip().startswith("|")]
    assert len(rows) == 9, f"Expected header + separator + 7 stage rows, got {len(rows)}"
    for ln in rows:
        unescaped = re.findall(r"(?<!\\)\|", ln)
        assert len(unescaped) == 5, f"Broken Markdown table row (expected 5 unescaped pipes for 4 columns): {ln}"

