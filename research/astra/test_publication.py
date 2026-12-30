"""Verify the Pages viewers, embedded previews and daily report links."""
import json
import re
from pathlib import Path

import pytest
from PIL import Image, ImageSequence

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PAGES = ROOT/"docs"/"transport"
VIEWERS = {"A02": ("pulse", "One bit"), "A03": ("circuits", "Circuit lengths"),
           "A04": ("split", "After the split")}


@pytest.mark.parametrize("name", ["A02", "A03", "A04"])
def test_online_viewer_and_gif(name):
    folder = HERE/name
    source = (folder/"replay.html").read_text("ascii")
    slug, title = VIEWERS[name]
    page = (PAGES/(slug+".html")).read_text("ascii")
    old = (PAGES.parent/"astra"/(name.lower()+".html")).read_text("ascii")
    assert "url=../transport/"+slug+".html" in old
    assert "ASTRA" not in page
    assert page.split("<script>")[1] == source.split("<script>")[1]
    assert 'aria-current="page">'+title in page
    assert name+"/REPORT.md" in page
    for target in re.findall(r'href="([^":]+\.html)"', page):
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
    assert "/transport/"+slug+".html" in report


def test_a04_report_reach():
    from link_daily import public_reports
    reports = public_reports()
    reports.extend(HERE.glob("A*/REPORT.md"))
    reports.extend([HERE/"A04"/"TRANSFER_040.md", HERE/"README.md"])
    assert len(reports) >= 104
    for path in reports:
        text = path.read_text("utf8")
        images = re.findall(r"!\[[^\]]*\]\(([^)]+\.gif)\)", text)
        assert (HERE/"A04"/"preview.gif") in {(path.parent/x).resolve() for x in images}, path
        assert "/transport/split.html" in text, path


def test_topic_navigation():
    home = (ROOT/"docs/index.html").read_text("utf8")
    research = HERE.parent
    for topic in ("geometry", "transport", "time"):
        assert f'id="{topic}"' in home
        assert f'/tree/main/research/{topic}' in home
        assert f'](research/{topic}/)' in (ROOT/"README.md").read_text("utf8")
    for path in [research/"README.md", *research.glob("*/README.md")]:
        text = path.read_text("utf8")
        for href in re.findall(r"\]\(([^)]+)\)", text):
            if ":" not in href:
                assert (path.parent/href.split("?")[0]).exists(), (path, href)
    for path in [ROOT/"README.md", ROOT/"START_HERE.md", ROOT/"docs/index.html",
                 *HERE.glob("A*/REPORT.md"), *PAGES.glob("*.html")]:
        text = path.read_text("utf8")
        assert not re.search(r"(?<![/\\_])\b(Astra|Neon|Opus)\b", text, re.I), path
    for slug in ("transport/split", "time/recovery"):
        assert f'href="{slug}.html"' in home
        assert (PAGES.parent/(slug+".html")).exists()


def test_report_index():
    from link_daily import DAILY, index, public_reports
    files = public_reports()
    assert set(files) == set(DAILY.glob("20??-??-??_*.md")) - set(DAILY.glob("20??-??-??_*_ru.md"))
    published = (DAILY.parent/"README.md").read_text("utf8")
    assert "_ru.md" not in published
    assert published == index(files)
    for path in files:
        assert published.count("](daily/"+path.name+")") == 1
        assert not re.search(r"^([#]+ .*?(Astra|Neon|Opus)|[*][*](Track|Branch / Worktree)[*][*])",
                             path.read_text("utf8"), re.M)
