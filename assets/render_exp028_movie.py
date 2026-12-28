"""Render real-data 3D rotating animated GIF and interactive HTML5 viewer for EXP-028
(seed 0, N=32) comparing Lamas's CCM (no Hastings), CCM Exact MH (+ Hastings dense
collapse), and Exact LP Ollivier-Ricci Flatness (zero hard degree, bipartition, or
square rules).

3D vertex positions come purely from shortest-path stress majorization for drawing
only; zero coordinates enter any Hamiltonian.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def _editorial_font(size: int = 12):
    for p in ("C:/Windows/Fonts/segoeui.ttf", "segoeui.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default()


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "results" / "EXP-028" / "ccm_movie_data.json"
OUT_GIF = ROOT / "assets" / "exp028-ccm-vs-ricci-flat.gif"
OUT_HTML = ROOT / "visualizations" / "interactive" / "exp028_ccm_live.html"


def project(
    pt: list[float], ang_y: float, ang_x: float, cx: float, cy: float, scale: float
) -> tuple[float, float, float]:
    x, y, z = pt
    cy_v, sy_v = math.cos(ang_y), math.sin(ang_y)
    x1 = x * cy_v + z * sy_v
    z1 = -x * sy_v + z * cy_v
    cx_v, sx_v = math.cos(ang_x), math.sin(ang_x)
    y2 = y * cx_v - z1 * sx_v
    z2 = y * sx_v + z1 * cx_v
    persp = 3.0 / (3.5 - z2)
    return cx + x1 * scale * persp, cy - y2 * scale * persp, z2


def render_gif(data: dict) -> None:
    W_img, H_img = 1080, 440
    font = _editorial_font(12)
    arm_specs = [
        ("ccm_lamas_no_hastings", "CCM Lamas (no Hastings)", (196, 132, 24), (196, 132, 24)),
        ("ccm_lamas_exact_mh", "CCM Exact MH (+ Hastings)", (200, 62, 43), (200, 62, 43)),
        ("ricci_flat_exact_mh", "Exact Ricci-Flat MH (sum k^2)", (27, 77, 137), (27, 77, 137)),
    ]
    n_stages = len(data["arms"]["ccm_lamas_no_hastings"]["frames"])
    sub_steps = 5
    pil_frames: list[Image.Image] = []

    for fi in range(n_stages * sub_steps):
        si = fi // sub_steps
        ang_y = 0.35 + 2.0 * math.pi * (fi / float(n_stages * sub_steps))
        ang_x = 0.32
        img = Image.new("RGB", (W_img, H_img), (250, 247, 240))
        draw = ImageDraw.Draw(img)

        draw.text(
            (16, 10),
            f"EXP-028 Coherence-Curvature Model (arXiv:2511.13423v3) vs Exact LP Ollivier-Ricci Flatness (N=32, seed=0) | "
            f"Frame {si+1}/{n_stages} | 3D layout from path lengths only",
            fill=(28, 26, 23),
            font=font,
        )

        for idx, (arm_key, title, accent, node_col) in enumerate(arm_specs):
            fr = data["arms"][arm_key]["frames"][si]
            cx = 180 + idx * 360
            cy = 248
            draw.text((20 + idx * 360, 34), f"{title} [{fr['stage']}]", fill=accent, font=font)
            draw.text(
                (20 + idx * 360, 50),
                f"<d>={fr['mean_deg']:.1f} | k={fr['mean_kappa']:+.2f} rms={fr['rms_kappa']:.2f} | "
                f"<dist>={fr['mean_dist']:.2f} ds={fr['d_s']:.2f}",
                fill=(110, 104, 92),
                font=font,
            )

            pts = [project(p, ang_y, ang_x, cx, cy, 118.0) for p in fr["positions"]]
            edge_items = [(0.5 * (pts[u][2] + pts[v][2]), u, v) for u, v in fr["edges"]]
            edge_items.sort(key=lambda e: e[0])
            edge_col = (214, 168, 156) if arm_key == "ccm_lamas_exact_mh" else (182, 174, 158)
            for _, u, v in edge_items:
                draw.line([pts[u][0], pts[u][1], pts[v][0], pts[v][1]], fill=edge_col, width=1)

            verts = sorted(range(len(pts)), key=lambda u: pts[u][2])
            for u in verts:
                px, py, _ = pts[u]
                draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=node_col, outline=(250, 247, 240))

        draw.text(
            (16, H_img - 22),
            "All runs start from Prufer trees (zero coordinates, zero hard degree-4, zero bipartition, zero explicit square counting)",
            fill=(110, 104, 92),
            font=font,
        )
        pil_frames.append(img.convert("P", palette=Image.ADAPTIVE, colors=64))

    durations = [110] * len(pil_frames)
    durations[0] = 650
    durations[-1] = 1500
    OUT_GIF.parent.mkdir(parents=True, exist_ok=True)
    pil_frames[0].save(
        OUT_GIF,
        save_all=True,
        append_images=pil_frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    print(f"Wrote EXP-028 GIF ({OUT_GIF.stat().st_size:,} bytes, {len(pil_frames)} frames) -> {OUT_GIF}")


def render_html(data: dict) -> None:
    payload = json.dumps(data, separators=(",", ":"))
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EXP-028 Coherence-Curvature Model vs Exact LP Ricci Flatness (3D Interactive)</title>
<style>
  body {{ margin:0; padding:20px; background:#FAF7F0; color:#1C1A17; font-family:system-ui,-apple-system,sans-serif; }}
  h1 {{ font-size:1.25rem; margin:0 0 6px; }}
  .sub {{ color:#6E685C; font-size:0.88rem; margin-bottom:14px; max-width:1040px; line-height:1.45; }}
  .controls {{ display:flex; gap:12px; align-items:center; flex-wrap:wrap; margin-bottom:14px; }}
  button {{ background:#F5F1E6; color:#f8fafc; border:1px solid #DCD4C2; border-radius:6px; padding:6px 12px; cursor:pointer; font-size:0.85rem; }}
  button:hover {{ background:#DCD4C2; }}
  input[type=range] {{ width:240px; accent-color:#1B4D89; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(310px, 1fr)); gap:14px; max-width:1160px; }}
  .card {{ background:#F5F1E6; border:1px solid #DCD4C2; border-radius:10px; padding:12px; }}
  .card h2 {{ margin:0 0 4px; font-size:0.98rem; }}
  .meta {{ color:#6E685C; font-size:0.78rem; margin-bottom:8px; font-family:ui-monospace,monospace; }}
  canvas {{ width:100%; height:300px; background:#FAF7F0; border-radius:6px; display:block; }}
</style>
</head>
<body>
<h1>EXP-028: Coherence-Curvature Model (arXiv:2511.13423v3) vs Exact LP Ollivier-Ricci Flatness (N=32, Seed 0)</h1>
<p class="sub">
  All three runs start from random Prufer trees with zero coordinates, zero hard degree-4, zero bipartition, and zero explicit square
  counting. 3D vertex positions come purely from shortest-path stress majorization for visualization only.
</p>
<div class="controls">
  <button id="playBtn">Pause</button>
  <button id="rotBtn">Toggle 3D Spin</button>
  <label>Milestone: <input id="stageSlider" type="range" min="0" max="8" value="0"> <span id="stageLabel">1/9</span></label>
</div>
<div class="grid">
  <div class="card">
    <h2 style="color:#C98A1E">CCM Lamas (no Hastings)</h2>
    <div id="m_ccm_lamas_no_hastings" class="meta"></div>
    <canvas id="c_ccm_lamas_no_hastings" width="360" height="300"></canvas>
  </div>
  <div class="card">
    <h2 style="color:#f87171">CCM Exact MH (+ Hastings)</h2>
    <div id="m_ccm_lamas_exact_mh" class="meta"></div>
    <canvas id="c_ccm_lamas_exact_mh" width="360" height="300"></canvas>
  </div>
  <div class="card">
    <h2 style="color:#1B4D89">Exact Ricci-Flat MH (sum k^2)</h2>
    <div id="m_ricci_flat_exact_mh" class="meta"></div>
    <canvas id="c_ricci_flat_exact_mh" width="360" height="300"></canvas>
  </div>
</div>
<script>
const DATA = {payload};
const ARMS = [
  ["ccm_lamas_no_hastings", "#C98A1E", "#64748b"],
  ["ccm_lamas_exact_mh", "#f87171", "#7f1d1d"],
  ["ricci_flat_exact_mh", "#1B4D89", "#64748b"],
];
const reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
let playing = !reducedMotion;
let rotating = !reducedMotion;
let stageIdx = 0;
let angY = 0.4;
let tick = 0;

const slider = document.getElementById("stageSlider");
const stageLabel = document.getElementById("stageLabel");
const playBtn = document.getElementById("playBtn");
const rotBtn = document.getElementById("rotBtn");
const nStages = DATA.arms.ccm_lamas_no_hastings.frames.length;
slider.max = String(nStages - 1);
playBtn.textContent = playing ? "Pause" : "Play";

playBtn.onclick = () => {{ playing = !playing; playBtn.textContent = playing ? "Pause" : "Play"; }};
rotBtn.onclick = () => {{ rotating = !rotating; }};
slider.oninput = (e) => {{ stageIdx = parseInt(e.target.value, 10); drawAll(); }};

function project(pt, ay, ax, cx, cy, sc) {{
  const [x, y, z] = pt;
  const cyv = Math.cos(ay), syv = Math.sin(ay);
  const x1 = x * cyv + z * syv;
  const z1 = -x * syv + z * cyv;
  const cxv = Math.cos(ax), sxv = Math.sin(ax);
  const y2 = y * cxv - z1 * sxv;
  const z2 = y * sxv + z1 * cxv;
  const p = 3.0 / (3.5 - z2);
  return [cx + x1 * sc * p, cy - y2 * sc * p, z2];
}}

function drawArm(armKey, nodeCol, edgeCol) {{
  const canvas = document.getElementById("c_" + armKey);
  const ctx = canvas.getContext("2d");
  const fr = DATA.arms[armKey].frames[stageIdx];
  const meta = document.getElementById("m_" + armKey);
  meta.textContent = `[${{fr.stage}}] <d>=${{fr.mean_deg.toFixed(1)}} | k=${{fr.mean_kappa.toFixed(2)}} rms=${{fr.rms_kappa.toFixed(2)}} | <dist>=${{fr.mean_dist.toFixed(2)}} ds=${{fr.d_s.toFixed(2)}}`;

  ctx.clearRect(0, 0, canvas.width, canvas.height);
  const pts = fr.positions.map(p => project(p, angY, 0.32, canvas.width / 2, canvas.height / 2, 112));
  const edges = fr.edges.map(([u, v]) => [0.5 * (pts[u][2] + pts[v][2]), u, v]);
  edges.sort((a, b) => a[0] - b[0]);
  ctx.strokeStyle = edgeCol;
  ctx.lineWidth = 1.1;
  for (const [, u, v] of edges) {{
    ctx.beginPath();
    ctx.moveTo(pts[u][0], pts[u][1]);
    ctx.lineTo(pts[v][0], pts[v][1]);
    ctx.stroke();
  }}
  const order = pts.map((p, i) => [p[2], i]).sort((a, b) => a[0] - b[0]);
  for (const [, u] of order) {{
    ctx.beginPath();
    ctx.arc(pts[u][0], pts[u][1], 4.6, 0, Math.PI * 2);
    ctx.fillStyle = nodeCol;
    ctx.fill();
    ctx.strokeStyle = "#FAF7F0";
    ctx.lineWidth = 1;
    ctx.stroke();
  }}
}}

function drawAll() {{
  stageLabel.textContent = `Frame ${{stageIdx + 1}} / ${{nStages}}`;
  slider.value = String(stageIdx);
  for (const [k, nc, ec] of ARMS) drawArm(k, nc, ec);
}}

function loop() {{
  if (rotating) angY += 0.015;
  if (playing) {{
    tick += 1;
    if (tick % 65 === 0) stageIdx = (stageIdx + 1) % nStages;
  }}
  drawAll();
  requestAnimationFrame(loop);
}}
drawAll();
requestAnimationFrame(loop);
</script>
</body>
</html>
"""
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Wrote interactive viewer -> {OUT_HTML}")


def main() -> None:
    with open(DATA_PATH, encoding="utf-8") as f:
        data = json.load(f)
    render_gif(data)
    render_html(data)


if __name__ == "__main__":
    main()
