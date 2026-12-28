"""Render real-data 3D rotating animated GIF and interactive HTML5 viewer for EXP-040
(seed 0, N=48) comparing no_spin_cyclic_null, cyclic_warm_eta10, and cyclic_warm_eta05
across 280,000 exact detailed-balance MC steps (80/20 switch-weighted kernel + damped 3-wave
cyclic warm annealing).

3D vertex positions come purely from shortest-path stress majorization for drawing
only; zero coordinates enter H(S, G). Cobalt edges indicate exact kappa_OR = 0.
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
DATA_PATH = ROOT / "results" / "EXP-040" / "cyclic_warm_movie_data.json"
OUT_GIF = ROOT / "assets" / "exp040-cyclic-warm-crystallization.gif"
OUT_HTML = ROOT / "visualizations" / "interactive" / "exp040_cyclic_warm_live.html"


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
        ("no_spin_cyclic_null", "No Spin Ablation (J=0, eta=0.5)", (27, 77, 137)),
        ("cyclic_warm_eta10", "Cyclic Warm (J=-3, eta=1.0)", (196, 132, 24)),
        ("cyclic_warm_eta05", "Cyclic Warm (J=-3, eta=0.5)", (27, 77, 137)),
    ]
    n_stages = len(data["arms"]["cyclic_warm_eta05"]["frames"])
    sub_steps = 5
    pil_frames: list[Image.Image] = []

    for fi in range(n_stages * sub_steps):
        si = fi // sub_steps
        ang_y = 0.35 + 2.0 * math.pi * (fi / float(n_stages * sub_steps))
        ang_x = 0.32
        img = Image.new("RGB", (W_img, H_img), (250, 247, 240))
        draw = ImageDraw.Draw(img)

        fr0 = data["arms"]["cyclic_warm_eta05"]["frames"][si]
        draw.text(
            (16, 10),
            f"EXP-040 Constant Single-Rule Cyclic Warm Annealing (N=48, seed=0) | "
            f"Stage: {fr0['stage']} (T={fr0['T']:.2f}, step={fr0['step']})",
            fill=(28, 26, 23),
            font=font,
        )

        for idx, (arm_key, title, accent) in enumerate(arm_specs):
            fr = data["arms"][arm_key]["frames"][si]
            cx = 180 + idx * 360
            cy = 248
            bip_str = "BIP" if fr["is_bipartite"] else "non-bip"
            draw.text((20 + idx * 360, 34), title, fill=accent, font=font)
            draw.text(
                (20 + idx * 360, 50),
                f"rms={fr['rms_kappa']:.3f} flat={100*fr['frac_flat']:.0f}% | <d>={fr['mean_dist']:.2f} | c>2:{fr['sum_cong']} {bip_str}",
                fill=(110, 104, 92),
                font=font,
            )

            pts = [project(p, ang_y, ang_x, cx, cy, 118.0) for p in fr["positions"]]
            spins = fr["spin0"]
            eflat = fr["edge_flat"]
            edge_items = [
                (0.5 * (pts[u][2] + pts[v][2]), u, v, eflat[ei])
                for ei, (u, v) in enumerate(fr["edges"])
            ]
            edge_items.sort(key=lambda e: e[0])
            for _, u, v, is_fl in edge_items:
                col = (27, 77, 137) if is_fl else (198, 190, 174)
                draw.line([pts[u][0], pts[u][1], pts[v][0], pts[v][1]], fill=col, width=2 if is_fl else 1)

            verts = sorted(range(len(pts)), key=lambda u: pts[u][2])
            for u in verts:
                px, py, _ = pts[u]
                col = (27, 77, 137) if spins[u] > 0 else (200, 62, 43)
                draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=col, outline=(250, 247, 240))

        draw.text(
            (16, H_img - 22),
            "Cobalt edges = exact Ricci-flat (kappa_OR = 0) | Nodes = q=1 spin (+1 blue / -1 red) | Zero hard deg-4/bip/squares/coords",
            fill=(110, 104, 92),
            font=font,
        )
        pil_frames.append(img.convert("P", palette=Image.ADAPTIVE, colors=64))

    durations = [110] * len(pil_frames)
    durations[0] = 650
    durations[-1] = 1600
    OUT_GIF.parent.mkdir(parents=True, exist_ok=True)
    pil_frames[0].save(
        OUT_GIF,
        save_all=True,
        append_images=pil_frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    print(f"Wrote EXP-040 GIF ({OUT_GIF.stat().st_size:,} bytes, {len(pil_frames)} frames) -> {OUT_GIF}")


def render_html(data: dict) -> None:
    payload = json.dumps(data, separators=(",", ":"))
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EXP-040 Constant Single-Rule Cyclic Warm Annealing (3D Interactive)</title>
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
<h1>EXP-040: Constant Single-Rule Cyclic Warm Annealing (N=48, Seed 0)</h1>
<p class="sub">
  All three panels start from the identical random connected Erdos-Renyi graph with ZERO hard degree-4,
  ZERO hard bipartition, ZERO explicit square counting, ZERO parameter ramping, and ZERO coordinates
  (280,000 exact detailed-balance MC steps, 80/20 switch-weighted kernel + damped 3-wave cyclic warm annealing).
  Cobalt edges have exact Ollivier-Ricci curvature kappa_OR = 0.
</p>
<div class="controls">
  <button id="playBtn">Pause</button>
  <button id="rotBtn">Toggle 3D Spin</button>
  <label>Stage: <input id="stageSlider" type="range" min="0" max="9" value="0"> <span id="stageLabel">init</span></label>
</div>
<div class="grid">
  <div class="card">
    <h2 style="color:#1B4D89">No Spin Ablation (J=0, eta=0.5)</h2>
    <div id="m_no_spin_cyclic_null" class="meta"></div>
    <canvas id="c_no_spin_cyclic_null" width="360" height="300"></canvas>
  </div>
  <div class="card">
    <h2 style="color:#C98A1E">Cyclic Warm (J=-3, eta=1.0)</h2>
    <div id="m_cyclic_warm_eta10" class="meta"></div>
    <canvas id="c_cyclic_warm_eta10" width="360" height="300"></canvas>
  </div>
  <div class="card">
    <h2 style="color:#1B4D89">Cyclic Warm (J=-3, eta=0.5)</h2>
    <div id="m_cyclic_warm_eta05" class="meta"></div>
    <canvas id="c_cyclic_warm_eta05" width="360" height="300"></canvas>
  </div>
</div>
<script>
const DATA = {payload};
const ARMS = ["no_spin_cyclic_null", "cyclic_warm_eta10", "cyclic_warm_eta05"];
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
const nStages = DATA.arms.cyclic_warm_eta05.frames.length;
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
  meta.textContent = `rms=${{fr.rms_kappa.toFixed(3)}} flat=${{Math.round(100*fr.frac_flat)}}% | <d>=${{fr.mean_dist.toFixed(2)}} | c>2:${{fr.sum_cong}} ${{fr.is_bipartite ? "BIP" : "non-bip"}}`;

  ctx.clearRect(0, 0, canvas.width, canvas.height);
  const pts = fr.positions.map(p => project(p, angY, 0.32, canvas.width / 2, canvas.height / 2, 112));
  const spins = fr.spin0;
  const eflat = fr.edge_flat;
  const edges = fr.edges.map(([u, v], i) => [0.5 * (pts[u][2] + pts[v][2]), u, v, eflat[i]]);
  edges.sort((a, b) => a[0] - b[0]);
  for (const [, u, v, isFl] of edges) {{
    ctx.beginPath();
    ctx.moveTo(pts[u][0], pts[u][1]);
    ctx.lineTo(pts[v][0], pts[v][1]);
    ctx.strokeStyle = isFl ? "#1B4D89" : "#475569";
    ctx.lineWidth = isFl ? 1.8 : 1.0;
    ctx.stroke();
  }}
  const order = pts.map((p, i) => [p[2], i]).sort((a, b) => a[0] - b[0]);
  for (const [, u] of order) {{
    ctx.beginPath();
    ctx.arc(pts[u][0], pts[u][1], 4.2, 0, Math.PI * 2);
    ctx.fillStyle = spins[u] > 0 ? "#1B4D89" : "#C83E2B";
    ctx.fill();
    ctx.strokeStyle = "#FAF7F0";
    ctx.lineWidth = 1;
    ctx.stroke();
  }}
}}

function drawAll() {{
  const fr0 = DATA.arms.cyclic_warm_eta05.frames[stageIdx];
  stageLabel.textContent = `${{fr0.stage}} (T=${{fr0.T.toFixed(2)}}, step=${{fr0.step}})`;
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
