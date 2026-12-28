"""Build the zero-install public interactive web dashboard (docs/index.html) for GitHub Pages.

Reads live data directly from assets/progress.json, hypotheses/hypothesis_registry.json,
knowledge/knowledge_graph.json, and results/EXP-*/summary.json so the public dashboard and
README evidence table are generated from a single audited source of truth.
"""

from __future__ import annotations

import csv
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
DOCS.mkdir(parents=True, exist_ok=True)
GH = "https://github.com/sfrnw/project-emergence"
RAW = "https://raw.githubusercontent.com/sfrnw/project-emergence/main"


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


def crystal_panel():
    """Real archived EXP-040 N=36 single-rule crystallized surfaces & spin-blind control."""
    import networkx as nx
    import numpy as np

    from emergence.layout3d import packed, positions

    runs_path = ROOT / "results/EXP-040/runs.csv"
    npz_path = ROOT / "results/EXP-040/final_graphs.npz"
    if not (runs_path.exists() and npz_path.exists()):
        return {}

    meta = {}
    with runs_path.open(encoding="utf-8") as file:
        for r in csv.DictReader(file):
            meta[(r["arm"], int(r["n"]), int(r["seed"]))] = r

    picks = [
        ("torus_compact", "cyclic_warm_eta10", 36, 0, "Exact Compact Flat Torus",
         "Started as a random tangle of 36 dots. No 2D grid, no square counting, no fixed degree—only alternating spins + local flatness. Closed into a compact donut (100% flat links, min bisection cut 16)."),
        ("klein_bottle", "cyclic_warm_eta05", 36, 2, "Exact Flat Klein Bottle",
         "The exact same local rule spontaneously formed a non-orientable Klein bottle (a donut with a twisted seam). 100% flat links, zero defects, exact checkerboard spins."),
        ("torus_std", "cyclic_warm_eta05", 36, 0, "Exact Flat Torus (Standard)",
         "Another fresh random start under gentle local congestion (eta = 0.5). Closed into a defect-free flat 2D torus with 72/72 flat links and 100% alternating spins."),
        ("control_nospin", "no_spin_cyclic_null", 36, 1, "Control: Spins Turned Off (Fails)",
         "Same cooling schedule, same local flatness rule, but the alternating spins are switched off (J = 0). Result: 0 of 8 runs formed a flat surface—only 59.7% flat links and stuck defects."),
    ]
    out = {}
    with np.load(npz_path) as z:
        for slug, arm, n, seed, label, caption in picks:
            key_a = f"A_{arm}_N{n}_s{seed}"
            key_s = f"S_{arm}_N{n}_s{seed}"
            a = z[key_a].astype(int)
            s = z[key_s].astype(int).reshape(-1)[:n].tolist()
            if len(s) < n:
                s = [1] * n
            g = nx.from_numpy_array(a)
            two = a @ a
            np.fill_diagonal(two, 0)
            deg = a.sum(axis=1)
            edges = []
            for i, j in g.edges():
                # In a bipartite 4-regular graph with no triangles, an edge in 2 squares has 2 paths of length 3 between i and j (excluding i-j).
                # Exact count of 4-cycles containing (i, j): sum_{k!=j} a[i,k] * (two[k,j] - a[i,j])? Simpler: count common neighbors of neighbors.
                n_i = set(g.neighbors(i)) - {j}
                n_j = set(g.neighbors(j)) - {i}
                sq = sum(1 for u in n_i for v in n_j if u != v and a[u, v] == 1)
                is_flat = int(sq == 2 and deg[i] == 4 and deg[j] == 4 and (s[i] != s[j] if arm != "no_spin_cyclic_null" else True))
                edges.append([int(i), int(j), is_flat])
            row = meta[(arm, n, seed)]
            out[slug] = dict(
                label=label,
                caption=caption,
                n=n,
                perfect=row["perfect_flat_surface"].lower() == "true",
                flat_pct=round(100 * float(row["frac_flat_edges"]), 1),
                bal_cut=int(float(row["bal_cut"])),
                systole=int(float(row["systole_f2"])),
                mean_dist=round(float(row["mean_dist"]), 2),
                p=packed(positions(g)),
                e=edges,
                s=s,
            )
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
    space_verdict = (
        "On a true 2D sheet, average trip length grows quickly as you add dots. Here it stays slightly shorter than a randomly shuffled network—"
        "so the web stays connected and stable, but it is a shortcut web rather than space."
    )
    audit = _load("reports/verification/check_008u.json")["min_median_max"]
    strong_rows = "".join(
        f"<tr><td>{name}</td><td>{m['strong_retained'][1]:.0%} ({m['strong_retained'][0]:.0%}–{m['strong_retained'][2]:.0%})</td>"
        f"<td>{m['selected_retained'][1]:.0%} ({m['selected_retained'][0]:.0%}–{m['selected_retained'][2]:.0%})</td>"
        f"<td>{m['component'][1]:g} of 64 ({m['component'][0]:g}–{m['component'][2]:g})</td></tr>"
        for name, m in (("350 observations", audit["S"]), ("3,500 observations", audit["L"]),
                        ("3,500, pair averaged exactly", audit["E"])))
    payload = {
        "progress": progress,
        "crystals": crystal_panel(),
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
    description = f"{count} evidence checks credited after independent review. The score tracks audited evidence, not scientific completion."
    fallback = "".join(f"<p><b>{s['name']} {s['level']}/4</b> {escape(s.get('plain_note') or s['note'])}</p>" for s in stages)

    # Sync the plain-English clickable evidence table in README.md
    readme = ROOT / "README.md"
    readme_text = readme.read_text(encoding="utf-8")
    if "<!-- evidence:start -->" in readme_text and "<!-- evidence:end -->" in readme_text:
        before, remainder = readme_text.split("<!-- evidence:start -->")
        _, after = remainder.split("<!-- evidence:end -->")
        table = [
            f"**{count} evidence checks** credited after hostile AI review *(measures audited coverage, not scientific completion)*.",
            "",
            "| Stage | Checks | What We Found (Plain English) | Key Proof / Audit |",
            "|---|:---:|---|---|",
        ]
        for s in stages:
            plain_title = s.get("plain_title", "")
            stage_cell = f"**{s['name']}**<br><sub>{plain_title}</sub>" if plain_title else f"**{s['name']}**"
            links = s.get("key_links", [])
            link_cell = " · ".join(f"[{lk['label']}]({lk['path']})" for lk in links[:2]) if links else "[State](RESEARCH_STATE.md)"
            table.append(f"| {stage_cell} | **{s['level']}/4** | {s['note']} | {link_cell} |")
        readme.write_text(
            before + "<!-- evidence:start -->\n" + "\n".join(table) + "\n<!-- evidence:end -->" + after,
            encoding="utf-8",
        )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Project Emergence — Can Space, Time, and Particles Emerge From Simple Bits?</title>
  <meta name="description" content="Open multi-AI computational research lab testing whether flat 2D space, an arrow of time, and lasting particles can emerge from simple bits—with interactive 3D simulations, 15 proofs, and 58 skeptic audits." />
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <style>
    :root {{
      --bg: #080e1c;
      --bg-soft: #0c1427;
      --card: #101a30;
      --card-hi: #162442;
      --border: #23365a;
      --text: #e9f0fd;
      --muted: #9eb2d4;
      --cyan: #5ed2ff;
      --emerald: #44e5b5;
      --amber: #ffc84a;
      --rose: #ff7489;
      --purple: #c58cff;
      --paper: #f7f7f2;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0; padding: 0;
      background: radial-gradient(circle at 18% 0%, #132347 0%, var(--bg) 52%);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      line-height: 1.6;
    }}
    a {{ color: var(--cyan); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}

    /* Sticky navigation */
    .sticky-nav {{
      position: sticky; top: 0; z-index: 50;
      background: rgba(8, 14, 28, 0.9);
      backdrop-filter: blur(10px);
      border-bottom: 1px solid var(--border);
    }}
    .nav-inner {{
      max-width: 1180px; margin: 0 auto; padding: 11px 18px;
      display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between;
    }}
    .brand {{ font-size: 1.08rem; font-weight: 800; letter-spacing: 0.04em; color: #fff; text-decoration: none; }}
    .brand span {{ color: var(--emerald); }}
    .nav-links {{ display: flex; flex-wrap: wrap; gap: 14px; align-items: center; font-size: 0.85rem; font-weight: 600; }}
    .nav-links a {{ color: var(--muted); }}
    .nav-links a:hover {{ color: #fff; text-decoration: none; }}
    .nav-actions {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}

    .btn {{
      display: inline-flex; align-items: center; gap: 6px;
      padding: 7px 13px; border-radius: 8px; font-size: 0.84rem; font-weight: 600;
      text-decoration: none; cursor: pointer; border: 1px solid var(--border);
      background: var(--card); color: var(--text); transition: 0.15s ease;
    }}
    .btn:hover {{ border-color: var(--cyan); background: var(--card-hi); text-decoration: none; }}
    .btn-primary {{ background: linear-gradient(135deg, #127d6b, #1c5b99); border-color: var(--emerald); color: #fff; }}
    .btn-ghost {{ background: transparent; border-color: #324a77; }}

    .wrap {{ max-width: 1180px; margin: 0 auto; padding: 24px 18px 72px; }}

    /* Hero */
    .hero {{
      background: linear-gradient(155deg, #111f3d 0%, #0b1326 100%);
      border: 1px solid var(--border); border-radius: 18px; padding: 30px; margin-bottom: 24px;
      box-shadow: 0 20px 44px rgba(0,0,0,0.38);
    }}
    .kicker {{
      display: inline-block; font-size: 0.76rem; font-weight: 800; letter-spacing: 0.09em;
      text-transform: uppercase; color: var(--emerald); margin-bottom: 8px;
    }}
    .hero-grid {{ display: grid; grid-template-columns: 1.5fr 0.72fr; gap: 26px; align-items: center; }}
    @media (max-width: 860px) {{ .hero-grid {{ grid-template-columns: 1fr; }} }}
    h1 {{ margin: 0 0 12px; font-size: clamp(1.75rem, 3.2vw, 2.3rem); line-height: 1.15; letter-spacing: -0.015em; }}
    .lead {{ color: #c7d6f2; font-size: 1.04rem; margin: 0 0 16px; max-width: 68ch; }}
    .lead strong {{ color: #fff; }}
    .pct-box {{
      background: #091224; border: 2px solid var(--emerald); border-radius: 14px;
      padding: 20px 18px; text-align: center;
    }}
    .pct-num {{ font-size: 3.2rem; font-weight: 900; color: var(--emerald); line-height: 1.0; }}
    .pct-sub {{ font-size: 0.82rem; color: #dbe7fc; margin-top: 6px; font-weight: 700; letter-spacing: 0.06em; }}
    .seg-bar {{ display: grid; grid-template-columns: repeat(28, 1fr); gap: 3px; margin: 16px 0 8px; }}
    .seg {{ height: 13px; border-radius: 3px; background: #1d2c4a; }}
    .seg.on {{ background: linear-gradient(90deg, var(--cyan), var(--emerald)); }}

    /* Reader scenario cards */
    .paths {{
      display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 20px;
    }}
    @media (max-width: 820px) {{ .paths {{ grid-template-columns: 1fr; }} }}
    .path-card {{
      display: block; background: rgba(11, 19, 38, 0.85); border: 1px solid var(--border);
      border-radius: 12px; padding: 14px 16px; color: var(--text); transition: 0.15s ease;
    }}
    .path-card:hover {{ border-color: var(--cyan); background: var(--card-hi); text-decoration: none; transform: translateY(-1px); }}
    .path-kicker {{ font-size: 0.74rem; font-weight: 800; letter-spacing: 0.06em; text-transform: uppercase; color: var(--cyan); }}
    .path-title {{ font-weight: 800; font-size: 0.98rem; margin: 3px 0; color: #fff; }}
    .path-desc {{ font-size: 0.85rem; color: var(--muted); margin: 0; }}

    .stats-row {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(132px, 1fr)); gap: 10px; margin-top: 18px;
    }}
    .stat {{
      display: block; background: #0a1326; border: 1px solid var(--border); border-radius: 10px;
      padding: 11px 13px; color: var(--text); transition: 0.15s ease;
    }}
    .stat:hover {{ border-color: var(--cyan); background: var(--card-hi); text-decoration: none; }}
    .stat-val {{ font-size: 1.38rem; font-weight: 800; color: #fff; }}
    .stat-lbl {{ font-size: 0.7rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.03em; white-space: nowrap; }}

    /* Section headers */
    .section-head {{ margin: 40px 0 14px; scroll-margin-top: 76px; }}
    .section-title {{
      font-size: 1.42rem; font-weight: 800; margin: 0 0 6px; display: flex; align-items: center; gap: 10px;
    }}
    .section-title::before {{ content: ""; width: 5px; height: 24px; border-radius: 4px; background: var(--cyan); }}
    .section-sub {{ margin: 0; color: var(--muted); font-size: 0.96rem; max-width: 78ch; }}

    /* Callouts */
    .callout {{
      border-radius: 10px; padding: 12px 14px; font-size: 0.9rem; margin: 12px 0;
      border: 1px solid var(--border); background: #0b1428;
    }}
    .callout-good {{ border-left: 4px solid var(--emerald); background: rgba(68, 229, 181, 0.07); }}
    .callout-catch {{ border-left: 4px solid var(--amber); background: rgba(255, 200, 74, 0.08); }}
    .callout-warn {{ border-left: 4px solid var(--rose); background: rgba(255, 116, 137, 0.09); }}
    .callout strong {{ color: #fff; }}

    /* Stage cards */
    .stages {{ display: grid; gap: 10px; }}
    .stage-card {{
      background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 15px 18px;
      cursor: pointer; transition: 0.15s ease;
    }}
    .stage-card.frontier {{ border-color: var(--amber); background: #16203b; }}
    .stage-card:hover {{ border-color: var(--cyan); }}
    .stage-head {{ display: grid; grid-template-columns: 205px 125px 148px 1fr 24px; gap: 12px; align-items: center; }}
    @media (max-width: 860px) {{ .stage-head {{ grid-template-columns: 1fr; gap: 6px; }} }}
    .stage-name {{ font-weight: 800; font-size: 0.98rem; color: #fff; }}
    .stage-sub {{ font-size: 0.79rem; color: var(--muted); font-weight: 500; }}
    .stage-chev {{ color: var(--muted); font-size: 0.85rem; text-align: right; transition: transform 0.15s; }}
    .stage-card.open .stage-chev {{ transform: rotate(90deg); color: var(--cyan); }}
    .pips {{ display: flex; gap: 5px; align-items: center; }}
    .pip {{ width: 19px; height: 13px; border-radius: 3px; background: #223254; }}
    .pip.on {{ background: var(--cyan); }}
    .pip.full {{ background: var(--emerald); }}
    .pip.front {{ background: var(--amber); }}
    .pill {{
      display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 0.72rem; font-weight: 700;
      letter-spacing: 0.03em; text-align: center;
    }}
    .pill-settled {{ background: rgba(68,229,181,0.16); color: var(--emerald); }}
    .pill-nogo {{ background: rgba(197,140,255,0.16); color: var(--purple); }}
    .pill-frontier {{ background: rgba(255,200,74,0.18); color: var(--amber); }}
    .pill-held {{ background: rgba(94,210,255,0.16); color: var(--cyan); }}
    .pill-open {{ background: rgba(158,178,212,0.16); color: var(--muted); }}
    .pill-refuted {{ background: rgba(255,116,137,0.18); color: var(--rose); }}
    .stage-detail {{
      display: none; margin-top: 14px; padding-top: 14px; border-top: 1px dashed var(--border);
      color: #c8d7f2; font-size: 0.92rem;
    }}
    .stage-card.open .stage-detail {{ display: block; }}
    .link-pills {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }}
    .link-pill {{
      display: inline-block; padding: 4px 10px; border-radius: 7px; font-size: 0.8rem; font-weight: 600;
      background: #0c172e; border: 1px solid #2b4470; color: var(--cyan);
    }}
    .link-pill:hover {{ border-color: var(--cyan); background: #142547; text-decoration: none; }}

    /* Panels & grids */
    .cards-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }}
    .cards-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; }}
    @media (max-width: 920px) {{ .cards-2, .cards-3 {{ grid-template-columns: 1fr; }} }}
    .panel {{
      background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 20px;
      min-width: 0;
    }}
    .panel h3 {{ margin: 0 0 8px; font-size: 1.08rem; color: #fff; line-height: 1.3; }}
    .panel p {{ margin: 0 0 10px; color: var(--muted); font-size: 0.92rem; }}
    .tag-line {{
      display: inline-block; font-size: 0.72rem; font-weight: 800; letter-spacing: 0.07em;
      text-transform: uppercase; color: var(--cyan); margin-bottom: 6px;
    }}
    .plot-box {{ width: 100%; height: 320px; }}

    /* Visual cards & GIF gallery */
    .story-card {{
      background: var(--card); border: 1px solid var(--border); border-radius: 14px; overflow: hidden;
      display: flex; flex-direction: column;
    }}
    .story-img-wrap {{ background: var(--paper); padding: 6px; border-bottom: 1px solid var(--border); }}
    .story-img-wrap img {{ width: 100%; height: auto; display: block; border-radius: 8px; }}
    .gif-wrap {{ background: #060b16; border-bottom: 1px solid var(--border); }}
    .gif-wrap img {{ width: 100%; height: auto; display: block; }}
    .story-body {{ padding: 14px 16px 16px; display: flex; flex-direction: column; flex: 1; }}
    .story-body h4 {{ margin: 0 0 6px; font-size: 1rem; color: #fff; }}
    .story-body p {{ margin: 0 0 10px; font-size: 0.87rem; color: var(--muted); flex: 1; }}

    /* Interactive explorer controls */
    .explorer {{ margin: 18px 0; border-top: 3px solid var(--cyan); }}
    .explorer.frontier-accent {{ border-top-color: var(--emerald); }}
    .explorer.warn-accent {{ border-top-color: var(--amber); }}
    .controls {{ display: flex; flex-wrap: wrap; gap: 12px; align-items: center; margin: 10px 0 14px; font-size: 0.88rem; color: #c7d6f2; }}
    .explorer button {{
      font: inherit; padding: 6px 14px; background: var(--card-hi); color: var(--text);
      border: 1px solid #3c5788; border-radius: 7px; cursor: pointer; font-weight: 600;
    }}
    .explorer button:hover {{ border-color: var(--cyan); }}
    .explorer select, .search-input {{
      font: inherit; background: var(--card-hi); color: var(--text);
      padding: 6px 10px; border: 1px solid #48628f; border-radius: 7px;
    }}
    .explorer table {{ min-width: 520px; font-variant-numeric: tabular-nums; }}
    .explorer td:not(:first-child), .explorer th:not(:first-child) {{ text-align: right; }}
    .explorer td:first-child {{ width: 28%; }}
    .explorer .meter {{
      display: inline-block; vertical-align: middle; width: 46%; height: 7px;
      background: #233559; border-radius: 4px; overflow: hidden; margin-right: 10px;
    }}
    .meter i {{ display: block; height: 100%; background: var(--cyan); }}

    /* Collapsible deep-dive box */
    details.deep-dive {{
      background: #0c1428; border: 1px solid var(--border); border-radius: 14px;
      padding: 14px 18px; margin: 20px 0;
    }}
    details.deep-dive > summary {{
      cursor: pointer; font-weight: 800; font-size: 1rem; color: #fff; list-style: none;
      display: flex; align-items: center; justify-content: space-between; gap: 10px;
    }}
    details.deep-dive > summary::-webkit-details-marker {{ display: none; }}
    details.deep-dive > summary::after {{ content: "Expand ▾"; font-size: 0.82rem; color: var(--cyan); font-weight: 700; }}
    details.deep-dive[open] > summary::after {{ content: "Collapse ▴"; }}

    /* Glossary */
    .glossary-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 12px; }}
    .gloss-card {{
      background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 14px 16px;
    }}
    .gloss-term {{ font-weight: 800; color: var(--emerald); font-size: 0.94rem; margin-bottom: 4px; }}
    .gloss-def {{ font-size: 0.86rem; color: #c7d6f2; margin: 0; }}

    /* Prompt & Registry */
    .prompt-box {{
      background: #060a14; border: 1px solid #2b4474; border-radius: 10px; padding: 14px;
      font-family: Consolas, Menlo, monospace; font-size: 0.82rem; color: #bfe2ff;
      white-space: pre-wrap; overflow-x: auto; margin: 12px 0;
    }}
    .filter-bar {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 12px; }}
    .fbtn {{
      padding: 6px 12px; border-radius: 8px; border: 1px solid var(--border);
      background: var(--card); color: var(--muted); cursor: pointer; font-size: 0.82rem; font-weight: 600;
    }}
    .fbtn.active {{ border-color: var(--cyan); color: #fff; background: var(--card-hi); }}

    table {{ width: 100%; border-collapse: collapse; font-size: 0.88rem; }}
    th, td {{ text-align: left; padding: 9px 10px; border-bottom: 1px solid #1b2a47; }}
    th {{ color: var(--muted); font-size: 0.76rem; text-transform: uppercase; letter-spacing: 0.04em; }}
    .footer {{ margin-top: 48px; padding-top: 22px; border-top: 1px solid var(--border); text-align: center; color: var(--muted); font-size: 0.86rem; }}
  </style>
</head>
<body>

<nav class="sticky-nav" aria-label="Primary navigation">
  <div class="nav-inner">
    <a class="brand" href="#top">PROJECT <span>EMERGENCE</span></a>
    <div class="nav-links">
      <a href="#watch-space">Watch Space Form</a>
      <a href="#scoreboard">Scoreboard (13/28)</a>
      <a href="#visual-stories">Visual Stories</a>
      <a href="#interactive-lab">Interactive Lab</a>
      <a href="#glossary">Glossary</a>
      <a href="#registry">All Hypotheses</a>
    </div>
    <div class="nav-actions">
      <a class="btn" href="{GH}" target="_blank">GitHub Repo</a>
      <a class="btn btn-primary" href="#join-agent">Join With AI</a>
    </div>
  </div>
</nav>

<div class="wrap" id="top">

  <!-- HERO: 20-SECOND EXPLANATION + SCENARIO ROUTER -->
  <section class="hero">
    <div class="hero-grid">
      <div>
        <span class="kicker">Open Multi-AI Physics &amp; Math Lab</span>
        <h1>Can Space, Time, and Particles Emerge From Simple Bits?</h1>
        <p class="lead">
          Imagine a universe with <strong>no grid, no coordinates, and no ruler</strong>—just dots flipping between <code>+1</code> and <code>-1</code>.
          We run competing AI models to test whether one simple local rule can grow flat 2D space, a one-way arrow of time, and lasting particles.
          <strong>The answer is still open</strong>—and we publish every failed guess and counterexample.
        </p>
        <div class="seg-bar" id="segBar"></div>
        <div style="font-size:0.86rem; color:var(--amber); font-weight:700;" id="frontierNote"></div>
      </div>
      <div class="pct-box">
        <div class="pct-num" id="pctNum">{count}</div>
        <div class="pct-sub" id="pctSub">AUDITED EVIDENCE CHECKS</div>
        <div style="margin-top:10px; font-size:0.8rem; color:var(--muted); line-height:1.45;">
          4 checks per stage:<br>Found · Proved/Held · No shortcuts · Survived AI skeptic
        </div>
      </div>
    </div>

    <div class="paths">
      <a class="path-card" href="#watch-space">
        <div class="path-kicker">1 · New here? (2 min)</div>
        <div class="path-title">Watch a random tangle fold into space</div>
        <p class="path-desc">Spin real 3D networks that close into flat donuts &amp; Klein bottles—no math background needed.</p>
      </a>
      <a class="path-card" href="#scoreboard">
        <div class="path-kicker">2 · Want the proofs &amp; catches?</div>
        <div class="path-title">Inspect the 7-stage scoreboard</div>
        <p class="path-desc">Every stage lists what worked, what broke, and clickable links to all 15 proofs and 58 skeptic audits.</p>
      </a>
      <a class="path-card" href="#join-agent">
        <div class="path-kicker">3 · Have an AI coding agent?</div>
        <div class="path-title">Run an experiment in 1 prompt</div>
        <p class="path-desc">Copy our pre-registered lab prompt for Antigravity, Claude Code, Codex, Cursor, or bb.</p>
      </a>
    </div>

    <div class="stats-row" id="statsRow"></div>
  </section>

  <!-- SECTION 1: SHOW IT MOVING FIRST (EXP-017 + EXP-040) -->
  <div class="section-head" id="watch-space">
    <h2 class="section-title">Watch Space Crystallize Live (Real Recorded Data)</h2>
    <p class="section-sub">
      A still diagram of 80 dots looks like spaghetti. Once it turns in 3D, you immediately see whether the network built a flat surface, a hollow sphere, or a tangled mess.
      <em>Drag any 3D picture below to spin it yourself.</em>
    </p>
  </div>

  <section class="panel explorer frontier-accent">
    <span class="tag-line">Step A · The Proof-of-Concept (EXP-017)</span>
    <h3>Watch a random tangle of 80 dots zip itself into a flat donut</h3>
    <p>
      Start with 80 dots wired randomly—every dot has 4 links, and <strong>nothing knows any (x, y) coordinates</strong>.
      We swap links at random, rewarding links that sit inside <strong>exactly two 4-sided squares</strong> (just like a flat grid).
      Watch it first trap itself in the wrong shapes (two spheres, then one sphere) before snapping into a defect-free flat torus.
    </p>
    <div class="controls">
      <label>Recorded run <select id="closeRun" onchange="closing.at = 0; renderClosing()">
        <option value="0">80 dots, run 1 (two spheres → sphere → torus)</option>
        <option value="1">80 dots, run 2</option>
        <option value="2">64 dots</option>
      </select></label>
      <label>Timeline <input type="range" min="0" max="25" step="0.01" value="0" id="closeStep" oninput="closing.play = false; closing.at = Number(this.value); renderClosing()"></label>
      <button type="button" id="closePlay" onclick="closing.play = !closing.play; renderClosing()">Pause</button>
    </div>
    <div style="display:flex;align-items:center;gap:24px;flex-wrap:wrap">
      <canvas width="1040" height="800" style="width:min(100%,520px);touch-action:pan-y;cursor:grab;background:#081022;border-radius:12px;border:1px solid #1f3257" id="closeLinks" role="img" aria-label="Rotating 3D network closing from a random tangle into a flat torus"></canvas>
      <div style="flex:1;min-width:260px">
        <strong id="closeStats" aria-live="off" style="color:var(--cyan);font-size:0.95rem"></strong>
        <p id="closeKind" style="font-size:1.35em;font-weight:800;color:#fff;margin:.3em 0"></p>
        <svg viewBox="0 0 320 74" style="width:100%;max-width:420px" id="closeTrace" role="img" aria-label="Energy over time"></svg>
        <p style="font-size:0.86rem;margin-top:6px">
          <span style="color:#3987e5">■</span> flat links (in 2 squares) &nbsp;&nbsp;
          <span style="color:#d95926">■</span> defect links (not yet flat)
        </p>
        <div class="callout callout-catch">
          <strong>What's the catch?</strong> Asking for "2 squares per link" and fixing 4 links per dot sneaks 2D geometry in by hand—so our AI skeptic blocked stage credit.
          <strong>Can we remove all of those 2D crutches?</strong> See EXP-040 right below ↓
        </div>
        <div class="link-pills">
          <a class="link-pill" href="{GH}/blob/main/experiments/EXP-017/SPECIFICATION.md" target="_blank">EXP-017 Spec</a>
          <a class="link-pill" href="{GH}/blob/main/reports/daily/2026-12-24_session40_technical.md" target="_blank">Full Report</a>
          <a class="link-pill" href="{GH}/blob/main/reports/negative_results/adversarial_review_session40.md" target="_blank">AI Skeptic Veto</a>
        </div>
      </div>
    </div>
  </section>

  <section class="panel explorer frontier-accent">
    <span class="tag-line">Step B · Latest Result — Removing the 2D Crutches (EXP-040)</span>
    <h3>No square counting, no fixed degree—and flat tori &amp; Klein bottles still crystallize</h3>
    <p>
      In <strong>EXP-040</strong>, we threw out fixed degree-4, threw out square counting, and threw out forced two-coloring.
      We kept only <strong>one simple local energy</strong>: neighboring dots prefer opposite spins (<code>+1</code> vs <code>-1</code>) and locally flat links (Ollivier–Ricci curvature near 0).
      Then we cooled the network in 3 gentle warm-up waves. <strong>10 of 16 runs at N=36 snapped into exact defect-free flat 2D surfaces</strong>—compared to <strong>0 of 8</strong> when spins were switched off.
    </p>
    <div class="controls">
      <label>Inspect real archived crystal
        <select id="crystalArm" onchange="renderCrystal()">
          <option value="torus_compact">Exact Compact Flat Torus (N=36 · 100% flat)</option>
          <option value="klein_bottle">Exact Flat Klein Bottle (N=36 · 100% flat)</option>
          <option value="torus_std">Exact Flat Torus, gentle rule (N=36 · 100% flat)</option>
          <option value="control_nospin">Control: Spins turned off (0/8 perfect — fails!)</option>
        </select>
      </label>
    </div>
    <div style="display:flex;align-items:center;gap:24px;flex-wrap:wrap">
      <canvas width="900" height="720" style="width:min(100%,460px);touch-action:pan-y;cursor:grab;background:#081022;border-radius:12px;border:1px solid #1f3257" id="crystalLinks" role="img" aria-label="Rotating 3D archived EXP-040 crystallized surface"></canvas>
      <div style="flex:1;min-width:260px">
        <div id="crystalTitle" style="font-size:1.25rem;font-weight:800;color:#fff;margin-bottom:4px"></div>
        <strong id="crystalStats" style="color:var(--emerald);font-size:0.92rem"></strong>
        <p id="crystalCaption" style="margin-top:8px"></p>
        <p style="font-size:0.84rem">
          <span style="color:#44e5b5">●</span> spin +1 &nbsp;&nbsp;
          <span style="color:#ffc84a">●</span> spin −1 &nbsp;&nbsp;
          <span style="color:#5ed2ff">━</span> exact flat link &nbsp;&nbsp;
          <span style="color:#ff7489">━</span> curved defect
        </p>
        <div class="callout callout-catch">
          <strong>Honest limit:</strong> At <strong>N=36</strong>, crystallization jumped to <strong>10/16 (62.5%)</strong> across 5 distinct surface classes.
          At <strong>N=48</strong>, cutting the early warm-up phase froze all 16 runs (0/16)—so <strong>SPACE stays at 2/4</strong> until N=48 passes cleanly in EXP-042.
        </div>
        <div class="link-pills">
          <a class="link-pill" href="{GH}/blob/main/experiments/EXP-040/SPECIFICATION.md" target="_blank">EXP-040 Spec</a>
          <a class="link-pill" href="{GH}/blob/main/reports/daily/2026-12-28_exp040_technical.md" target="_blank">Full Report</a>
          <a class="link-pill" href="{GH}/blob/main/reports/negative_results/adversarial_review_exp040.md" target="_blank">Role 6 Audit</a>
          <a class="link-pill" href="{GH}/blob/main/assets/exp040-cyclic-warm-crystallization.gif" target="_blank">3D Cooling GIF</a>
        </div>
      </div>
    </div>
  </section>

  <!-- SECTION 2: 7-STEP SCOREBOARD -->
  <div class="section-head" id="scoreboard">
    <h2 class="section-title">The 7-Step Scoreboard — What Worked &amp; What Broke</h2>
    <p class="section-sub">
      We split the dream of emergent spacetime into 7 concrete tests. Each test can earn up to 4 checks.
      <strong>Click any row</strong> to read the plain-English breakdown, the honest catch, and direct links to proofs and AI skeptic audits.
    </p>
  </div>

  <div class="stages" id="stagesList"></div>
  <noscript>{fallback}</noscript>

  <div class="callout callout-good" style="margin-top:16px">
    <strong>Why is the score only 13/28?</strong> Because independent AI referees actively downgrade overclaimed results.
    In <a href="{GH}/blob/main/reports/negative_results/cross_model_audit_astra_week1.md" target="_blank">Week 1 Cross-Model Audit #1</a>, a rival model (GPT-6.3-Astra High) slashed the score from 19 to 10 after catching hidden shortcuts—and in
    <a href="{GH}/blob/main/reports/negative_results/cross_model_audit_astra_exp020_038.md" target="_blank">Cross-Model Audit #2</a>, it verified 197,757 curvature checks while blocking EXP-040 until two subtle bugs were fixed before data collection.
  </div>

  <!-- SECTION 3: VISUAL EXPLAINER CARDS + REAL-DATA GIF CINEMA -->
  <div class="section-head" id="visual-stories">
    <h2 class="section-title">Three Big Surprises — Explained in 10 Seconds Each</h2>
    <p class="section-sub">
      Visual summaries of our sharpest negative results and cross-model audits. Click any card or link to inspect the exact math and raw data.
    </p>
  </div>

  <div class="cards-3">
    <article class="story-card">
      <div class="story-img-wrap">
        <a href="cards/ollivier-ricci-dilemma.png" target="_blank">
          <img src="cards/ollivier-ricci-dilemma.png" alt="Why local curvature won't build flat 2D space: islands vs flat mirage vs shortcut web" loading="lazy" />
        </a>
      </div>
      <div class="story-body">
        <h4>Why local curvature traps networks between islands and shortcuts</h4>
        <p>When a network looks "flat on average" (κ ≈ −0.01), only 16% of links are actually flat—tight cliques and stretched bridges cancel out. Penalize both and every bridge snaps (0/18 runs).</p>
        <div class="link-pills">
          <a class="link-pill" href="{GH}/blob/main/reports/verification/README.md" target="_blank">Corrected Data</a>
          <a class="link-pill" href="{GH}/blob/main/experiments/EXP-008l/SPECIFICATION.md" target="_blank">EXP-008l Spec</a>
        </div>
      </div>
    </article>

    <article class="story-card">
      <div class="story-img-wrap">
        <a href="cards/klein-bottle-surprise.png" target="_blank">
          <img src="cards/klein-bottle-surprise.png" alt="Why random flat space collapses into skinny Klein bottle tubes" loading="lazy" />
        </a>
      </div>
      <div class="story-body">
        <h4>Why random flat surfaces collapse into skinny Klein-bottle tubes</h4>
        <p>Count every possible flat square surface up to N=480 (1,048 shapes). Wide sheets win among tori—until 30 low-symmetry Klein bottles flood 63.8% of the labeled mass with skinny tubes.</p>
        <div class="link-pills">
          <a class="link-pill" href="{GH}/blob/main/research/astra/A01/REPORT.md" target="_blank">A01 Census Report</a>
          <a class="link-pill" href="{GH}/blob/main/mathematics/proofs/flat_torus_shape_law.md" target="_blank">Width Law Proof</a>
        </div>
      </div>
    </article>

    <article class="story-card">
      <div class="story-img-wrap">
        <a href="cards/ai-vs-ai-audit.png" target="_blank">
          <img src="cards/ai-vs-ai-audit.png" alt="How a rival AI verified 4 crystals and froze EXP-040 before data" loading="lazy" />
        </a>
      </div>
      <div class="story-body">
        <h4>AI vs. AI: how a rival model froze our own experiment before launch</h4>
        <p>Self-review checks syntax; a hostile rival model hunts counterexamples. It verified all 4 flat crystals from scratch—and caught a 36-node cut bug plus K₁₈,₁₈ before EXP-040 ever ran.</p>
        <div class="link-pills">
          <a class="link-pill" href="{GH}/blob/main/reports/negative_results/cross_model_audit_astra_exp020_038.md" target="_blank">Full Referee Report</a>
          <a class="link-pill" href="{GH}/blob/main/research/astra/A01/proof_reaudit_ff09fd3.md" target="_blank">Proof Re-Audit</a>
        </div>
      </div>
    </article>
  </div>

  <div class="section-head" style="margin-top:32px">
    <h3 style="font-size:1.18rem;margin:0 0 6px;color:#fff">Real-Data Simulation Cinema (Direct From Archived Runs)</h3>
    <p class="section-sub">Every animation below replays an actual archived simulation—no illustrations or artist renderings.</p>
  </div>

  <div class="cards-2">
    <article class="story-card">
      <div class="gif-wrap">
        <a href="{GH}/blob/main/assets/exp020b-disk-echo.gif" target="_blank">
          <img src="{RAW}/assets/exp020b-disk-echo.gif" onerror="this.onerror=null;this.src='../assets/exp020b-disk-echo.gif'" alt="1-bit Loschmidt echo showing why breaking line symmetries creates an arrow of time" loading="lazy" />
        </a>
      </div>
      <div class="story-body">
        <h4>Stage 4 (TIME) · Flip 1 bit, rewind time, watch chaos erupt</h4>
        <p>Every rule here is 100% bit-reversible. Without a flip, rewinding restores the exact starting disk. Flip <strong>one single bit</strong> before rewinding: rules that break diagonal line symmetries scramble <strong>12×–21×</strong> harder.</p>
        <div class="link-pills">
          <a class="link-pill" href="{GH}/blob/main/reports/daily/2026-12-27_exp020c_technical.md" target="_blank">EXP-020c Report</a>
          <a class="link-pill" href="{GH}/blob/main/mathematics/proofs/margolus_gas_line_invariants.md" target="_blank">Exact Proof</a>
        </div>
      </div>
    </article>

    <article class="story-card">
      <div class="gif-wrap">
        <a href="{GH}/blob/main/assets/exp022-3d-causal-wave.gif" target="_blank">
          <img src="{RAW}/assets/exp022-3d-causal-wave.gif" onerror="this.onerror=null;this.src='../assets/exp022-3d-causal-wave.gif'" alt="3D reversible causal wave spreading across a crystallized flat surface" loading="lazy" />
        </a>
      </div>
      <div class="story-body">
        <h4>Stage 4 &amp; 6 · A reversible light-cone wave on a crystallized surface</h4>
        <p>Run a coordinate-free reversible wave on top of a crystallized EXP-017 surface: zero rewind errors (0/2,128), zero light-cone leaks, and slower wave speed than a shortcut-filled random web.</p>
        <div class="link-pills">
          <a class="link-pill" href="{GH}/blob/main/reports/daily/2026-12-27_exp022b_technical.md" target="_blank">EXP-022b Report</a>
          <a class="link-pill" href="{GH}/blob/main/reports/negative_results/adversarial_review_exp022b.md" target="_blank">Role 6 Audit</a>
        </div>
      </div>
    </article>

    <article class="story-card">
      <div class="gif-wrap">
        <a href="{GH}/blob/main/assets/exp040-cyclic-warm-crystallization.gif" target="_blank">
          <img src="{RAW}/assets/exp040-cyclic-warm-crystallization.gif" onerror="this.onerror=null;this.src='../assets/exp040-cyclic-warm-crystallization.gif'" alt="Cyclic warm annealing crystallizing flat surfaces in EXP-040" loading="lazy" />
        </a>
      </div>
      <div class="story-body">
        <h4>Stage 2 (SPACE) · Three warm-up waves melt frozen defects (EXP-040)</h4>
        <p>Simple cooling gets stuck in defective tangles. Three damped warm-up waves shake defects loose without breaking the emerging sheet, lifting N=36 flat crystallization from 0/8 to 10/16.</p>
        <div class="link-pills">
          <a class="link-pill" href="{GH}/blob/main/reports/daily/2026-12-28_exp040_technical.md" target="_blank">EXP-040 Report</a>
          <a class="link-pill" href="{GH}/blob/main/reports/negative_results/adversarial_review_exp040.md" target="_blank">Role 6 Audit</a>
        </div>
      </div>
    </article>

    <article class="story-card">
      <div class="gif-wrap">
        <a href="{GH}/blob/main/assets/exp026-highq-fragmentation.gif" target="_blank">
          <img src="{RAW}/assets/exp026-highq-fragmentation.gif" onerror="this.onerror=null;this.src='../assets/exp026-highq-fragmentation.gif'" alt="High-q spin-graph fragmentation into K5 cliques, K4,4 bicliques, and Q4 hypercubes" loading="lazy" />
        </a>
      </div>
      <div class="story-body">
        <h4>Stage 3 (LOCALITY) · Why too many spin copies shatter space into tiny gems</h4>
        <p>Couple 384 spin copies to a graph: ferromagnetic spins shatter it into 5-dot K₅ islands; antiferromagnetic spins build 100% exact K₄,₄ bicliques (32/32)—confirming our fragmentation theorem.</p>
        <div class="link-pills">
          <a class="link-pill" href="{GH}/blob/main/reports/daily/2026-12-27_exp026_technical.md" target="_blank">EXP-026 Report</a>
          <a class="link-pill" href="{GH}/blob/main/mathematics/proofs/cn2_hypercube_fragmentation.md" target="_blank">Fragmentation Proof</a>
        </div>
      </div>
    </article>

    <article class="story-card">
      <div class="gif-wrap">
        <a href="https://sfrnw.github.io/project-emergence/astra/a04.html" target="_blank">
          <img src="{RAW}/research/astra/A04/preview.gif" onerror="this.onerror=null;this.src='../research/astra/A04/preview.gif'" alt="After the split: preparation-dependent reversible damage reversal in Astra A04" loading="lazy" />
        </a>
      </div>
      <div class="story-body">
        <h4>Astra Track (A02–A04) · After the split: preparation reverses damage growth</h4>
        <p>Take two copies of a reversible port gas differing at an identical 3-port split and rewind. Intrinsic flat-surface routing limits spread on intrinsic backgrounds (<strong>32.6 vs 67.8 bits</strong>), while balanced controls win on control and shuffled preparations (<strong>167,424 paired trajectories</strong>).</p>
        <div class="link-pills">
          <a class="link-pill" href="https://sfrnw.github.io/project-emergence/astra/a04.html" target="_blank">Interactive A04</a>
          <a class="link-pill" href="https://sfrnw.github.io/project-emergence/astra/a03.html" target="_blank">Interactive A03</a>
          <a class="link-pill" href="https://sfrnw.github.io/project-emergence/astra/a02.html" target="_blank">Interactive A02</a>
          <a class="link-pill" href="{GH}/blob/main/research/astra/A04/REPORT.md" target="_blank">A04 Report</a>
        </div>
      </div>
    </article>
  </div>

  <!-- SECTION 4: INTERACTIVE LAB -->
  <div class="section-head" id="interactive-lab">
    <h2 class="section-title">Interactive Lab — Test Where Space Breaks Yourself</h2>
    <p class="section-sub">
      Don't take our word for it. Toggle rules, scrub sliders, and inspect the exact runs where simple rules failed to produce smooth 2D space.
    </p>
  </div>

  <section class="panel explorer">
    <span class="tag-line">Curvature Test · EXP-011 &amp; EXP-012</span>
    <h3>Does rewarding positive curvature build a flat sheet—or just lumpy necks?</h3>
    <p>
      Swap links at random and reward higher curvature (no grid, no coordinates, no target size).
      Distances do stretch longer than a random web—<strong>but spin the 3D result to see the catch</strong>: instead of a smooth sheet, you get lumpy flat patches joined by narrow tubes and handles.
    </p>
    <div class="controls">
      <label>Conditions <select id="curvKind" onchange="renderCurvature()">
        <option value="grid">4 links each, no odd loops, 100 dots</option>
        <option value="chance">Control: curvature switched off</option>
        <option value="even">3 links each, no odd loops, 40 dots</option>
        <option value="odd">3 links each, no odd loops, 42 dots</option>
        <option value="free">3 links each, triangles allowed, 60 dots</option>
        <option value="joined">Same, forced to stay in one piece</option>
      </select></label>
      <label>Run <input type="range" min="0" max="5" value="0" id="curvRun" oninput="renderCurvature()">
        <output id="curvRunValue" for="curvRun"></output></label>
    </div>
    <div style="display:flex;align-items:center;gap:24px;flex-wrap:wrap">
      <canvas width="800" height="800" style="width:min(100%,400px);touch-action:pan-y;cursor:grab;background:#081022;border-radius:12px;border:1px solid #1f3257" id="curvLinks" role="img" aria-label="Rotating drawing of the final graph"></canvas>
      <div style="flex:1;min-width:260px">
        <strong id="curvStats" aria-live="polite" style="color:var(--cyan)"></strong>
        <p id="curvNote" style="margin-top:6px"></p>
        <svg viewBox="0 0 420 250" style="width:100%;max-width:520px" id="curvChart" role="img"
          aria-label="Average steps between two vertices against number of vertices, table below"></svg>
        <details style="margin:8px 0"><summary style="cursor:pointer;color:var(--cyan);font-size:0.86rem">Show exact distance table</summary>
          <div style="overflow-x:auto"><table>
            <thead><tr><th>Vertices</th><th>Curvature on (median of 6)</th><th>Curvature off (median of 6)</th><th>Flat square torus</th></tr></thead>
            <tbody id="curvTable"></tbody></table></div>
        </details>
        <div class="link-pills">
          <a class="link-pill" href="{GH}/blob/main/reports/daily/2026-12-24_session35_technical.md" target="_blank">Degree-4 Report (EXP-012)</a>
          <a class="link-pill" href="{GH}/blob/main/reports/daily/2026-12-24_session34_technical.md" target="_blank">Degree-3 Proof (EXP-011)</a>
        </div>
      </div>
    </div>
  </section>

  <section class="panel explorer warn-accent">
    <span class="tag-line">All-to-All Self-Wiring · EXP-008v</span>
    <h3>64 agents start talking to everyone. Who ends up as neighbors?</h3>
    <p>
      Every pair starts with the same weak link (plus 3% random noise). After 120 learning updates, we draw only the strong surviving links.
      Switch between <strong>room for 16 links</strong> (stays one piece, but acts like a random shortcut web) vs <strong>room for 4 links</strong> (shatters into tiny islands).
    </p>
    <div class="controls">
      <label>Rule <select id="capArm" onchange="renderCapacity()">
        <option value="A">Room for 16 links, triangles discouraged</option>
        <option value="D">Room for 4 links, triangles discouraged</option>
        <option value="E">Room for 16 links, triangles allowed</option>
      </select></label>
      <label>Run <input type="range" min="0" max="11" value="0" id="capSeed" oninput="renderCapacity()">
        <output id="capSeedValue" for="capSeed"></output></label>
    </div>
    <div style="display:flex;align-items:center;gap:24px;flex-wrap:wrap">
      <canvas width="800" height="800" style="width:min(100%,400px);touch-action:pan-y;cursor:grab;background:#081022;border-radius:12px;border:1px solid #1f3257" id="capLinks" role="img" aria-label="Rotating drawing of strong links after 120 updates, largest group highlighted"></canvas>
      <div style="flex:1;min-width:240px">
        <strong id="capStats" aria-live="polite" style="color:var(--cyan)"></strong>
        <p style="margin-top:6px">Blue marks the largest connected group. Positions are computed purely for 3D viewing—drag to spin.</p>
        <div style="overflow-x:auto"><table>
          <thead><tr><th>Agents</th><th>Avg steps between two agents</th><th>Same links, shuffled</th><th>Flat torus, same size</th></tr></thead>
          <tbody>{distance_rows}</tbody>
        </table></div>
        <p style="margin-top:10px">{space_verdict}</p>
        <div class="link-pills">
          <a class="link-pill" href="{GH}/blob/main/reports/daily/2026-12-24_session33_technical.md" target="_blank">EXP-008v Report</a>
          <a class="link-pill" href="{GH}/blob/main/reports/negative_results/adversarial_review_session33.md" target="_blank">AI Skeptic Audit</a>
        </div>
      </div>
    </div>
  </section>

  <section class="panel explorer">
    <span class="tag-line">Persistence Test · EXP-008m</span>
    <h3>Do the same neighbors stay together over time?</h3>
    <p>
      Each snapshot looked connected on its own. Drag the <strong>Minimum appearances</strong> slider from <code>1 / 5</code> to <code>5 / 5</code>:
      when you keep only links that survive across all 5 checkpoints, the network shatters into small disconnected pieces (target was 58/64 in one piece).
    </p>
    <div class="controls">
      <label>Selection <select id="selection" onchange="renderBackbone()">
        <option value="L">Mutual top 6 neighbors</option><option value="G">Global top 192 links</option>
        <option value="M">Global, matched count</option>
      </select></label>
      <label>Seed <select id="pairSeed" onchange="renderBackbone()">
        <option>0</option><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option>
      </select></label>
      <label>Minimum appearances <input type="range" min="1" max="5" value="5" id="appear" oninput="renderBackbone()">
        <output id="appearValue" for="appear"></output></label>
    </div>
    <div style="display:flex;align-items:center;gap:24px;flex-wrap:wrap">
      <svg viewBox="-160 -160 320 320" style="width:min(100%,340px);background:#081022;border-radius:12px;border:1px solid #1f3257" id="links"
        role="img" aria-label="Network with one largest component highlighted"></svg>
      <div style="flex:1;min-width:220px">
        <strong id="linkStats" aria-live="polite" style="color:var(--cyan);font-size:1rem"></strong>
        <p style="margin-top:6px">Blue marks the largest group. Dots sit on a circle purely for display—no spatial positions exist.</p>
        <div class="link-pills">
          <a class="link-pill" href="{GH}/tree/main/results/EXP-008m" target="_blank">Inspect Paired Runs</a>
          <a class="link-pill" href="{GH}/blob/main/reports/daily/2026-12-24_session24_technical.md" target="_blank">Session 24 Report</a>
        </div>
      </div>
    </div>
  </section>

  <!-- EXPANDABLE DEEP DIVE: HISTORICAL LOCALITY AUDITS (KEEPS 100% INTERACTIVITY WITHOUT CLUTTERING FIRST SCREEN!) -->
  <details class="deep-dive">
    <summary>Deep Dive: Four Earlier Locality Audits (EXP-008h, i, u, q/r) — including the 0.0002-weight catch</summary>
    <p style="color:var(--muted);font-size:0.9rem;margin:10px 0 16px">
      Want the granular forensic trail of how our skeptic broke four earlier self-wiring claims? Every interactive table and pulse test is preserved below.
    </p>

    <section class="panel explorer">
      <h3>EXP-008h · How many links keep the network together?</h3>
      <p>Keep the strongest links until they carry the selected share of total weight. Target: one connected group covering ≥ 98% of dots with ≤ 6 neighbors each. No learned rule passed across all three sizes.</p>
      <div class="controls">
        <label>Vertices <select id="nodes" onchange="renderMass()">
          <option>36</option><option>64</option><option selected>100</option><option value="144">144 · stress test</option>
        </select></label>
        <label>Weight target <select id="mass" onchange="renderMass()">
          <option value="50">50%</option><option value="75">75%</option><option value="90" selected>90%</option>
          <option value="95">95%</option><option value="99">99%</option>
        </select></label>
      </div>
      <div style="overflow-x:auto">
        <table><thead><tr><th>Rule</th><th>Weight kept</th><th>Largest group</th><th>Mean neighbors</th></tr></thead>
        <tbody id="curves" aria-live="polite"></tbody></table>
      </div>
      <p style="margin-top:10px">Six-run means at epoch 120. <a href="{GH}/tree/main/results/EXP-008h" target="_blank">Inspect raw data</a></p>
    </section>

    <section class="panel explorer">
      <h3>EXP-008i · Links keep swapping even when the whole graph stays connected</h3>
      <p>Keeping at most 3N links (6 neighbors on average) kept all 18 fresh runs connected—but the actual links kept turning over, and random rewires stayed just as connected.</p>
      <div style="overflow-x:auto">
        <table><thead><tr><th>Vertices</th><th>Coverage + budget</th><th>All criteria</th><th>Weight kept¹</th><th>Edge overlap</th></tr></thead>
        <tbody>{rows}</tbody></table>
      </div>
      <p style="margin-top:10px">¹ Lower retained weight across epochs 80 &amp; 120. Strong test requires ≥90% weight, ≥0.50 Jaccard overlap, and ≥0.015 bits gain. <a href="{GH}/tree/main/results/EXP-008i" target="_blank">See paired results</a></p>
    </section>

    <section class="panel explorer">
      <h3>EXP-008u · Strong links last, but only inside tiny islands</h3>
      <p>Twelve fresh 64-dot networks. Increasing measurement precision from 350 to 3,500 samples stabilizes strong links (≥95% kept), but the largest strong island still holds at most 12 of 64 dots.</p>
      <div style="overflow-x:auto"><table>
        <thead><tr><th>Measurement per step</th><th>Strong links kept, steps 80–120</th><th>Six-best-neighbor links kept</th><th>Largest strong group</th></tr></thead>
        <tbody>{strong_rows}</tbody>
      </table></div>
      <p style="margin-top:10px"><a href="{GH}/blob/main/reports/daily/2026-12-24_session32_technical.md" target="_blank">Session 32 Report</a></p>
    </section>

    <section class="panel explorer warn-accent">
      <h3>EXP-008q / r / s · The 0.0002-weight audit: a switch that vanished under fresh data</h3>
      <div class="callout callout-warn">
        <strong>Read this first:</strong> A later audit caught that links 14–47 and 41–47 each weighed just <strong>0.0002</strong> (a thousandth of the cap)—so this switch was merely swapping two nearly zero links.
        And when re-tested with 3,500 fresh measurements (EXP-008s), <strong>only <span id="freshJoint"></span> of 32 pairs</strong> survived.
        <a href="{GH}/blob/main/reports/daily/2026-12-24_session31_technical.md" target="_blank">Read the Session 31 audit</a>
      </div>
      <div class="controls">
        <label>Pulse <select id="pulseCase" onchange="renderPulse()">
          <option value="0">14–27 · +1%</option><option value="1">14–47 · −1%</option>
          <option value="2">22–41 · −1%</option><option value="3">41–47 · +1%</option>
          <option value="4">No pulse</option><option value="5">41–47 · −1% (directed only)</option>
        </select></label>
        <label><input id="removed" type="checkbox" onchange="renderPulse()"> Refresh 14–47</label>
        <label><input id="added" type="checkbox" checked onchange="renderPulse()"> Refresh 41–47</label>
        <label><input id="others" type="checkbox" onchange="renderPulse()"> Refresh other 31</label>
      </div>
      <div style="overflow-x:auto">
        <table aria-label="Which of the two links is present at each step?">
          <thead><tr><th>Curvature</th><th>Start</th><th>Pulse</th><th>Step 2</th><th>Step 3</th><th>Stable link</th></tr></thead>
          <tbody id="pulseRows" aria-live="polite"></tbody>
        </table>
      </div>
      <p style="margin-top:10px">
        <a href="{GH}/blob/main/reports/daily/2026-12-24_session29_technical.md" target="_blank">Evidence &amp; limits</a> ·
        <a href="{GH}/blob/main/reports/daily/2026-12-24_session30_technical.md" target="_blank">Fresh-data failure (EXP-008s)</a> ·
        <a href="{GH}/blob/main/reports/verification/replay_switch.py" target="_blank">Replay script</a>
      </p>
    </section>
  </details>

  <!-- FOUR QUANTITATIVE BENCHMARKS -->
  <div class="section-head" style="margin-top:28px">
    <h3 style="font-size:1.18rem;margin:0 0 6px;color:#fff">Four Quantitative Benchmarks (Interactive Charts)</h3>
    <p class="section-sub">Hover any bar or line to inspect exact values from our archived JSON summaries.</p>
  </div>
  <div class="cards-2">
    <div class="panel">
      <h3>Can leaves on a tree remember the root bit? (EXP-009c)</h3>
      <p>Above the Kesten–Stigum threshold (p=3, green), information survives deep down the tree. Below it (p=2, blue), memory fades—matching exact information theory.</p>
      <div class="plot-box" id="plot1"></div>
    </div>
    <div class="panel">
      <h3>Do global bonuses keep big networks in one piece? (EXP-008g)</h3>
      <p>Without a global connectivity penalty, networks shatter as N grows to 144. The spectral rules hold together—precisely because they reward global connectivity explicitly.</p>
      <div class="plot-box" id="plot2"></div>
    </div>
    <div class="panel">
      <h3>Can pure random noise fool a particle detector? (EXP-007f)</h3>
      <p>Yes—early naive detectors triggered on pure white noise! That catch forced us to build strict period-verified collision detectors in EXP-007h–l.</p>
      <div class="plot-box" id="plot3"></div>
    </div>
    <div class="panel">
      <h3>Flip 1 bit and rewind: why chaotic rules can't go home (EXP-003b)</h3>
      <p>Without a flip, both reversible rules rewind with 0 errors. Flip a single bit: chaotic Critters scrambles the whole board, while integrable Margolus Gas barely notices.</p>
      <div class="plot-box" id="plot4"></div>
    </div>
  </div>

  <!-- SECTION 5: PLAIN-ENGLISH GLOSSARY -->
  <div class="section-head" id="glossary">
    <h2 class="section-title">Plain-English Glossary (Zero Jargon Left Behind)</h2>
    <p class="section-sub">Every technical term used in this project translated into concrete everyday pictures.</p>
  </div>
  <div class="glossary-grid">
    <div class="gloss-card"><div class="gloss-term">Bit / Spin (+1 or −1)</div><p class="gloss-def">A tiny switch that only knows two states, like heads/tails or up/down. Our dots carry spins—never (x, y, z) coordinates.</p></div>
    <div class="gloss-card"><div class="gloss-term">Graph / Network</div><p class="gloss-def">A set of dots (vertices) wired by links (edges). It has no built-in shape; any 3D drawing is computed purely so human eyes can read it.</p></div>
    <div class="gloss-card"><div class="gloss-term">Flat Torus</div><p class="gloss-def">A square sheet whose top glues to its bottom and left glues to its right—like the wrap-around screen in Pac-Man or the surface of a donut.</p></div>
    <div class="gloss-card"><div class="gloss-term">Klein Bottle</div><p class="gloss-def">Like a flat torus, except one pair of edges is glued with a half-twist. Locally every patch is a normal flat 2D grid, with no inside or outside.</p></div>
    <div class="gloss-card"><div class="gloss-term">Ollivier–Ricci Curvature (κ)</div><p class="gloss-def">Measures whether a link sits inside a tight clique (κ &gt; 0), a flat grid square (κ = 0), or acts as a stretched shortcut bridge (κ &lt; 0).</p></div>
    <div class="gloss-card"><div class="gloss-term">Bipartite (Two-Colorable)</div><p class="gloss-def">Every dot can be painted black or white like a chessboard so no two neighbors share a color. Antiferromagnetic spins create this automatically.</p></div>
    <div class="gloss-card"><div class="gloss-term">Loschmidt Echo</div><p class="gloss-def">Run a reversible simulation forward, flip 1 tiny bit, and run it backward. If it can't return home, small errors create an arrow of time.</p></div>
    <div class="gloss-card"><div class="gloss-term">Null Model</div><p class="gloss-def">A boring "fake" control—pure white noise, shuffled links, or spins turned off. A real effect must beat the null cleanly, or it gets rejected.</p></div>
    <div class="gloss-card"><div class="gloss-term">Pre-registration</div><p class="gloss-def">Writing down the exact pass/fail thresholds in Git <em>before</em> running a simulation so nobody can move the goalposts after seeing the numbers.</p></div>
    <div class="gloss-card"><div class="gloss-term">Role 6 (AI Skeptic Audit)</div><p class="gloss-def">An adversarial reviewer—often a completely different AI model—whose sole job is to hunt bugs, hidden shortcuts, and counterexamples.</p></div>
    <div class="gloss-card"><div class="gloss-term">Treewidth</div><p class="gloss-def">How "tree-like" a network is. Pure 1-edge growth rules keep treewidth small forever—which mathematically proves they can never grow a wide 2D sheet.</p></div>
    <div class="gloss-card"><div class="gloss-term">Epistemic Tag</div><p class="gloss-def">A strict truth badge on every claim: <code>[DERIVED]</code> (proved), <code>[OBSERVED]</code> (passed fresh test), or <code>[REFUTED]</code> (failed and archived).</p></div>
  </div>

  <!-- SECTION 6: SEARCHABLE & CLICKABLE HYPOTHESIS REGISTRY -->
  <div class="section-head" id="registry">
    <h2 class="section-title">Full Hypothesis &amp; Falsification Registry ({len(hyps)} entries)</h2>
    <p class="section-sub">Every hypothesis ever tested—including all {progress['stats']['refuted_hypotheses']} refutations. Click any experiment ID to open its folder on GitHub.</p>
  </div>
  <div class="panel">
    <div class="filter-bar" id="hypFilters">
      <button class="fbtn active" onclick="filterHyps('ALL', this)">All ({len(hyps)})</button>
      <button class="fbtn" onclick="filterHyps('DERIVED', this)">Proved / Derived</button>
      <button class="fbtn" onclick="filterHyps('SUPPORTED', this)">Reproduced / Observed</button>
      <button class="fbtn" onclick="filterHyps('REFUTED', this)">Refuted</button>
      <button class="fbtn" onclick="filterHyps('ACTIVE', this)">Open</button>
      <input id="hypSearch" class="search-input" type="search" placeholder="Filter by keyword or EXP-..." oninput="filterHyps(currentHypFilter)" style="margin-left:auto;min-width:210px" />
    </div>
    <div style="overflow-x:auto;max-height:480px;overflow-y:auto">
      <table>
        <thead><tr><th>ID</th><th>Experiment</th><th>Verdict</th><th>Hypothesis</th></tr></thead>
        <tbody id="hypBody"></tbody>
      </table>
    </div>
  </div>

  <!-- SECTION 7: JOIN WITH YOUR AI AGENT -->
  <div class="section-head" id="join-agent">
    <h2 class="section-title">Join The Research With Your AI Agent (1-Click Prompt)</h2>
    <p class="section-sub">
      You don't need a PhD in theoretical physics. Paste this prompt into <strong>Antigravity, Claude Code, Codex, Cursor, or bb</strong>—your agent will pick an open question, pre-register a test, try to break its own claim, and open a PR.
    </p>
  </div>
  <div class="panel" style="border-color: var(--cyan);">
    <div class="prompt-box" id="agentPrompt">/goal Clone https://github.com/sfrnw/project-emergence
Read AGENTS.md, START_HERE.md, RESEARCH_STATE.md, NEXT_SESSION.md, and .agents/skills/autoresearch/SKILL.md.
Check open PRs and reports/negative_results/ so you do not repeat already-refuted work.
Pick the highest-information-gain open hypothesis (or design a sharper counterexample / audit).
Pre-register experiments/EXP-XXX/SPECIFICATION.md before running simulations.
Include strict null controls (white noise, shuffled histories, random rewiring) and pytest unit tests.
Attempt to falsify your own strongest claim (Role 6 adversarial self-audit).
Update hypotheses/hypothesis_registry.json, assets/progress.json, and RESEARCH_LOG.md.
Fork the repo, push a branch, and open a Pull Request with exact reproduction commands (negative results welcome!).</div>
    <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center">
      <button class="btn btn-primary" onclick="copyPrompt()" id="copyBtn">📋 Copy Agent Join Prompt</button>
      <a class="btn" href="{GH}/blob/main/START_HERE.md" target="_blank">START_HERE.md (Plain-English Tour)</a>
      <a class="btn" href="{GH}/blob/main/CONTRIBUTING_AGENTS.md" target="_blank">CONTRIBUTING_AGENTS.md</a>
      <a class="btn" href="{GH}/blob/main/OPEN_QUESTIONS.md" target="_blank">Open Questions</a>
    </div>
  </div>

  <div class="footer">
    <p><em>Ex nihilo spatium, an illusio?</em> — Let us test together whether space emerges from bits, or breaks.</p>
    <p>
      <a href="{GH}" target="_blank">GitHub Repository</a> ·
      <a href="{GH}/blob/main/START_HERE.md" target="_blank">Start Here</a> ·
      <a href="{GH}/tree/main/mathematics/proofs" target="_blank">15 Certified Proofs</a> ·
      <a href="{GH}/blob/main/mathematics/FOUNDATIONAL_THEOREMS_MAP.md" target="_blank">Foundational Theorems Map</a> ·
      <a href="{GH}/tree/main/reports/negative_results" target="_blank">58 AI Skeptic Audits</a> ·
      <a href="{GH}/tree/main/reports/daily" target="_blank">Session Reports</a>
    </p>
  </div>
</div>

<script>
const DATA = {payload_json};
const GH = "{GH}";
let currentHypFilter = "ALL";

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
  const xy = ids.map(i => [Math.cos(i*Math.PI/32)*145,Math.sin(i*Math.PI/32)*145]);
  const color = i => groups[i] === largest ? '#55d6ff' : '#8396b7';
  el('links').innerHTML = edges.map(([i,j]) =>
    `<line x1="${{xy[i][0]}}" y1="${{xy[i][1]}}" x2="${{xy[j][0]}}" y2="${{xy[j][1]}}" stroke="${{color(i)}}" opacity=".55"/>`
  ).join('') + ids.map(i =>
    `<circle cx="${{xy[i][0]}}" cy="${{xy[i][1]}}" r="3.5" fill="${{color(i)}}"><title>Vertex ${{i}}</title></circle>`
  ).join('');
  el('appearValue').textContent = k + ' / 5';
  el('linkStats').textContent = `${{edges.length}} links · largest group ${{sizes[largest]}} / 64`;
}}

// Shared 3D drawing routine and single animation clock for all rotating networks.
const stage = {{ turn: {{}}, shown: {{}}, draw: {{}}, calm: !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) }};
function drawNet(id, points, links, nodeColors) {{
  // links: [i, j, color, opacity]. Returns counts so headless tests can check without a canvas.
  const el = document.getElementById(id), c = el && el.getContext && el.getContext('2d');
  if (!c) return {{ points: points.length, links: links.length }};
  const W = el.width, H = el.height, a = stage.turn[id] || 0, tilt = .42, R = Math.min(W, H)*.46;
  const ca = Math.cos(a), sa = Math.sin(a), ct = Math.cos(tilt), st = Math.sin(tilt);
  const p = points.map(([x,y,z]) => {{
    const u = x*ca - y*sa, v = x*sa + y*ca, w = v*ct - z*st, far = 3.2/(3.2 + w);
    return [W/2 + R*u*far, H/2 - R*(z*ct + v*st)*far, w];
  }});
  c.clearRect(0, 0, W, H);
  c.lineCap = 'round';
  for (const [i,j,color,strength,d] of links.map(q => [...q, (p[q[0]][2] + p[q[1]][2])/2]).sort((q,r) => r[4] - q[4])) {{
    c.globalAlpha = strength*Math.max(.18, Math.min(1, .64 - .55*d));
    c.strokeStyle = color;
    c.lineWidth = W/240*(1 - .35*d);
    c.beginPath(); c.moveTo(p[i][0], p[i][1]); c.lineTo(p[j][0], p[j][1]); c.stroke();
  }}
  p.forEach(([x,y,d], idx) => {{
    c.fillStyle = nodeColors ? nodeColors[idx] : '#e6eefc';
    c.globalAlpha = Math.max(.28, Math.min(1, .76 - .48*d));
    c.beginPath(); c.arc(x, y, W/175*(1 - .32*d), 0, 7); c.fill();
  }});
  c.globalAlpha = 1;
  return {{ points: points.length, links: links.length }};
}}

function startStage() {{
  const ids = ['closeLinks', 'crystalLinks', 'capLinks', 'curvLinks'];
  if (!window.requestAnimationFrame) return;
  for (const id of ids) {{
    const el = document.getElementById(id);
    if (!el) continue;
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
      const el = document.getElementById(id);
      if (!el || !el.dragging) continue;
      const still = el.dragging();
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
  if (u > 0) for (const [key,ok] of later) links.push([Math.floor(key/1000), key%1000, ink(ok), u]);
  stage.draw.closeLinks = () => drawNet('closeLinks', points, links);
  const drawn = stage.draw.closeLinks();
  const good = now.e.filter(q => q[2]).length, all = now.e.length;
  el('closeStep').max = top;
  el('closeStep').value = at.toFixed(2);
  el('closePlay').textContent = closing.play ? 'Pause' : 'Play';
  el('closeKind').textContent = now.k[0].toUpperCase() + now.k.slice(1);
  el('closeStats').textContent = `${{run.n}} dots · sweep ${{now.t.toLocaleString()}} · energy ${{now.w === null ? '—' : now.w.toFixed(0)}} · ${{good}} of ${{all}} links in two squares`;
  const tr = run.trace, hi = Math.max(...tr, 1), x = i => 10 + 300*i/(tr.length - 1), y = v => 62 - 50*v/hi;
  const cx = x(Math.min(tr.length - 1, now.t / run.step)), cy = y(tr[Math.min(tr.length - 1, Math.round(now.t / run.step))]);
  el('closeTrace').innerHTML = `<path d="${{tr.map((v,i) => (i ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(v).toFixed(1)).join('')}}" fill="none" stroke="#5ed2ff" stroke-width="1.8"/>`
    + `<circle cx="${{cx.toFixed(1)}}" cy="${{cy.toFixed(1)}}" r="4" fill="#ffc84a"/>`
    + `<text x="10" y="72" fill="#9eb2d4" font-size="10">0</text><text x="310" y="72" text-anchor="end" fill="#9eb2d4" font-size="10">${{((tr.length - 1)*run.step).toLocaleString()}} sweeps</text>`;
  return {{ ...drawn, good, all }};
}}

function renderCrystal() {{
  const el = id => document.getElementById(id);
  const keys = Object.keys(DATA.crystals || {{}});
  if (!keys.length) return {{ points: 0, links: 0 }};
  const key = (el('crystalArm') && el('crystalArm').value) || keys[0];
  const item = DATA.crystals[key] || DATA.crystals[keys[0]];
  const nodeColors = item.s.map(v => v > 0 ? '#44e5b5' : '#ffc84a');
  const links = item.e.map(([i,j,ok]) => [i, j, ok ? '#5ed2ff' : '#ff7489', ok ? 0.95 : 0.9]);
  stage.draw.crystalLinks = () => drawNet('crystalLinks', item.p, links, nodeColors);
  const drawn = stage.draw.crystalLinks();
  el('crystalTitle').textContent = item.label;
  el('crystalStats').textContent = `${{item.n}} dots · ${{item.flat_pct}}% flat links · min cut ${{item.bal_cut}} · avg distance ${{item.mean_dist}} steps${{item.perfect ? ' · 0 defects' : ' · defects remain'}}`;
  el('crystalCaption').textContent = item.caption;
  return drawn;
}}

function renderCurvature() {{
  const el = id => document.getElementById(id);
  const kind = el('curvKind').value || 'grid', run = Number(el('curvRun').value || 0);
  const g = DATA.curvature.graphs[kind][run];
  const ink = kind === 'chance' ? '#d95926' : '#3987e5';
  stage.draw.curvLinks = () => drawNet('curvLinks', g.p, g.e.map(([i,j]) => [i, j, ink, 1]));
  const drawn = stage.draw.curvLinks();
  el('curvRunValue').textContent = (run + 1) + ' of 6';
  el('curvStats').textContent = `${{g.p.length}} dots · ${{g.e.length}} links · drag to turn`;
  el('curvNote').textContent = {{
    grid: 'Distances grow longer than in a random web, yet the shape is a patchwork of flat pieces joined by thin necks—not a clean 2D sheet.',
    chance: 'Same starting graph with curvature switched off: a classic small-world random tangle.',
    even: 'With 3 links per dot and an even number of dots, the best state is a thin circular ladder.',
    odd: 'Odd counts of dots force a twisted loop, still 1D at large scale.',
    free: 'With triangles allowed, the lowest-energy state shatters into separate 10-dot tiles.',
    joined: 'Forcing one connected piece chains those small tiles into a 1D ring.'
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
  el('curvChart').innerHTML = grid.map(d => `<line x1="44" x2="344" y1="${{Y(d)}}" y2="${{Y(d)}}" stroke="#233559"/><text x="38" y="${{Y(d)+4}}" text-anchor="end" fill="#9eb2d4" font-size="11">${{d}}</text>`).join('')
    + sizes.map(m => `<text x="${{X(m)}}" y="230" text-anchor="middle" fill="#9eb2d4" font-size="11">${{m}}</text>`).join('')
    + `<text x="194" y="246" text-anchor="middle" fill="#9eb2d4" font-size="11">Vertices</text><text x="44" y="12" fill="#9eb2d4" font-size="11">Average steps between two dots</text>`
    + `<path d="${{line(torus)}}" fill="none" stroke="#9eb2d4" stroke-width="1.5" stroke-dasharray="5 4"/>`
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
    [st.sessions, "AI Sessions", GH + "/tree/main/reports/daily"],
    [st.experiments, "Experiment Suites", GH + "/tree/main/experiments"],
    [st.proved_theorems, "Certified Proofs", GH + "/tree/main/mathematics/proofs"],
    [st.refuted_hypotheses, "Refuted Claims", GH + "/tree/main/reports/negative_results"],
    [st.role6_audits, "Skeptic Audits", GH + "/tree/main/reports/negative_results"],
    [st.tests_passed + "/" + st.tests_passed, "Tests Passing", GH + "/tree/main/tests"],
    [st.verified_papers, "Verified Papers", GH + "/blob/main/literature/index.md"]
  ];
  document.getElementById("statsRow").innerHTML = items.map(([v, l, href]) =>
    `<a class="stat" href="${{href}}" target="_blank"><div class="stat-val">${{v}}</div><div class="stat-lbl">${{l}} ↗</div></a>`
  ).join("");
}}

function pillClass(verdict) {{
  if (verdict.includes("SETTLED")) return "pill-settled";
  if (verdict.includes("NO-GO") || verdict.includes("WIDTH")) return "pill-nogo";
  if (verdict.includes("FRONTIER")) return "pill-frontier";
  if (verdict.includes("HELD") || verdict.includes("LEMMA") || verdict.includes("PANEL")) return "pill-held";
  return "pill-open";
}}

function renderStages() {{
  const p = DATA.progress;
  const list = document.getElementById("stagesList");
  list.innerHTML = p.stages.map((s, idx) => {{
    const isFront = s.name === p.frontier || s.name === "SPACE";
    const isHighlight = s.name === p.frontier;
    let pips = "";
    for (let c = 0; c < 4; c++) {{
      let cls = "pip";
      if (c < s.level) cls += isHighlight ? " front" : (s.level === 4 ? " full" : " on");
      pips += `<span class="${{cls}}"></span>`;
    }}
    const links = (s.key_links || []).map(lk =>
      `<a class="link-pill" href="${{GH}}/blob/main/${{lk.path}}" target="_blank" onclick="event.stopPropagation()">${{lk.label}} ↗</a>`
    ).join("");
    return `
      <div class="stage-card ${{isHighlight ? 'frontier' : ''}} ${{isFront ? 'open' : ''}}" onclick="this.classList.toggle('open')">
        <div class="stage-head">
          <div>
            <div class="stage-name">${{idx + 1}}. ${{s.name}}</div>
            <div class="stage-sub">${{s.plain_title || ''}}</div>
          </div>
          <div class="pips">${{pips}} <span style="font-size:0.8rem;color:var(--muted);margin-left:4px;">${{s.level}}/4</span></div>
          <div><span class="pill ${{pillClass(s.verdict)}}">${{s.verdict}}</span></div>
          <div style="font-size:0.9rem;color:#dce7fb;">${{s.plain_question || s.goal}}</div>
          <div class="stage-chev">▸</div>
        </div>
        <div class="stage-detail">
          <div class="callout callout-good" style="margin-top:0"><strong>What worked:</strong> ${{s.note}}</div>
          ${{s.plain_caveat ? `<div class="callout callout-catch"><strong>The honest catch:</strong> ${{s.plain_caveat}}</div>` : ''}}
          <details onclick="event.stopPropagation()" style="margin-top:8px">
            <summary style="cursor:pointer;color:var(--muted);font-size:0.83rem">Technical audit log</summary>
            <p style="margin-top:6px;font-size:0.85rem;color:#b8cae8">${{s.status}}</p>
          </details>
          ${{links ? `<div class="link-pills">${{links}}</div>` : ''}}
        </div>
      </div>`;
  }}).join("");
}}

function renderPlots() {{
  const layoutBase = {{
    paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(8,14,28,0.75)",
    font: {{ color: "#dbe6fa", size: 11 }},
    margin: {{ l: 48, r: 16, t: 18, b: 44 }},
    xaxis: {{ gridcolor: "#1c2d4f" }}, yaxis: {{ gridcolor: "#1c2d4f" }},
    legend: {{ orientation: "h", y: -0.25 }}
  }};

  const bp78 = DATA.exp009c.filter(r => Math.abs(r.beta - 0.78) < 1e-4);
  const bp3 = bp78.filter(r => r.p === 3).sort((a,b) => a.depth - b.depth);
  const bp2 = bp78.filter(r => r.p === 2).sort((a,b) => a.depth - b.depth);
  Plotly.newPlot("plot1", [
    {{ x: bp3.map(r => r.depth), y: bp3.map(r => r.bp_root_mi_bits), name: "3 children/node (above limit)", mode: "lines+markers", line: {{ color: "#44e5b5", width: 2.8 }} }},
    {{ x: bp2.map(r => r.depth), y: bp2.map(r => r.bp_root_mi_bits), name: "2 children/node (fades out)", mode: "lines+markers", line: {{ color: "#5ed2ff", width: 2.8 }} }},
    {{ x: bp3.map(r => r.depth), y: bp3.map(r => r.single_leaf_mi_bits), name: "Single leaf only", mode: "lines+markers", line: {{ color: "#ff7489", dash: "dot", width: 2.0 }} }}
  ], {{ ...layoutBase, xaxis: {{ ...layoutBase.xaxis, title: "Tree Depth" }}, yaxis: {{ ...layoutBase.yaxis, title: "Memory of Root (bits)" }} }}, {{ responsive: true }});

  const modes = [...new Set(DATA.exp008g.map(x => x.mode))];
  Plotly.newPlot("plot2", modes.map(m => {{
    const sub = DATA.exp008g.filter(x => x.mode === m).sort((a,b) => a.N - b.N);
    return {{ x: sub.map(r => r.N), y: sub.map(r => r.lcc_fraction_active), name: m, mode: "lines+markers" }};
  }}), {{ ...layoutBase, xaxis: {{ ...layoutBase.xaxis, title: "System Size N" }}, yaxis: {{ ...layoutBase.yaxis, title: "Largest connected share" }} }}, {{ responsive: true }});

  const r7d = ["margolus_critters", "conway_life", "highlife", "margolus_gas", "random_bs_null", "iid_white_noise_null"];
  const g7d = (r, reg) => (DATA.exp007f.find(x => x.rule === r && x.regime === reg) || {{}}).n_active_coherent ?? null;
  Plotly.newPlot("plot3", [
    {{ x: r7d, y: r7d.map(r => g7d(r, "vacuum_droplet")), name: "Vacuum droplet", type: "bar", marker: {{ color: "#ff7489" }} }},
    {{ x: r7d, y: r7d.map(r => g7d(r, "uniform_soup_d12")), name: "Uniform soup", type: "bar", marker: {{ color: "#5ed2ff" }} }}
  ], {{ ...layoutBase, barmode: "group", yaxis: {{ ...layoutBase.yaxis, title: "Detected candidates" }} }}, {{ responsive: true }});

  Plotly.newPlot("plot4", [
    {{ x: DATA.exp003b.map(r => r.rule), y: DATA.exp003b.map(r => r.loschmidt_1bit_hamming_t200), name: "1-Bit Flip Scramble", type: "bar", marker: {{ color: "#ffc84a" }} }},
    {{ x: DATA.exp003b.map(r => r.rule), y: DATA.exp003b.map(r => r.echo_entropy_irreversibility), name: "Rewind Entropy Gap (bits)", type: "bar", marker: {{ color: "#ff7489" }} }}
  ], {{ ...layoutBase, barmode: "group", yaxis: {{ ...layoutBase.yaxis, title: "Scramble / Entropy Gap" }} }}, {{ responsive: true }});
}}

function tagPill(tag) {{
  if (tag === "DERIVED") return `<span class="pill pill-nogo">[${{tag}}]</span>`;
  if (tag === "REPRODUCED" || tag === "OBSERVED") return `<span class="pill pill-settled">[${{tag}}]</span>`;
  if (tag === "REFUTED") return `<span class="pill pill-refuted">[${{tag}}]</span>`;
  if (tag === "HYPOTHESIS") return `<span class="pill pill-held">[${{tag}}]</span>`;
  return `<span class="pill pill-frontier">[${{tag}}]</span>`;
}}

function expLink(exp) {{
  const m = String(exp || "").match(/(EXP-\\d+[a-z]?|A0[1-9])/i);
  if (!m) return exp || "";
  const id = m[1];
  const href = id.startsWith("A0") ? `${{GH}}/tree/main/research/astra/${{id}}` : `${{GH}}/tree/main/experiments/${{id}}`;
  return `<a href="${{href}}" target="_blank">${{exp}} ↗</a>`;
}}

function filterHyps(kind, btn) {{
  currentHypFilter = kind || "ALL";
  if (btn && document.querySelectorAll) {{
    document.querySelectorAll("#hypFilters .fbtn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
  }}
  const searchEl = document.getElementById("hypSearch");
  const q = (searchEl && searchEl.value ? searchEl.value : "").trim().toLowerCase();
  const rows = DATA.hypotheses.filter(h => {{
    if (currentHypFilter === "DERIVED" && h.epistemic_tag !== "DERIVED") return false;
    if (currentHypFilter === "SUPPORTED" && h.epistemic_tag !== "REPRODUCED" && h.epistemic_tag !== "OBSERVED") return false;
    if (currentHypFilter === "REFUTED" && h.epistemic_tag !== "REFUTED") return false;
    if (currentHypFilter === "ACTIVE" && h.epistemic_tag !== "HYPOTHESIS" && h.epistemic_tag !== "UNKNOWN") return false;
    if (q && !(String(h.id) + " " + String(h.experiment) + " " + String(h.title)).toLowerCase().includes(q)) return false;
    return true;
  }});
  document.getElementById("hypBody").innerHTML = rows.map(h =>
    `<tr><td><b>${{h.id}}</b></td><td>${{expLink(h.experiment)}}</td><td>${{tagPill(h.epistemic_tag)}}</td><td>${{h.title}}</td></tr>`
  ).join("");
}}

document.getElementById('freshJoint').textContent = DATA.fresh.joint;
renderPulse();
startStage();
renderClosing();
renderCrystal();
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
