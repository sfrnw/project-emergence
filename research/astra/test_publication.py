"""Verify the Pages viewers, embedded previews and daily report links."""
import json
import re
from pathlib import Path

import pytest
from PIL import Image, ImageSequence

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PAGES = ROOT/"docs"/"astra"


@pytest.mark.parametrize("name", ["A02", "A03", "A04"])
def test_online_viewer_and_gif(name):
    folder = HERE/name
    source = (folder/"replay.html").read_text("ascii")
    page = (PAGES/(name.lower()+".html")).read_text("ascii")
    assert page.split("<script>")[1] == source.split("<script>")[1]
    assert 'aria-current="page">'+name in page
    assert name+"/REPORT.md" in page
    for target in re.findall(r'href="(a0[234]\.html)"', page):
        assert (PAGES/target).is_file()
    data = json.loads(page.split("const data=")[1].split(";")[0])
    assert len(data[0]["reps"][0]["arms"][0]) == 15
    with Image.open(folder/"preview.gif") as gif:
        assert gif.size == (900, 510)
        assert gif.info["loop"] == 0
        assert gif.n_frames == 45
        views = set()
        for frame in ImageSequence.Iterator(gif):
            assert frame.info["duration"] >= 190
            views.add(frame.convert("RGB").crop((25, 150, 425, 440)).tobytes())
        assert len(views) == 45
    report = (folder/"REPORT.md").read_text("utf8")
    assert "](preview.gif)" in report
    assert "/astra/"+name.lower()+".html" in report


def test_a04_report_reach():
    reports = list((ROOT/"reports"/"daily").glob("20??-??-??_*.md"))
    reports.extend(HERE.glob("A*/REPORT.md"))
    reports.extend([HERE/"A04"/"TRANSFER_040.md", HERE/"README.md"])
    assert len(reports) >= 104
    for path in reports:
        text = path.read_text("utf8")
        images = re.findall(r"!\[[^\]]*\]\(([^)]+\.gif)\)", text)
        assert (HERE/"A04"/"preview.gif") in {(path.parent/x).resolve() for x in images}, path
        assert "/astra/a04.html" in text, path
