"""Audit every numbered page, reading order, date and primary evidence link."""
from pathlib import Path
import json
import re

from emergence import build_notebook as notebook
from emergence import film_data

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
    def files(root):
        return sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())
    assert files(tmp_path) == files(OUT)
    for name in files(tmp_path):
        assert (tmp_path/name).read_text(encoding="utf-8") == (OUT/name).read_text(encoding="utf-8"), name
    sources = "".join(p.read_text(encoding="utf-8") for p in OUT.glob("*.html"))
    for source in (ROOT/"reports/daily").glob("*.md"):
        if source.name.endswith("_ru.md"):
            assert source.name not in sources
        else:
            assert source.name in sources


def test_every_entry_shows_a_figure():
    used = set(notebook.HOME_FILMS)
    for n in range(1, TOTAL+1):
        text = (OUT/notebook.link(n)).read_text(encoding="utf-8")
        plates = re.findall('<figure class="plate">(.*?)</figure>', text, re.S)
        assert plates, f"Entry {n} has no figure"
        for plate in plates:
            assert re.search('<h3>.+?</h3>', plate) and re.search('<figcaption>.+?<a href="http', plate, re.S)
        names = re.findall('data-film="(.*?)"', text)
        assert bool(names) == ('src="figures.js"' in text)
        assert not re.search("<video|<img", text), "Figures are drawn from data, not from film files"
        used.update(names)
    assert used == {p.stem for p in (OUT/"data").iterdir()}


def test_interactive_films_repeat_the_archived_networks():
    """Decode the published figure data and compare them with the experiment files."""
    def published(name):
        text = (OUT/"data"/f"{name}.js").read_text(encoding="utf-8")
        return json.loads(text[text.index("]=")+2:].rstrip().rstrip(";"))

    def archived(folder, name):
        return json.loads((ROOT/"results"/folder/name).read_text(encoding="utf-8"))

    raw = archived("EXP-052", "pt_fusion_movie_data.json")["arms"]["pt_from_two_lobe_er"]["frames"]
    cover = published("cover")
    assert len(cover["panels"]) == 1 and len(cover["panels"][0]["f"]) == len(raw) == len(cover["labels"])
    for shown, saved in zip(cover["panels"][0]["f"], raw):
        links = {tuple(shown["l"][i:i+2]) for i in range(0, len(shown["l"]), 3)}
        assert links == {tuple(e[:2]) for e in saved["edges"]}
        assert shown["g"] == [int(v > 0) for v in saved["spin0"]]
        assert shown["l"][2::3] == [int(bool(v)) for v in saved["edge_flat"]]
    assert raw[-1]["frac_flat"] == 1 and raw[-1]["n_components"] == 1
    raw = archived("EXP-062c", "movie_trajectories.json")["coupled_2p_N36_s0"]
    for shown, saved in zip(published("exp062c-ghremd-gravity-binding")["panels"][0]["f"], raw):
        assert shown["m"] == [i for i, v in enumerate(saved["phi"]) if v]
        assert len(shown["l"]) == 3*len(saved["edges"])
    raw = archived("EXP-022", "causal_wave_3d_data.json")["graphs"]["surface_80"]["frames"]
    assert [f["h"] for f in published("exp022-3d-causal-wave")["panels"][0]["f"]] == [f["damaged"] for f in raw]
    # Layouts are for display only, but each one must belong to its network.
    for name in film_data.networks():
        for panel in published(name)["panels"] if (OUT/"data"/f"{name}.js").exists() else []:
            first = panel["f"][0]
            assert len(first["x"]) == 3*panel["n"] and max(first["l"][0::3] + first["l"][1::3]) < panel["n"]
    dense = published("exp060-all-to-all-self-wiring")["panels"][0]["f"][0]
    assert "300 drawn" in dense["s"] and len(dense["l"]) == 900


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


def test_dates_cross_the_new_year():
    from datetime import date
    from emergence.build_notebook import anchor
    assert anchor(date(2026, 12, 31)) == "day31" and anchor(date(2027, 1, 1)) == "day2027-01-01"


def test_every_film_spreads_its_dots():
    """A film without a stored layout would draw all dots in a few places."""
    import json
    from pathlib import Path
    data = Path(__file__).resolve().parents[1]/"docs/notebook/data"
    for path in sorted(data.glob("*.js")):
        text = path.read_text(encoding="utf-8")
        for panel in json.loads(text[text.index("]=")+2:].rstrip().rstrip(";"))["panels"]:
            for frame in panel["f"]:
                if "x" in frame:
                    x, n = frame["x"], panel["n"]
                    assert len(x) == 3*n, path.name
                    assert len({tuple(x[i:i+3]) for i in range(0, 3*n, 3)}) >= .9*n, (path.name, panel["title"])
