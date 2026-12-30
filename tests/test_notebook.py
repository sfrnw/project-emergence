"""Audit every numbered page, reading order, date and primary evidence link."""
from pathlib import Path
import json
import re

from emergence import build_notebook as notebook

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/notebook"
TOTAL = json.loads((ROOT / "assets/progress.json").read_text(encoding="utf-8"))["stats"]["sessions"]


def test_reading_order_and_authorship():
    home = (OUT.parent/"index.html").read_text(encoding="utf-8")
    index = (OUT/"index.html").read_text(encoding="utf-8")
    assert 'href="notebook/index.html"' in home
    assert f'href="notebook/{TOTAL:03}.html"' in home
    assert re.findall('class="entry" href="(.*?)"', index) == [notebook.link(n) for n in range(1, TOTAL+1)]
    for n in range(1, TOTAL+1):
        text = (OUT/notebook.link(n)).read_text(encoding="utf-8")
        assert f'Notebook № {n}' in text and f'href="index.html#n{n}"' in text
        assert 'name="author" content="Aleksandr Safronov"' in text
        assert "in collaboration with AI" in text
        assert re.findall('rel="prev" href="(.*?)"', text) == ([notebook.link(n-1)] if n > 1 else [])
        assert re.findall('rel="next" href="(.*?)"', text) == ([notebook.link(n+1)] if n < TOTAL else [])
        assert "Independent review" in text
        for anchor in re.findall('href="../index.html#(.*?)"', text):
            assert f'id="{anchor}"' in home


def test_notebook_reproduces_from_sources(tmp_path):
    home = (OUT.parent/"index.html").read_text(encoding="utf-8")
    notebook.build(TOTAL, home, tmp_path)
    assert sorted(p.name for p in tmp_path.iterdir()) == sorted(p.name for p in OUT.iterdir())
    for p in tmp_path.iterdir():
        assert p.read_text(encoding="utf-8") == (OUT / p.name).read_text(encoding="utf-8")
    sources = "".join(p.read_text(encoding="utf-8") for p in OUT.glob("*.html"))
    for source in (ROOT/"reports/daily").glob("*.md"):
        assert source.name in sources


def test_every_entry_shows_a_figure():
    films = OUT.parent/"films"
    used = set()
    for n in range(1, TOTAL+1):
        text = (OUT/notebook.link(n)).read_text(encoding="utf-8")
        plates = re.findall('<figure class="plate">(.*?)</figure>', text, re.S)
        assert plates, f"Entry {n} has no figure"
        for plate in plates:
            assert re.search('<h3>.+?</h3>', plate) and re.search('<figcaption>.+?<a href="http', plate, re.S)
        for name in re.findall(r'src="\.\./films/(.*?)"', text):
            data = (films/name).read_bytes()
            assert data[:4] == b"\x1a\x45\xdf\xa3", f"{name} is not a WebM file"
            used.add(name)
    assert used == {p.name for p in films.iterdir()}


def test_new_figures_match_the_archives():
    marked = (OUT/"079.html").read_text(encoding="utf-8")
    runs = json.loads((ROOT/"results/EXP-070f/summary.json").read_text(encoding="utf-8"))["runs"]
    chosen = [r for r in runs if r["eligible"]]
    own = sum(ok and i in r["marked"] for r in chosen for ok, i in zip(r["post"], r["occupants"]))
    assert marked.count('class="bit1"') == own
    assert marked.count('class="bit2"') == sum(r["count"] for r in chosen) - own
    lines = (OUT/"080.html").read_text(encoding="utf-8")
    table = json.loads((ROOT/"results/EXP-070g/summary.json").read_text(encoding="utf-8"))["rows"]
    for row in table:
        if (row["k"], row["p"], row["start"]) == (7, "4/5", 5):
            a, b = map(int, row["cdf"][-1].split("/"))
            assert f"{100*a/b:.2f}%</text>" in lines
