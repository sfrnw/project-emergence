"""Render real-data 3D rotating animated GIF and interactive HTML5 viewer for EXP-026
(seed 0, N=32, q=384 paramagnetic co-evolution) showing real-time fragmentation of
ferro_q384 (K5 cliques), antiferro_q384 (K4,4 bicliques), and antiferro_q384_cn2
(Theorem 3 (0,2)-graph islands vs extended geometry).

3D vertex positions come purely from shortest-path stress majorization for drawing
only; zero coordinates enter the co-evolving spin-graph Hamiltonian.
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
DATA_PATH = ROOT / "results" / "EXP-026" / "coevolving_movie_data.json"
OUT_GIF = ROOT / "assets" / "exp026-highq-fragmentation.gif"
OUT_HTML = ROOT / "visualizations" / "interactive" / "exp026_highq_live.html"

COMP_COLORS_RGB = [
    (27, 77, 137),   # sky
    (200, 62, 43),  # pink
    (27, 77, 137),   # emerald
    (196, 132, 24),   # amber
    (31, 107, 82),  # violet
    (200, 62, 43),  # red
    (45, 212, 191),   # teal
    (196, 132, 24),   # orange
]
COMP_COLORS_HEX = ["#1B4D89", "#C83E2B", "#1B4D89", "#C98A1E", "#1F6B52", "#f87171", "#1F6B52", "#fb923c"]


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
        ("ferro_q384", "Ferro q=384 (J=+0.25, k=0)", (200, 62, 43)),
        ("antiferro_q384", "Antiferro q=384 (J=-0.25, k=0)", (196, 132, 24)),
        ("antiferro_q384_cn2", "AF q=384 + cn<=2 (J=-0.25, k=6)", (27, 77, 137)),
    ]
    n_stages = len(data["arms"]["ferro_q384"]["frames"])
    sub_steps = 5
    pil_frames: list[Image.Image] = []

    for fi in range(n_stages * sub_steps):
        si = fi // sub_steps
        ang_y = 0.35 + 2.0 * math.pi * (fi / float(n_stages * sub_steps))
        ang_x = 0.32
        img = Image.new("RGB", (W_img, H_img), (250, 247, 240))
        draw = ImageDraw.Draw(img)

        fr0 = data["arms"]["ferro_q384"]["frames"][si]
        draw.text(
            (16, 10),
            f"EXP-026 High-q (q=384) Paramagnetic Co-Evolution (N=32, seed=0) | "
            f"Stage: {fr0['stage']} (|J|={abs(fr0['J']):.2f}, sweep={fr0['sweep']}) | "
            f"3D layout from graph path lengths only",
            fill=(28, 26, 23),
            font=font,
        )

        for idx, (arm_key, title, accent) in enumerate(arm_specs):
            fr = data["arms"][arm_key]["frames"][si]
            cx = 180 + idx * 360
            cy = 248
            draw.text((20 + idx * 360, 34), title, fill=accent, font=font)
            bip_str = "BIP" if fr["is_bipartite"] else "non-bip"
            draw.text(
                (20 + idx * 360, 50),
                f"LCC={fr['lcc_frac']:.2f} ({fr['n_components']} comp) | "
                f"tri/N={fr['triangles_per_n']:.2f} sq/N={fr['squares_per_n']:.2f} | {bip_str}",
                fill=(110, 104, 92),
                font=font,
            )

            pts = [project(p, ang_y, ang_x, cx, cy, 118.0) for p in fr["positions"]]
            cids = fr["comp_id"]

            edge_items = []
            for u, v in fr["edges"]:
                zm = 0.5 * (pts[u][2] + pts[v][2])
                edge_items.append((zm, u, v, cids[u]))
            edge_items.sort(key=lambda e: e[0])

            for _, u, v, cid in edge_items:
                base_col = COMP_COLORS_RGB[cid % len(COMP_COLORS_RGB)]
                col = (base_col[0] // 2 + 30, base_col[1] // 2 + 30, base_col[2] // 2 + 30)
                draw.line([pts[u][0], pts[u][1], pts[v][0], pts[v][1]], fill=col, width=1)

            verts = sorted(range(len(pts)), key=lambda u: pts[u][2])
            for u in verts:
                px, py, _ = pts[u]
                col = COMP_COLORS_RGB[cids[u] % len(COMP_COLORS_RGB)]
                draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=col, outline=(250, 247, 240))

        draw.text(
            (16, H_img - 22),
            "Vertices & edges colored by connected component ID (largest -> smallest) | Zero coordinates in Hamiltonian",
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
    print(f"Wrote high-q co-evolution GIF ({OUT_GIF.stat().st_size:,} bytes, {len(pil_frames)} frames) -> {OUT_GIF}")


def render_html(data: dict) -> None:
    payload = json.dumps(data, separators=(",", ":"))
    cols_js = json.dumps(COMP_COLORS_HEX)
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EXP-026 High-q Paramagnetic Co-Evolution (3D Interactive)</title>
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
<h1>EXP-026: High-q (q=384) Paramagnetic Co-Evolving Spin-Graph Hamiltonians (N=32, Seed 0)</h1>
<p class="sub">
  Exact Rao-Blackwellized Block-Gibbs dynamics crossing the q = Omega(ln N) entropy barrier inside the paramagnetic phase
  (|J|=0.25 &lt; beta_c). Vertices are colored by connected component. 3D positions come strictly from shortest-path stress
  majorization for drawing only; zero coordinates, hard degrees, bipartition rules, or explicit square counts enter H(S, A).
</p>
<div class="controls">
  <button id="playBtn">Pause</button>
  <button id="rotBtn">Toggle 3D Spin</button>
  <label>Stage: <input id="stageSlider" type="range" min="0" max="8" value="0"> <span id="stageLabel">init</span></label>
</div>
<div class="grid">
  <div class="card">
    <h2 style="color:#f87171">Ferro q=384 (J=+0.25, k=0)</h2>
    <div id="m_ferro_q384" class="meta"></div>
    <canvas id="c_ferro_q384" width="360" height="300"></canvas>
  </div>
  <div class="card">
    <h2 style="color:#C98A1E">Antiferro q=384 (J=-0.25, k=0)</h2>
    <div id="m_antiferro_q384" class="meta"></div>
    <canvas id="c_antiferro_q384" width="360" height="300"></canvas>
  </div>
  <div class="card">
    <h2 style="color:#1B4D89">AF q=384 + cn&lt;=2 (J=-0.25, k=6)</h2>
    <div id="m_antiferro_q384_cn2" class="meta"></div>
    <canvas id="c_antiferro_q384_cn2" width="360" height="300"></canvas>
  </div>
</div>
<script>
const DATA = {payload};
const COLS = {cols_js};
const ARMS = ["ferro_q384", "antiferro_q384", "antiferro_q384_cn2"];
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
const nStages = DATA.arms.ferro_q384.frames.length;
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

function drawArm(armKey) {{
  const canvas = document.getElementById("c_" + armKey);
  const ctx = canvas.getContext("2d");
  const fr = DATA.arms[armKey].frames[stageIdx];
  const meta = document.getElementById("m_" + armKey);
  meta.textContent = `LCC=${{fr.lcc_frac.toFixed(2)}} (${{fr.n_components}} comp) | tri/N=${{fr.triangles_per_n.toFixed(2)}} sq/N=${{fr.squares_per_n.toFixed(2)}} | ${{fr.is_bipartite ? "BIPARTITE" : "non-bip"}}`;

  ctx.clearRect(0, 0, canvas.width, canvas.height);
  const pts = fr.positions.map(p => project(p, angY, 0.32, canvas.width / 2, canvas.height / 2, 112));
  const cids = fr.comp_id;

  const edges = fr.edges.map(([u, v]) => [0.5 * (pts[u][2] + pts[v][2]), u, v, cids[u]]);
  edges.sort((a, b) => a[0] - b[0]);
  for (const [, u, v, cid] of edges) {{
    ctx.beginPath();
    ctx.moveTo(pts[u][0], pts[u][1]);
    ctx.lineTo(pts[v][0], pts[v][1]);
    ctx.strokeStyle = COLS[cid % COLS.length] + "88";
    ctx.lineWidth = 1.4;
    ctx.stroke();
  }}

  const order = pts.map((p, i) => [p[2], i]).sort((a, b) => a[0] - b[0]);
  for (const [, u] of order) {{
    ctx.beginPath();
    ctx.arc(pts[u][0], pts[u][1], 4.8, 0, Math.PI * 2);
    ctx.fillStyle = COLS[cids[u] % COLS.length];
    ctx.fill();
    ctx.strokeStyle = "#FAF7F0";
    ctx.lineWidth = 1;
    ctx.stroke();
  }}
}}

function drawAll() {{
  const fr0 = DATA.arms.ferro_q384.frames[stageIdx];
  stageLabel.textContent = `${{fr0.stage}} (|J|=${{Math.abs(fr0.J).toFixed(2)}}, sweep=${{fr0.sweep}})`;
  slider.value = String(stageIdx);
  for (const k of ARMS) drawArm(k);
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
