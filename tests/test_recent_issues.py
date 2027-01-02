"""Both front pages take their latest entries from the ascending notebook."""
from html import escape
import json
from pathlib import Path
import re

from emergence.build_public_dashboard import recent_issues


ROOT = Path(__file__).resolve().parents[1]


def test_latest_five_are_current_on_both_front_pages():
    def read(rel):
        return (ROOT / rel).read_text(encoding="utf-8")

    count = json.loads(read("assets/progress.json"))["stats"]["sessions"]
    expected = list(range(count, count - 5, -1))
    home = read("docs/index.html")
    readme = read("README.md")
    latest = home.split('<section class="recent"', 1)[1].split("</section>", 1)[0]
    block = readme.split("<!-- recent:start -->", 1)[1].split("<!-- recent:end -->", 1)[0].strip()
    html, markdown = recent_issues(count)
    assert html in latest and block == markdown
    for text in (latest, block):
        assert [int(n) for n in re.findall(r"notebook/(\d+)\.html", text)] == expected
        assert text.count("adversarial_review_") >= 5
    assert "Latest milestone" not in home
    assert home.index('id="latest"') < home.index('id="topics"')
    assert readme.index("<!-- recent:end -->") < readme.index("Selected stories by topic")
    records = {r["n"]: r for p in (ROOT / "reports/notebook").glob("[0-9]*.json")
               for r in json.loads(p.read_text(encoding="utf-8"))}
    for n in expected:
        note = records[n]
        assert escape(note["title"]) in latest and escape(note["lead"]) in latest
        assert note["lead"] in block
    archive = read("docs/notebook/index.html")
    assert [int(n) for n in re.findall(r'<a class="entry" href="(\d+)\.html"', archive)] == list(range(1, count + 1))
