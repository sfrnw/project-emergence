"""Draw the card about thin and wide flat surfaces from the census table. Needs Playwright with Chrome.

Usage: python assets/klein_card.py
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ROWS = {m[1]: [int(q) for q in m[2].split("|")] for m in re.finditer(r"^\| (Torus|Total) \|((?: *\d+ *\|){3} *\d+) \|$", (ROOT/"research/astra/A01/REPORT.md").read_text(encoding="utf-8"), re.M)}
assert ROWS == {"Torus": [195, 320, 156, 252], "Total": [225, 446, 268, 1258]}


def bars(x, title, row):
    _, wide, middle, thin = row
    total, out = wide+middle+thin, [f'<text class="h" x="{x}" y="250">{title}</text>']
    for i, (name, v, color) in enumerate((("Wide", wide, "#1F56A5"), ("In between", middle, "#CFC8B8"), ("Thin", thin, "#D8402B"))):
        y = 290+74*i
        out.append(f'<text class="l" x="{x}" y="{y+29}">{name}</text><rect x="{x+130}" y="{y}" width="{300*v/total:.1f}" height="42" fill="{color}"/>'
                   f'<text class="v" x="{x+142+300*v/total:.1f}" y="{y+30}">{100*v/total:.0f}%</text>')
    return "".join(out)


PAGE = f"""<!doctype html><meta charset="utf-8"><style>body{{margin:0;background:#FBF9F3}} text{{fill:#1B1A18;font:22px Georgia,serif}}
.t{{font:700 44px Georgia,serif}} .h{{font:700 26px Georgia,serif}} .v{{font:700 24px Consolas,monospace}} .k{{font:700 19px Arial;fill:#D8402B}} .r{{font:700 17px Consolas,monospace;fill:#4A453D}} .f{{font:italic 21px Georgia,serif;fill:#4A453D}}</style>
<svg width="1200" height="675" viewBox="0 0 1200 675"><path d="M54 38h1092" stroke="#D8402B" stroke-width="3"/><path d="M54 176h1092M54 590h1092M600 220v320" stroke="#1B1A18"/>
<text class="k" x="54" y="72">PROJECT EMERGENCE / SPACE</text><text class="r" x="1146" y="72" text-anchor="end">EVERY FLAT SURFACE OF 480 DOTS</text>
<text class="t" x="54" y="128">A twist makes thin tubes win</text>
{bars(54, "Rings without a twist", ROWS["Torus"])}{bars(650, "All shapes, twisted ones included", ROWS["Total"])}
<text class="f" x="54" y="628">Each shape counts as often as it can be wired. Thin twisted tubes have few symmetries and so many wirings.</text></svg>"""

if __name__ == "__main__":
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        chrome = pw.chromium.launch(channel="chrome")
        tab = chrome.new_page(viewport=dict(width=1200, height=675))
        tab.set_content(PAGE)
        for folder in ("assets/cards", "docs/cards"):
            tab.screenshot(path=str(ROOT/folder/"klein-bottle-surprise.png"))
        chrome.close()
