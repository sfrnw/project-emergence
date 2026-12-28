"""Render real-data 3D rotating GIF and interactive HTML5 viewer for EXP-019:
N = 36 flat torus (E = 0) vs N = 36 8-corner sphere with 4 paired long links (E = 4)
taken directly from experiments/EXP-019/surfaces.npz, paired with the archived N = 36
parallel-tempering crossover across beta = 0.80 -> 4.00 from results/EXP-019/visits.csv.

3D vertex positions come purely from shortest-path stress majorization (layout3d.py) for
display only; no coordinates enter the graph energy or sampling rule.
"""

from __future__ import annotations

import csv
import json
import math
import sys
from collections import defaultdict
from itertools import permutations
from pathlib import Path

import networkx as nx
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "experiments" / "EXP-015")]
import exact_shapes as shapes  # noqa: E402
from emergence.layout3d import positions  # noqa: E402

OUT_GIF = ROOT / "assets" / "exp019-sphere-vs-sheet.gif"
OUT_HTML = ROOT / "visualizations" / "interactive" / "exp019_sphere_vs_sheet_live.html"
OUT_JSON = ROOT / "results" / "EXP-019" / "crossover_movie_data.json"

BETAS = np.exp(np.linspace(np.log(0.8), np.log(4.0), 10))


def _font(size: int = 12):
    for p in ("C:/Windows/Fonts/segoeui.ttf", "segoeui.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _find_paired_sphere_36() -> tuple[nx.Graph, list[tuple[int, int]]]:
    """Load the first balanced 8-corner N=36 sphere from surfaces.npz with an allowed 4-link pairing."""
    with np.load(ROOT / "experiments" / "EXP-019" / "surfaces.npz") as z:
        tables = z["t36"]
        meta = z["m36"]
    for t, (_order, chi) in zip(tables, meta):
        if int(chi) != 2:
            continue
        g = nx.Graph((u, int(v)) for u, row in enumerate(t) for v in row if v >= 0)
        color = nx.bipartite.color(g)
        black = [v for v in g if g.degree(v) == 3 and color[v] == 0]
        white = [v for v in g if g.degree(v) == 3 and color[v] == 1]
        if len(black) != 4 or len(white) != 4:
            continue
        for perm in permutations(white):
            if any(w in g[u] for u, w in zip(black, perm)):
                continue
            near = {v: set(g[v]) for v in g}
            links = list(zip(black, perm))
            for u, w in links:
                near[u].add(w)
                near[w].add(u)
            if all(not (near[x] & near[w]) - {u} for u, w in links for x in near[u] - {w}) and all(
                len(near[a] & near[b]) <= 2 for a in g for b in g if a < b
            ):
                h = g.copy()
                h.add_edges_from(links)
                return h, [(int(u), int(w)) for u, w in links]
    raise RuntimeError("No valid paired N=36 sphere found in surfaces.npz")


def build_movie_data() -> dict:
    # 1. Archived N=36 flat torus (6x6 shift 0)
    torus_nb = shapes.build("torus", 6, 6, 0)
    g_torus = nx.Graph((u, int(v)) for u, row in enumerate(torus_nb) for v in row)
    pos_torus = positions(g_torus).tolist()
    edges_torus = [[int(u), int(v)] for u, v in sorted(g_torus.edges())]

    # 2. Archived N=36 sphere + 4 allowed long links
    g_sph, long_links = _find_paired_sphere_36()
    long_set = {tuple(sorted(e)) for e in long_links}
    pos_sph = positions(g_sph).tolist()
    edges_sph = [[int(u), int(v), 1 if tuple(sorted((u, v))) in long_set else 0] for u, v in sorted(g_sph.edges())]

    # 3. Archived N=36 visits & exact ratio across k=0..9
    exact_row = {}
    with (ROOT / "results" / "EXP-019" / "exact.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if int(r["n"]) == 36:
                exact_row = r
                break
    exact_sph = float(exact_row["sphere"])
    exact_proj = float(exact_row["projective"])

    seen = defaultdict(int)
    with (ROOT / "results" / "EXP-019" / "visits.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if int(r["n"]) == 36:
                seen[int(r["replica"]), r["state"]] += int(r["visits"])

    curve = []
    for k, b in enumerate(BETAS):
        fl = seen[k, "flat"]
        sp = seen[k, "sphere"]
        pr = seen[k, "projective"]
        tot = fl + sp + pr + seen[k, "other"] + seen[k, "two_projective"]
        emp_sph_flat = (sp / fl) if fl > 0 else None
        ex_sph_flat = exact_sph * math.exp(-4.0 * float(b))
        ex_proj_flat = exact_proj * math.exp(-2.0 * float(b))
        curve.append(
            dict(
                k=k,
                beta=round(float(b), 4),
                flat=int(fl),
                sphere=int(sp),
                projective=int(pr),
                other=int(seen[k, "other"]),
                total=int(tot),
                emp_ratio=round(emp_sph_flat, 5) if emp_sph_flat is not None else None,
                exact_sph_ratio=round(ex_sph_flat, 5),
                exact_proj_ratio=round(ex_proj_flat, 5),
                flat_share=round(fl / tot, 4) if tot else 0.0,
                sphere_share=round(sp / tot, 4) if tot else 0.0,
            )
        )

    data = dict(
        experiment="EXP-019",
        n=36,
        exact_sphere_over_flat=round(exact_sph, 4),
        exact_projective_over_flat=round(exact_proj, 4),
        torus=dict(positions=pos_torus, edges=edges_torus),
        sphere=dict(positions=pos_sph, edges=edges_sph),
        curve=curve,
    )
    OUT_JSON.write_text(json.dumps(data, indent=1), encoding="utf-8")
    return data


def project(pt: list[float], ang_y: float, ang_x: float, cx: float, cy: float, scale: float):
    x, y, z = pt
    cy_v, sy_v = math.cos(ang_y), math.sin(ang_y)
    x1 = x * cy_v + z * sy_v
    z1 = -x * sy_v + z * cy_v
    cx_v, sx_v = math.cos(ang_x), math.sin(ang_x)
    y2 = y * cx_v - z1 * sx_v
    z2 = y * sx_v + z1 * cx_v
    persp = 3.0 / (3.6 - z2)
    return cx + x1 * scale * persp, cy - y2 * scale * persp, z2


def render_gif(data: dict) -> None:
    W, H = 1040, 420
    f_title = _font(13)
    f_sub = _font(11)
    n_frames = 50
    frames: list[Image.Image] = []
    curve = data["curve"]

    # Plot box for right panel
    px0, py0, px1, py1 = 695, 72, 1010, 345
    log_min, log_max = -4.0, 2.5

    def map_pt(k_val: float, ratio: float):
        x = px0 + (k_val / 9.0) * (px1 - px0)
        lv = max(log_min, min(log_max, math.log10(max(ratio, 1e-6))))
        y = py1 - ((lv - log_min) / (log_max - log_min)) * (py1 - py0)
        return x, y

    for fi in range(n_frames):
        ang_y = 0.3 + 2.0 * math.pi * (fi / float(n_frames))
        ang_x = 0.34
        ki = min(9, int(fi * 10 / n_frames))
        pt_k = curve[ki]

        img = Image.new("RGB", (W, H), (250, 247, 240))
        draw = ImageDraw.Draw(img)

        draw.text(
            (16, 10),
            f"EXP-019 Exact Multiplicity vs Sampling (N=36) | Replica k={ki} (beta={pt_k['beta']:.2f}) | "
            f"Exact Omega(sphere)/Omega(flat) = {data['exact_sphere_over_flat']:.1f}",
            fill=(28, 26, 23),
            font=f_title,
        )

        # Left: Flat Torus
        draw.text((22, 38), "Flat Torus (E = 0, 72 edges in 2 squares)", fill=(27, 77, 137), font=f_sub)
        draw.text((22, 54), f"Sampled share at k={ki}: {100*pt_k['flat_share']:.1f}% ({pt_k['flat']:,} visits)", fill=(108, 100, 88), font=f_sub)
        t_pts = [project(p, ang_y, ang_x, 175, 228, 115.0) for p in data["torus"]["positions"]]
        t_edges = sorted(((0.5 * (t_pts[u][2] + t_pts[v][2]), u, v) for u, v in data["torus"]["edges"]), key=lambda e: e[0])
        for _, u, v in t_edges:
            draw.line([t_pts[u][0], t_pts[u][1], t_pts[v][0], t_pts[v][1]], fill=(27, 77, 137), width=2)
        for u in sorted(range(len(t_pts)), key=lambda i: t_pts[i][2]):
            x, y, _ = t_pts[u]
            draw.ellipse([x - 3.5, y - 3.5, x + 3.5, y + 3.5], fill=(27, 77, 137), outline=(250, 247, 240))

        # Middle: 8-Corner Sphere + 4 Long Links
        draw.text((345, 38), "8-Corner Sphere + 4 Long Links (E = 4)", fill=(200, 62, 43), font=f_sub)
        draw.text((345, 54), f"Sampled share at k={ki}: {100*pt_k['sphere_share']:.1f}% ({pt_k['sphere']:,} visits)", fill=(108, 100, 88), font=f_sub)
        s_pts = [project(p, ang_y, ang_x, 505, 228, 115.0) for p in data["sphere"]["positions"]]
        s_edges = sorted(((0.5 * (s_pts[u][2] + s_pts[v][2]), u, v, is_l) for u, v, is_l in data["sphere"]["edges"]), key=lambda e: e[0])
        for _, u, v, is_l in s_edges:
            col = (200, 62, 43) if is_l else (120, 145, 175)
            draw.line([s_pts[u][0], s_pts[u][1], s_pts[v][0], s_pts[v][1]], fill=col, width=3 if is_l else 1)
        corner_nodes = {u for u, v, is_l in data["sphere"]["edges"] if is_l} | {v for u, v, is_l in data["sphere"]["edges"] if is_l}
        for u in sorted(range(len(s_pts)), key=lambda i: s_pts[i][2]):
            x, y, _ = s_pts[u]
            col = (200, 62, 43) if u in corner_nodes else (27, 77, 137)
            r = 4.5 if u in corner_nodes else 3.2
            draw.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=(250, 247, 240))

        # Right: Crossover plot (log10 sphere/flat vs beta)
        draw.text((px0, 38), "N=36 Sphere / Flat Ratio vs beta", fill=(28, 26, 23), font=f_sub)
        draw.text((px0, 54), "Solid: exact 5176.3 exp(-4b) | Dots: 6 ladders", fill=(108, 100, 88), font=f_sub)
        draw.rectangle([px0, py0, px1, py1], outline=(185, 178, 165), fill=(246, 242, 233))

        # Parity line y = 1 (log10 = 0)
        _, y_eq = map_pt(0, 1.0)
        draw.line([px0, y_eq, px1, y_eq], fill=(201, 138, 30), width=1)
        draw.text((px0 + 4, y_eq - 14), "parity = 1 (sphere = flat)", fill=(165, 110, 20), font=f_sub)

        # Exact curve
        ex_poly = [map_pt(c["k"], c["exact_sph_ratio"]) for c in curve]
        for a, b_pt in zip(ex_poly, ex_poly[1:]):
            draw.line([a[0], a[1], b_pt[0], b_pt[1]], fill=(28, 26, 23), width=2)

        # Empirical points (k >= 4 where flat visits > 0)
        for c in curve:
            if c["emp_ratio"] is not None and c["flat"] >= 20:
                ex_x, ex_y = map_pt(c["k"], c["emp_ratio"])
                col = (200, 62, 43) if c["emp_ratio"] > 1.0 else (27, 77, 137)
                draw.ellipse([ex_x - 4, ex_y - 4, ex_x + 4, ex_y + 4], fill=col, outline=(250, 247, 240))

        # Active cursor
        cx_k, cy_k = map_pt(pt_k["k"], pt_k["exact_sph_ratio"])
        draw.line([cx_k, py0, cx_k, py1], fill=(200, 62, 43), width=1)
        draw.ellipse([cx_k - 6, cy_k - 6, cx_k + 6, cy_k + 6], outline=(200, 62, 43), width=2)
        winner = "SPHERE WINS (6/6 at k=5)" if pt_k["exact_sph_ratio"] > 1.0 else "FLAT WINS (6/6 at k=9)"
        draw.text((px0, py1 + 8), f"beta={pt_k['beta']:.2f} | {winner}", fill=(200, 62, 43) if pt_k["exact_sph_ratio"] > 1.0 else (27, 77, 137), font=f_sub)

        draw.text(
            (16, H - 22),
            "3D positions = stress-majorization layout for display only | Real archived N=36 graphs & 6-ladder tempering counts (EXP-019)",
            fill=(110, 104, 92),
            font=f_sub,
        )
        frames.append(img.convert("P", palette=Image.ADAPTIVE, colors=64))

    durations = [120] * len(frames)
    durations[0] = 600
    durations[-1] = 1200
    OUT_GIF.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(OUT_GIF, save_all=True, append_images=frames[1:], duration=durations, loop=0, optimize=True)


def render_html(data: dict) -> None:
    payload = json.dumps(data, separators=(",", ":"))
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>EXP-019 | Exact Spheres vs Flat Sheets (N = 36)</title>
<style>
  body {{ margin:0; background:#FAF7F0; color:#1C1A17; font-family: Georgia, "Times New Roman", serif; }}
  .wrap {{ max-width: 1060px; margin: 20px auto; padding: 0 18px; }}
  h1 {{ font-size: 1.45rem; margin: 0 0 6px; }}
  .sub {{ font-family: system-ui, sans-serif; font-size: 0.88rem; color: #5C5549; margin-bottom: 14px; }}
  .bar {{ display:flex; gap:12px; align-items:center; flex-wrap:wrap; margin-bottom:12px; font-family: system-ui, sans-serif; font-size: 0.88rem; }}
  button {{ background:#1B4D89; color:#FAF7F0; border:0; border-radius:4px; padding:6px 12px; cursor:pointer; }}
  canvas {{ width:100%; height:auto; border:1px solid #D8D0C0; border-radius:4px; background:#FAF7F0; cursor:grab; }}
  .foot {{ font-family: system-ui, sans-serif; font-size: 0.8rem; color:#6E685C; margin-top:8px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>EXP-019 — Flat Torus (E = 0) vs. 8-Corner Sphere with 4 Long Links (E = 4) at N = 36</h1>
  <div class="sub">Real archived graphs from <code>surfaces.npz</code> and 6-ladder parallel-tempering counts from <code>visits.csv</code>. Drag to rotate in 3D; use the slider to sweep inverse temperature &beta;.</div>
  <div class="bar">
    <button id="toggle">Pause</button>
    <label>Replica k: <input id="slider" type="range" min="0" max="9" step="1" value="5" /> <span id="readout"></span></label>
  </div>
  <canvas id="cv" width="1040" height="420"></canvas>
  <div class="foot">Positions are computed purely from graph shortest-path stress majorization (layout3d.py) for visualization. No coordinates enter the Hamiltonian.</div>
</div>
<script>
const DATA = {payload};
const cv = document.getElementById('cv'), ctx = cv.getContext('2d');
const slider = document.getElementById('slider'), readout = document.getElementById('readout'), btn = document.getElementById('toggle');
let playing = true, angY = 0.35, angX = 0.34, dragging = false, lastX = 0, lastY = 0, tick = 0;

btn.onclick = () => {{ playing = !playing; btn.textContent = playing ? 'Pause' : 'Play'; }};
cv.onmousedown = e => {{ dragging = true; lastX = e.clientX; lastY = e.clientY; }};
window.onmouseup = () => dragging = false;
window.onmousemove = e => {{
  if (!dragging) return;
  angY += (e.clientX - lastX) * 0.01;
  angX += (e.clientY - lastY) * 0.01;
  lastX = e.clientX; lastY = e.clientY;
}};

function proj(pt, cx, cy, scale) {{
  const [x, y, z] = pt;
  const cyv = Math.cos(angY), syv = Math.sin(angY);
  const x1 = x * cyv + z * syv, z1 = -x * syv + z * cyv;
  const cxv = Math.cos(angX), sxv = Math.sin(angX);
  const y2 = y * cxv - z1 * sxv, z2 = y * sxv + z1 * cxv;
  const p = 3.0 / (3.6 - z2);
  return [cx + x1 * scale * p, cy - y2 * scale * p, z2];
}}

function draw() {{
  if (playing && !dragging) {{
    angY += 0.018;
    tick++;
    if (tick % 45 === 0) slider.value = (Number(slider.value) + 1) % 10;
  }}
  const k = Number(slider.value), c = DATA.curve[k];
  readout.textContent = `k=${{k}} (beta=${{c.beta.toFixed(2)}}): exact sph/flat=${{c.exact_sph_ratio.toFixed(4)}}, sampled flat=${{c.flat.toLocaleString()}}, sphere=${{c.sphere.toLocaleString()}}`;
  ctx.fillStyle = '#FAF7F0'; ctx.fillRect(0, 0, cv.width, cv.height);

  // Torus
  ctx.fillStyle = '#1B4D89'; ctx.font = '13px system-ui,sans-serif';
  ctx.fillText('Flat Torus (E = 0, 72 edges in 2 squares)', 22, 28);
  const tp = DATA.torus.positions.map(p => proj(p, 175, 228, 115));
  DATA.torus.edges.forEach(([u, v]) => {{
    ctx.strokeStyle = '#1B4D89'; ctx.lineWidth = 1.8;
    ctx.beginPath(); ctx.moveTo(tp[u][0], tp[u][1]); ctx.lineTo(tp[v][0], tp[v][1]); ctx.stroke();
  }});
  tp.forEach(([x, y]) => {{ ctx.fillStyle = '#1B4D89'; ctx.beginPath(); ctx.arc(x, y, 3.5, 0, 6.283); ctx.fill(); }});

  // Sphere
  ctx.fillStyle = '#C83E2B';
  ctx.fillText('8-Corner Sphere + 4 Long Links (E = 4)', 345, 28);
  const sp = DATA.sphere.positions.map(p => proj(p, 505, 228, 115));
  const corners = new Set();
  DATA.sphere.edges.forEach(([u, v, isL]) => {{
    if (isL) {{ corners.add(u); corners.add(v); }}
    ctx.strokeStyle = isL ? '#C83E2B' : '#7891AF'; ctx.lineWidth = isL ? 3.0 : 1.2;
    ctx.beginPath(); ctx.moveTo(sp[u][0], sp[u][1]); ctx.lineTo(sp[v][0], sp[v][1]); ctx.stroke();
  }});
  sp.forEach(([x, y], i) => {{
    ctx.fillStyle = corners.has(i) ? '#C83E2B' : '#1B4D89';
    ctx.beginPath(); ctx.arc(x, y, corners.has(i) ? 4.5 : 3.2, 0, 6.283); ctx.fill();
  }});

  // Right chart
  const px0 = 695, py0 = 56, px1 = 1010, py1 = 355;
  ctx.fillStyle = '#F6F2E9'; ctx.fillRect(px0, py0, px1 - px0, py1 - py0);
  ctx.strokeStyle = '#B9B2A5'; ctx.lineWidth = 1; ctx.strokeRect(px0, py0, px1 - px0, py1 - py0);
  const mapPt = (kv, val) => {{
    const x = px0 + (kv / 9) * (px1 - px0);
    const lv = Math.max(-4, Math.min(2.5, Math.log10(Math.max(val, 1e-6))));
    const y = py1 - ((lv + 4) / 6.5) * (py1 - py0);
    return [x, y];
  }};
  const [, y1] = mapPt(0, 1);
  ctx.strokeStyle = '#C98A1E'; ctx.beginPath(); ctx.moveTo(px0, y1); ctx.lineTo(px1, y1); ctx.stroke();
  ctx.strokeStyle = '#1C1A17'; ctx.lineWidth = 2; ctx.beginPath();
  DATA.curve.forEach((r, i) => {{ const [x, y] = mapPt(r.k, r.exact_sph_ratio); if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); }});
  ctx.stroke();
  DATA.curve.forEach(r => {{
    if (r.emp_ratio !== null && r.flat >= 20) {{
      const [x, y] = mapPt(r.k, r.emp_ratio);
      ctx.fillStyle = r.emp_ratio > 1 ? '#C83E2B' : '#1B4D89';
      ctx.beginPath(); ctx.arc(x, y, 4.5, 0, 6.283); ctx.fill();
    }}
  }});
  const [cxk, cyk] = mapPt(c.k, c.exact_sph_ratio);
  ctx.strokeStyle = '#C83E2B'; ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.moveTo(cxk, py0); ctx.lineTo(cxk, py1); ctx.stroke();
  ctx.beginPath(); ctx.arc(cxk, cyk, 6, 0, 6.283); ctx.stroke();
  ctx.fillStyle = '#1C1A17'; ctx.fillText('N=36 Sphere/Flat Ratio vs beta', px0, 28);
  requestAnimationFrame(draw);
}}
requestAnimationFrame(draw);
</script>
</body>
</html>
"""
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    d = build_movie_data()
    render_gif(d)
    render_html(d)
    print(f"Rendered {OUT_GIF} ({OUT_GIF.stat().st_size} B) and {OUT_HTML} ({OUT_HTML.stat().st_size} B)")
