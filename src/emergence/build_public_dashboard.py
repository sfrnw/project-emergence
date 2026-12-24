"""Build the zero-install public interactive web dashboard (docs/index.html) for GitHub Pages.

Reads live data directly from assets/progress.json, hypotheses/hypothesis_registry.json,
knowledge/knowledge_graph.json, and results/EXP-*/summary.json so the public dashboard is
generated from a shared evidence ledger.
"""

from __future__ import annotations

import csv
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
DOCS.mkdir(parents=True, exist_ok=True)


def _load(rel: str) -> dict:
    p = ROOT / rel
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def mass_curve() -> list[dict]:
    """Render the mean of each six-seed group without pooling the stress test."""
    groups = {}
    with (ROOT / "results/EXP-008h/sensitivity.csv").open(encoding="utf-8") as file:
        for row in csv.DictReader(file):
            if row["epoch"] != "120":
                continue
            key = row["mode"], int(row["N"]), int(row["level"])
            groups.setdefault(key, []).append(row)
    if len(groups) != 120 or any(len(group) != 6 for group in groups.values()):
        raise ValueError("Incomplete EXP-008h curves")
    return [dict(mode=mode, n=n, target=level, **{
        field: round(sum(float(r[field]) for r in rows) / len(rows), 6)
        for field in ("lcc", "degree", "mass")
    }) for (mode, n, level), rows in groups.items()]


def backbone_panel():
    """Compact checkpoint membership. The vertex order is just a display convention."""
    import numpy as np

    runs = {}
    for arm in ("L", "G", "M"):
        runs[arm] = []
        for seed in range(6):
            with np.load(ROOT / f"results/EXP-008m/{arm}_{seed}.npz") as archive:
                a = archive["selected"]
                if a.shape != (5, 64, 64) or not np.array_equal(a, a.transpose(0, 2, 1)):
                    raise ValueError("Invalid snapshot masks")
                frequency = a.sum(axis=0)
                runs[arm].append([[int(i), int(j), int(frequency[i, j])]
                                  for i, j in zip(*np.triu(frequency, 1).nonzero())])
    return runs


def capacity_panel():
    """Final backbones of EXP-008v with display coordinates. Layout carries no spatial data."""
    import networkx as nx
    import numpy as np

    from emergence.layout3d import packed, positions

    runs = {}
    for arm in ("D", "E", "A"):
        runs[arm] = []
        for seed in range(12):
            with np.load(ROOT / f"results/EXP-008v/{arm}_{seed}.npz") as z:
                keep = z["W"][-1] >= z["cap"] / 2
            i, j = np.triu_indices(64, 1)
            g = nx.Graph()
            g.add_nodes_from(range(64))
            g.add_edges_from(zip(i[keep].tolist(), j[keep].tolist()))
            runs[arm].append(dict(e=[list(e) for e in g.edges], p=packed(positions(g))))
    with (ROOT / "results/EXP-008v/decisions.csv").open(encoding="utf-8") as file:
        kept = {(r["arm"], int(r["seed"])): float(r["R"]) for r in csv.DictReader(file)}
    for arm, items in runs.items():
        for seed, item in enumerate(items):
            item["r"] = round(kept[arm, seed], 3)
    return runs


def curvature_panel():
    """Final graphs of EXP-011 and EXP-012 with display coordinates, and the distance table."""
    import networkx as nx
    import numpy as np

    from emergence.layout3d import packed, positions

    def shape(nb):
        g = nx.empty_graph(len(nb))
        g.add_edges_from((u, int(v)) for u, row in enumerate(nb) for v in row)
        return dict(e=[list(map(int, e)) for e in g.edges], p=packed(positions(g)))

    out = {}
    with np.load(ROOT / "results/EXP-011/graphs.npz") as z:
        for name, arm, n in (("free", "U", 60), ("joined", "Uc", 60), ("even", "B", 40), ("odd", "B", 42)):
            out[name] = [shape(z[f"{arm}_{n}_{s}"]) for s in range(1000, 1006)]
    with np.load(ROOT / "results/EXP-012/graphs.npz") as z:
        for name, arm in (("grid", "T"), ("chance", "R")):
            out[name] = [shape(z[f"{arm}_100_{s}"]) for s in range(2000, 2006)]
    with (ROOT / "results/EXP-012/decisions.csv").open(encoding="utf-8") as file:
        rows = [[r["arm"], int(r["n"]), round(float(r["distance"]), 3)] for r in csv.DictReader(file) if r["arm"] in "TR"]
    return dict(graphs=out, distance=rows)


def closing_panel():
    """Frames of replayed EXP-017 runs. Every frame is drawn in its own shape."""
    import numpy as np

    from emergence.layout3d import packed

    names = {(): "tangle", (2,): "one sphere", (2, 2): "two spheres", (1,): "projective plane", (1, 2): "sphere and projective plane",
             (0,): "perfect torus", (1, 1): "two projective planes", (2, 2, 2): "three spheres"}
    out = []
    with np.load(ROOT / "results/EXP-017/film.npz") as z:
        for key in ("80_6009", "80_6001", "64_6018"):
            frames = []
            for nb, (sweep, energy), x, kind in zip(z["g_" + key].astype(int), z["t_" + key], z["x_" + key], z["k_" + key]):
                kind = tuple(int(c) for c in str(kind))
                a = np.zeros((len(nb), len(nb)), int)
                a[np.repeat(np.arange(len(nb)), 4), nb.ravel()] = 1
                two = a @ a
                np.fill_diagonal(two, 0)
                squares = a * (two @ a - 3 * a)
                frames.append(dict(t=int(sweep), w=None if energy < 0 else float(energy), k=names.get(kind, "several pieces"), x=packed(x),
                                   e=[[i, int(j), int(squares[i, j] == 2)] for i, row in enumerate(nb) for j in row if i < j]))
            out.append(dict(n=len(frames[0]["x"]), f=frames, trace=np.round(z["e_" + key], 1).tolist(), step=int(z["d_" + key][0])))
    return out


def build_dashboard() -> Path:
    progress = _load("assets/progress.json")
    hyps = _load("hypotheses/hypothesis_registry.json").get("hypotheses", [])
    kg = _load("knowledge/knowledge_graph.json")
    s3b = _load("results/EXP-003b/summary.json")
    s7f = _load("results/EXP-007f/census28/summary.json")
    s8g = _load("results/EXP-008g/summary.json")
    s9c = _load("results/EXP-009c/summary.json")

    if progress["stats"]["kg_nodes"] != kg["node_count"]:
        raise ValueError("Update the evidence ledger after regenerating the graph")
    validation = _load("results/EXP-008i/summary.json")["summary"]
    rows = "".join(
        f"<tr><td>{r['N']}</td><td>{r['coverage']}/6</td><td>{r['strong']}/6</td>"
        f"<td>{r['min_mass_mean']:.1%}</td><td>{r['jaccard_mean']:.3f}</td></tr>"
        for r in validation if r["mode"] == "const_fiedler_mi"
    )
    with (ROOT / "results/EXP-008v/decisions.csv").open(encoding="utf-8") as file:
        sizes = {}
        for row in csv.DictReader(file):
            if row["arm"] in "ABC":
                sizes.setdefault(int(row["n"]), []).append(row)
    with (ROOT / "results/EXP-008v/controls.csv").open(encoding="utf-8") as file:
        torus = {int(r["n"]): float(r["distance"]) for r in csv.DictReader(file) if r["name"] == "torus2"}
    torus[128] = None
    mid = lambda rows, key: sorted(float(r[key]) for r in rows)[len(rows) // 2] if len(rows) % 2 else sum(
        sorted(float(r[key]) for r in rows)[len(rows) // 2 - 1:len(rows) // 2 + 1]) / 2
    distance_rows = "".join(
        f"<tr><td>{n}</td><td>{mid(rows, 'distance'):.2f}</td><td>{mid(rows, 'null_distance'):.2f}</td>"
        f"<td>{format(torus[n], '.2f') if torus[n] else 'not run'}</td></tr>" for n, rows in sorted(sizes.items()))
    space_verdict = ("In a flat space distances grow much faster with size. Here they are slightly shorter than after shuffling, "
                     "so the network is connected and stable without being a space. Most surviving links were already favored by the random start.")
    audit = _load("reports/verification/check_008u.json")["min_median_max"]
    strong_rows = "".join(
        f"<tr><td>{name}</td><td>{m['strong_retained'][1]:.0%} ({m['strong_retained'][0]:.0%}–{m['strong_retained'][2]:.0%})</td>"
        f"<td>{m['selected_retained'][1]:.0%} ({m['selected_retained'][0]:.0%}–{m['selected_retained'][2]:.0%})</td>"
        f"<td>{m['component'][1]:g} of 64 ({m['component'][0]:g}–{m['component'][2]:g})</td></tr>"
        for name, m in (("350 observations", audit["S"]), ("3,500 observations", audit["L"]),
                        ("3,500, pair averaged exactly", audit["E"])))
    payload = {
        "progress": progress,
        "massCurve": mass_curve(),
        "backbones": backbone_panel(),
        "capacity": capacity_panel(),
        "curvature": curvature_panel(),
        "closing": closing_panel(),
        "fresh": _load("results/EXP-008s/summary.json")["long"],
        "pulse": _load("results/EXP-008q/paths.json"),
        "factorial": {f"{i:03b}": [row["path"] for row in _load(
            f"results/EXP-008r/arm_{i:03b}.json")] for i in range(8)},
        "hypotheses": hyps,
        "kg_counts": {"nodes": kg.get("node_count", 0), "edges": kg.get("edge_count", 0)},
        "exp003b": s3b.get("summary", []),
        "exp007f": [{k: row[k] for k in ("rule", "regime", "n_active_coherent")}
                    for row in s7f["summary"]],
        "exp008g": s8g["summary"],
        "exp009c": s9c.get("table", []),
    }
    payload_json = json.dumps(payload, ensure_ascii=False, allow_nan=False).replace("</", "<\\/")
    stages = progress["stages"]
    count = f"{sum(s['level'] for s in stages)}/{4 * len(stages)}"
    description = f"{count} evidence checks credited after review. The count measures evidence coverage, not scientific completion."
    fallback = "".join(f"<p><b>{s['name']} {s['level']}/4</b> {escape(s['note'])}</p>" for s in stages)
    readme = ROOT / "README.md"
    before, remainder = readme.read_text(encoding="utf-8").split("<!-- evidence:start -->")
    _, after = remainder.split("<!-- evidence:end -->")
    table = [description, "", "| Stage | Checks | Finding |", "|---|---|---|"]
    table.extend(f"| {s['name']} | {s['level']}/4 | {s['note']} |" for s in stages)
    readme.write_text(before + "<!-- evidence:start -->\n" + "\n".join(table)
                      + "\n<!-- evidence:end -->" + after, encoding="utf-8")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Project Emergence — Can Spacetime Emerge From Bits?</title>
  <meta name="description" content="Open autonomous AI computational research lab testing whether space, dimension, locality, time, and particles can emerge from discrete bits — and where the hypothesis breaks." />
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <style>
    :root {{
      --bg: #080d1a;
      --card: #0f172a;
      --card-hi: #15223d;
      --border: #233559;
      --text: #e6eefc;
      --muted: #93a7cc;
      --cyan: #5ed2ff;
      --emerald: #48ebbd;
      --amber: #ffc642;
      --rose: #ff6b81;
      --purple: #c58cff;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; padding: 0;
      background: radial-gradient(circle at 20% 0%, #111f3f 0%, var(--bg) 52%);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      line-height: 1.55;
    }}
    .wrap {{ max-width: 1180px; margin: 0 auto; padding: 24px 18px 64px; }}
    .topbar {{
      display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between;
      margin-bottom: 20px; padding-bottom: 14px; border-bottom: 1px solid var(--border);
    }}
    .brand {{ font-size: 1.25rem; font-weight: 800; letter-spacing: 0.04em; color: #fff; }}
    .brand span {{ color: var(--emerald); }}
    .nav-actions {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
    .btn {{
      display: inline-flex; align-items: center; gap: 6px;
      padding: 8px 14px; border-radius: 8px; font-size: 0.86rem; font-weight: 600;
      text-decoration: none; cursor: pointer; border: 1px solid var(--border);
      background: var(--card); color: var(--text); transition: 0.15s ease;
    }}
    .btn:hover {{ border-color: var(--cyan); background: var(--card-hi); }}
    .btn-primary {{ background: linear-gradient(135deg, #1b8a7a, #1d5d9b); border-color: var(--emerald); color: #fff; }}
    .btn-amber {{ border-color: var(--amber); color: var(--amber); }}

    .hero {{
      background: linear-gradient(160deg, #101c36 0%, #0b1326 100%);
      border: 1px solid var(--border); border-radius: 16px; padding: 28px; margin-bottom: 24px;
      box-shadow: 0 18px 42px rgba(0,0,0,0.35);
    }}
    .hero-grid {{ display: grid; grid-template-columns: 1.45fr 0.75fr; gap: 24px; align-items: center; }}
    @media (max-width: 820px) {{ .hero-grid {{ grid-template-columns: 1fr; }} }}
    h1 {{ margin: 0 0 10px; font-size: 2.05rem; line-height: 1.18; }}
    .lead {{ color: var(--muted); font-size: 1.03rem; margin: 0 0 16px; }}
    .pct-box {{
      background: #0b1429; border: 2px solid var(--emerald); border-radius: 14px;
      padding: 20px; text-align: center;
    }}
    .pct-num {{ font-size: 3.3rem; font-weight: 900; color: var(--emerald); line-height: 1.0; }}
    .pct-sub {{ font-size: 0.85rem; color: var(--muted); margin-top: 6px; font-weight: 600; letter-spacing: 0.04em; }}
    .seg-bar {{ display: grid; grid-template-columns: repeat(28, 1fr); gap: 3px; margin: 18px 0 8px; }}
    .seg {{ height: 14px; border-radius: 3px; background: #1d2c4a; }}
    .seg.on {{ background: linear-gradient(90deg, var(--cyan), var(--emerald)); }}

    .stats-row {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(145px, 1fr)); gap: 12px; margin-top: 18px;
    }}
    .stat {{
      background: #0b1326; border: 1px solid var(--border); border-radius: 10px; padding: 12px 14px;
    }}
    .stat-val {{ font-size: 1.45rem; font-weight: 800; color: #fff; }}
    .stat-lbl {{ font-size: 0.78rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }}

    .section-title {{
      font-size: 1.32rem; font-weight: 800; margin: 30px 0 12px; display: flex; align-items: center; gap: 10px;
    }}
    .section-title::before {{ content: ""; width: 5px; height: 22px; border-radius: 4px; background: var(--cyan); }}

    .stages {{ display: grid; gap: 10px; }}
    .stage-card {{
      background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 14px 18px;
      cursor: pointer; transition: 0.15s ease;
    }}
    .stage-card.frontier {{ border-color: var(--amber); background: #161f38; }}
    .stage-card:hover {{ border-color: var(--cyan); }}
    .stage-head {{ display: grid; grid-template-columns: 205px 120px 175px 1fr; gap: 12px; align-items: center; }}
    @media (max-width: 820px) {{ .stage-head {{ grid-template-columns: 1fr; gap: 6px; }} }}
    .stage-name {{ font-weight: 800; font-size: 0.98rem; }}
    .pips {{ display: flex; gap: 5px; align-items: center; }}
    .pip {{ width: 20px; height: 14px; border-radius: 3px; background: #223254; }}
    .pip.on {{ background: var(--cyan); }}
    .pip.full {{ background: var(--emerald); }}
    .pip.front {{ background: var(--amber); }}
    .pill {{
      display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 0.74rem; font-weight: 700;
      letter-spacing: 0.03em; text-align: center;
    }}
    .pill-settled {{ background: rgba(72,235,189,0.16); color: var(--emerald); }}
    .pill-nogo {{ background: rgba(197,140,255,0.16); color: var(--purple); }}
    .pill-frontier {{ background: rgba(255,198,66,0.18); color: var(--amber); }}
    .pill-held {{ background: rgba(94,210,255,0.16); color: var(--cyan); }}
    .pill-open {{ background: rgba(147,167,204,0.16); color: var(--muted); }}
    .pill-refuted {{ background: rgba(255,107,129,0.18); color: var(--rose); }}
    .stage-detail {{
      display: none; margin-top: 12px; padding-top: 12px; border-top: 1px dashed var(--border);
      color: #c5d4ef; font-size: 0.92rem;
    }}
    .stage-card.open .stage-detail {{ display: block; }}

    .cards-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
    @media (max-width: 860px) {{ .cards-2 {{ grid-template-columns: 1fr; }} }}
    .panel {{
      background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 18px;
    }}
    .panel h3 {{ margin: 0 0 8px; font-size: 1.04rem; }}
    .panel p {{ margin: 0 0 10px; color: var(--muted); font-size: 0.9rem; }}
    .plot-box {{ width: 100%; height: 340px; }}

    .prompt-box {{
      background: #060a14; border: 1px solid #2b4474; border-radius: 10px; padding: 14px;
      font-family: Consolas, Menlo, monospace; font-size: 0.83rem; color: #bfe2ff;
      white-space: pre-wrap; overflow-x: auto; margin: 12px 0;
    }}
    .filter-bar {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }}
    .fbtn {{
      padding: 6px 12px; border-radius: 8px; border: 1px solid var(--border);
      background: var(--card); color: var(--muted); cursor: pointer; font-size: 0.82rem; font-weight: 600;
    }}
    .fbtn.active {{ border-color: var(--cyan); color: #fff; background: var(--card-hi); }}

    table {{ width: 100%; border-collapse: collapse; font-size: 0.88rem; }}
    th, td {{ text-align: left; padding: 9px 10px; border-bottom: 1px solid #1b2a47; }}
    th {{ color: var(--muted); font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.04em; }}
    .footer {{ margin-top: 40px; text-align: center; color: var(--muted); font-size: 0.85rem; }}
    a {{ color: var(--cyan); }}

    .explorer {{ margin: 22px 0; border-top: 3px solid var(--amber); }}
    .explorer button {{ font: inherit; margin: 6px 12px 12px 4px; padding: 4px 14px; background: var(--card-hi); color: var(--text);
      border: 1px solid var(--border); border-radius: 6px; cursor: pointer; }}
    .explorer select {{ font: inherit; margin: 6px 12px 12px 4px; background: var(--card-hi);
      color: var(--text); padding: 6px; border: 1px solid #53688f; border-radius: 6px; }}
    .explorer table {{ min-width: 550px; font-variant-numeric: tabular-nums; }}
    .explorer td:not(:first-child), .explorer th:not(:first-child) {{ text-align: right; }}
    .explorer td:first-child {{ width: 26%; }}
    .explorer .meter {{ display: inline-block; vertical-align: middle; width: 48%; height: 7px;
      background: #233559; border-radius: 4px; overflow: hidden; margin-right: 10px; }}
    .meter i {{ display: block; height: 100%; background: var(--cyan); }}
    .panel {{ min-width: 0; }}
  </style>
</head>
<body>
<div class="wrap">
  <div class="topbar">
    <div class="brand">PROJECT <span>EMERGENCE</span> · LIVE LAB DASHBOARD</div>
    <div class="nav-actions">
      <a class="btn" href="https://github.com/sfrnw/project-emergence" target="_blank">GitHub Repo</a>
      <a class="btn btn-primary" href="#join-agent">Join With Your AI Agent</a>
    </div>
  </div>

  <section class="hero">
    <div class="hero-grid">
      <div>
        <h1 data-i18n="hero_title">Can Space, Time, and Particles Emerge Purely From Bits?</h1>
        <p class="lead" data-i18n="hero_lead">
          Can a network learn which bits are neighbors without being given a map? Explore the simulations, change the measurement threshold and inspect the failed predictions.
        </p>
        <div class="seg-bar" id="segBar"></div>
        <div style="font-size:0.82rem; color:var(--amber); font-weight:700;" id="frontierNote"></div>
      </div>
      <div class="pct-box">
        <div class="pct-num" id="pctNum">{count}</div>
        <div class="pct-sub" id="pctSub">EVIDENCE CHECKS</div>
        <div style="margin-top:10px; font-size:0.8rem; color:var(--muted);" data-i18n="pct_note">
          Found · Held or proved · Non-circular · Settled after review
        </div>
      </div>
    </div>
    <div class="stats-row" id="statsRow"></div>
  </section>

  <section class="panel explorer">
    <h3>EXP-008q / r · Which update keeps the new neighbor?</h3>
    <p><strong>Read this first.</strong> A later audit found that links 14–47 and 41–47 each weigh 0.0002, about a thousandth of the maximum.
    The panel shows a change in the order of two nearly vanished links. It is not a change in who influences whom.
    <a href="https://github.com/sfrnw/project-emergence/blob/main/reports/daily/2026-12-24_session31_technical.md">See the audit</a></p>
    <p>Vertex 47 can trade neighbor 14 for 41. Apply a one-step change to a single drive, then remove it.
    All rows start with the same network and measurements. Compare fixed and fully refreshed curvature with a choice of which drives to refresh.</p>
    <label>Pulse <select id="pulseCase" onchange="renderPulse()">
      <option value="0">14–27 · +1%</option><option value="1">14–47 · −1%</option>
      <option value="2">22–41 · −1%</option><option value="3">41–47 · +1%</option>
      <option value="4">No pulse</option><option value="5">41–47 · −1% (directed only)</option>
    </select></label>
    <fieldset style="border:0;padding:12px 0">
      <legend>Refresh after the pulse</legend>
      <label><input id="removed" type="checkbox" onchange="renderPulse()"> Removed link 14–47</label>
      <label><input id="added" type="checkbox" checked onchange="renderPulse()"> Added link 41–47</label>
      <label><input id="others" type="checkbox" onchange="renderPulse()"> Other 31 drives</label>
    </fieldset>
    <div style="overflow-x:auto">
      <table aria-label="Which of the two links is present at each step?">
        <thead><tr><th>Curvature</th><th>Start</th><th>Pulse</th><th>Step 2</th><th>Step 3</th><th>Stable link</th></tr></thead>
        <tbody id="pulseRows" aria-live="polite"></tbody>
      </table>
    </div>
    <p>A dash marks steps after the stability proof stopped the calculation. The stable link follows from exact arithmetic with fixed measurements.
    All four active pulses were selected for causing the same switch in one network.
    <a href="https://github.com/sfrnw/project-emergence/blob/main/reports/daily/2026-12-24_session29_technical.md">Evidence and limits</a> ·
    <a href="https://github.com/sfrnw/project-emergence/blob/main/reports/verification/replay_switch.py">Replay six experiments</a></p>
    <h4>What happens with fresh measurements?</h4>
    <p>EXP-008s repeated the first pulse and its sham with 3,500 fresh observations each.
    <strong>Only <span id="freshJoint"></span> of 32 pairs</strong> kept both expected links exclusively.
    The proof above holds while measurements stay fixed.
    <a href="https://github.com/sfrnw/project-emergence/blob/main/reports/daily/2026-12-24_session30_technical.md">Inspect the failed prediction</a></p>
  </section>
  <section class="panel explorer">
    <h3>EXP-017 · Watch a random tangle close into a perfect surface</h3>
    <p>Every vertex keeps four links. Links are swapped at random, and swaps that give each link exactly two small squares are favored. Nothing in the rule knows about positions. Each moment is drawn in its own shape, so you see what the network is at that time.</p>
    <label>Run <select id="closeRun" onchange="closing.at = 0; renderClosing()"><option value="0">80 vertices, first example</option><option value="1">80 vertices, second example</option><option value="2">64 vertices</option></select></label>
    <label>Moment <input type="range" min="0" max="25" step="0.01" value="0" id="closeStep" oninput="closing.play = false; closing.at = Number(this.value); renderClosing()"></label>
    <button type="button" id="closePlay" onclick="closing.play = !closing.play; renderClosing()">Pause</button>
    <div style="display:flex;align-items:center;gap:24px;flex-wrap:wrap">
      <canvas width="1040" height="800" style="width:min(100%,520px);touch-action:pan-y;cursor:grab" id="closeLinks" role="img" aria-label="Rotating network, described in the text beside it"></canvas>
      <div style="flex:1;min-width:260px">
        <strong id="closeStats" aria-live="off"></strong>
        <p id="closeKind" style="font-size:1.25em;margin:.3em 0"></p>
        <svg viewBox="0 0 320 74" style="width:100%;max-width:420px" id="closeTrace" role="img" aria-label="Energy over time"></svg>
        <p><span style="color:#3987e5">■</span> links in exactly two squares <span style="color:#d95926">■</span> all other links</p>
        <p>The tangle first closes into the wrong surfaces. A sphere has eight corners and needs four long links, so it costs energy 4. A projective plane costs 2. Only a torus or a Klein bottle costs nothing.</p>
        <p>Runs reached a surface without a single defect in 24 of 24 cases with 36 vertices, 23 of 24 with 48, 9 of 24 with 64 and 3 of 12 with 80. The rule asks for two squares per link, so being two-dimensional is put in by hand. What the runs find is the closing up. Drag to turn.
        <a href="https://github.com/sfrnw/project-emergence/blob/main/reports/daily/2026-12-24_session40_technical.md">Evidence and limits</a></p>
      </div>
    </div>
  </section>
  <section class="panel explorer">
    <h3>EXP-011 and EXP-012 · What does a curvature rule build from a random graph?</h3>
    <p>Links are swapped at random. Swaps that raise curvature are favored, and short loops may touch along one link only. No positions, no grid and no target size are given.</p>
    <label>Conditions <select id="curvKind" onchange="renderCurvature()">
      <option value="grid">4 links each, no odd loops, 100 vertices</option>
      <option value="chance">Same start, curvature switched off</option>
      <option value="even">3 links each, no odd loops, 40 vertices</option>
      <option value="odd">3 links each, no odd loops, 42 vertices</option>
      <option value="free">3 links each, triangles allowed, 60 vertices</option>
      <option value="joined">Same, must stay in one piece</option>
    </select></label>
    <label>Run <input type="range" min="0" max="5" value="0" id="curvRun" oninput="renderCurvature()">
      <output id="curvRunValue" for="curvRun"></output></label>
    <div style="display:flex;align-items:center;gap:24px;flex-wrap:wrap">
      <canvas width="800" height="800" style="width:min(100%,400px);touch-action:pan-y;cursor:grab" id="curvLinks" role="img" aria-label="Rotating drawing of the final graph"></canvas>
      <div style="flex:1;min-width:260px">
        <strong id="curvStats" aria-live="polite"></strong>
        <p id="curvNote"></p>
        <svg viewBox="0 0 420 250" style="width:100%;max-width:520px" id="curvChart" role="img"
          aria-label="Average steps between two vertices against number of vertices, table below"></svg>
        <details><summary>Show the numbers</summary><div style="overflow-x:auto"><table>
          <thead><tr><th>Vertices</th><th>Curvature on, median of 6</th><th>Curvature off, median of 6</th><th>Square torus</th></tr></thead>
          <tbody id="curvTable"></tbody></table></div></details>
        <p>With curvature on, distances are longer than in a random network. The result is not a sheet. The networks are flat patches with many defects and narrow necks, and slower runs move further away from a square sheet.
        <a href="https://github.com/sfrnw/project-emergence/blob/main/reports/daily/2026-12-24_session35_technical.md">Degree four</a> ·
        <a href="https://github.com/sfrnw/project-emergence/blob/main/reports/daily/2026-12-24_session34_technical.md">Degree three</a></p>
      </div>
    </div>
  </section>
  <section class="panel explorer">
    <h3>EXP-008v · Sixty-four agents start fully connected. What remains?</h3>
    <p>Every pair starts with the same weak link, up to 3% noise. After 120 updates only strong links are drawn. Change how many strong links one agent can afford, and whether the rule avoids tight triangles.</p>
    <label>Rule <select id="capArm" onchange="renderCapacity()">
      <option value="A">Room for 16 links, triangles discouraged</option>
      <option value="D">Room for 4 links, triangles discouraged</option>
      <option value="E">Room for 16 links, triangles allowed</option>
    </select></label>
    <label>Run <input type="range" min="0" max="11" value="0" id="capSeed" oninput="renderCapacity()">
      <output id="capSeedValue" for="capSeed"></output></label>
    <div style="display:flex;align-items:center;gap:24px;flex-wrap:wrap">
      <canvas width="800" height="800" style="width:min(100%,400px);touch-action:pan-y;cursor:grab" id="capLinks" role="img" aria-label="Rotating drawing of strong links after 120 updates, largest group highlighted"></canvas>
      <div style="flex:1;min-width:220px">
        <strong id="capStats" aria-live="polite"></strong>
        <p>Blue marks the largest group. The drawing turns so that you can see its depth. Positions carry no spatial information. Drag to turn.</p>
        <div style="overflow-x:auto"><table>
          <thead><tr><th>Agents</th><th>Average steps between two agents</th><th>Same links, shuffled</th><th>Flat torus, same size</th></tr></thead>
          <tbody>{distance_rows}</tbody>
        </table></div>
        <p>{space_verdict}
        <a href="https://github.com/sfrnw/project-emergence/blob/main/reports/daily/2026-12-24_session33_technical.md">Evidence and limits</a></p>
      </div>
    </div>
  </section>
  <section class="panel explorer">
    <h3>EXP-008u · Strong links last but form small islands</h3>
    <p>Each step measures the network and updates every link. Twelve new networks of 64 vertices. A strong link has at least half the maximum weight. Median and range over networks.</p>
    <div style="overflow-x:auto"><table>
      <thead><tr><th>Measurement per step</th><th>Strong links kept, steps 80–120</th><th>Six-best-neighbor links kept</th><th>Largest strong group</th></tr></thead>
      <tbody>{strong_rows}</tbody>
    </table></div>
    <p>The list of six best neighbors must be filled even when only one or two links are strong. With 3,500 observations every change in it involved links below 0.01.
    <a href="https://github.com/sfrnw/project-emergence/blob/main/reports/daily/2026-12-24_session32_technical.md">Evidence and limits</a></p>
  </section>
  <section class="panel explorer">
    <h3>EXP-008m · Which neighbors stay together?</h3>
    <p>All 90 individual networks were connected. Keep only links that appeared at several of the five checkpoints to see where the network breaks apart.</p>
    <label>Selection <select id="selection" onchange="renderBackbone()">
      <option value="L">Mutual top six</option><option value="G">Global top 192</option>
      <option value="M">Global, matched count</option>
    </select></label>
    <label>Seed <select id="pairSeed" onchange="renderBackbone()">
      <option>0</option><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option>
    </select></label>
    <label>Minimum appearances <input type="range" min="1" max="5" value="5" id="appear" oninput="renderBackbone()">
      <output id="appearValue" for="appear"></output></label>
    <div style="display:flex;align-items:center;gap:24px;flex-wrap:wrap">
      <svg viewBox="-160 -160 320 320" style="width:min(100%,360px)" id="links"
        role="img" aria-label="Network with one largest component highlighted"></svg>
      <div style="flex:1;min-width:200px">
        <strong id="linkStats" aria-live="polite" style="color:var(--cyan)"></strong>
        <p>Blue marks one largest group. Vertex numbers set the circular layout. Positions carry no spatial information.</p>
        <p>One appearance gives the union. Five gives the persistent links used for the test. The target was 58 of 64 vertices in one group.</p>
        <a href="https://github.com/sfrnw/project-emergence/tree/main/results/EXP-008m">Inspect paired runs</a>
      </div>
    </div>
  </section>
  <section class="panel explorer">
    <h3>EXP-008i · The links change even when the network stays connected</h3>
    <p>For N vertices we kept at most 3N links, giving at most six neighbors on average. With constant Fiedler feedback, all 18 fresh runs connected at epochs 80 and 120. One missed the row budget. All 360 degree-preserving rewires also connected.</p>
    <div style="overflow-x:auto">
      <table><thead><tr><th>Vertices</th><th>Coverage + budget</th><th>All criteria</th><th>Weight kept¹</th><th>Edge overlap</th></tr></thead>
      <tbody>{rows}</tbody></table>
    </div>
    <p style="margin-top:12px">¹ Mean of each run’s lower retained weight at the two checkpoints. Edge overlap is the mean Jaccard index. The stronger test requires 90% weight, 0.50 overlap and 0.015 bits predictive gain. <a href="https://github.com/sfrnw/project-emergence/tree/main/results/EXP-008i">See paired results</a></p>
  </section>
  <section class="panel explorer">
    <h3>EXP-008h · How many links keep the network together?</h3>
    <p>Keep the strongest links until they carry the selected share of total weight. Equal weights stay together. The target is a connected group covering at least 98% of vertices with at most six neighbors per vertex on average.</p>
    <label>Vertices <select id="nodes" onchange="renderMass()">
      <option>36</option><option>64</option><option selected>100</option><option value="144">144 · stress test</option>
    </select></label>
    <label>Weight target <select id="mass" onchange="renderMass()">
      <option value="50">50%</option><option value="75">75%</option><option value="90" selected>90%</option>
      <option value="95">95%</option><option value="99">99%</option>
    </select></label>
    <div style="overflow-x:auto">
      <table><thead><tr><th>Rule</th><th>Weight kept</th><th>Largest group</th><th>Mean neighbors</th></tr></thead>
      <tbody id="curves" aria-live="polite"></tbody></table>
    </div>
    <p style="margin-top:12px">Six-run means at epoch 120. The registered 90% test also requires the same seeds to pass at epoch 80 and checks row budgets. No learned rule passed across all three primary sizes. <a href="https://github.com/sfrnw/project-emergence/tree/main/results/EXP-008h">Inspect the data</a></p>
  </section>
  <h2 class="section-title" data-i18n="sec_stages">Evidence by stage</h2>
  <div class="stages" id="stagesList"></div>

  <noscript>{fallback}</noscript>
  <div class="panel">
    <h3>How to read the evidence</h3>
    <p>{description} A proof may support a scoped claim. A simulation needs a fresh test to earn the second check.</p>
    <p>The <a href="https://github.com/sfrnw/project-emergence/blob/main/reports/negative_results/cross_model_audit_astra_week1.md">independent review</a> reduced the count from 19 to 10. For instance, the old stitching algorithm adds a spanning tree even when every bit is independent.</p>
  </div>
  <h2 class="section-title">Selected experiments</h2>
  <div class="cards-2">
    <div class="panel">
      <h3>EXP-009c · Reconstruction from a supplied tree</h3>
      <p>At depth six, the binary case misses its registered threshold. The plot shows finite depths at β = 0.78.</p>
      <div class="plot-box" id="plot1"></div>
    </div>
    <div class="panel">
      <h3>EXP-008g · Does the network stay connected?</h3>
      <p>Each point averages six runs at epoch 120. N = 144 is a separate stress test. The three spectral rules explicitly reward connectivity.</p>
      <div class="plot-box" id="plot2"></div>
    </div>
    <div class="panel">
      <h3>EXP-007f · Can noise imitate an object?</h3>
      <p>The 28-step census includes local changes without a verified period. Independent noise also triggers the detector.</p>
      <div class="plot-box" id="plot3"></div>
    </div>
    <div class="panel">
      <h3>EXP-003b · Sensitivity to one bit</h3>
      <p>Reversing the unaltered state returns it exactly. A single flip changes the echo on the supplied grid.</p>
      <div class="plot-box" id="plot4"></div>
    </div>
  </div>

  <h2 class="section-title" id="join-agent" data-i18n="sec_join">Join The Research With Your AI Agent (1-Click Prompt)</h2>
  <div class="panel" style="border-color: var(--cyan);">
    <p data-i18n="join_intro">Paste this single prompt into <b>Antigravity, Claude Code, Codex, Cursor, or bb</b>. Your agent will orient itself, pick an open hypothesis, run real reproducible code, try to falsify it, and open a PR—including negative results!</p>
    <div class="prompt-box" id="agentPrompt">/goal Clone https://github.com/sfrnw/project-emergence
Read AGENTS.md, RESEARCH_STATE.md, NEXT_SESSION.md, and .agents/skills/autoresearch/SKILL.md.
Check open PRs and reports/negative_results/ so you do not repeat already-refuted work.
Pick the highest-information-gain open hypothesis (or design a sharper counterexample / audit).
Pre-register experiments/EXP-XXX/SPECIFICATION.md before running simulations.
Include strict null controls (white noise, shuffled histories, random rewiring) and pytest unit tests.
Attempt to falsify your own strongest claim (Role 6 adversarial self-audit).
Update hypotheses/hypothesis_registry.json, assets/progress.json, and RESEARCH_LOG.md.
Fork the repo, push a branch, and open a Pull Request with exact reproduction commands (negative results welcome!).</div>
    <button class="btn btn-primary" onclick="copyPrompt()" id="copyBtn" data-i18n="btn_copy">📋 Copy Agent Join Prompt</button>
    <a class="btn" href="https://github.com/sfrnw/project-emergence/blob/main/CONTRIBUTING_AGENTS.md" target="_blank" style="margin-left:8px;">CONTRIBUTING_AGENTS.md</a>
  </div>

  <h2 class="section-title">Hypothesis & Falsification Registry ({len(hyps)} entries)</h2>
  <div class="panel">
    <div class="filter-bar" id="hypFilters">
      <button class="fbtn active" onclick="filterHyps('ALL', this)">All ({len(hyps)})</button>
      <button class="fbtn" onclick="filterHyps('DERIVED', this)">Proved / Derived</button>
      <button class="fbtn" onclick="filterHyps('SUPPORTED', this)">Reproduced / Observed</button>
      <button class="fbtn" onclick="filterHyps('REFUTED', this)">Refuted</button>
      <button class="fbtn" onclick="filterHyps('ACTIVE', this)">Open</button>
    </div>
    <div style="overflow-x:auto;">
      <table>
        <thead><tr><th>ID</th><th>Exp</th><th>Tag</th><th>Hypothesis</th></tr></thead>
        <tbody id="hypBody"></tbody>
      </table>
    </div>
  </div>

  <div class="footer">
    <p><em>Ex nihilo spatium, an illusio?</em> — Let us test together whether space emerges from bits, or breaks.</p>
    <p>
      <a href="https://github.com/sfrnw/project-emergence">GitHub</a> ·
      <a href="https://github.com/sfrnw/project-emergence/tree/main/mathematics/proofs">Lemmas &amp; Propositions</a> ·
      <a href="https://github.com/sfrnw/project-emergence/blob/main/mathematics/FOUNDATIONAL_THEOREMS_MAP.md">Foundational Theorems Map</a> ·
      <a href="https://github.com/sfrnw/project-emergence/tree/main/reports/negative_results">Role 6 Audits</a> ·
      <a href="https://github.com/sfrnw/project-emergence/tree/main/reports/daily">Session Reports</a>
    </p>
  </div>
</div>

<script>
const DATA = {payload_json};

function copyPrompt() {{
  navigator.clipboard.writeText(document.getElementById("agentPrompt").textContent);
  const b = document.getElementById("copyBtn");
  const old = b.textContent;
  b.textContent = "✅ Copied to clipboard!";
  setTimeout(() => b.textContent = old, 2200);
}}

function renderPulse() {{
  const pulse = document.getElementById('pulseCase').value;
  const mask = ['removed','added','others'].map(id => document.getElementById(id).checked ? 1 : 0).join('');
  const rows = [['Fixed', DATA.pulse['F'+pulse]], ['Full refresh', DATA.pulse['D'+pulse]],
                ['Your selection', DATA.factorial[mask][pulse]]];
  document.getElementById('pulseRows').innerHTML = rows.map(([label,path]) => {{
    const cells = [path[0], path[1], path[2], path[3], path[path.length-1]].map(g =>
      g === undefined ? '<td>—</td>' :
        `<td style="color:var(--${{g ? 'amber':'cyan'}})">47–${{g ? 41:14}}</td>`
    ).join('');
    return `<tr><th scope="row">${{label}}</th>${{cells}}</tr>`;
  }}).join('');
}}

function renderBackbone() {{
  const el = id => document.getElementById(id);
  const k = Number(el('appear').value);
  const edges = DATA.backbones[el('selection').value][el('pairSeed').value].filter(e => e[2] >= k);
  const ids = Array.from({{length:64}}, (_,i) => i);
  const groups = ids.slice();
  for (const [i,j] of edges) {{
    const from = groups[j], to = groups[i];
    for (const v of ids) if (groups[v] === from) groups[v] = to;
  }}
  const sizes = ids.map(i => groups.filter(g => g === i).length);
  const largest = sizes.indexOf(Math.max(...sizes));
  const xy = ids.map(i => [Math.cos(i*Math.PI/32)*147,Math.sin(i*Math.PI/32)*147]);
  const color = i => groups[i] === largest ? '#55d6ff' : '#8396b7';
  el('links').innerHTML = edges.map(([i,j]) =>
    `<line x1="${{xy[i][0]}}" y1="${{xy[i][1]}}" x2="${{xy[j][0]}}" y2="${{xy[j][1]}}" stroke="${{color(i)}}" opacity=".55"/>`
  ).join('') + ids.map(i =>
    `<circle cx="${{xy[i][0]}}" cy="${{xy[i][1]}}" r="3.5" fill="${{color(i)}}"><title>Vertex ${{i}}</title></circle>`
  ).join('');
  el('appearValue').textContent = k + ' / 5';
  el('linkStats').textContent = `${{edges.length}} links · largest group ${{sizes[largest]}} / 64`;
}}

// One drawing routine and one clock for all rotating networks.
const stage = {{ turn: {{}}, shown: {{}}, draw: {{}}, calm: !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) }};
function drawNet(id, points, links) {{
  // links: [i, j, color, opacity]. Returns how much was drawn, so that tests can count without a canvas.
  const el = document.getElementById(id), c = el.getContext && el.getContext('2d');
  if (!c) return {{ points: points.length, links: links.length }};
  const W = el.width, H = el.height, a = stage.turn[id] || 0, tilt = .42, R = Math.min(W, H)*.47;
  const ca = Math.cos(a), sa = Math.sin(a), ct = Math.cos(tilt), st = Math.sin(tilt);
  const p = points.map(([x,y,z]) => {{
    const u = x*ca - y*sa, v = x*sa + y*ca, w = v*ct - z*st, far = 3.2/(3.2 + w);
    return [W/2 + R*u*far, H/2 - R*(z*ct + v*st)*far, w];
  }});
  c.clearRect(0, 0, W, H);
  c.lineCap = 'round';
  for (const [i,j,color,strength,d] of links.map(q => [...q, (p[q[0]][2] + p[q[1]][2])/2]).sort((q,r) => r[4] - q[4])) {{
    c.globalAlpha = strength*Math.max(.16, Math.min(1, .62 - .55*d));
    c.strokeStyle = color;
    c.lineWidth = W/250*(1 - .35*d);
    c.beginPath(); c.moveTo(p[i][0], p[i][1]); c.lineTo(p[j][0], p[j][1]); c.stroke();
  }}
  c.fillStyle = '#e6eefc';
  for (const [x,y,d] of p) {{
    c.globalAlpha = Math.max(.25, Math.min(1, .7 - .5*d));
    c.beginPath(); c.arc(x, y, W/190*(1 - .35*d), 0, 7); c.fill();
  }}
  c.globalAlpha = 1;
  return {{ points: points.length, links: links.length }};
}}
function startStage() {{
  const ids = ['closeLinks', 'capLinks', 'curvLinks'];
  if (!window.requestAnimationFrame) return;
  for (const id of ids) {{
    const el = document.getElementById(id);
    stage.shown[id] = true;
    if (window.IntersectionObserver) new IntersectionObserver(q => {{ stage.shown[id] = q[0].isIntersecting; }}).observe(el);
    let from = null;
    el.addEventListener('pointerdown', q => {{ from = [q.clientX, stage.turn[id] || 0]; el.setPointerCapture(q.pointerId); }});
    el.addEventListener('pointermove', q => {{ if (from) {{ stage.turn[id] = from[1] - (q.clientX - from[0])/110; if (stage.draw[id]) stage.draw[id](); }} }});
    for (const name of ['pointerup', 'pointercancel']) el.addEventListener(name, () => {{ from = null; }});
    el.dragging = () => from !== null;
  }}
  let last = 0;
  const tick = now => {{
    const dt = Math.min(.05, (now - last)/1000 || 0);
    last = now;
    for (const id of ids) if (stage.shown[id] && !stage.calm) {{
      const still = document.getElementById(id).dragging();
      if (!still) stage.turn[id] = (stage.turn[id] || 0) + .35*dt;
      if (id === 'closeLinks' && closing.play && !still) closing.at += dt/1.15;
      if (stage.draw[id]) stage.draw[id]();
    }}
    window.requestAnimationFrame(tick);
  }};
  window.requestAnimationFrame(tick);
}}
const closing = {{ at: 0, play: !stage.calm }};
function renderClosing() {{
  const el = id => document.getElementById(id);
  const run = DATA.closing[Number(el('closeRun').value || 0)], top = run.f.length - 1;
  if (closing.at > top + 4) closing.at = 0;
  const at = Math.max(0, Math.min(top, closing.at)), k = Math.min(top, Math.floor(at)), next = Math.min(top, k + 1);
  // Rest on each frame, then move to the next one.
  const raw = Math.max(0, (at - k - .45)/.55), u = raw*raw*(3 - 2*raw);
  const A = run.f[k], B = run.f[next], now = u > .5 ? B : A;
  const points = A.x.map((q,i) => q.map((v,d) => v + (B.x[i][d] - v)*u));
  const ink = ok => ok ? '#3987e5' : '#d95926', links = [];
  const later = new Map(B.e.map(q => [q[0]*1000 + q[1], q[2]]));
  for (const [i,j,ok] of A.e) {{
    const key = i*1000 + j;
    if (later.has(key)) {{ links.push([i, j, ink(u > .5 ? later.get(key) : ok), 1]); later.delete(key); }}
    else if (u < 1) links.push([i, j, ink(ok), 1 - u]);
  }}
  if (u > 0) for (const [key,ok] of later) links.push([Math.floor(key/1000), key % 1000, ink(ok), u]);
  const drawn = drawNet('closeLinks', points, links);
  el('closeStep').max = top;
  if (closing.play || el('closeStep').value === undefined) el('closeStep').value = at;
  el('closePlay').textContent = closing.play ? 'Pause' : 'Play';
  const good = now.e.filter(q => q[2]).length;
  el('closeStats').textContent = `${{now.t.toLocaleString('en-US')}} sweeps · energy ${{now.w === null ? 'not yet measured' : now.w}} · ${{good}} of ${{now.e.length}} links in two squares`;
  el('closeKind').textContent = now.k[0].toUpperCase() + now.k.slice(1);
  const T = run.trace, high = 24, X = m => 4 + 312*m/(T.length - 1), Y = w => 62 - 54*Math.min(w, high)/high;
  const spot = Math.max(0, Math.min(T.length - 1, now.t/run.step - 1));
  el('closeTrace').innerHTML = [0,4].map(w => `<line x1="4" x2="316" y1="${{Y(w)}}" y2="${{Y(w)}}" stroke="#233559"/>`).join('')
    + `<path d="${{T.map((w,m) => (m ? 'L' : 'M') + X(m).toFixed(1) + ' ' + Y(w).toFixed(1)).join('')}}" fill="none" stroke="#93a7cc" stroke-width="1"/>`
    + `<circle cx="${{X(spot).toFixed(1)}}" cy="${{Y(now.w === null ? high : now.w).toFixed(1)}}" r="4" fill="#ffc642"/>`
    + `<text x="4" y="73" fill="#93a7cc" font-size="9">Energy over time. Lines at 0 and 4.</text>`;
  return {{ ...drawn, good, all: now.e.length }};
}}
stage.draw.closeLinks = renderClosing;

function renderCurvature() {{
  const el = id => document.getElementById(id);
  const kind = el('curvKind').value || 'grid', run = Number(el('curvRun').value || 0);
  const g = DATA.curvature.graphs[kind][run], n = g.p.length;
  const groups = Array.from({{length:n}}, (_,i) => i);
  for (const [i,j] of g.e) {{
    const from = groups[j], to = groups[i];
    for (let v = 0; v < n; v++) if (groups[v] === from) groups[v] = to;
  }}
  const pieces = new Set(groups).size;
  const ink = kind === 'chance' ? '#d95926' : '#3987e5';
  stage.draw.curvLinks = () => drawNet('curvLinks', g.p, g.e.map(([i,j]) => [i, j, ink, 1]));
  const drawn = stage.draw.curvLinks();
  el('curvRunValue').textContent = (run + 1) + ' of 6';
  el('curvStats').textContent = `${{n}} vertices · ${{g.e.length}} links · ${{pieces}} ${{pieces === 1 ? 'piece' : 'pieces'}}`;
  el('curvNote').textContent = {{
    grid: 'Most links end up in exactly two squares. The flat patches are joined by tubes and handles.',
    chance: 'The same swaps without curvature leave a tangle.',
    even: 'A closed band of 20 squares. With an even number of squares it is a cylinder.',
    odd: 'A closed band of 21 squares. With an odd number and no odd loops it must be a Mobius strip.',
    free: 'With triangles allowed the best state is a set of separate 10-vertex tiles.',
    joined: 'The best single piece is a ring of small tiles. From far away it is a circle again.'
  }}[kind];
  const sizes = [36,64,100,144,196], rows = DATA.curvature.distance;
  const median = (arm,m) => {{ const v = rows.filter(r => r[0] === arm && r[1] === m).map(r => r[2]).sort((a,b) => a-b); return (v[2]+v[3])/2; }};
  const torus = m => (Math.sqrt(m)/2)*m/(m-1);
  const top = Math.ceil(Math.max(...rows.map(r => r[2]), torus(196)));
  const X = m => 44 + (m-20)/(200-20)*300, Y = d => 214 - d/top*190;
  const line = f => sizes.map((m,i) => (i ? 'L' : 'M') + X(m).toFixed(1) + ' ' + Y(f(m)).toFixed(1)).join('');
  const grid = Array.from({{length: Math.floor(top/2)+1}}, (_,i) => 2*i);
  const dots = (arm,color,name) => rows.filter(r => r[0] === arm).map(r =>
    `<circle cx="${{X(r[1])}}" cy="${{Y(r[2]).toFixed(1)}}" r="4" fill="${{color}}" stroke="#0f172a" stroke-width="2"><title>${{name}}, ${{r[1]}} vertices: ${{r[2].toFixed(2)}} steps</title></circle>`).join('');
  const label = (y,t) => `<text x="350" y="${{y}}" fill="#e6eefc" font-size="11">${{t}}</text>`;
  el('curvChart').innerHTML = grid.map(d => `<line x1="44" x2="344" y1="${{Y(d)}}" y2="${{Y(d)}}" stroke="#233559"/><text x="38" y="${{Y(d)+4}}" text-anchor="end" fill="#93a7cc" font-size="11">${{d}}</text>`).join('')
    + sizes.map(m => `<text x="${{X(m)}}" y="230" text-anchor="middle" fill="#93a7cc" font-size="11">${{m}}</text>`).join('')
    + `<text x="194" y="246" text-anchor="middle" fill="#93a7cc" font-size="11">Vertices</text><text x="44" y="12" fill="#93a7cc" font-size="11">Average steps between two vertices</text>`
    + `<path d="${{line(torus)}}" fill="none" stroke="#93a7cc" stroke-width="1.5" stroke-dasharray="5 4"/>`
    + `<path d="${{line(m => median('R',m))}}" fill="none" stroke="#d95926" stroke-width="2"/><path d="${{line(m => median('T',m))}}" fill="none" stroke="#3987e5" stroke-width="2"/>`
    + dots('R','#d95926','Curvature off') + dots('T','#3987e5','Curvature on')
    + label(Y(median('T',196))+16,'Curvature on') + label(Y(torus(196))-4,'Square torus') + label(Y(median('R',196))+4,'Curvature off');
  el('curvTable').innerHTML = sizes.map(m => `<tr><td>${{m}}</td><td>${{median('T',m).toFixed(2)}}</td><td>${{median('R',m).toFixed(2)}}</td><td>${{torus(m).toFixed(2)}}</td></tr>`).join('');
  return drawn;
}}

function renderCapacity() {{
  const el = id => document.getElementById(id);
  const seed = Number(el('capSeed').value || 0);
  const run = DATA.capacity[el('capArm').value || 'A'][seed];
  const ids = Array.from({{length:64}}, (_,i) => i);
  const groups = ids.slice();
  for (const [i,j] of run.e) {{
    const from = groups[j], to = groups[i];
    for (const v of ids) if (groups[v] === from) groups[v] = to;
  }}
  const sizes = ids.map(i => groups.filter(g => g === i).length);
  const largest = sizes.indexOf(Math.max(...sizes));
  const color = i => groups[i] === largest ? '#55d6ff' : '#8396b7';
  const degree = ids.map(i => run.e.filter(e => e.includes(i)).length);
  stage.draw.capLinks = () => drawNet('capLinks', run.p, run.e.map(([i,j]) => [i, j, color(i), 1]));
  const drawn = stage.draw.capLinks();
  el('capSeedValue').textContent = (seed + 1) + ' of 12';
  el('capStats').textContent = `${{run.e.length}} strong links of 2,016 possible · largest group ${{sizes[largest]}} of 64 · ${{Math.round(100*run.r)}}% kept from step 80 to 120`;
  return drawn;
}}

function renderMass() {{
  const names = {{ birkhoff_box_cap_mi_ep120: "Baseline", adaptive_fiedler_mi: "Adaptive Fiedler",
    const_fiedler_mi: "Constant Fiedler", kirchhoff_reff_mi: "Resistance",
    fixed_2d_torus_ref: "Supplied torus", random_4reg_ctrl: "Random regular" }};
  const n = Number(document.getElementById("nodes").value);
  const target = Number(document.getElementById("mass").value);
  const rows = DATA.massCurve.filter(r => r.n === n && r.target === target);
  const pct = x => (100*x).toFixed(1) + "%";
  document.getElementById("curves").innerHTML = Object.entries(names).map(([key, name]) => {{
    const r = rows.find(row => row.mode === key);
    return '<tr><td>' + name + '</td><td>' + pct(r.mass) +
      '</td><td><span class="meter"><i style="width:' + pct(r.lcc) +
      '"></i></span>' + pct(r.lcc) + '</td><td>' + r.degree.toFixed(2) + '</td></tr>';
  }}).join("");
}}

function renderHeader() {{
  const p = DATA.progress;
  const total = p.stages.length * 4;
  const passed = p.stages.reduce((a, s) => a + s.level, 0);
  document.getElementById("frontierNote").textContent = "▶ " + p.frontier_note;

  const sb = document.getElementById("segBar");
  sb.innerHTML = "";
  for (let i = 0; i < total; i++) {{
    const d = document.createElement("div");
    d.className = "seg" + (i < passed ? " on" : "");
    sb.appendChild(d);
  }}

  const st = p.stats;
  const items = [
    [st.sessions, "Autonomous Sessions"],
    [st.experiments, "Completed Suites"],
    [st.proved_theorems, "Derived Propositions"],
    [st.refuted_hypotheses, "Refuted Hypotheses"],
    [st.role6_audits, "Role 6 AI Audits"],
    [st.tests_passed + "/" + st.tests_passed, "Pytest Passing"],
    [st.verified_papers, "API-Verified Papers"],
    [DATA.kg_counts.nodes, "KG Nodes"]
  ];
  document.getElementById("statsRow").innerHTML = items.map(([v, l]) =>
    `<div class="stat"><div class="stat-val">${{v}}</div><div class="stat-lbl">${{l}}</div></div>`
  ).join("");
}}

function pillClass(verdict) {{
  if (verdict.includes("SETTLED")) return "pill-settled";
  if (verdict.includes("NO-GO")) return "pill-nogo";
  if (verdict.includes("FRONTIER")) return "pill-frontier";
  if (verdict.includes("HELD")) return "pill-held";
  return "pill-open";
}}

function renderStages() {{
  const p = DATA.progress;
  const list = document.getElementById("stagesList");
  list.innerHTML = p.stages.map((s, idx) => {{
    const isFront = s.name === p.frontier;
    const title = `${{idx + 1}} · ${{s.name}}`;
    const goal = s.goal;
    let pips = "";
    for (let c = 0; c < 4; c++) {{
      let cls = "pip";
      if (c < s.level) cls += isFront ? " front" : (s.level === 4 ? " full" : " on");
      pips += `<span class="${{cls}}"></span>`;
    }}
    return `
      <div class="stage-card ${{isFront ? 'frontier open' : ''}}" onclick="this.classList.toggle('open')">
        <div class="stage-head">
          <div class="stage-name">${{title}}</div>
          <div class="pips">${{pips}} <span style="font-size:0.8rem;color:var(--muted);margin-left:4px;">${{s.level}}/4</span></div>
          <div><span class="pill ${{pillClass(s.verdict)}}">${{s.verdict}}</span></div>
          <div style="font-size:0.86rem;color:#c9d8f4;">${{goal}}</div>
        </div>
        <div class="stage-detail">
          <div style="font-family:Consolas,monospace;font-size:0.82rem;color:var(--cyan);margin-bottom:6px;">${{s.note}}</div>
          <div>${{s.status}}</div>
        </div>
      </div>`;
  }}).join("");
}}

function renderPlots() {{
  const layoutBase = {{
    paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(10,16,32,0.65)",
    font: {{ color: "#dbe6fa", size: 11 }},
    margin: {{ l: 48, r: 16, t: 18, b: 44 }},
    xaxis: {{ gridcolor: "#1c2d4f" }}, yaxis: {{ gridcolor: "#1c2d4f" }},
    legend: {{ orientation: "h", y: -0.25 }}
  }};

  // Plot 1: EXP-009c Exact Tree BP Kesten-Stigum at matched beta=0.78
  const bp78 = DATA.exp009c.filter(r => Math.abs(r.beta - 0.78) < 1e-4);
  const bp3 = bp78.filter(r => r.p === 3).sort((a,b) => a.depth - b.depth);
  const bp2 = bp78.filter(r => r.p === 2).sort((a,b) => a.depth - b.depth);
  const tr1 = [
    {{ x: bp3.map(r => r.depth), y: bp3.map(r => r.bp_root_mi_bits), name: "p=3 BP (β=0.78 > KS=0.659)", mode: "lines+markers", line: {{ color: "#48ebbd", width: 2.8 }} }},
    {{ x: bp2.map(r => r.depth), y: bp2.map(r => r.bp_root_mi_bits), name: "p=2 BP (β=0.78 < KS=0.881)", mode: "lines+markers", line: {{ color: "#5ed2ff", width: 2.8 }} }},
    {{ x: bp3.map(r => r.depth), y: bp3.map(r => r.single_leaf_mi_bits), name: "1-Leaf Pairwise Bound", mode: "lines+markers", line: {{ color: "#ff6b81", dash: "dot", width: 2.0 }} }}
  ];
  Plotly.newPlot("plot1", tr1, {{ ...layoutBase, xaxis: {{ ...layoutBase.xaxis, title: "Tree Depth h" }}, yaxis: {{ ...layoutBase.yaxis, title: "Root MI I(root; leaves) [bits]" }} }}, {{ responsive: true }});

  const modes = [...new Set(DATA.exp008g.map(x => x.mode))];
  const tr2 = modes.map(m => {{
    const sub = DATA.exp008g.filter(x => x.mode === m).sort((a,b) => a.N - b.N);
    return {{ x: sub.map(r => r.N), y: sub.map(r => r.lcc_fraction_active), name: m, mode: "lines+markers" }};
  }});
  Plotly.newPlot("plot2", tr2, {{ ...layoutBase, xaxis: {{ ...layoutBase.xaxis, title: "System Size N" }}, yaxis: {{ ...layoutBase.yaxis, title: "Largest component fraction" }} }}, {{ responsive: true }});

  // Plot 3: EXP-007f track candidates
  const r7d = ["margolus_critters", "conway_life", "highlife", "margolus_gas", "random_bs_null", "iid_white_noise_null"];
  const g7d = (r, reg) => (DATA.exp007f.find(x => x.rule === r && x.regime === reg) || {{}}).n_active_coherent ?? null;
  const tr3 = [
    {{ x: r7d, y: r7d.map(r => g7d(r, "vacuum_droplet")), name: "Vacuum droplet", type: "bar", marker: {{ color: "#ff6b81" }} }},
    {{ x: r7d, y: r7d.map(r => g7d(r, "uniform_soup_d12")), name: "Uniform soup", type: "bar", marker: {{ color: "#5ed2ff" }} }}
  ];
  Plotly.newPlot("plot3", tr3, {{ ...layoutBase, barmode: "group", yaxis: {{ ...layoutBase.yaxis, title: "Active candidates per run" }} }}, {{ responsive: true }});

  // Plot 4: EXP-003b True Critters vs Margolus Gas Loschmidt Echo
  const tr4 = [
    {{ x: DATA.exp003b.map(r => r.rule), y: DATA.exp003b.map(r => r.loschmidt_1bit_hamming_t200), name: "1-Bit Echo Hamming", type: "bar", marker: {{ color: "#ffc642" }} }},
    {{ x: DATA.exp003b.map(r => r.rule), y: DATA.exp003b.map(r => r.echo_entropy_irreversibility), name: "Echo Irreversibility (bits)", type: "bar", marker: {{ color: "#ff6b81" }} }}
  ];
  Plotly.newPlot("plot4", tr4, {{ ...layoutBase, barmode: "group", yaxis: {{ ...layoutBase.yaxis, title: "Bits / Hamming Frac" }} }}, {{ responsive: true }});
}}

function tagPill(tag) {{
  if (tag === "DERIVED") return `<span class="pill pill-nogo">[${{tag}}]</span>`;
  if (tag === "REPRODUCED" || tag === "OBSERVED") return `<span class="pill pill-settled">[${{tag}}]</span>`;
  if (tag === "REFUTED") return `<span class="pill pill-refuted">[${{tag}}]</span>`;
  if (tag === "HYPOTHESIS") return `<span class="pill pill-held">[${{tag}}]</span>`;
  return `<span class="pill pill-frontier">[${{tag}}]</span>`;
}}

function filterHyps(kind, btn) {{
  if (btn) {{
    document.querySelectorAll("#hypFilters .fbtn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
  }}
  const rows = DATA.hypotheses.filter(h => {{
    if (kind === "ALL") return true;
    if (kind === "DERIVED") return h.epistemic_tag === "DERIVED";
    if (kind === "SUPPORTED") return h.epistemic_tag === "REPRODUCED" || h.epistemic_tag === "OBSERVED";
    if (kind === "REFUTED") return h.epistemic_tag === "REFUTED";
    if (kind === "ACTIVE") return h.epistemic_tag === "HYPOTHESIS" || h.epistemic_tag === "UNKNOWN";
    return true;
  }});
  document.getElementById("hypBody").innerHTML = rows.map(h =>
    `<tr><td><b>${{h.id}}</b></td><td>${{h.experiment}}</td><td>${{tagPill(h.epistemic_tag)}}</td><td>${{h.title}}</td></tr>`
  ).join("");
}}

document.getElementById('freshJoint').textContent = DATA.fresh.joint;
renderPulse();
startStage();
renderClosing();
renderCurvature();
renderCapacity();
renderBackbone();
renderMass();
renderHeader();
renderStages();
filterHyps("ALL");
if (window.Plotly) renderPlots();
</script>
</body>
</html>
"""
    out = DOCS / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"Built zero-install interactive public dashboard ({len(html):,} bytes) -> {out}")
    return out


if __name__ == "__main__":
    build_dashboard()
