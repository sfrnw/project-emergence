"""Draw the cards about hidden bends and about the second referee. Needs NetworkX, NumPy and Playwright with Chrome.

Usage: python assets/review_cards.py
Every number comes from an archived file. The script stops if one of them changes.
"""
import json
from pathlib import Path
import re

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RED, BLUE, TEAL, YELLOW, INK = "#D8402B", "#1F56A5", "#2F8F83", "#F3C63F", "#1B1A18"
STYLE = f"""<!doctype html><meta charset="utf-8"><style>body{{margin:0;background:#FBF9F3}} text{{fill:{INK};font:32px Georgia,serif}}
.t{{font:700 52px Georgia,serif}} .h{{font:700 32px Georgia,serif}} .v{{font:700 34px Consolas,monospace}} .w{{font:700 31px Consolas,monospace;fill:#fff}}
.k{{font:700 24px Arial;fill:{RED}}} .r{{font:700 24px Consolas,monospace;fill:#4A453D}} .f{{font:italic 31px Georgia,serif;fill:#4A453D}}</style>"""


def page(topic, corner, title, body, foot):
    return f"""{STYLE}<svg width="1200" height="675" viewBox="0 0 1200 675"><path d="M54 34h1092" stroke="{RED}" stroke-width="3"/>
<path d="M54 158h1092M54 592h1092" stroke="{INK}"/><text class="k" x="54" y="70">PROJECT EMERGENCE / {topic}</text>
<text class="r" x="1146" y="70" text-anchor="end">{corner}</text><text class="t" x="54" y="130">{title}</text>{body}<text class="f" x="54" y="640">{foot}</text></svg>"""


def average():
    """Shares of clumped, flat and bridging links behind each average curvature."""
    data = json.loads((ROOT/"reports/verification/link_shares.json").read_text(encoding="utf-8"))
    counts = {k: [v[q] for q in ("clump", "flat", "bridge")] for k, v in data.items()}
    assert counts == dict(none=[1178, 170, 452], medium=[917, 274, 609], strong=[90, 233, 1477], sheets=[0, 4600, 0])
    out = []
    for x, name, color in ((384, "Clump", RED), (540, "Flat", BLUE), (664, "Shortcut", TEAL)):
        out.append(f'<rect x="{x}" y="186" width="28" height="28" fill="{color}" stroke="{INK}" stroke-width="2"/><text x="{x+40}" y="211">{name}</text>')
    out.append('<text x="1146" y="211" text-anchor="end">Average curvature</text>')
    names = dict(none="Rule off", medium="Rule halfway", strong="Rule full", sheets="Closed sheets")
    for i, (key, name) in enumerate(names.items()):
        y, x, total = 238+84*i, 384., sum(counts[key])
        out.append(f'<text class="h" x="54" y="{y+43}">{name}</text>')
        for n, color in zip(counts[key], (RED, BLUE, TEAL)):
            wide = 600*n/total
            if n:
                out.append(f'<rect x="{x:.1f}" y="{y}" width="{wide:.1f}" height="62" fill="{color}" stroke="{INK}" stroke-width="2"/>')
                if wide > 50:
                    out.append(f'<text class="w" x="{x+wide/2:.1f}" y="{y+42}" text-anchor="middle">{100*n/total:.0f}%</text>')
            x += wide
        mean = data[key]["mean"]
        out.append(f'<text class="v" x="1146" y="{y+43}" text-anchor="end">{f"{mean:+.2f}".replace("-", "−") if mean else "0"}</text>')
    return page("LOCALITY", "LINKS IN NETWORKS OF 100 DOTS", "Flat on average is not flat", "".join(out),
                "A rule favors shortcuts. Turned up halfway, it only balances the clumps.")


def referee():
    """The network from the second referee's report, with the six links between its halves."""
    text = (ROOT/"reports/negative_results/cross_model_audit_astra_exp020_038.md").read_text(encoding="utf-8")
    code, = re.findall(r"^    (c\?\S+)$", text, re.M)
    found, real = map(int, re.search(r"heuristic returns \*\*(\d+)\*\* here\. Vertices 0 through 17 versus 18 through 35 cut \*\*(\d+)\*\*", text).groups())
    g = nx.from_graph6_bytes(code.encode())
    across = [e for e in g.edges if (e[0] < 18) != (e[1] < 18)]
    assert (found, real, len(across), len(g), g.number_of_edges()) == (8, 6, 6, 36, 72) and nx.is_connected(g)
    # Positions only help to see the links. Each half keeps its own side.
    start = {v: (-1. if v < 18 else 1., .9*np.sin(v)) for v in g}
    at = nx.kamada_kawai_layout(g, pos=start)
    p = np.array([at[v] for v in range(36)])
    axis = p[18:].mean(0)-p[:18].mean(0)
    axis /= np.hypot(*axis)
    p = np.c_[p @ axis, p @ [-axis[1], axis[0]]]
    p = (p-p.min(0))/np.ptp(p, axis=0)*[1, 330]+[0, 212]
    for half, left in ((slice(0, 18), 74), (slice(18, 36), 368)):
        x = p[half, 0]
        p[half, 0] = left+212*(x-x.min())/np.ptp(x)
    line = lambda e, color, width: f'<path d="M{p[e[0], 0]:.1f} {p[e[0], 1]:.1f}L{p[e[1], 0]:.1f} {p[e[1], 1]:.1f}" stroke="{color}" stroke-width="{width}"/>'
    out = [line(e, INK, 1.8) for e in g.edges if e not in across]
    out += [line(e, INK, 10) for e in across]+[line(e, YELLOW, 6.5) for e in across]
    out += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="{TEAL}" stroke="{INK}" stroke-width="2"/>' for x, y in p]
    out.append(f'<path d="M327 180V570" stroke="{RED}" stroke-width="4" stroke-dasharray="14 10"/>')
    out.append('<text class="h" x="650" y="214">How few cuts split it in half?</text>')
    for y, name, n, color in ((250, "Our program", found, "#CFC8B8"), (378, "True answer", real, YELLOW)):
        out.append(f'<text x="650" y="{y+28}">{name}</text>')
        out += [f'<rect x="{650+52*i}" y="{y+44}" width="40" height="40" fill="{color}" stroke="{INK}" stroke-width="2"/>' for i in range(n)]
        out.append(f'<text class="v" x="1146" y="{y+76}" text-anchor="end">{n}</text>')
    assert "a certified cut of six at a threshold of eight" in text
    out.append('<text x="650" y="538">Needed to pass the test: 8 or more</text>')
    return page("REVIEW", "36 DOTS, 72 LINKS", "A second AI found a hole in our test", "".join(out),
                "We put in an exact program first and ran the experiment after that.")


CARDS = {"ollivier-ricci-dilemma": average, "ai-vs-ai-audit": referee}

if __name__ == "__main__":
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        chrome = pw.chromium.launch(channel="chrome")
        tab = chrome.new_page(viewport=dict(width=1200, height=675))
        for name, draw in CARDS.items():
            tab.set_content(draw())
            for folder in ("assets/cards", "docs/cards"):
                tab.screenshot(path=str(ROOT/folder/f"{name}.png"))
        chrome.close()
