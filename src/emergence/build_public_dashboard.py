"""Build the zero-install public interactive web dashboard (docs/index.html) for GitHub Pages.

Designed as a living print science magazine: warm uncoated book paper (#FBF9F3), editorial serif
typography (Newsreader + IBM Plex Sans/Mono), two-ink offset print accents (vermilion #D8402B &
blue #1F56A5, yellow and teal; pink and cyan for compared quantities), clickable inline glossary terms, numbered margin sidenotes,
open-air interactive 3D figures, quiet expandable technical drawers, and LaTeX booktabs tables.
"""

from __future__ import annotations

import csv
from datetime import date
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
DOCS.mkdir(parents=True, exist_ok=True)
GH = "https://github.com/sfrnw/project-emergence"
RAW = "https://raw.githubusercontent.com/sfrnw/project-emergence/main"


def latest_month():
    """Month of the newest daily report, for the cover."""
    newest = max(p.name[:10] for p in (Path(__file__).resolve().parents[2]/"reports/daily").glob("20??-??-??_*.md"))
    return f"{date.fromisoformat(newest):%B %Y}"


def recent_issues(count):
    """Render the five newest notebook records in both publication formats."""
    from emergence import build_notebook as notebook

    # Read the text without rendering all the interactive figures a second time.
    records = [r for path in sorted(notebook.SOURCES.glob("[0-9]*.json"))
               for r in json.loads(path.read_text(encoding="utf-8"))]
    if [r["n"] for r in records] != list(range(1, count + 1)):
        raise ValueError("Check notebook numbering against the session count")
    home, readme = [], []
    for r in reversed(records[-5:]):
        n = r["n"]
        path = "notebook/" + notebook.link(n)
        _, links, _ = notebook.sources(n)
        review = next(url for label, url in links if label.startswith("Independent review"))
        home.append(
            f'<li><a href="{path}"><span>№ {n}</span>{escape(r["title"])}</a>'
            f'<div>{escape(r["lead"])} <a href="{escape(review)}" '
            f'aria-label="Independent review of entry {n}">Review ↗</a></div></li>'
        )
        title = r["title"].replace("[", "\\[").replace("]", "\\]")
        readme.append(
            f'- [**№ {n} · {title}**](https://sfrnw.github.io/project-emergence/{path}) '
            f'{r["lead"]} [Review]({review.removeprefix(notebook.GH)})'
        )
    return "\n".join(home), "\n".join(readme)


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
         "Started as a random tangle of 36 dots. No 2D grid, no square counting, no fixed degree—only alternating spins and local flatness. Closed into a compact donut (100% flat links, min bisection cut 16)."),
        ("klein_bottle", "cyclic_warm_eta05", 36, 2, "Exact Flat Klein Bottle",
         "The exact same local rule spontaneously formed a non-orientable Klein bottle (a donut with a half-twisted seam). 100% flat links, zero defects, exact checkerboard spins."),
        ("torus_std", "cyclic_warm_eta05", 36, 0, "Exact Flat Torus (Standard)",
         "Another fresh random start under gentle local congestion (eta = 0.5). Closed into a defect-free flat 2D torus with 72 of 72 flat links and 100% alternating spins."),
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
            deg = a.sum(axis=1)
            edges = []
            for i, j in g.edges():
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


def exchange_panel():
    """Draw each measured terminal graph in its own intrinsic distance layout."""
    import networkx as nx
    import numpy as np
    from emergence.layout3d import packed, positions

    labels = {"lambda_hremd_local_2d": "Exchange", "single_replica_local_ref": "Single",
              "lambda_hremd_spinless_ctrl": "No spins"}
    root = ROOT / "results/EXP-070"
    items = []
    with np.load(root / "final_graphs.npz") as archive, (root / "runs.csv").open(encoding="utf-8") as file:
        for row in csv.DictReader(file):
            arm, n, seed = row["arm"], int(row["n"]), int(row["seed"])
            key = f"{arm}_N{n}_s{seed}"
            g = nx.from_numpy_array(archive["A_" + key])
            spins = [] if arm == "lambda_hremd_spinless_ctrl" else archive["S_" + key][0].tolist()
            items.append(dict(label=f"{labels[arm]} · {n} dots · seed {seed}",
                              p=packed(positions(g)), e=list(g.edges), s=spins,
                              shape=row["a01_key"], rms=round(float(row["rms_kappa"]), 4),
                              d4=sum(deg == 4 for _, deg in g.degree())))
    return items


def gravity_panel():
    """Validate all saved EXP-062c snapshots before displaying them."""
    import networkx as nx
    import numpy as np
    from emergence.layout3d import packed

    names = {
        "coupled_2p": "Pair · coupling on",
        "null_g0_2p": "Pair · coupling off",
        "coupled_1p_halo": "One particle · coupling on",
        "frozen_flat_g475_2p": "Pair · fixed flat network",
    }
    # The frozen control reuses the dynamic movie tags to align the panels.
    # Its actual warm-up round numbers come from run_frozen_flat_control().
    warmup = {"p1": 10, "p3": 20, "p5": 30, "rx_0400": 40,
              "rx_0800": 52, "rx_1200": 66, "rx_1600": 80}
    tags = ["init", *warmup, *(f"eq_{i:02d}" for i in range(3, 31, 3))]
    movies = _load("results/EXP-062c/movie_trajectories.json")
    runs = []
    with np.load(ROOT / "results/EXP-062c/final_graphs.npz") as archive:
        for arm, name in names.items():
            key = f"{arm}_N36_s0"
            frames = []
            for tag, snap in zip(tags, movies[key], strict=True):
                graph = nx.empty_graph(36)
                graph.add_weighted_edges_from(snap["edges"])
                phi = np.array(snap["phi"])
                marked = np.flatnonzero(phi).tolist()
                if (snap["label"] != tag or len(graph) != 36 or not nx.is_connected(graph)
                        or nx.number_of_selfloops(graph) or graph.size() != len(snap["edges"])
                        or phi.shape != (36,) or not np.isin(phi, [0, 1]).all()
                        or len(marked) != (1 if arm == "coupled_1p_halo" else 2)):
                    raise ValueError(f"Invalid EXP-062c snapshot {key} {tag}")
                path = nx.shortest_path(graph, *marked) if len(marked) == 2 else []
                sums = np.array([graph.degree(i, weight="weight") for i in graph])
                # Edge and vertex curvatures were independently rounded to four decimals.
                errors = (np.array([graph.degree(i) for i in graph]) + 1) * 0.00005 + 1e-10
                if (len(path) - 1 != snap["d12"] or np.any(abs(sums - snap["R"]) > errors)
                        or abs(sums[marked].mean() - snap["R_matter"]) > errors[marked].mean()
                        or round(sum(d == 4 for _, d in graph.degree()) / 36, 4) != snap["frac_d4"]):
                    raise ValueError(f"Inconsistent EXP-062c measurements {key} {tag}")
                if tag == "init":
                    phase = "Start"
                elif tag.startswith("eq_"):
                    phase = f"Sample {int(tag[3:])} of 30"
                elif arm == "frozen_flat_g475_2p":
                    phase = f"Warm-up round {warmup[tag]}"
                elif tag.startswith("rx_"):
                    phase = f"Exchange round {int(tag[3:])}"
                else:
                    phase = f"Cooling stage {tag[1:]}"
                # The runner stores layout3d.positions(graph, before=previous) for
                # each individual snapshot. Preserve the replayed camera alignment.
                xyz = np.asarray(snap["pts"])
                if xyz.shape != (36, 3) or not np.isfinite(xyz).all() or not xyz.any():
                    raise ValueError(f"Invalid EXP-062c layout {key} {tag}")
                frames.append(dict(phase=phase, p=packed(xyz), e=list(graph.edges), marked=marked,
                                   path=path, T=snap["T"], curvature=snap["R_matter"]))
            if (not np.array_equal(nx.to_numpy_array(graph, weight=None), archive[key + "__A"])
                    or not np.array_equal(phi, archive[key + "__phi"])
                    or not np.allclose(snap["R"], archive[key + "__R"], rtol=0, atol=0.00005)):
                raise ValueError(f"EXP-062c movie and terminal archive differ for {key}")
            runs.append(dict(key=key, label=name, frames=frames))
    return runs


def build_dashboard() -> Path:
    FIGURES_JS = (ROOT / 'reports/notebook/figures.js').read_text(encoding='utf-8')
    FILM_CSS = (ROOT / 'reports/notebook/film.css').read_text(encoding='utf-8')
    from emergence.passage_panel import passage_panel, PASSAGE_HTML, PASSAGE_JS
    from emergence.walker_panel import walker_panel, WALKER_HTML, WALKER_JS
    from emergence.occupancy_panel import occupancy_panel, crossed_panel, marked_panel, OCCUPANCY_HTML, OCCUPANCY_JS
    from emergence.transport_panel import transport_panel, TRANSPORT_HTML, TRANSPORT_JS
    from emergence.binding_panel import binding_panel, BINDING_HTML, BINDING_JS
    progress = _load("assets/progress.json")
    hyps = _load("hypotheses/hypothesis_registry.json").get("hypotheses", [])
    # Keep historical records intact and use subject labels in the public view.
    for h in hyps:
        h["title"] = h.get("title", "").replace("Astra Amendment 1", "Amendment 1").replace(
            "Astra Audit #2", "Independent audit #2")
    for stage in progress["stages"]:
        for item in stage.get("key_links", []):
            if item.get("label") == "Astra Audit #2":
                item["label"] = "Independent audit #2"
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
        "exchange": exchange_panel(),
        "gravity": gravity_panel(),
        "binding": binding_panel(ROOT),
        "transport": transport_panel(ROOT),
        "orders": transport_panel(ROOT, "070c"),
        "occupancy": occupancy_panel(ROOT),
        "passage": passage_panel(ROOT),
        "walker": walker_panel(ROOT),
        "crossed": crossed_panel(ROOT),
        "marked": marked_panel(ROOT),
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
    exchange_options = "".join(f'<option value="{i}">{escape(item["label"])}</option>'
                               for i, item in enumerate(payload["exchange"]))
    gravity_options = "".join(f'<option value="{i}">{escape(item["label"])}</option>'
                              for i, item in enumerate(payload["gravity"]))
    stages = progress["stages"]
    stats = progress["stats"]
    count = f"{sum(s['level'] for s in stages)}/{4 * len(stages)}"
    description = f"{count} evidence checks credited after independent review. The score tracks audited evidence, not scientific completion."
    fallback = "".join(f"<p><b>{s['name']} {s['level']}/4</b> {escape(s.get('plain_note') or s['note'])}</p>" for s in stages)

    # Sync the plain-English clickable evidence table in README.md
    readme = ROOT / "README.md"
    readme_text = readme.read_text(encoding="utf-8")
    latest_html, latest_md = recent_issues(stats["sessions"])
    before, remainder = readme_text.split("<!-- recent:start -->")
    _, after = remainder.split("<!-- recent:end -->")
    readme_text = before + "<!-- recent:start -->\n\n" + latest_md + "\n\n<!-- recent:end -->" + after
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
            safe_note = s["note"].replace("|", "\\|")
            table.append(f"| {stage_cell} | **{s['level']}/4** | {safe_note} | {link_cell} |")
        readme_text = before + "<!-- evidence:start -->\n" + "\n".join(table) + "\n<!-- evidence:end -->" + after
    readme.write_text(readme_text, encoding="utf-8")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Project Emergence — Can Space, Time, and Particles Grow Out of Simple Bits?</title>
  <meta name="description" content="A living computational physics notebook testing whether flat 2D space, an arrow of time, and lasting particles can emerge from simple bits—with interactive 3D models, {stats['proved_theorems']} proofs, and {stats['role6_audits']} skeptic audits." />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;0,6..72,700;1,6..72,400;1,6..72,600&family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&family=Zilla+Slab:ital,wght@0,700;1,700&display=swap" rel="stylesheet" />
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <style>
    :root {{
      --paper: #FBF9F3;
      --paper-tint: #F4EFE2;
      --paper-plate: #F5F1E6;
      --ink: #1B1A18;
      --ink-soft: #4A453D;
      --muted: #6E685C;
      --rule: #DCD4C2;
      --rule-light: #E8E1D1;
      --red: #D8402B;
      --blue: #1F56A5;
      --ochre: #D9A41E;
      --teal: #2F8F83;
      --yellow: #F3C63F;
      --pink: #D6338A;
      --cyan: #1C8FCB;
      --slab: "Zilla Slab", Rockwell, "Roboto Slab", Georgia, serif;
      --serif: "Newsreader", Georgia, "Palatino Linotype", serif;
      --sans: "IBM Plex Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      --mono: "IBM Plex Mono", Consolas, Menlo, monospace;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0; padding: 0;
      background: var(--paper);
      color: var(--ink);
      font-family: var(--serif);
      font-size: 17px;
      line-height: 1.68;
      -webkit-font-smoothing: antialiased;
    }}
    a {{
      color: var(--blue);
      text-decoration: none;
      border-bottom: 1px solid rgba(31, 86, 165, 0.32);
      transition: border-color 0.15s;
    }}
    a:hover {{ border-bottom-color: var(--blue); }}

    /* Quiet sticky print masthead */
    .mast-wrap {{
      position: sticky; top: 0; z-index: 40;
      background: rgba(251, 249, 243, 0.96);
      backdrop-filter: blur(6px);
      border-bottom: 2px solid var(--ink);
    }}
    .mast-wrap::after {{
      content: none;
    }}
    .mast {{
      max-width: 1060px; margin: 0 auto; padding: 11px 24px 9px;
      display: flex; flex-wrap: wrap; gap: 10px 20px; align-items: baseline; justify-content: space-between;
    }}
    .brand {{
      font: italic 700 1.62rem/1 var(--slab); letter-spacing: -0.035em;
      color: var(--ink); border-bottom: none;
    }}
    .brand:hover {{ color: var(--red); }}
    .nav-links {{
      display: flex; flex-wrap: wrap; gap: 16px; align-items: baseline;
      font-family: var(--sans); font-size: 0.82rem; font-weight: 500;
    }}
    .nav-links a {{ color: var(--ink-soft); border-bottom: 1px solid transparent; }}
    .nav-links a:hover {{ color: var(--red); border-bottom-color: var(--red); }}

    @media (max-width: 880px) {{
      .nav-links {{ flex-wrap: nowrap; overflow-x: auto; white-space: nowrap; scrollbar-width: none; max-width: 100%; }}
    }}
    .page {{ max-width: 1060px; margin: 0 auto; padding: 34px 24px 80px; }}

    /* Two-column print magazine spread: prose + right marginalia */
    .spread {{
      display: grid;
      grid-template-columns: minmax(0, 680px) minmax(210px, 270px);
      gap: 48px;
      align-items: start;
    }}
    @media (max-width: 880px) {{
      .spread {{ grid-template-columns: 1fr; gap: 22px; }}
      .page {{ padding: 24px 18px 64px; }}
    }}

    /* Editorial typography */
    .rubric {{
      font-family: var(--sans); font-size: 0.82rem; font-weight: 600;
      color: var(--red); margin-bottom: 8px;
    }}
    h1 {{
      font-family: var(--serif); font-size: clamp(2rem, 4.1vw, 2.75rem);
      font-weight: 700; line-height: 1.09; letter-spacing: -0.02em;
      margin: 0 0 14px; color: #141210;
    }}
    .deck {{
      font-family: var(--sans); font-size: 1rem; font-weight: 600; line-height: 1.52;
      color: var(--ink); margin: 0 0 22px;
    }}
    p {{ margin: 0 0 16px; color: #22201C; }}
    h2 {{
      font-family: var(--serif); font-size: 1.5rem; font-weight: 700;
      line-height: 1.2; margin: 52px 0 16px; padding: 9px 0; color: #141210;
      border-top: 4px solid var(--red); border-bottom: 4px solid var(--blue);
      scroll-margin-top: 62px;
    }}
    h2 .sec-num {{ color: var(--red); font-style: italic; margin-right: 8px; font-weight: 600; }}
    h3 {{
      font-family: var(--serif); font-size: 1.26rem; font-weight: 700;
      line-height: 1.25; margin: 26px 0 8px; color: #141210;
    }}
    .sec-lead {{
      font-family: var(--sans); font-size: 0.93rem; color: var(--ink-soft);
      margin: 0 0 18px; line-height: 1.58;
    }}

    /* Clickable inline glossary terms & footnote markers */
    button.term {{
      all: unset; cursor: pointer; color: var(--blue);
      border-bottom: 1.5px dotted var(--blue);
      transition: background 0.15s;
    }}
    button.term:hover, button.term.active {{ background: rgba(31, 86, 165, 0.09); }}
    button.fn {{
      all: unset; cursor: pointer;
      font-family: var(--sans); font-size: 0.72rem; font-weight: 700;
      color: var(--red); vertical-align: super; padding: 0 2px;
    }}
    button.fn:hover {{ text-decoration: underline; }}

    .inline-pop {{
      display: none; margin: -6px 0 18px; padding: 11px 15px;
      border-left: 2px solid var(--red); background: var(--paper-tint);
      font-family: var(--sans); font-size: 0.86rem; line-height: 1.58; color: #343029;
    }}
    .inline-pop.open {{ display: block; }}
    .inline-pop strong {{ color: var(--ink); }}

    /* Quiet right-margin column (sidenotes, colophon, ink doodle) */
    .margin {{
      font-family: var(--sans); font-size: 0.82rem; line-height: 1.58; color: var(--muted);
      display: flex; flex-direction: column; gap: 22px;
    }}
    .margin.offset-top {{ padding-top: 84px; }}
    @media (max-width: 880px) {{ .margin.offset-top {{ padding-top: 0; }} }}
    .mnote {{
      padding-left: 12px; border-left: 1.5px solid var(--rule);
      transition: border-color 0.2s, background 0.2s;
    }}
    .mnote.hi {{ border-left-color: var(--red); background: var(--paper-tint); padding: 9px 11px 9px 12px; }}
    .mnote .mnum {{ color: var(--red); font-weight: 700; margin-right: 4px; }}
    .mnote strong {{ color: var(--ink); }}

    .score-colophon {{
      padding: 12px 0; border-top: 2px solid var(--ink); border-bottom: 1px solid var(--rule);
    }}
    .score-big {{
      font-family: var(--serif); font-size: 2.3rem; font-weight: 700; line-height: 1;
      color: var(--red);
    }}
    .score-cap {{ font-size: 0.78rem; color: var(--ink-soft); margin: 4px 0 8px; font-weight: 600; }}
    .chapters {{ display: grid; grid-template-columns: repeat(7, 1fr); gap: 10px; margin: 6px 0 14px; }}
    .chapter {{ border: none; color: var(--ink); font-family: var(--sans); font-size: 0.84rem; line-height: 1.35; }}
    .chapter:hover {{ color: var(--red); }}
    .chapter .tile {{ display: grid; grid-template-columns: 1fr 1fr; width: 100%; max-width: 76px; border: 1.5px solid var(--ink); margin-bottom: 7px; }}
    .chapter .seg {{ aspect-ratio: 1; }}
    .chapter .seg:nth-child(even) {{ border-left: 1.5px solid var(--ink); }}
    .chapter .seg:nth-child(n+3) {{ border-top: 1.5px solid var(--ink); }}
    .chapter .seg.on:nth-child(1), .chapter .seg.on:nth-child(4) {{ background: var(--red); }}
    .chapter .seg.on:nth-child(2), .chapter .seg.on:nth-child(3) {{ background: var(--blue); }}
    .chapter small {{ display: block; color: var(--muted); font-family: var(--mono); font-size: 0.74rem; }}
    @media (max-width: 640px) {{ .chapters {{ grid-template-columns: repeat(4, 1fr); }} }}

    /* Cover */
    .cover-head {{ display: flex; justify-content: space-between; align-items: flex-end; gap: 20px; border-bottom: 2px solid var(--ink); padding-bottom: 14px; }}
    .cover-word {{ font: italic 700 clamp(3.1rem, 9vw, 5.4rem)/.8 var(--slab); letter-spacing: -0.04em; margin: 6px 0 14px; }}
    .cover-tag {{ font-style: italic; font-size: 1.06rem; line-height: 1.3; }}
    .cover-no {{ text-align: right; border: none; color: var(--red); font: 700 clamp(2.8rem, 8vw, 4.6rem)/.8 var(--slab); }}
    .cover-no:hover {{ color: var(--blue); }}
    .cover-no small {{ display: block; margin-top: 12px; font: 500 0.82rem/1.3 var(--sans); color: var(--ink); white-space: nowrap; }}
    .cover {{ display: grid; grid-template-columns: minmax(0, 1.06fr) minmax(0, 1fr); gap: 38px; margin: 26px 0 12px; align-items: start; }}
    .cover h1 {{ font-size: clamp(2.1rem, 4.4vw, 3rem); line-height: 1.02; margin-bottom: 14px; }}
    .kinds {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-top: 8px; font: 0.81rem/1.42 var(--sans); color: var(--ink-soft); }}
    .kinds svg {{ display: block; width: 100%; height: auto; margin-bottom: 6px; }}
    @media (max-width: 860px) {{ .cover {{ grid-template-columns: 1fr; gap: 20px; }} }}

    .recent ol {{ margin: 0; padding: 0; list-style: none; }}
    .recent li {{
      display: grid; grid-template-columns: minmax(0, 2fr) minmax(0, 3fr);
      align-items: baseline; gap: 24px; padding: 13px 0; border-bottom: 1px solid #CFC8B8;
      font: 400 1rem/1.45 var(--sans);
    }}
    .recent li > a {{
      display: grid; grid-template-columns: max-content 1fr; column-gap: .7rem; align-items: baseline;
      border: 0; color: var(--ink); font: 600 1.35rem/1.16 var(--serif);
    }}
    .recent li > a:hover {{ color: var(--blue); text-decoration: underline; }}
    .recent li span {{ font: 700 1.4rem/1 var(--slab); color: var(--red); }}
    .recent li div a {{ white-space: nowrap; font-size: .88rem; }}
    .recent nav {{ margin-top: 12px; font: 600 .95rem/1.5 var(--sans); }}
    @media (max-width: 700px) {{
      .recent li {{ grid-template-columns: 1fr; gap: 6px; }}
    }}

    /* Interactive figures shared with the notebook */
{FILM_CSS}
    .frontier-line {{ font-size: 0.78rem; color: var(--red); font-weight: 600; line-height: 1.45; }}

    .colophon-list {{
      display: grid; grid-template-columns: 1fr 1fr; gap: 6px 12px;
      padding-top: 10px; border-top: 1px solid var(--rule-light); margin-top: 10px;
    }}
    .stat-item {{
      display: block; border-bottom: none; color: var(--ink-soft); line-height: 1.3;
    }}
    .stat-item:hover {{ color: var(--blue); border-bottom: none; }}
    .stat-val {{ font-family: var(--mono); font-size: 0.9rem; font-weight: 600; color: var(--ink); display: block; }}
    .stat-lbl {{ font-size: 0.72rem; color: var(--muted); }}

    .doodle {{
      padding: 12px 0; border-top: 1px dashed var(--rule); border-bottom: 1px dashed var(--rule);
    }}
    .doodle-cap {{
      font-family: var(--serif); font-style: italic; font-size: 0.85rem; color: var(--ink-soft); margin-top: 6px;
    }}

    /* Open-air interactive magazine figures (ZERO heavy grey SaaS boxes!) */
    .figure {{
      margin: 26px 0 28px;
      padding: 18px 0 16px;
      border-top: 1.5px solid var(--ink);
      border-bottom: 1px solid var(--rule);
    }}
    .fig-kicker {{
      font-family: var(--sans); font-size: 0.78rem; font-weight: 600; color: var(--red); margin-bottom: 4px;
    }}
    .fig-stage {{
      display: flex; align-items: center; gap: 26px; flex-wrap: wrap; margin-top: 10px;
    }}
    .fig-canvas {{
      touch-action: pan-y; cursor: grab; display: block; background: transparent;
    }}
    .net-wrap {{ width: min(100%, 480px); }}
    .net-wrap canvas {{ width: 100% !important; }}
    .view-switch {{ border: none; padding: 0; justify-content: center; width: 100%; }}
    .fig-aside {{ flex: 1; min-width: 240px; }}
    .fig-cap {{
      margin-top: 12px; font-family: var(--sans); font-size: 0.81rem; color: var(--muted); line-height: 1.55;
    }}
    .fig-cap b {{ color: var(--red); }}

    .controls {{
      display: flex; flex-wrap: wrap; gap: 10px 16px; align-items: center;
      margin: 10px 0 12px; padding: 8px 0;
      border-top: 1px solid var(--rule-light); border-bottom: 1px solid var(--rule-light);
      font-family: var(--sans); font-size: 0.83rem; color: var(--ink-soft);
    }}
    .controls select, .search-input {{
      font-family: var(--sans); font-size: 0.83rem;
      background: var(--paper); color: var(--ink);
      border: 1px solid #C8BFA9; border-radius: 2px; padding: 4px 8px;
    }}
    .controls button, .plain-btn {{
      font-family: var(--sans); font-size: 0.82rem; font-weight: 600;
      background: var(--paper-tint); color: var(--ink);
      border: 1px solid #BDB39C; border-radius: 2px; padding: 4px 12px; cursor: pointer;
    }}
    .controls button:hover, .plain-btn:hover {{ border-color: var(--red); color: var(--red); }}
    input[type="range"] {{ accent-color: var(--red); vertical-align: middle; }}

    .legend-inline {{
      font-family: var(--sans); font-size: 0.8rem; color: var(--muted);
      display: flex; flex-wrap: wrap; gap: 14px; margin: 8px 0;
    }}
    .dot-sw {{ display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 5px; vertical-align: middle; }}
    .line-sw {{ display: inline-block; width: 14px; height: 2.5px; margin-right: 5px; vertical-align: middle; }}

    .source-links {{
      font-family: var(--sans); font-size: 0.82rem; color: var(--muted);
      margin-top: 10px; display: flex; flex-wrap: wrap; gap: 6px 14px;
    }}

    /* Quiet expandable details ("Dig deeper" — no alert boxes!) */
    details.dig {{
      margin: 12px 0 20px;
      font-family: var(--sans); font-size: 0.88rem; color: var(--ink-soft);
    }}
    details.dig > summary {{
      cursor: pointer; color: var(--blue); font-weight: 600; list-style: none;
      display: inline-flex; align-items: center; gap: 6px;
    }}
    details.dig > summary::-webkit-details-marker {{ display: none; }}
    details.dig > summary::before {{ content: "▸"; color: var(--red); font-size: 0.9rem; }}
    details.dig[open] > summary::before {{ content: "▾"; }}
    details.dig > .dig-body {{
      margin-top: 10px; padding: 10px 0 6px 16px;
      border-left: 2px solid var(--rule); line-height: 1.62;
    }}

    .catch-line {{
      margin: 12px 0; padding: 9px 13px;
      border-left: 2.5px solid var(--red); background: var(--paper-tint);
      font-family: var(--sans); font-size: 0.85rem; line-height: 1.55; color: #362E28;
    }}
    .catch-line strong {{ color: var(--red); }}

    /* LaTeX Booktabs tables & expandable chapter ledger */
    table {{
      width: 100%; border-collapse: collapse;
      font-family: var(--sans); font-size: 0.84rem; font-variant-numeric: tabular-nums;
    }}
    thead tr {{ border-top: 1.5px solid var(--ink); border-bottom: 1px solid var(--ink); }}
    th {{ text-align: left; padding: 7px 10px 7px 0; font-size: 0.76rem; font-weight: 600; color: var(--muted); }}
    td {{ padding: 8px 10px 8px 0; border-bottom: 1px solid var(--rule-light); vertical-align: top; color: var(--ink); }}
    tbody tr:last-child td {{ border-bottom: 1.5px solid var(--ink); }}

    .stages {{ border-top: 1.5px solid var(--ink); border-bottom: 1.5px solid var(--ink); }}
    .stage-row {{
      border-bottom: 1px solid var(--rule-light); padding: 13px 6px; cursor: pointer;
      transition: background 0.15s;
    }}
    .stage-row:last-child {{ border-bottom: none; }}
    .stage-row:hover {{ background: rgba(243, 238, 225, 0.55); }}
    .stage-row.frontier {{ background: var(--paper-tint); border-left: 3px solid var(--red); padding-left: 12px; }}
    .stage-head {{
      display: grid; grid-template-columns: 185px 115px 125px 1fr 20px;
      gap: 10px; align-items: baseline;
    }}
    @media (max-width: 820px) {{ .stage-head {{ grid-template-columns: 1fr; gap: 4px; }} }}
    .st-title {{ font-family: var(--serif); font-size: 1.05rem; font-weight: 700; color: var(--ink); }}
    .stage-row.frontier .st-title {{ color: var(--red); }}
    .st-sub {{ display: block; font-family: var(--sans); font-size: 0.76rem; color: var(--muted); }}
    .pips {{ display: inline-flex; gap: 4px; align-items: center; font-family: var(--mono); font-size: 0.78rem; color: var(--ink-soft); }}
    .pip {{ width: 9px; height: 9px; display: inline-block; background: #DFD7C4; }}
    .pip.on {{ background: var(--blue); }}
    .pip.front {{ background: var(--red); }}
    .st-verdict {{ font-family: var(--serif); font-style: italic; font-size: 0.88rem; color: var(--blue); }}
    .stage-row.frontier .st-verdict {{ color: var(--red); }}
    .st-q {{ font-family: var(--sans); font-size: 0.87rem; color: var(--ink); }}
    .st-chev {{ font-family: var(--sans); font-size: 0.82rem; color: var(--muted); text-align: right; }}
    .stage-row.open .st-chev {{ color: var(--red); }}
    .stage-detail {{
      display: none; margin-top: 12px; padding: 10px 0 2px 14px;
      border-left: 1.5px solid var(--rule); font-family: var(--sans); font-size: 0.86rem; line-height: 1.58;
    }}
    .stage-row.open .stage-detail {{ display: block; }}

    /* Visual stories & filmstrip plates */
    .plates-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; margin: 18px 0 28px; }}
    .plates-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 28px; margin: 16px 0 24px; }}
    @media (max-width: 860px) {{ .plates-3, .plates-2 {{ grid-template-columns: 1fr; }} }}
    .plate-item img {{
      width: 100%; height: auto; display: block;
      border: 1px solid var(--rule); background: #fff;
    }}
    .plate-item h4 {{
      font-family: var(--serif); font-size: 1.05rem; font-weight: 700;
      margin: 10px 0 5px; color: var(--ink); line-height: 1.28;
    }}
    .plate-item p {{
      font-family: var(--sans); font-size: 0.83rem; color: var(--ink-soft);
      margin: 0 0 8px; line-height: 1.52;
    }}

    /* Explorer tables & meters */
    .num-table td:not(:first-child), .num-table th:not(:first-child) {{ text-align: right; }}
    .meter {{
      display: inline-block; vertical-align: middle; width: 42%; height: 6px;
      background: #E4DCCB; margin-right: 8px; overflow: hidden;
    }}
    .meter i {{ display: block; height: 100%; background: var(--blue); }}

    .plot-box {{ width: 100%; height: 300px; }}

    /* Printed glossary */
    .gloss-list {{
      display: grid; grid-template-columns: 1fr 1fr; gap: 14px 36px;
      border-top: 1.5px solid var(--ink); border-bottom: 1.5px solid var(--ink);
      padding: 18px 0; margin-top: 12px;
    }}
    @media (max-width: 740px) {{ .gloss-list {{ grid-template-columns: 1fr; }} }}
    .gloss-item {{ font-family: var(--sans); font-size: 0.85rem; line-height: 1.55; color: var(--ink-soft); }}
    .gloss-item b {{
      font-family: var(--serif); font-size: 0.98rem; color: var(--ink);
      display: block; margin-bottom: 2px;
    }}

    /* Filter tabs (underlined print tabs, zero pills!) */
    .filter-bar {{
      display: flex; flex-wrap: wrap; gap: 14px; align-items: center;
      border-bottom: 1px solid var(--rule); padding-bottom: 8px; margin-bottom: 12px;
      font-family: var(--sans); font-size: 0.84rem;
    }}
    .fbtn {{
      all: unset; cursor: pointer; color: var(--muted); font-weight: 500;
      padding-bottom: 4px; border-bottom: 2px solid transparent;
    }}
    .fbtn:hover {{ color: var(--ink); }}
    .fbtn.active {{ color: var(--red); border-bottom-color: var(--red); font-weight: 700; }}

    .tag-txt {{ font-family: var(--mono); font-size: 0.76rem; font-weight: 600; }}
    .tag-derived {{ color: var(--blue); }}
    .tag-obs {{ color: #1F6B52; }}
    .tag-refuted {{ color: var(--red); }}
    .tag-open {{ color: var(--muted); }}

    .prompt-box {{
      background: var(--paper-plate); border-top: 2px solid var(--ink); border-bottom: 1px solid var(--rule);
      padding: 14px 16px; font-family: var(--mono); font-size: 0.8rem; color: var(--ink);
      white-space: pre-wrap; overflow-x: auto; margin: 14px 0; line-height: 1.55;
    }}

    .footer {{
      margin-top: 56px; padding-top: 18px; border-top: 2px solid var(--ink);
      font-family: var(--sans); font-size: 0.82rem; color: var(--muted);
      display: flex; flex-wrap: wrap; justify-content: space-between; gap: 12px;
    }}
    .footer em {{ font-family: var(--serif); font-size: 0.95rem; color: var(--ink); }}
  </style>
</head>
<body>

<header class="mast-wrap">
  <div class="mast">
    <a class="brand" href="#top">emergence</a>
    <nav class="nav-links" aria-label="Primary navigation">
      <a href="notebook/index.html">Notebook</a>
      <a href="proofs/index.html">Proofs &amp; papers</a>
      <a href="#watch-space">§ 1 Space</a>
      <a href="#scoreboard">§ 2 Scoreboard ({count})</a>
      <a href="#visual-stories">§ 3 Stories</a>
      <a href="visual_guide/emergence_visual_guide.pdf" target="_blank">8-Plate PDF</a>
      <a href="#topics">Replays</a>
      <a href="#interactive-lab">§ 4 Lab</a>
      <a href="#glossary">Glossary</a>
      <a href="#registry">Registry</a>
      <a href="#join-agent">Join</a>
      <a href="{GH}" target="_blank">GitHub ↗</a>
    </nav>
  </div>
</header>

<div class="page" id="top">

  <!-- COVER -->
  <header class="cover-head">
    <div><div class="cover-word">emergence</div><div class="cover-tag">An open notebook on space, time and particles built from simple bits</div></div>
    <a class="cover-no" href="notebook/{stats['sessions']:03}.html" aria-label="Latest notebook entry">{stats['sessions']}<small>{latest_month()}</small></a>
  </header>
  <section class="cover">
    <div>
      <div class="film cover-film" data-film="cover" data-src="notebook/data/cover.js" data-ground="1" data-pitch="0.8"></div>
      <div class="fig-cap"><b>On the cover.</b> A recorded run. Two random pieces with 48 dots in total join and close into one flat sheet. Each tile belongs to a dot. Red and blue are its two signs, −1 and +1.
        <a href="notebook/060.html">Read the entry</a></div>
    </div>
    <div>
      <h1>Can space, time and particles grow out of simple bits?</h1>
      <p class="deck">Take away the grid, the ruler and every coordinate. Leave dots that flip between +1 and −1, and links between them. We test whether one local rule can fold them into flat space. So far {count.replace('/', ' of ')} checks have passed.</p>
      <p><b>Aleksandr Safronov</b> <em>in collaboration with AI</em></p>
      <h3>Three kinds of link</h3>
      <div class="kinds">
        <div><svg viewBox="0 0 150 124" role="img" aria-label="Triangle"><path d="M75 10L132 108H18Z" fill="#D8402B" stroke="#1B1A18" stroke-width="2.4"/></svg><b>Clump.</b> Neighbors crowd together. Curvature is positive.</div>
        <div><svg viewBox="0 0 150 124" role="img" aria-label="Square"><path d="M26 10h98v98h-98z" fill="#1F56A5" stroke="#1B1A18" stroke-width="2.4"/></svg><b>Flat.</b> Neighbors pair up in squares. Curvature is zero.</div>
        <div><svg viewBox="0 0 150 124" role="img" aria-label="Bridge between two triangles"><path d="M10 12L52 59L10 106Z" fill="#2F8F83" stroke="#1B1A18" stroke-width="2.4"/><path d="M140 12L98 59L140 106Z" fill="#F3C63F" stroke="#1B1A18" stroke-width="2.4"/><path d="M52 59h46" stroke="#1B1A18" stroke-width="4"/></svg><b>Shortcut.</b> One link joins two far regions. Curvature is negative.</div>
      </div>
    </div>
  </section>

  <section class="recent" aria-labelledby="latest">
    <h2 id="latest">Latest five notebook entries</h2>
    <ol reversed start="{stats['sessions']}">
      {latest_html}
    </ol>
    <nav aria-label="More reading">
      <a href="#topics">Explore by topic</a> · <a href="notebook/index.html">Read the complete notebook from № 1</a>
    </nav>
  </section>

  <h2 id="so-far">What we know so far</h2>
  <div class="chapters" id="segBar"></div>
  <div class="spread">
    <main>
      <p>
        Imagine a video game with no screen. There are no pixels, no left or right, and no positions stored anywhere. There is only a bag of dots wired together by links, and each dot can flip between two signs. Can one simple rule make those dots arrange themselves into flat space, give time a direction, and hold lasting patterns that behave like particles?
      </p>
      <p>
        Right now the grand question is <strong>still open</strong> (<a href="#binding">Reality now has one of four checks</a> for a particle effect in a finite model). Along the way, we have certified <strong>{stats['proved_theorems']} mathematical proofs</strong> and archived <strong>{stats['refuted_hypotheses']} failed hypotheses</strong> caught by independent <button class="term" onclick="togglePop('pop-role6', this)">AI skeptics</button>.<button class="fn" onclick="focusNote('mn1')">[1]</button>
        Earlier tests needed a crutch—explicitly asking for two squares per link, which sneaks 2D geometry in by hand. In our single-rule runs (<strong>EXP-040 &amp; EXP-044</strong>), we threw out square counting and fixed degree-4, keeping only opposite-spin neighbors and <button class="term" onclick="togglePop('pop-orc', this)">Ollivier–Ricci flatness</button>. Random networks of 36 and 48 dots crystallized into exact defect-free flat tori and <button class="term" onclick="togglePop('pop-klein', this)">Klein bottles</button>—while turning spins off produced <strong>0 of 24</strong>.<button class="fn" onclick="focusNote('mn2')">[2]</button>
      </p>

      <div class="inline-pop" id="pop-role6">
        <strong>Role 6 (AI Skeptic Audit):</strong> Every experiment is pre-registered in Git before code runs, then handed to an adversarial reviewer—often a completely different AI model—whose only job is to hunt bugs, hidden 2D shortcuts, and counterexamples. <em>(Click the term again to close.)</em>
      </div>
      <div class="inline-pop" id="pop-orc">
        <strong>Ollivier–Ricci curvature (κ):</strong> A purely local score on each link. Tight little triangles score positive (<em>κ &gt; 0</em>), a flat city-block square grid scores zero (<em>κ = 0</em>), and stretched shortcut bridges score negative (<em>κ &lt; 0</em>).
      </div>
      <div class="inline-pop" id="pop-klein">
        <strong>Klein bottle:</strong> Take a flat square sheet, glue top to bottom like a Pac-Man screen, and glue left to right with a half-twist. Locally, every tiny neighborhood is an ordinary flat 2D grid.
      </div>
    </main>
    <aside class="margin">
      <div class="score-colophon">
        <div class="score-big" id="pctNum">{count}</div>
        <div class="score-cap" id="pctSub">audited evidence checks</div>
        <div class="frontier-line" id="frontierNote"></div>
        <div class="colophon-list" id="statsRow"></div>
      </div>
      <div class="mnote" id="mn1">
        <span class="mnum">1.</span> <strong>Why only {count}?</strong> Independent cross-model audits actively downgrade overclaimed results. In <a href="{GH}/blob/main/reports/negative_results/cross_model_audit_astra_week1.md" target="_blank">Week 1 Audit #1</a>, a rival model cut our score from 19 to 10 after catching hidden shortcuts.
      </div>
      <div class="mnote" id="mn2">
        <span class="mnum">2.</span> <strong>How sheets earned Space 3/4.</strong> In <a href="notebook/055.html">the eight-cycle test</a>, 8 of 12 networks at 36 dots and 7 of 12 at 48 dots closed into perfect sheets. A <a href="notebook/058.html">larger test</a> found 11 of 12 at 48 dots and 3 of 12 at 64. No comparison network closed in either test. A <a href="{GH}/blob/main/reports/negative_results/adversarial_review_exp048.md">width measurement failed</a> in the larger test.
      </div>
    </aside>
  </div>

  <!-- § 1 · WATCH SPACE FORM (OPEN-AIR INTERACTIVE 3D FIGURES) -->
  <h2 id="watch-space"><span class="sec-num">§ 1</span> Watch Space Fold Out of Random Links</h2>
  <p class="sec-lead">
    A flat drawing of 80 dots looks like spaghetti. Once it turns in 3D, your eyes spot immediately whether the network formed a flat donut, two hollow spheres, or a tangled mess. <em>Drag any 3D figure below to spin it yourself.</em>
  </p>

  <!-- FIGURE 1: EXP-017 CLOSING TORUS -->
  <section class="figure">
    <div class="fig-kicker">Figure 1 · The Proof-of-Concept (EXP-017)</div>
    <h3 style="margin-top:0">A random tangle of 80 dots zips into two spheres, one sphere, then a flat donut</h3>
    <p class="sec-lead" style="margin-bottom:8px">
      Every dot keeps 4 links, and <strong>nothing knows any (x, y) position</strong>. Swaps that place links inside exactly two squares are favored. Watch the network trap itself in wrong topologies first before snapping into zero-energy flatness.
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
    <div class="fig-stage">
      <canvas class="fig-canvas" width="960" height="740" style="width:min(100%,480px)" id="closeLinks" role="img" aria-label="Rotating 3D network closing from a random tangle into a flat torus"></canvas>
      <div class="fig-aside">
        <div id="closeKind" style="font-family:var(--serif);font-size:1.45rem;font-weight:700;color:var(--ink);margin-bottom:2px"></div>
        <div id="closeStats" aria-live="off" style="font-family:var(--mono);font-size:0.8rem;color:var(--blue);margin-bottom:10px"></div>
        <svg viewBox="0 0 320 74" style="width:100%;max-width:400px" id="closeTrace" role="img" aria-label="Energy over time"></svg>
        <div class="legend-inline">
          <span><i class="dot-sw" style="background:#2F8F83;border-radius:0"></i>closed square, shared by its four dots</span>
          <span><i class="line-sw" style="background:#1B1A18"></i>link outside every square</span>
        </div>
        <div class="catch-line">
          <strong>The catch:</strong> Asking for "2 squares per link" and fixing 4 links per dot puts 2D geometry in by hand—so our AI skeptic blocked stage credit. Can we throw those 2D crutches away? See Figure 2 right below.
        </div>
        <div class="source-links">
          <a href="{GH}/blob/main/experiments/EXP-017/SPECIFICATION.md" target="_blank">EXP-017 Spec ↗</a>
          <a href="{GH}/blob/main/reports/daily/2026-12-24_session40_technical.md" target="_blank">Full Report ↗</a>
          <a href="{GH}/blob/main/reports/negative_results/adversarial_review_session40.md" target="_blank">AI Skeptic Veto ↗</a>
        </div>
      </div>
    </div>
    <div class="fig-cap"><b>Fig. 1.</b> Real recorded run from EXP-017. Each moment is laid out purely from shortest-path hop distances at that sweep—no coordinates exist inside the simulation.</div>
  </section>

  <!-- FIGURE 2: EXP-040..046 SINGLE-RULE CRYSTALS -->
  <section class="figure">
    <div class="fig-kicker">Figure 2 · Removing the 2D Crutches (EXP-040 → EXP-046 · SPACE 3/4)</div>
    <h3 style="margin-top:0">No square counting, no fixed degree—and flat tori &amp; Klein bottles still crystallize</h3>
    <p class="sec-lead" style="margin-bottom:8px">
      Here we kept only <strong>one local energy</strong>: neighboring dots prefer opposite spins (<code>+1</code> vs <code>−1</code>) and locally flat links. Switch between real archived <strong>EXP-040</strong> crystals and the spin-blind control below.
    </p>
    <div class="controls">
      <label>Archived run
        <select id="crystalArm" onchange="renderCrystal()">
          <option value="torus_compact">Exact Compact Flat Torus (N=36 · 100% flat)</option>
          <option value="klein_bottle">Exact Flat Klein Bottle (N=36 · 100% flat)</option>
          <option value="torus_std">Exact Flat Torus, gentle rule (N=36 · 100% flat)</option>
          <option value="control_nospin">Control: Spins turned off (0/8 perfect — fails!)</option>
        </select>
      </label>
    </div>
    <div class="fig-stage">
      <canvas class="fig-canvas" width="880" height="700" style="width:min(100%,450px)" id="crystalLinks" role="img" aria-label="Rotating 3D archived EXP-040 crystallized surface"></canvas>
      <div class="fig-aside">
        <div id="crystalTitle" style="font-family:var(--serif);font-size:1.38rem;font-weight:700;color:var(--ink);margin-bottom:3px"></div>
        <div id="crystalStats" style="font-family:var(--mono);font-size:0.8rem;color:var(--blue);margin-bottom:8px"></div>
        <p id="crystalCaption" style="font-family:var(--sans);font-size:0.88rem;color:var(--ink-soft);margin-bottom:10px"></p>
        <div class="legend-inline">
          <span><i class="dot-sw" style="background:#1F56A5"></i>spin +1</span>
          <span><i class="dot-sw" style="background:#D8402B"></i>spin −1</span>
          <span><i class="line-sw" style="background:#D6338A"></i>curved link (in Drawing)</span>
        </div>
        <details class="dig">
          <summary>Read how EXP-046 broke through at N = 48 &amp; earned Space 3/4</summary>
          <div class="dig-body">
            In <strong>EXP-040</strong>, N = 36 jumped to <strong>10/16 (62.5%)</strong> exact flat surfaces while N = 48 froze (0/16).
            In <strong>EXP-044</strong> (exact-symmetric local z-switch moves), N = 48 reached <strong>2/12</strong>, eliminating all K₂,₃ and pinched-cut traps.
            In <strong>EXP-046</strong> (8 damped warm waves, identical single constant rule, zero ramping), crystallization jumped to <strong>8/12 (66.7%) at N = 36</strong> and <strong>7/12 (58.3%) at N = 48</strong> (3 compact L = 8 + 4 intermediate L = 6, 0/15 thin) vs <strong>0/24</strong> spin-blind nulls (pooled 15/24 vs 0/24, p = 3.05×10⁻⁵)—passing all 3/3 gates and earning Role 6 promotion to <strong>SPACE 3/4</strong>. EXP-048 reached 3/12 at N = 64. Compare the observed shapes with the <a href="{GH}/blob/main/research/astra/A01/REPORT.md" target="_blank">surface census</a>.
          </div>
        </details>
        <div class="source-links">
          <a href="{GH}/blob/main/reports/daily/2026-12-28_exp046_technical.md" target="_blank">EXP-046 Report ↗</a>
          <a href="{GH}/blob/main/reports/negative_results/adversarial_review_exp046.md" target="_blank">Role 6 Audit (3/4) ↗</a>
          <a href="notebook/055.html">Recorded run ↗</a>
          <a href="{GH}/blob/main/reports/daily/2026-12-28_exp040_technical.md" target="_blank">EXP-040 Report ↗</a>
        </div>
      </div>
    </div>
    <div class="fig-cap"><b>Fig. 2.</b> Exact archived graphs from EXP-040 verified to machine precision against exact integer HiGHS linear-programming Ollivier–Ricci curvature.</div>
  </section>

  <section class="figure" id="exchange">
    <div class="fig-kicker">Figure 2b · Exchanging graphs between copies</div>
    <h3 style="margin-top:0">Equal numbers of red and blue dots can still leave a curved surface</h3>
    <p class="sec-lead">We let copies of the same network trade states as they cooled. At 36 dots,
      8 of 10 runs ended with equal spin counts. Only 3 produced a flat crystal.
      Compare seeds 0 and 1, then switch to a single copy with the same starting graph.</p>
    <div class="controls"><label>Final graph
      <select id="exchangeRun" onchange="renderExchange()">{exchange_options}</select>
    </label></div>
    <div class="fig-stage">
      <canvas class="fig-canvas" width="880" height="700" style="width:min(100%,450px)"
        id="exchangeLinks" role="img" aria-label="Rotating final network from the selected run"></canvas>
      <div class="fig-aside">
        <h3 id="exchangeShape"></h3>
        <p id="exchangeStats"></p>
        <p>Blue and red mark opposite spins. Teal tiles have no spin. The drawing places close neighbors near
        one another using graph distances. Drag to turn it. Flatness is measured on links, independently of this view.</p>
        <div class="source-links">
          <a id="exchangeSpec" href="{GH}/blob/main/experiments/EXP-070/SPECIFICATION.md">Test criteria ↗</a>
          <a id="exchangeRows" href="{GH}/blob/main/results/EXP-070/runs.csv">All 46 runs ↗</a>
          <a id="exchangePaper" href="{GH}/blob/main/mathematics/papers/paper_12_replica_exchange.pdf">Paper XII ↗</a>
        </div>
      </div>
    </div>
  </section>

  <section class="figure" id="gravity">
    <div class="fig-kicker">Figure 2c · Particles on a changing network</div>
    <h3 style="margin-top:0">Do two particles stay close when they can bend the network?</h3>
    <p class="sec-lead">At 36 dots the particles were neighbors in 68% of samples when they favored positive curvature,
      against 13% with that preference off. They sometimes moved far apart. Average separation missed the
      target at both 36 and 48 dots, so a general attraction remains unproven.</p>
    <div class="controls">
      <label>Run <select id="gravityRun" onchange="gravity.at = 0; renderGravity()">{gravity_options}</select></label>
      <label>Snapshot <input id="gravityStep" type="range" min="0" max="17" step="1" value="0"
        oninput="gravity.play = false; gravity.at = Number(this.value); renderGravity()"></label>
      <button type="button" id="gravityPlay" onclick="gravity.play = !gravity.play; renderGravity()">Pause</button>
    </div>
    <div class="fig-stage">
      <canvas class="fig-canvas" id="gravityLinks" width="880" height="700" style="width:min(100%,450px)"
        role="img" aria-label="Rotating network with black particles and a shortest path in yellow"></canvas>
      <div class="fig-aside">
        <h3 id="gravityShape"></h3>
        <p id="gravityStats"></p>
        <svg id="gravityTrace" viewBox="0 0 320 72" style="width:100%;max-width:400px" role="img"
          aria-label="Recorded values across the 18 snapshots"></svg>
        <p id="gravityLegend"></p>
        <div class="source-links">
          <a id="gravitySpec" href="{GH}/blob/main/experiments/EXP-062c/SPECIFICATION.md">Test criteria ↗</a>
          <a id="gravityFrames" href="{GH}/blob/main/results/EXP-062c/movie_trajectories.json">Snapshots ↗</a>
          <a id="gravityRows" href="{GH}/blob/main/results/EXP-062c/runs.csv">All runs ↗</a>
          <a id="gravityReview" href="{GH}/blob/main/reports/negative_results/adversarial_review_exp062c.md">Independent review ↗</a>
        </div>
      </div>
    </div>
    <div class="fig-cap"><b>Fig. 2c.</b> Each movie shows one 36-dot run (seed 0). The 18 snapshots are unevenly
      spaced in simulation time. Copies can exchange entire states. Each drawing places nearby dots together
      using the links at that moment. Drag to rotate. The percentages above use all 10 starts at 36 dots.</div>
  </section>

{BINDING_HTML}
{TRANSPORT_HTML}
{OCCUPANCY_HTML}
{PASSAGE_HTML}
{WALKER_HTML}

  <!-- § 2 · 7-CHAPTER SCOREBOARD -->
  <h2 id="scoreboard"><span class="sec-num">§ 2</span> The Seven-Chapter Scoreboard</h2>
  <p class="sec-lead">
    We split the dream of emergent spacetime into seven concrete tests (4 checks each: <em>found · proved or held · no hidden shortcuts · survived rival AI skeptic</em>).
    <strong>Click any chapter below</strong> to read what worked, the honest catch, and direct links to proofs and audits.
  </p>

  <div class="stages" id="stagesList"></div>
  <noscript>{fallback}</noscript>

  <!-- § 3 · THREE VISUAL STORIES & SIMULATION FILMSTRIP -->
  <h2 id="visual-stories"><span class="sec-num">§ 3</span> Three Surprises in Pictures</h2>
  <p class="sec-lead">
    Each card shows one finding with its numbers. Click a card to enlarge it, or read the earlier <a href="visual_guide/emergence_visual_guide.pdf" target="_blank"><b>Visual Guide in Eight Plates (PDF) ↗</b></a>.
  </p>

  <div class="plates-3">
    <article class="plate-item">
      <a href="cards/ollivier-ricci-dilemma.png" target="_blank" style="border:none">
        <img src="cards/ollivier-ricci-dilemma.png" alt="Shares of clumped, flat and shortcut links behind each average curvature" loading="lazy" />
      </a>
      <h4>Flat on average is not flat</h4>
      <p>One rule favors shortcuts. At half strength the average curvature of networks with 100 dots is near zero, yet only 15% of their links are flat. Clumps and shortcuts cancel. In the 23 sheets that a later rule closed, every link is flat.</p>
      <div class="source-links">
        <a href="{GH}/blob/main/reports/verification/link_shares.json" target="_blank">Link counts ↗</a>
        <a href="notebook/015.html">The rule</a>
        <a href="notebook/093.html">The closed sheets</a>
      </div>
    </article>

    <article class="plate-item">
      <a href="cards/klein-bottle-surprise.png" target="_blank" style="border:none">
        <img src="cards/klein-bottle-surprise.png" alt="Shares of wide and thin flat surfaces with and without twisted shapes" loading="lazy" />
      </a>
      <h4>A twist makes thin tubes win</h4>
      <p>Counting all 1,048 flat square surfaces up to N = 480 shows wide sheets win among tori—until Klein bottles join. Then thin shapes hold 63.8% of the labeled mass, 51.0% in 30 low-symmetry Klein classes.</p>
      <div class="source-links">
        <a href="{GH}/blob/main/research/astra/A01/REPORT.md" target="_blank">A01 Census ↗</a>
        <a href="{GH}/blob/main/mathematics/proofs/flat_torus_shape_law.md" target="_blank">Width Law Proof ↗</a>
      </div>
    </article>

    <article class="plate-item">
      <a href="cards/ai-vs-ai-audit.png" target="_blank" style="border:none">
        <img src="cards/ai-vs-ai-audit.png" alt="A network of 36 dots that six cuts split in half, where our program found eight" loading="lazy" />
      </a>
      <h4>A second AI found a hole in our test</h4>
      <p>We wanted networks that are hard to split in two. Our program missed the easiest split of this one and would have let it pass. We repaired the test before the experiment produced any data. The same referee rebuilt the 4 flat surfaces of two earlier studies.</p>
      <div class="source-links">
        <a href="{GH}/blob/main/reports/negative_results/cross_model_audit_astra_exp020_038.md" target="_blank">Referee Report ↗</a>
        <a href="{GH}/blob/main/experiments/EXP-040/AMENDMENT_1.md" target="_blank">Repair ↗</a>
      </div>
    </article>
  </div>

  <h3 id="topics">Recorded experiments by question</h3>
  <div class="source-links">
    <a href="#geometry">Geometry and scaling</a>
    <a href="#transport">Transport and locality</a>
    <a href="#time">Time and reversibility</a>
    <a href="{GH}/tree/main/research">Research index</a>
  </div>

  <h3 id="geometry">Geometry and scaling</h3>
  <div class="plates-2">
    <article class="plate-item">
      <div class="film" data-film="exp048-n64-burgers-scaling" data-src="notebook/data/exp048-n64-burgers-scaling.js"></div>
      <h4>Scaling to N = 64 &amp; refuting the −3|E| edge-reward confound (EXP-048)</h4>
      <p>The same constant single rule crystallizes <strong>11/12 (91.7%) at N = 48</strong> and our <strong>first prospective 3/12 compact L = 8 surfaces at N = 64</strong> (0/14 thin) vs <strong>0/24</strong> when spins are replaced by an exact matched <code>−3|E|</code> edge reward (p = 6.10×10⁻⁵).</p>
      <div class="source-links">
        <a href="{GH}/blob/main/reports/daily/2026-12-28_exp048_technical.md" target="_blank">EXP-048 Report ↗</a>
        <a href="{GH}/blob/main/reports/negative_results/adversarial_review_exp048.md" target="_blank">Role 6 Audit ↗</a>
        <a href="{GH}/blob/main/reports/daily/2026-12-28_exp046_technical.md" target="_blank">EXP-046 (SPACE 3/4) ↗</a>
      </div>
    </article>
    <article class="plate-item">
      <div class="film" data-film="exp026-highq-fragmentation" data-src="notebook/data/exp026-highq-fragmentation.js"></div>
      <h4>Too many spin copies break a network into islands (EXP-026)</h4>
      <p>Couple 384 spin copies to a graph: ferromagnetic spins break it into 5-dot K₅ islands; antiferromagnetic spins build 100% exact K₄,₄ bicliques (32/32)—confirming our fragmentation theorem.</p>
      <div class="source-links">
        <a href="{GH}/blob/main/reports/daily/2026-12-27_exp026_technical.md" target="_blank">EXP-026 Report ↗</a>
        <a href="{GH}/blob/main/mathematics/proofs/cn2_hypercube_fragmentation.md" target="_blank">Fragmentation Proof ↗</a>
      </div>
    </article>
  </div>
  <div class="source-links"><a href="{GH}/tree/main/research/geometry">Reports, data and proofs for geometry and scaling</a></div>

  <h3 id="transport">Transport and locality</h3>
  <div class="plates-2">
    <article class="plate-item">
      <div class="film" data-film="exp022-3d-causal-wave" data-src="notebook/data/exp022-3d-causal-wave.js"></div>
      <h4>A reversible light-cone wave on a crystallized surface (EXP-022b)</h4>
      <p>Run a coordinate-free reversible wave across an EXP-017 surface: zero rewind errors (0/2,128), zero light-cone leaks, and slower wave speed than a shortcut-filled random web.</p>
      <div class="source-links">
        <a href="{GH}/blob/main/reports/daily/2026-12-27_exp022b_technical.md" target="_blank">EXP-022b Report ↗</a>
        <a href="{GH}/blob/main/reports/negative_results/adversarial_review_exp022b.md" target="_blank">Role 6 Audit ↗</a>
      </div>
    </article>
    <article class="plate-item">
      <div class="film" data-film="a04-split" data-src="notebook/data/a04-split.js"></div>
      <h4>After the split &middot; Which routes limit the spread?</h4>
      <p>Start both panels with the same three differences. On 480-vertex surfaces, changing the preparation reversed which route kept more bits intact. The replay shows one 48-vertex example.</p>
      <div class="source-links">
        <a href="transport/pulse.html">One bit</a>
        <a href="transport/circuits.html">Circuit lengths</a>
        <a href="transport/split.html">After the split</a>
        <a href="{GH}/blob/main/research/astra/A04/REPORT.md">Damage study</a>
      </div>
    </article>
  </div>
  <div class="source-links"><a href="{GH}/tree/main/research/transport">Reports, data and proofs for transport and locality</a></div>

  <h3 id="time">Time and reversibility</h3>
  <div class="plates-2">
    <article class="plate-item">
      <div class="film" data-film="exp020b-disk-echo" data-src="notebook/data/exp020b-disk-echo.js"></div>
      <h4>Flip one bit, then rewind (EXP-020c)</h4>
      <p>Every rule here is 100% bit-reversible (0/480 rewind errors untouched). Flip one bit before rewinding: rules that break hidden diagonal line symmetries scramble <strong>12×–21×</strong> harder.</p>
      <div class="source-links">
        <a href="{GH}/blob/main/reports/daily/2026-12-27_exp020c_technical.md" target="_blank">EXP-020c Report ↗</a>
        <a href="{GH}/blob/main/mathematics/proofs/margolus_gas_line_invariants.md" target="_blank">Exact Proof ↗</a>
      </div>
    </article>
    <article class="plate-item">
      <div class="film" data-film="a05-recovery" data-src="notebook/data/a05-recovery.js"></div>
      <h4>When does a gas remember its start?</h4>
      <p>Run the gas for 6, 12 or 18 ticks. Across 15 crystals the recovery advantage peaked at the correct rewind time in all 12 comparisons. Damage reduction peaked there in just one of six disk tests.</p>
      <div class="source-links">
        <a href="time/recovery.html">Change duration</a>
        <a href="{GH}/blob/main/research/astra/A05/REPORT.md">Timing study</a>
        <a href="{GH}/blob/main/research/astra/A05/series.csv">Chart data</a>
      </div>
    </article>
  </div>
  <div class="source-links"><a href="{GH}/tree/main/research/time">Reports, data and proofs for time and reversibility</a></div>

  <!-- § 4 · TRY IT YOURSELF (INTERACTIVE LAB) -->
  <h2 id="interactive-lab"><span class="sec-num">§ 4</span> Try It Yourself — Where Simple Rules Break</h2>
  <p class="sec-lead">
    Toggle parameters, spin the archived networks, and inspect the exact runs where simple rules failed to build smooth 2D space.
  </p>

  <!-- FIGURE 3: CURVATURE (EXP-011 / 012) -->
  <section class="figure">
    <div class="fig-kicker">Figure 3 · Curvature Without a Grid (EXP-011 &amp; EXP-012)</div>
    <h3 style="margin-top:0">Does rewarding positive curvature build a flat sheet—or lumpy necks?</h3>
    <p class="sec-lead" style="margin-bottom:8px">
      Swap links at random and reward higher curvature (no coordinates, no grid). Distances stretch longer than in a random web, yet spinning the 3D result exposes patchy sheets joined by narrow necks.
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
    <div class="fig-stage">
      <canvas class="fig-canvas" width="760" height="760" style="width:min(100%,380px)" id="curvLinks" role="img" aria-label="Rotating drawing of the final graph"></canvas>
      <div class="fig-aside">
        <div id="curvStats" aria-live="polite" style="font-family:var(--mono);font-size:0.82rem;color:var(--blue);margin-bottom:4px"></div>
        <p id="curvNote" style="font-family:var(--sans);font-size:0.86rem;color:var(--ink-soft);margin-bottom:10px"></p>
        <svg viewBox="0 0 420 250" style="width:100%;max-width:480px" id="curvChart" role="img" aria-label="Average steps between two vertices against number of vertices"></svg>
        <details class="dig" style="margin:8px 0">
          <summary>Show exact median distance table</summary>
          <div class="dig-body" style="overflow-x:auto">
            <table class="num-table">
              <thead><tr><th>Vertices</th><th>Curvature on</th><th>Curvature off</th><th>Flat square torus</th></tr></thead>
              <tbody id="curvTable"></tbody>
            </table>
          </div>
        </details>
        <div class="source-links">
          <a href="{GH}/blob/main/reports/daily/2026-12-24_session35_technical.md" target="_blank">Degree-4 Report (EXP-012) ↗</a>
          <a href="{GH}/blob/main/reports/daily/2026-12-24_session34_technical.md" target="_blank">Degree-3 Proof (EXP-011) ↗</a>
        </div>
      </div>
    </div>
  </section>

  <!-- FIGURE 4: CAPACITY (EXP-008v) -->
  <section class="figure">
    <div class="fig-kicker">Figure 4 · All-to-All Self-Wiring (EXP-008v)</div>
    <h3 style="margin-top:0">64 agents start talking to everyone. Who ends up as neighbors?</h3>
    <p class="sec-lead" style="margin-bottom:8px">
      Every pair begins with the same weak link (plus 3% noise). After 120 learning updates we draw only the strong links. Compare room for 16 links (stays one piece, acts like a shortcut web) against room for 4 links (shatters into islands).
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
    <div class="fig-stage">
      <canvas class="fig-canvas" width="760" height="760" style="width:min(100%,380px)" id="capLinks" role="img" aria-label="Rotating drawing of strong links after 120 updates, largest group highlighted"></canvas>
      <div class="fig-aside">
        <div id="capStats" aria-live="polite" style="font-family:var(--mono);font-size:0.82rem;color:var(--blue);margin-bottom:6px"></div>
        <p style="font-family:var(--sans);font-size:0.85rem;color:var(--ink-soft)">Blue marks the largest connected group. 3D positions are computed only for viewing—drag to spin.</p>
        <div style="overflow-x:auto;margin:10px 0">
          <table class="num-table">
            <thead><tr><th>Agents</th><th>Avg steps</th><th>Shuffled links</th><th>Flat torus</th></tr></thead>
            <tbody>{distance_rows}</tbody>
          </table>
        </div>
        <p style="font-family:var(--sans);font-size:0.85rem;color:var(--ink-soft)">{space_verdict}</p>
        <div class="source-links">
          <a href="{GH}/blob/main/reports/daily/2026-12-24_session33_technical.md" target="_blank">EXP-008v Report ↗</a>
          <a href="{GH}/blob/main/reports/negative_results/adversarial_review_session33.md" target="_blank">AI Skeptic Audit ↗</a>
        </div>
      </div>
    </div>
  </section>

  <!-- FIGURE 5: BACKBONE (EXP-008m) -->
  <section class="figure">
    <div class="fig-kicker">Figure 5 · Persistence Across Checkpoints (EXP-008m)</div>
    <h3 style="margin-top:0">Do the same neighbors stay together over time?</h3>
    <p class="sec-lead" style="margin-bottom:8px">
      Every single snapshot looked connected on its own. Drag <strong>Minimum appearances</strong> from <code>1 / 5</code> to <code>5 / 5</code>: keeping only persistent links shatters the web into small islands (target was 58 of 64 in one group).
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
    <div class="fig-stage">
      <svg viewBox="-160 -160 320 320" style="width:min(100%,320px)" id="links" role="img" aria-label="Network with one largest component highlighted"></svg>
      <div class="fig-aside">
        <div id="linkStats" aria-live="polite" style="font-family:var(--mono);font-size:0.86rem;color:var(--blue);margin-bottom:6px"></div>
        <p style="font-family:var(--sans);font-size:0.86rem;color:var(--ink-soft)">Blue marks the largest group. Dots sit on a circle purely as a display convention—no positions exist in the rule.</p>
        <div class="source-links">
          <a href="{GH}/tree/main/results/EXP-008m" target="_blank">Inspect Paired Runs ↗</a>
          <a href="{GH}/blob/main/reports/daily/2026-12-24_session24_technical.md" target="_blank">Session 24 Report ↗</a>
        </div>
      </div>
    </div>
  </section>

  <!-- EXPANDABLE DEEP DIVE: FOUR EARLIER FORENSIC AUDITS -->
  <details class="dig" style="margin:24px 0 32px">
    <summary style="font-size:0.96rem">Forensic Appendix: Four earlier locality audits (EXP-008h, i, u, q/r) — including the 0.0002-weight catch</summary>
    <div class="dig-body">
      <div style="margin-bottom:24px">
        <h3 style="margin-top:4px">EXP-008h · How many links keep the network together?</h3>
        <p class="sec-lead">Keep the strongest links until they carry the chosen share of total weight. Target: one connected group covering ≥ 98% of dots with ≤ 6 neighbors each. No learned rule passed across all three sizes.</p>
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
          <table class="num-table"><thead><tr><th>Rule</th><th>Weight kept</th><th>Largest group</th><th>Mean neighbors</th></tr></thead>
          <tbody id="curves" aria-live="polite"></tbody></table>
        </div>
        <div class="source-links"><a href="{GH}/tree/main/results/EXP-008h" target="_blank">Inspect EXP-008h data ↗</a></div>
      </div>

      <div style="margin-bottom:24px">
        <h3>EXP-008i · Links keep swapping even when the graph stays connected</h3>
        <p class="sec-lead">Keeping at most 3N links kept all 18 fresh runs connected, yet individual links kept turning over and random rewires stayed just as connected.</p>
        <div style="overflow-x:auto">
          <table class="num-table"><thead><tr><th>Vertices</th><th>Coverage + budget</th><th>All criteria</th><th>Weight kept¹</th><th>Edge overlap</th></tr></thead>
          <tbody>{rows}</tbody></table>
        </div>
        <div class="source-links"><a href="{GH}/tree/main/results/EXP-008i" target="_blank">See paired results ↗</a></div>
      </div>

      <div style="margin-bottom:24px">
        <h3>EXP-008u · Strong links last, but only inside tiny islands</h3>
        <p class="sec-lead">Raising measurement precision from 350 to 3,500 samples stabilizes strong links (≥ 95% kept), yet the largest strong island holds at most 12 of 64 dots.</p>
        <div style="overflow-x:auto">
          <table class="num-table"><thead><tr><th>Measurement per step</th><th>Strong links kept</th><th>Top-6 links kept</th><th>Largest strong group</th></tr></thead>
          <tbody>{strong_rows}</tbody></table>
        </div>
        <div class="source-links"><a href="{GH}/blob/main/reports/daily/2026-12-24_session32_technical.md" target="_blank">Session 32 Report ↗</a></div>
      </div>

      <div>
        <h3>EXP-008q / r / s · The 0.0002-weight audit: a switch that vanished under fresh data</h3>
        <div class="catch-line">
          <strong>Read this first:</strong> A later audit caught that links 14–47 and 41–47 each weighed only <strong>0.0002</strong> (a thousandth of the cap)—so this switch merely reordered two nearly vanished links. Under 3,500 fresh observations (EXP-008s), <strong>only <span id="freshJoint"></span> of 32 pairs</strong> survived. <a href="{GH}/blob/main/reports/daily/2026-12-24_session31_technical.md" target="_blank">Read the Session 31 audit ↗</a>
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
        <div class="source-links">
          <a href="{GH}/blob/main/reports/daily/2026-12-24_session29_technical.md" target="_blank">Evidence &amp; limits ↗</a>
          <a href="{GH}/blob/main/reports/daily/2026-12-24_session30_technical.md" target="_blank">Fresh-data failure ↗</a>
          <a href="{GH}/blob/main/reports/verification/replay_switch.py" target="_blank">Replay script ↗</a>
        </div>
      </div>
    </div>
  </details>

  <!-- FOUR QUANTITATIVE CHARTS (PRINT-PAPER PLOTLY) -->
  <h3>Four Quantitative Benchmarks (Interactive Charts)</h3>
  <p class="sec-lead">Hover any curve or bar to inspect exact archived measurements.</p>
  <div class="plates-2">
    <div>
      <h4 style="font-family:var(--serif);margin:0 0 4px">Can leaves on a tree remember the root bit? (EXP-009c)</h4>
      <p style="font-family:var(--sans);font-size:0.82rem;color:var(--muted);margin:0 0 6px">Above the Kesten–Stigum limit (p = 3), memory survives deep down the tree; below it (p = 2), memory fades.</p>
      <div class="plot-box" id="plot1"></div>
    </div>
    <div>
      <h4 style="font-family:var(--serif);margin:0 0 4px">Do global bonuses keep big webs in one piece? (EXP-008g)</h4>
      <p style="font-family:var(--sans);font-size:0.82rem;color:var(--muted);margin:0 0 6px">Unconstrained local rules shatter as N reaches 144; only rules rewarding connectivity explicitly hold together.</p>
      <div class="plot-box" id="plot2"></div>
    </div>
    <div>
      <h4 style="font-family:var(--serif);margin:0 0 4px">Can pure random noise fool a particle detector? (EXP-007f)</h4>
      <p style="font-family:var(--sans);font-size:0.82rem;color:var(--muted);margin:0 0 6px">Yes—naive early detectors fired on white noise, forcing us to build strict period-verified detectors in EXP-007h–l.</p>
      <div class="plot-box" id="plot3"></div>
    </div>
    <div>
      <h4 style="font-family:var(--serif);margin:0 0 4px">Flip 1 bit and rewind: why chaos breaks symmetry (EXP-003b)</h4>
      <p style="font-family:var(--sans);font-size:0.82rem;color:var(--muted);margin:0 0 6px">Untouched, both reversible rules return home with 0 errors. Flip 1 bit and chaotic Critters scrambles the whole board.</p>
      <div class="plot-box" id="plot4"></div>
    </div>
  </div>

  <!-- § 5 · PLAIN-ENGLISH GLOSSARY -->
  <h2 id="glossary"><span class="sec-num">§ 5</span> Plain-English Dictionary</h2>
  <p class="sec-lead">Every technical term in this notebook translated into everyday pictures.</p>
  <div class="gloss-list">
    <div class="gloss-item"><b>Bit / Spin (+1 or −1)</b>A two-state switch on a dot—like heads or tails. Our dots carry spins, never (x, y, z) coordinates.</div>
    <div class="gloss-item"><b>Graph / Network</b>A set of dots (vertices) wired by links (edges). It has no built-in shape; 3D drawings are computed purely for human eyes.</div>
    <div class="gloss-item"><b>Flat Torus</b>A square sheet whose top glues to its bottom and left glues to its right—like a Pac-Man screen or a donut surface.</div>
    <div class="gloss-item"><b>Klein Bottle</b>Like a flat torus, except one pair of edges glues with a half-twist. Locally every patch is a normal flat 2D grid.</div>
    <div class="gloss-item"><b>Ollivier–Ricci Curvature (κ)</b>Measures whether a link sits inside a tight clique (κ &gt; 0), a flat grid square (κ = 0), or a stretched shortcut bridge (κ &lt; 0).</div>
    <div class="gloss-item"><b>Bipartite (Two-Colorable)</b>Every dot can be painted black or white like a chessboard so no two neighbors share a color.</div>
    <div class="gloss-item"><b>Loschmidt Echo</b>Run a reversible rule forward, flip one tiny bit, and rewind. Failing to return home measures practical irreversibility.</div>
    <div class="gloss-item"><b>Null Model</b>A boring fake baseline (white noise, shuffled links, or spins turned off) that a real effect must beat cleanly.</div>
    <div class="gloss-item"><b>Pre-registration</b>Freezing exact pass/fail thresholds in Git <em>before</em> running code so nobody can move the goalposts afterward.</div>
    <div class="gloss-item"><b>Role 6 (AI Skeptic Audit)</b>An independent adversarial reviewer—often a rival AI model—empowered to reject claims and downgrade scores.</div>
    <div class="gloss-item"><b>Treewidth</b>How "tree-like" a network is. Low treewidth mathematically proves a 1-edge growth rule can never build a wide 2D sheet.</div>
    <div class="gloss-item"><b>Epistemic Tag</b>Strict truth badge on every claim: <code>[DERIVED]</code> (proved), <code>[OBSERVED]</code> (passed fresh test), or <code>[REFUTED]</code> (archived failure).</div>
  </div>

  <!-- § 6 · FULL HYPOTHESIS ARCHIVE -->
  <h2 id="registry"><span class="sec-num">§ 6</span> Complete Hypothesis &amp; Falsification Archive ({len(hyps)} entries)</h2>
  <p class="sec-lead">Every hypothesis ever tested—including all {stats['refuted_hypotheses']} refutations. Click any experiment ID to open its specification and data on GitHub.</p>

  <div class="filter-bar" id="hypFilters">
    <button class="fbtn active" onclick="filterHyps('ALL', this)">All ({len(hyps)})</button>
    <button class="fbtn" onclick="filterHyps('DERIVED', this)">Proved / Derived</button>
    <button class="fbtn" onclick="filterHyps('SUPPORTED', this)">Reproduced / Observed</button>
    <button class="fbtn" onclick="filterHyps('REFUTED', this)">Refuted</button>
    <button class="fbtn" onclick="filterHyps('ACTIVE', this)">Open</button>
    <input id="hypSearch" class="search-input" type="search" placeholder="Search keyword or EXP-..." oninput="filterHyps(currentHypFilter)" style="margin-left:auto;min-width:210px" />
  </div>
  <div style="overflow-x:auto;max-height:460px;overflow-y:auto">
    <table>
      <thead><tr><th>ID</th><th>Experiment</th><th>Verdict</th><th>Hypothesis</th></tr></thead>
      <tbody id="hypBody"></tbody>
    </table>
  </div>

  <!-- § 7 · JOIN WITH YOUR AI AGENT -->
  <h2 id="join-agent"><span class="sec-num">§ 7</span> Join This Notebook With Your Own AI Agent</h2>
  <p class="sec-lead">
    You need no PhD in theoretical physics. Paste this prompt into <strong>Antigravity, Claude Code, Codex, Cursor, or bb</strong>—your agent picks an open question, pre-registers a test, tries to break its own claim, and opens a Pull Request.
  </p>
  <div class="prompt-box" id="agentPrompt">/goal Clone https://github.com/sfrnw/project-emergence
Read AGENTS.md, START_HERE.md, RESEARCH_STATE.md, NEXT_SESSION.md, and .agents/skills/autoresearch/SKILL.md.
Check open PRs and reports/negative_results/ so you do not repeat already-refuted work.
Pick the highest-information-gain open hypothesis (or design a sharper counterexample or skeptical audit).
Pre-register experiments/EXP-XXX/SPECIFICATION.md before running simulations.
Include strict null controls (white noise, shuffled histories, random rewiring) and pytest unit tests.
Attempt to falsify your own strongest claim (Role 6 adversarial self-audit).
Update hypotheses/hypothesis_registry.json, assets/progress.json, and RESEARCH_LOG.md.
Fork the repo, push a branch, and open a Pull Request with exact reproduction commands (negative results welcome!).</div>
  <div style="display:flex;flex-wrap:wrap;gap:14px;align-items:center;font-family:var(--sans);font-size:0.85rem">
    <button class="plain-btn" onclick="copyPrompt()" id="copyBtn">Copy agent prompt</button>
    <a href="{GH}/blob/main/START_HERE.md" target="_blank">3-Minute Plain-English Tour (START_HERE.md) ↗</a>
    <a href="{GH}/blob/main/CONTRIBUTING_AGENTS.md" target="_blank">Agent Contribution Guide ↗</a>
    <a href="{GH}/blob/main/OPEN_QUESTIONS.md" target="_blank">Open Questions ↗</a>
  </div>

  <footer class="footer">
    <div><em>Ex nihilo spatium, an illusio?</em> — Testing whether space emerges from bits, or breaks.</div>
    <div>
      <a href="{GH}" target="_blank">GitHub</a> ·
      <a href="{GH}/blob/main/START_HERE.md" target="_blank">Start Here</a> ·
      <a href="{GH}/tree/main/mathematics/proofs" target="_blank">Proofs</a> ·
      <a href="{GH}/blob/main/mathematics/FOUNDATIONAL_THEOREMS_MAP.md" target="_blank">Theorems Map</a> ·
      <a href="{GH}/tree/main/reports/negative_results" target="_blank">Skeptic Audits</a> ·
      <a href="{GH}/tree/main/reports/daily" target="_blank">Reports</a>
    </div>
  </footer>
</div>

<script>
{FIGURES_JS}
const DATA = {payload_json};
const GH = "{GH}";
let currentHypFilter = "ALL";

function togglePop(id, btn) {{
  const el = document.getElementById(id);
  if (!el) return;
  const open = el.classList.toggle("open");
  if (btn) btn.classList.toggle("active", open);
}}

function focusNote(id) {{
  if (document.querySelectorAll) document.querySelectorAll(".mnote").forEach(n => n.classList.remove("hi"));
  const el = document.getElementById(id);
  if (el) {{
    el.classList.add("hi");
    if (el.scrollIntoView) el.scrollIntoView({{ behavior: "smooth", block: "nearest" }});
  }}
}}

function copyPrompt() {{
  navigator.clipboard.writeText(document.getElementById("agentPrompt").textContent);
  const b = document.getElementById("copyBtn");
  const old = b.textContent;
  b.textContent = "Copied to clipboard";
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
        `<td style="color:${{g ? '#D8402B' : '#1F56A5'}};font-weight:600">47–${{g ? 41:14}}</td>`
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
  const xy = ids.map(i => [Math.cos(i*Math.PI/32)*142,Math.sin(i*Math.PI/32)*142]);
  const color = i => groups[i] === largest ? '#1F56A5' : '#B5AC9B';
  el('links').innerHTML = edges.map(([i,j]) =>
    `<line x1="${{xy[i][0]}}" y1="${{xy[i][1]}}" x2="${{xy[j][0]}}" y2="${{xy[j][1]}}" stroke="${{color(i)}}" stroke-width="1.2" opacity=".7"/>`
  ).join('') + ids.map(i =>
    `<circle cx="${{xy[i][0]}}" cy="${{xy[i][1]}}" r="3.4" fill="${{color(i)}}"><title>Vertex ${{i}}</title></circle>`
  ).join('');
  el('appearValue').textContent = k + ' / 5';
  el('linkStats').textContent = `${{edges.length}} links · largest group ${{sizes[largest]}} / 64`;
}}

// Shared volumetric 3D ink drawing routine and single animation clock for all rotating networks.
const stage = {{ turn: {{}}, shown: {{}}, draw: {{}}, calm: !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) }};
const _quadCache = new Map();
function _getQuads(n, links) {{
  if (n > 120 || links.length > 360) return [];
  // Two snapshots can share both end edges while the squares between them change.
  const sig = n + ':' + links.filter(q => q[3] >= .45).map(q => q.slice(0, 3).join(',')).join('|');
  const hit = _quadCache.get(sig);
  if (hit && hit.len === links.length) return hit.quads;
  const adj = Array.from({{length: n}}, () => new Set());
  const colMap = new Map();
  for (const [i, j, col, str] of links) {{
    if (str < 0.45) continue;
    adj[i].add(j); adj[j].add(i);
    colMap.set(Math.min(i, j)*1000 + Math.max(i, j), col);
  }}
  const seen = new Set(), quads = [];
  for (let u = 0; u < n; u++) {{
    const nu = [...adj[u]].sort((a, b) => a - b);
    for (let i = 0; i < nu.length; i++) {{
      const a = nu[i]; if (a <= u) continue;
      for (let j = i + 1; j < nu.length; j++) {{
        const c = nu[j]; if (c <= u || adj[a].has(c)) continue;
        for (const w of adj[a]) {{
          if (w <= u || !adj[c].has(w) || adj[u].has(w)) continue;
          const key = [u, a, w, c].sort((p, q) => p - q).join(',');
          if (seen.has(key)) continue;
          seen.add(key);
          const blueCount = [
            colMap.get(Math.min(u,a)*1000+Math.max(u,a)),
            colMap.get(Math.min(a,w)*1000+Math.max(a,w)),
            colMap.get(Math.min(w,c)*1000+Math.max(w,c)),
            colMap.get(Math.min(c,u)*1000+Math.max(c,u)),
          ].filter(k => k === '#1F56A5').length;
          quads.push([u, a, w, c, blueCount >= 3]);
        }}
      }}
    }}
  }}
  if (_quadCache.size > 48) _quadCache.clear();
  _quadCache.set(sig, {{ len: links.length, quads }});
  return quads;
}}

// Recorded networks with signs or particles use the shared tile engine.
const SIGNED = new Set(['closeLinks', 'crystalLinks', 'exchangeLinks', 'gravityLinks', 'bindingLinks']);
const scenes = new WeakMap();
function netScene(id, points, links, nodeColors, marked, mix) {{
  if (mix) {{
    // The two recorded snapshots stay the same while the clock moves between them.
    const kept = scenes.get(mix.a) || new Map();
    if (!kept.has(mix.b)) kept.set(mix.b, Net.scene(mix.a, mix.b, 'none'));
    scenes.set(mix.a, kept);
    return kept.get(mix.b);
  }}
  if (!scenes.has(links)) {{
    const signs = nodeColors && nodeColors.some(q => q === '#D8402B') && id !== 'bindingLinks' && id !== 'gravityLinks';
    scenes.set(links, Net.scene({{p: points, m: marked, g: signs ? nodeColors.map(q => q === '#D8402B' ? 0 : 1) : null,
      l: links.flatMap(q => [q[0], q[1], q[2] === '#D9A41E' && marked.length ? 2 : q[2] === '#1F56A5' ? 1 : 0])}}, null, 'sign'));
  }}
  return scenes.get(links);
}}
function drawNet(id, points, links, nodeColors, marked = [], mix = null) {{
  const el = document.getElementById(id), c = el && el.getContext && el.getContext('2d');
  if (!c) return {{ points: points.length, links: links.length }};
  if (SIGNED.has(id)) {{
    Net.draw(c, el.width, el.height, netScene(id, points, links, nodeColors, marked, mix),
      {{t: mix ? mix.t : 0, yaw: stage.turn[id] || 0, pitch: .62, view: stage.view || 'tiles', scale: .45}});
    return {{ points: points.length, links: links.length }};
  }}
  const W = el.width, H = el.height, a = stage.turn[id] || 0, tilt = .42, R = Math.min(W, H)*.43;
  const ca = Math.cos(a), sa = Math.sin(a), ct = Math.cos(tilt), st = Math.sin(tilt);
  const p = points.map(([x,y,z]) => {{
    const u = x*ca - y*sa, v = x*sa + y*ca, w = v*ct - z*st, yRot = z*ct + v*st, far = 3.2/(3.2 + w);
    return [W/2 + R*u*far, H*.47 - R*yRot*far, w, u, yRot];
  }});
  c.clearRect(0, 0, W, H);

  // Subtle floating ground shadow ellipse on the warm paper for sculptural 3D volume
  if (c.createRadialGradient) {{
    const shY = H * .90, shR = W * .29;
    const sh = c.createRadialGradient(W/2, shY, W*.02, W/2, shY, shR);
    sh.addColorStop(0, 'rgba(110, 100, 82, 0.16)');
    sh.addColorStop(0.65, 'rgba(110, 100, 82, 0.06)');
    sh.addColorStop(1, 'rgba(110, 100, 82, 0)');
    c.save(); c.translate(W/2, shY); c.scale(1, .21);
    c.fillStyle = sh; c.beginPath(); c.arc(0, 0, shR, 0, 7); c.fill(); c.restore();
  }}

  let wMin = Infinity, wMax = -Infinity;
  for (const pt of p) {{ if (pt[2] < wMin) wMin = pt[2]; if (pt[2] > wMax) wMax = pt[2]; }}
  const wSpan = Math.max(.01, wMax - wMin);

  // Translucent Lambert-lit 4-cycle plaquettes (turns flat wireframe into a sculpted 3D shell)
  const quads = _getQuads(points.length, links);
  if (quads.length) {{
    const faces = quads.map(([a0, b0, c0, d0, isBlue]) => {{
      const wm = .25*(p[a0][2] + p[b0][2] + p[c0][2] + p[d0][2]);
      const ux = p[b0][3]-p[a0][3], uy = p[b0][4]-p[a0][4], uz = p[b0][2]-p[a0][2];
      const vx = p[d0][3]-p[a0][3], vy = p[d0][4]-p[a0][4], vz = p[d0][2]-p[a0][2];
      const nx = uy*vz - uz*vy, ny = uz*vx - ux*vz, nz = ux*vy - uy*vx;
      const lamb = Math.abs((-.42*nx + .56*ny - .71*nz) / (Math.hypot(nx, ny, nz) + 1e-9));
      return [wm, a0, b0, c0, d0, isBlue, lamb];
    }}).sort((q, r) => r[0] - q[0]);
    for (const [wm, a0, b0, c0, d0, isBlue, lamb] of faces) {{
      const front = 1 - (wm - wMin)/wSpan;
      const alpha = (.04 + .13*lamb) * (.42 + .65*front);
      c.fillStyle = isBlue ? `rgba(31,86,165,${{alpha.toFixed(3)}})` : `rgba(216,64,43,${{(alpha*.82).toFixed(3)}})`;
      c.beginPath();
      c.moveTo(p[a0][0], p[a0][1]); c.lineTo(p[b0][0], p[b0][1]);
      c.lineTo(p[c0][0], p[c0][1]); c.lineTo(p[d0][0], p[d0][1]);
      c.closePath(); c.fill();
    }}
  }}

  // Depth-cued edges sorted back-to-front (smaller w is closer to camera)
  c.lineCap = 'round';
  for (const [i,j,color,strength,d] of links.map(q => [...q, (p[q[0]][2] + p[q[1]][2])/2]).sort((q,r) => r[4] - q[4])) {{
    const front = 1 - (d - wMin)/wSpan;
    const onPath = marked.length && color === '#D9A41E';
    c.globalAlpha = onPath ? 1 : strength*(.18 + .80*front);
    c.strokeStyle = color;
    c.lineWidth = (W/320)*(onPath ? 2.1 : .62 + 1.05*front);
    c.beginPath(); c.moveTo(p[i][0], p[i][1]); c.lineTo(p[j][0], p[j][1]); c.stroke();
  }}

  // Volumetric depth-shaded 3D nodes with warm paper halo and specular highlight
  const order = p.map((_, idx) => idx).sort((a0, b0) => p[b0][2] - p[a0][2]);
  for (const idx of [...order.filter(i => !marked.includes(i)), ...marked]) {{
    const [x, y, d] = p[idx];
    const front = 1 - (d - wMin)/wSpan;
    const rad = marked.includes(idx) ? W/84 : (W/215)*(.72 + .62*front);
    const col = nodeColors ? nodeColors[idx] : '#1B1A18';
    c.globalAlpha = 1;
    c.fillStyle = '#FBF9F3';
    c.beginPath(); c.arc(x, y, rad + W/520, 0, 7); c.fill();
    c.globalAlpha = marked.includes(idx) ? 1 : .46 + .54*front;
    if (c.createRadialGradient) {{
      const hi = col === '#1F56A5' ? '#79AEE2' : (col === '#D8402B' ? '#F09482' : '#7D766B');
      const g = c.createRadialGradient(x - rad*.32, y - rad*.32, rad*.1, x, y, rad);
      g.addColorStop(0, hi);
      g.addColorStop(0.58, col);
      g.addColorStop(1, col === '#1F56A5' ? '#103159' : (col === '#D8402B' ? '#8C2719' : '#12100E'));
      c.fillStyle = g;
    }} else {{
      c.fillStyle = col;
    }}
    c.beginPath(); c.arc(x, y, rad, 0, 7); c.fill();
  }}
  c.globalAlpha = 1;
  return {{ points: points.length, links: links.length }};
}}

function startStage() {{
  const ids = ['closeLinks', 'crystalLinks', 'exchangeLinks', 'gravityLinks', 'bindingLinks', 'capLinks', 'curvLinks'];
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
  stage.shown.walkerChart = true;
  if (window.IntersectionObserver) new IntersectionObserver(q => {{ stage.shown.walkerChart = q[0].isIntersecting; }}).observe(document.getElementById('walkerChart'));
  stage.shown.passChart = true;
  if (window.IntersectionObserver) new IntersectionObserver(q => {{ stage.shown.passChart = q[0].isIntersecting; }}).observe(document.getElementById('passChart'));
  stage.shown.timeChart = true;
  if (window.IntersectionObserver) new IntersectionObserver(q => {{ stage.shown.timeChart = q[0].isIntersecting; }}).observe(document.getElementById('timeChart'));
  stage.shown.walkChart = true;
  if (window.IntersectionObserver) new IntersectionObserver(q => {{ stage.shown.walkChart = q[0].isIntersecting; }}).observe(document.getElementById('walkChart'));
  if (document.querySelectorAll) {{
    // One switch for every network on the page.
    const tools = [...SIGNED].map(id => {{
      const el = document.getElementById(id), box = document.createElement('div');
      box.className = 'view-switch';
      box.setAttribute('role', 'group');
      box.setAttribute('aria-label', 'Style');
      box.innerHTML = '<button type="button" data-v="tiles">Tiles</button><button type="button" data-v="drawing">Drawing</button>';
      const wrap = document.createElement('div');
      wrap.className = 'net-wrap';
      el.replaceWith(wrap);
      wrap.append(el, box);
      return box;
    }});
    const show = v => {{
      stage.view = v;
      tools.forEach(b => b.querySelectorAll('button').forEach(q => q.setAttribute('aria-pressed', String(q.dataset.v === v))));
      ids.forEach(id => stage.draw[id] && stage.draw[id]());
    }};
    tools.forEach(b => b.querySelectorAll('button').forEach(q => {{ q.onclick = () => show(q.dataset.v); }}));
    show('tiles');
    openFilms();
  }}
  let last = 0;
  const tick = now => {{
    const dt = Math.min(.05, (now - last)/1000 || 0);
    last = now;
    if (walker.play && stage.shown.walkerChart) {{
      walker.at = (walker.at + dt*1.35) % 13;
      drawWalker();
    }}
    if (passage.play && stage.shown.passChart) {{
      passage.at = (passage.at + dt*1.35) % 12;
      drawPass();
    }}
    if (timing.play && stage.shown.timeChart) {{
      timing.at = (timing.at + dt*1.35) % 12;
      drawTime();
    }}
    if (walk.play && stage.shown.walkChart) {{
      walk.at = (walk.at + dt*4) % 76;
      if (walk.at < 75) drawWalk();
    }}
    for (const id of ids) if (stage.shown[id] && (!stage.calm || (id === 'gravityLinks' && gravity.play))) {{
      const el = document.getElementById(id);
      if (!el || !el.dragging) continue;
      const still = el.dragging();
      if (id === 'gravityLinks' && gravity.play && !still) gravity.at += dt / 1.1;
      if (!still && !stage.calm) stage.turn[id] = (stage.turn[id] || 0) + .2*dt;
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
  const ink = ok => ok ? '#1F56A5' : '#D8402B', links = [];
  const later = new Map(B.e.map(q => [q[0]*1000 + q[1], q[2]]));
  for (const [i,j,ok] of A.e) {{
    const key = i*1000 + j;
    if (later.has(key)) {{ links.push([i, j, ink(u > .5 ? later.get(key) : ok), 1]); later.delete(key); }}
    else if (u < 1) links.push([i, j, ink(ok), 1 - u]);
  }}
  if (u > 0) for (const [key,ok] of later) links.push([Math.floor(key/1000), key%1000, ink(ok), u]);
  const shot = f => f.shot || (f.shot = {{p: f.x, l: f.e.flatMap(q => [q[0], q[1], q[2]])}});
  stage.draw.closeLinks = () => drawNet('closeLinks', points, links, null, [], {{a: shot(A), b: shot(B), t: u}});
  const drawn = stage.draw.closeLinks();
  const good = now.e.filter(q => q[2]).length, all = now.e.length;
  el('closeStep').max = top;
  el('closeStep').value = at.toFixed(2);
  // The text and the curve change only with the recorded snapshot.
  const told = [el('closeRun').value, now.t, closing.play].join();
  if (closing.told === told) return {{ ...drawn, good, all }};
  closing.told = told;
  el('closePlay').textContent = closing.play ? 'Pause' : 'Play';
  el('closeKind').textContent = now.k[0].toUpperCase() + now.k.slice(1);
  el('closeStats').textContent = `${{run.n}} dots · sweep ${{now.t.toLocaleString()}} · energy ${{now.w === null ? '—' : now.w.toFixed(0)}} · ${{good}} of ${{all}} links in two squares`;
  const tr = run.trace, hi = Math.max(...tr, 1), x = i => 10 + 300*i/(tr.length - 1), y = v => 60 - 48*v/hi;
  const cx = x(Math.min(tr.length - 1, now.t / run.step)), cy = y(tr[Math.min(tr.length - 1, Math.round(now.t / run.step))]);
  el('closeTrace').innerHTML = `<line x1="10" x2="310" y1="60" y2="60" stroke="#DCD4C2"/>`
    + `<path d="${{tr.map((v,i) => (i ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(v).toFixed(1)).join('')}}" fill="none" stroke="#1F56A5" stroke-width="1.8"/>`
    + `<circle cx="${{cx.toFixed(1)}}" cy="${{cy.toFixed(1)}}" r="4" fill="#D8402B"/>`
    + `<text x="10" y="72" fill="#6E685C" font-size="10" font-family="IBM Plex Sans, sans-serif">0</text><text x="310" y="72" text-anchor="end" fill="#6E685C" font-size="10" font-family="IBM Plex Sans, sans-serif">${{((tr.length - 1)*run.step).toLocaleString()}} sweeps</text>`;
  return {{ ...drawn, good, all }};
}}

function renderCrystal() {{
  const el = id => document.getElementById(id);
  const keys = Object.keys(DATA.crystals || {{}});
  if (!keys.length) return {{ points: 0, links: 0 }};
  const key = (el('crystalArm') && el('crystalArm').value) || keys[0];
  const item = DATA.crystals[key] || DATA.crystals[keys[0]];
  const nodeColors = item.s.map(v => v > 0 ? '#1F56A5' : '#D8402B');
  const links = item.e.map(([i,j,ok]) => [i, j, ok ? '#1F56A5' : '#D9A41E', ok ? 0.92 : 0.96]);
  stage.draw.crystalLinks = () => drawNet('crystalLinks', item.p, links, nodeColors);
  const drawn = stage.draw.crystalLinks();
  el('crystalTitle').textContent = item.label;
  el('crystalStats').textContent = `${{item.n}} dots · ${{item.flat_pct}}% flat links · min cut ${{item.bal_cut}} · avg distance ${{item.mean_dist}} steps${{item.perfect ? ' · 0 defects' : ' · defects remain'}}`;
  el('crystalCaption').textContent = item.caption;
  return drawn;
}}

function renderExchange() {{
  const el = id => document.getElementById(id);
  const item = DATA.exchange[Number(el('exchangeRun').value || 0)];
  const colors = item.p.map((_, i) => !item.s.length ? '#D9A41E' : item.s[i] > 0 ? '#1F56A5' : '#D8402B');
  const edges = item.e.map(([i,j]) => [i,j,'#1B1A18',0.85]);
  const plus = item.s.filter(x => x > 0).length;
  const balance = item.s.length ? `${{plus}} blue · ${{item.s.length-plus}} red` : 'No spins';
  el('exchangeShape').textContent = item.shape ? 'Flat crystal · '+item.shape : 'No flat crystal';
  el('exchangeStats').textContent = `${{balance}} · ${{item.d4}} of ${{item.p.length}} dots have four neighbors · RMS link curvature ${{item.rms.toFixed(4)}}`;
  stage.draw.exchangeLinks = () => drawNet('exchangeLinks', item.p, edges, colors);
  return stage.draw.exchangeLinks();
}}

const gravity = {{at: 0, play: !stage.calm}};
function renderGravity() {{
  const el = id => document.getElementById(id);
  const run = DATA.gravity[Number(el('gravityRun').value || 0)];
  if (gravity.at >= run.frames.length) gravity.at = 0;
  const k = Math.floor(gravity.at), frame = run.frames[k];
  el('gravityPlay').textContent = gravity.play ? 'Pause' : 'Play';
  if (gravity.frame === frame) return gravity.draw();
  const pair = frame.marked.length === 2;
  const colors = frame.p.map((_, i) => frame.marked.includes(i) ? '#D8402B' : '#1F56A5');
  const edges = frame.e.map(([i, j]) => {{
    const a = frame.path.indexOf(i), b = frame.path.indexOf(j);
    const onPath = a >= 0 && b >= 0 && Math.abs(a - b) === 1;
    return [i, j, onPath ? '#D9A41E' : '#1F56A5', onPath ? 1 : .65];
  }});
  el('gravityStep').value = String(k);
  el('gravityShape').textContent = pair
    ? (frame.path.length === 2 ? 'Neighbors · 1 link apart' : (frame.path.length - 1) + ' links apart')
    : 'One particle · local curvature ' + frame.curvature.toFixed(3);
  el('gravityStats').textContent = frame.phase + ' · temperature ' + frame.T.toFixed(2) + ' · snapshot ' + (k+1) + ' of ' + run.frames.length;
  el('gravityLegend').textContent = pair
    ? 'Black dots mark particles. Yellow marks a shortest path. Bars show its length on a scale of 0 to 6 links.'
    : 'The black dot marks the particle. Each bar sums the curvature of its links. Higher values mean stronger positive bending.';
  const values = run.frames.map(f => pair ? f.path.length - 1 : f.curvature);
  // Use one scale for the three pair movies, even if a run never reaches six links.
  const hi = pair ? 6 : Math.max(...values, 1), lo = Math.min(...values, 0);
  const y = v => 52 - (v-lo) * 46 / (hi-lo);
  el('gravityTrace').innerHTML = '<path stroke="#BDB39C" d="M4 '+y(0)+' H316"/>' +
    values.map((v, i) => '<rect x="'+(8 + 17*i)+'" y="'+Math.min(y(v), y(0))+'" width="11" height="'+
      Math.max(1, Math.abs(y(v)-y(0)))+'" fill="'+(i === k ? '#D8402B' : '#1F56A5')+'"/>').join('') +
    '<g fill="#6E685C" font-size="10" font-family="sans-serif"><text x="8" y="69">Start</text>'+
    '<text x="308" y="69" text-anchor="end">Sample 30</text></g>';
  gravity.frame = frame;
  gravity.draw = () => drawNet('gravityLinks', frame.p, edges, colors, frame.marked);
  return gravity.draw();
}}
stage.draw.gravityLinks = renderGravity;

function renderCurvature() {{
  const el = id => document.getElementById(id);
  const kind = el('curvKind').value || 'grid', run = Number(el('curvRun').value || 0);
  const g = DATA.curvature.graphs[kind][run];
  const ink = kind === 'chance' ? '#D8402B' : '#1F56A5';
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
    `<circle cx="${{X(r[1])}}" cy="${{Y(r[2]).toFixed(1)}}" r="3.8" fill="${{color}}" stroke="#FBF9F3" stroke-width="1.5"><title>${{name}}, ${{r[1]}} vertices: ${{r[2].toFixed(2)}} steps</title></circle>`).join('');
  const label = (y,t,col) => `<text x="350" y="${{y}}" fill="${{col}}" font-size="11" font-family="IBM Plex Sans, sans-serif">${{t}}</text>`;
  el('curvChart').innerHTML = grid.map(d => `<line x1="44" x2="344" y1="${{Y(d)}}" y2="${{Y(d)}}" stroke="#E6DFCE"/><text x="38" y="${{Y(d)+4}}" text-anchor="end" fill="#6E685C" font-size="11" font-family="IBM Plex Sans, sans-serif">${{d}}</text>`).join('')
    + sizes.map(m => `<text x="${{X(m)}}" y="230" text-anchor="middle" fill="#6E685C" font-size="11" font-family="IBM Plex Sans, sans-serif">${{m}}</text>`).join('')
    + `<text x="194" y="246" text-anchor="middle" fill="#6E685C" font-size="11" font-family="IBM Plex Sans, sans-serif">Vertices</text><text x="44" y="12" fill="#4A453D" font-size="11" font-family="IBM Plex Sans, sans-serif">Average steps between two dots</text>`
    + `<path d="${{line(torus)}}" fill="none" stroke="#6E685C" stroke-width="1.5" stroke-dasharray="5 4"/>`
    + `<path d="${{line(m => median('R',m))}}" fill="none" stroke="#D8402B" stroke-width="2"/><path d="${{line(m => median('T',m))}}" fill="none" stroke="#1F56A5" stroke-width="2"/>`
    + dots('R','#D8402B','Curvature off') + dots('T','#1F56A5','Curvature on')
    + label(Y(median('T',196))+16,'Curvature on','#1F56A5') + label(Y(torus(196))-4,'Square torus','#6E685C') + label(Y(median('R',196))+4,'Curvature off','#D8402B');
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
  const color = i => groups[i] === largest ? '#1F56A5' : '#B5AC9B';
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
  document.getElementById("frontierNote").textContent = p.frontier_note;

  const sb = document.getElementById("segBar");
  sb.innerHTML = p.stages.map(s => '<a class="chapter" href="#scoreboard"><span class="tile">' +
    [0, 1, 2, 3].map(i => '<i class="seg' + (i < s.level ? ' on' : '') + '"></i>').join('') +
    '</span>' + s.name[0] + s.name.slice(1).toLowerCase() + '<small>' + s.level + ' of 4</small></a>').join('');

  const st = p.stats;
  const items = [
    [st.sessions, "Sessions", GH + "/tree/main/reports/daily"],
    [st.experiments, "Suites", GH + "/tree/main/experiments"],
    [st.proved_theorems, "Certified Proofs", "proofs/index.html"],
    [st.refuted_hypotheses, "Refuted Claims", GH + "/tree/main/reports/negative_results"],
    [st.role6_audits, "Skeptic Audits", GH + "/tree/main/reports/negative_results"],
    [st.tests_passed + "/" + st.tests_passed, "Tests Passing", GH + "/tree/main/tests"]
  ];
  document.getElementById("statsRow").innerHTML = items.map(([v, l, href]) =>
    `<a class="stat-item" href="${{href}}" target="_blank"><span class="stat-val">${{v}}</span><span class="stat-lbl">${{l}} ↗</span></a>`
  ).join("");
}}

function renderStages() {{
  const p = DATA.progress;
  const list = document.getElementById("stagesList");
  list.innerHTML = p.stages.map((s, idx) => {{
    const isFront = s.name === p.frontier;
    const startOpen = isFront || s.name === "SPACE";
    let pips = "";
    for (let c = 0; c < 4; c++) {{
      let cls = "pip";
      if (c < s.level) cls += isFront ? " front" : " on";
      pips += `<span class="${{cls}}"></span>`;
    }}
    const verdict = (s.verdict || "").toLowerCase().replace(/^./, ch => ch.toUpperCase());
    const links = (s.key_links || []).map(lk =>
      `<a href="${{GH}}/blob/main/${{lk.path}}" target="_blank" onclick="event.stopPropagation()">${{lk.label}} ↗</a>`
    ).join(" · ");
    return `
      <div class="stage-row ${{isFront ? 'frontier' : ''}} ${{startOpen ? 'open' : ''}}" onclick="this.classList.toggle('open')">
        <div class="stage-head">
          <div>
            <span class="st-title">${{idx + 1}}. ${{s.name[0] + s.name.slice(1).toLowerCase()}}</span>
            <span class="st-sub">${{s.plain_title || ''}}</span>
          </div>
          <div class="pips">${{pips}} <span style="margin-left:4px">${{s.level}}/4</span></div>
          <div class="st-verdict">${{verdict}}</div>
          <div class="st-q">${{s.plain_question || s.goal}}</div>
          <div class="st-chev">▸</div>
        </div>
        <div class="stage-detail">
          <p style="margin:0 0 8px"><strong style="color:#1B1A18">What worked:</strong> ${{s.note}}</p>
          ${{s.plain_caveat ? `<p style="margin:0 0 8px;color:#6B2A1F"><strong>The honest catch:</strong> ${{s.plain_caveat}}</p>` : ''}}
          <details class="dig" onclick="event.stopPropagation()" style="margin:4px 0 8px">
            <summary>Technical audit log</summary>
            <div class="dig-body">${{s.status}}</div>
          </details>
          ${{links ? `<div class="source-links">${{links}}</div>` : ''}}
        </div>
      </div>`;
  }}).join("");
}}

function renderPlots() {{
  const layoutBase = {{
    paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "#F5F1E6",
    font: {{ color: "#1B1A18", size: 11, family: "IBM Plex Sans, sans-serif" }},
    margin: {{ l: 48, r: 14, t: 14, b: 48 }},
    xaxis: {{ gridcolor: "#E3DCCB", linecolor: "#BDB5A3", zerolinecolor: "#D5CCB8" }},
    yaxis: {{ gridcolor: "#E3DCCB", linecolor: "#BDB5A3", zerolinecolor: "#D5CCB8" }},
    legend: {{ orientation: "h", y: -0.28 }}
  }};

  const bp78 = DATA.exp009c.filter(r => Math.abs(r.beta - 0.78) < 1e-4);
  const bp3 = bp78.filter(r => r.p === 3).sort((a,b) => a.depth - b.depth);
  const bp2 = bp78.filter(r => r.p === 2).sort((a,b) => a.depth - b.depth);
  Plotly.newPlot("plot1", [
    {{ x: bp3.map(r => r.depth), y: bp3.map(r => r.bp_root_mi_bits), name: "3 children/node (above limit)", mode: "lines+markers", line: {{ color: "#1F56A5", width: 2.5 }} }},
    {{ x: bp2.map(r => r.depth), y: bp2.map(r => r.bp_root_mi_bits), name: "2 children/node (fades out)", mode: "lines+markers", line: {{ color: "#D9A41E", width: 2.5 }} }},
    {{ x: bp3.map(r => r.depth), y: bp3.map(r => r.single_leaf_mi_bits), name: "Single leaf only", mode: "lines+markers", line: {{ color: "#D8402B", dash: "dot", width: 2.0 }} }}
  ], {{ ...layoutBase, xaxis: {{ ...layoutBase.xaxis, title: "Tree Depth" }}, yaxis: {{ ...layoutBase.yaxis, title: "Memory of Root (bits)" }} }}, {{ responsive: true }});

  const palette = ["#1F56A5", "#D8402B", "#D9A41E", "#1F6B52", "#6E685C", "#8A4F7D"];
  const modes = [...new Set(DATA.exp008g.map(x => x.mode))];
  Plotly.newPlot("plot2", modes.map((m, i) => {{
    const sub = DATA.exp008g.filter(x => x.mode === m).sort((a,b) => a.N - b.N);
    return {{ x: sub.map(r => r.N), y: sub.map(r => r.lcc_fraction_active), name: m, mode: "lines+markers", line: {{ color: palette[i % palette.length], width: 2 }} }};
  }}), {{ ...layoutBase, xaxis: {{ ...layoutBase.xaxis, title: "System Size N" }}, yaxis: {{ ...layoutBase.yaxis, title: "Largest connected share" }} }}, {{ responsive: true }});

  const r7d = ["margolus_critters", "conway_life", "highlife", "margolus_gas", "random_bs_null", "iid_white_noise_null"];
  const g7d = (r, reg) => (DATA.exp007f.find(x => x.rule === r && x.regime === reg) || {{}}).n_active_coherent ?? null;
  Plotly.newPlot("plot3", [
    {{ x: r7d, y: r7d.map(r => g7d(r, "vacuum_droplet")), name: "Vacuum droplet", type: "bar", marker: {{ color: "#D8402B" }} }},
    {{ x: r7d, y: r7d.map(r => g7d(r, "uniform_soup_d12")), name: "Uniform soup", type: "bar", marker: {{ color: "#1F56A5" }} }}
  ], {{ ...layoutBase, barmode: "group", yaxis: {{ ...layoutBase.yaxis, title: "Detected candidates" }} }}, {{ responsive: true }});

  Plotly.newPlot("plot4", [
    {{ x: DATA.exp003b.map(r => r.rule), y: DATA.exp003b.map(r => r.loschmidt_1bit_hamming_t200), name: "1-Bit Flip Scramble", type: "bar", marker: {{ color: "#1F56A5" }} }},
    {{ x: DATA.exp003b.map(r => r.rule), y: DATA.exp003b.map(r => r.echo_entropy_irreversibility), name: "Rewind Entropy Gap (bits)", type: "bar", marker: {{ color: "#D8402B" }} }}
  ], {{ ...layoutBase, barmode: "group", yaxis: {{ ...layoutBase.yaxis, title: "Scramble / Entropy Gap" }} }}, {{ responsive: true }});
}}

function tagSpan(tag) {{
  if (tag === "DERIVED") return `<span class="tag-txt tag-derived">[${{tag}}]</span>`;
  if (tag === "REPRODUCED" || tag === "OBSERVED") return `<span class="tag-txt tag-obs">[${{tag}}]</span>`;
  if (tag === "REFUTED") return `<span class="tag-txt tag-refuted">[${{tag}}]</span>`;
  return `<span class="tag-txt tag-open">[${{tag}}]</span>`;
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
    `<tr><td><b>${{h.id}}</b></td><td>${{expLink(h.experiment)}}</td><td>${{tagSpan(h.epistemic_tag)}}</td><td>${{h.title}}</td></tr>`
  ).join("");
}}

if (window.location && window.location.protocol === 'file:') {{
  document.getElementById('gravitySpec').href = '../experiments/EXP-062c/SPECIFICATION.md';
  document.getElementById('gravityFrames').href = '../results/EXP-062c/movie_trajectories.json';
  document.getElementById('gravityRows').href = '../results/EXP-062c/runs.csv';
  document.getElementById('gravityReview').href = '../reports/negative_results/adversarial_review_exp062c.md';
  document.getElementById('exchangeSpec').href = '../experiments/EXP-070/SPECIFICATION.md';
  document.getElementById('exchangeRows').href = '../results/EXP-070/runs.csv';
  document.getElementById('exchangePaper').href = '../mathematics/papers/paper_12_replica_exchange.pdf';
}}
document.getElementById('freshJoint').textContent = DATA.fresh.joint;
renderPulse();
{BINDING_JS}
{TRANSPORT_JS}
{OCCUPANCY_JS}
{PASSAGE_JS}
{WALKER_JS}
startStage();
renderClosing();
renderCrystal();
renderExchange();
renderGravity();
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
    from emergence.build_notebook import build as build_notebook
    from emergence.proof_index import build as build_proof_index
    build_proof_index()
    build_notebook(stats["sessions"], html)
    out = DOCS / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"Built living print-magazine public dashboard ({len(html):,} bytes) -> {out}")
    return out


if __name__ == "__main__":
    from emergence.compute import full_speed
    full_speed()
    build_dashboard()
