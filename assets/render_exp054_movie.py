"""Render warm print-magazine (#FAF7F0) real-data 4-panel 3D rotating GIF and interactive
HTML5 viewer for EXP-054: one zero-target-degree Hamiltonian sweeping 1D (r=3), 2D (r=7),
curvature-forced 3->4 jump (r=5.75, g=60), and 3D octahedral-link emergence (r=11).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "results" / "EXP-054" / "staircase_movie_data.json"
OUT_GIF = ROOT / "assets" / "exp054-1d-2d-3d-staircase.gif"
OUT_HTML = ROOT / "visualizations" / "interactive" / "exp054_1d_2d_3d_staircase_live.html"


def _normalize_positions(pts: list[list[float]]) -> list[list[float]]:
    if not pts:
        return pts
    mx = sum(p[0] for p in pts) / len(pts)
    my = sum(p[1] for p in pts) / len(pts)
    mz = sum(p[2] for p in pts) / len(pts)
    centered = [[p[0] - mx, p[1] - my, p[2] - mz] for p in pts]
    rmax = max(math.sqrt(p[0] * p[0] + p[1] * p[1] + p[2] * p[2]) for p in centered)
    if rmax < 1e-9:
        return centered
    return [[p[0] / rmax, p[1] / rmax, p[2] / rmax] for p in centered]


def project(pt: list[float], ang_y: float, ang_x: float, cx: float, cy: float, scale: float) -> tuple[float, float, float]:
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
    W_img, H_img = 860, 560
    font = ImageFont.load_default()
    panels = [
        ("dim1_r3_N36", "1D Circle: r = 3.0 (d -> 2)", (15, 118, 110)),
        ("dim2_r7_N36", "2D Flat Surface: r = 7.0 (d -> 4, no '4'!)", (27, 77, 137)),
        ("odd_r575_g60_N36", "Curvature Jump: r = 5.75, g = 60 (prior 3 -> 4)", (200, 62, 43)),
        ("dim3_r11_N38", "3D Staircase: r = 11.0, N = 38 (d -> 6)", (107, 33, 168)),
    ]
    n_stages = max(len(data["arms"][p[0]]["frames"]) for p in panels)
    sub_steps = 6
    pil_frames: list[Image.Image] = []

    for fi in range(n_stages * sub_steps):
        si = fi // sub_steps
        ang_y = 0.35 + 2.0 * math.pi * (fi / float(n_stages * sub_steps))
        ang_x = 0.28
        img = Image.new("RGB", (W_img, H_img), (250, 247, 240))
        draw = ImageDraw.Draw(img)

        fr0_list = data["arms"][panels[0][0]]["frames"]
        fr0 = fr0_list[min(si, len(fr0_list) - 1)]
        draw.text(
            (16, 10),
            f"EXP-054 Zero-Target-Degree Wedge-Ricci Staircase | Stage {si + 1}/{n_stages}: {fr0['stage']}",
            fill=(26, 29, 36),
            font=font,
        )
        draw.line([(430, 32), (430, H_img - 26)], fill=(214, 208, 196), width=1)
        draw.line([(12, 286), (W_img - 12, 286)], fill=(214, 208, 196), width=1)

        for idx, (arm_key, title, accent) in enumerate(panels):
            fr_list = data["arms"][arm_key]["frames"]
            fr = fr_list[min(si, len(fr_list) - 1)]
            col_i = idx % 2
            row_i = idx // 2
            x0 = 18 + col_i * 430
            y0 = 34 + row_i * 256
            cx = 215 + col_i * 430
            cy = 176 + row_i * 256
            draw.text((x0, y0), title, fill=accent, font=font)
            draw.text(
                (x0, y0 + 14),
                f"<d>={fr['mean_deg']:.2f} | d2={100*fr['frac_d2']:.0f}% d4={100*fr['frac_d4']:.0f}% d6={100*fr['frac_d6']:.0f}% | flat={100*fr['frac_flat']:.0f}%",
                fill=(75, 85, 99),
                font=font,
            )
            norm_pos = _normalize_positions(fr["positions"])
            pts = [project(p, ang_y, ang_x, cx, cy, 76.0) for p in norm_pos]
            spins = fr["spin0"]
            eflat = fr["edge_flat"]
            edge_items = [(0.5 * (pts[u][2] + pts[v][2]), u, v, eflat[ei]) for ei, (u, v) in enumerate(fr["edges"])]
            edge_items.sort(key=lambda e: e[0])
            for _, u, v, is_fl in edge_items:
                col = accent if is_fl else (188, 182, 172)
                draw.line([pts[u][0], pts[u][1], pts[v][0], pts[v][1]], fill=col, width=2 if is_fl else 1)
            for u in sorted(range(len(pts)), key=lambda u: pts[u][2]):
                px, py, _ = pts[u]
                col = (27, 77, 137) if spins[u] > 0 else (200, 62, 43)
                draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=col, outline=(250, 247, 240))

        draw.text(
            (16, H_img - 20),
            "One local rule H = -J sum S_i S_j + alpha sum C(d_i,2) + gamma sum k_OR^2 + eta sum cn: ZERO target degree integer, ZERO connectivity guard",
            fill=(75, 85, 99),
            font=font,
        )
        pil_frames.append(img.convert("P", palette=Image.ADAPTIVE, colors=64))

    durations = [115] * len(pil_frames)
    durations[0] = 750
    durations[-1] = 1800
    OUT_GIF.parent.mkdir(parents=True, exist_ok=True)
    pil_frames[0].save(OUT_GIF, save_all=True, append_images=pil_frames[1:], duration=durations, loop=0, optimize=True)
    print(f"Wrote EXP-054 GIF ({OUT_GIF.stat().st_size:,} bytes, {len(pil_frames)} frames) -> {OUT_GIF}")


def render_html(data: dict) -> None:
    payload = json.dumps(data, separators=(",", ":"))
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EXP-054 Zero-Target-Degree Dimensional Staircase (3D Interactive)</title>
<style>
  body {{ margin:0; padding:22px; background:#FAF7F0; color:#1A1D24; font-family:Georgia,serif; }}
  h1 {{ font-size:1.28rem; margin:0 0 6px; }}
  .sub {{ color:#4B5563; font-size:0.9rem; margin-bottom:14px; max-width:960px; line-height:1.45; font-family:system-ui,sans-serif; }}
  .controls {{ display:flex; gap:12px; align-items:center; flex-wrap:wrap; margin-bottom:14px; font-family:system-ui,sans-serif; }}
  button {{ background:#1B4D89; color:#FAF7F0; border:none; border-radius:6px; padding:6px 14px; cursor:pointer; font-size:0.85rem; }}
  input[type=range] {{ width:240px; accent-color:#1B4D89; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(380px, 1fr)); gap:14px; max-width:960px; }}
  .card {{ background:#F3EFE4; border:1px solid #D6D0C4; border-radius:10px; padding:12px; }}
  .card h2 {{ margin:0 0 4px; font-size:0.95rem; }}
  .meta {{ color:#4B5563; font-size:0.78rem; margin-bottom:8px; font-family:ui-monospace,monospace; }}
  canvas {{ width:100%; height:280px; background:#FAF7F0; border:1px solid #E5E0D5; border-radius:6px; display:block; }}
</style>
</head>
<body>
<h1>EXP-054: Zero-Target-Degree Dimensional Staircase (1D / 2D / 3D) &amp; Curvature Jump</h1>
<div class="sub">Real archived trajectories from one local wedge-Ricci Hamiltonian with ZERO target degree integer and ZERO connectivity guard. Drag any panel to orbit in 3D.</div>
<div class="controls">
  <button id="playBtn">Pause</button>
  <label>Stage: <input id="stageSlider" type="range" min="0" max="6" value="0"></label>
  <span id="stageLabel" style="font-family:ui-monospace,monospace;font-size:0.85rem;color:#1B4D89"></span>
</div>
<div class="grid">
  <div class="card"><h2 style="color:#0F766E">1D Circle: r = 3.0 (d -&gt; 2)</h2><div id="m0" class="meta"></div><canvas id="c0" width="440" height="280"></canvas></div>
  <div class="card"><h2 style="color:#1B4D89">2D Flat Surface: r = 7.0 (d -&gt; 4, no '4'!)</h2><div id="m1" class="meta"></div><canvas id="c1" width="440" height="280"></canvas></div>
  <div class="card"><h2 style="color:#C83E2B">Curvature Jump: r = 5.75, g = 60 (prior 3 -&gt; 4)</h2><div id="m2" class="meta"></div><canvas id="c2" width="440" height="280"></canvas></div>
  <div class="card"><h2 style="color:#6B21A8">3D Staircase: r = 11.0, N = 38 (d -&gt; 6)</h2><div id="m3" class="meta"></div><canvas id="c3" width="440" height="280"></canvas></div>
</div>
<script>
const DATA = {payload};
const KEYS = ["dim1_r3_N36", "dim2_r7_N36", "odd_r575_g60_N36", "dim3_r11_N38"];
const COLS = ["#0F766E", "#1B4D89", "#C83E2B", "#6B21A8"];
const nFrames = Math.max(...KEYS.map(k => DATA.arms[k].frames.length));
const slider = document.getElementById("stageSlider");
slider.max = String(nFrames - 1);
let playing = true, angY = 0.35, angX = 0.28, dragging = false, lx = 0, ly = 0, lastStep = 0;
document.getElementById("playBtn").onclick = () => {{ playing = !playing; document.getElementById("playBtn").textContent = playing ? "Pause" : "Play"; }};
for (const cid of ["c0","c1","c2","c3"]) {{
  const cv = document.getElementById(cid);
  cv.onpointerdown = e => {{ dragging = true; lx = e.clientX; ly = e.clientY; cv.setPointerCapture(e.pointerId); }};
  cv.onpointerup = () => {{ dragging = false; }};
  cv.onpointermove = e => {{ if (!dragging) return; angY += (e.clientX - lx)*0.01; angX = Math.max(-1.3, Math.min(1.3, angX + (e.clientY - ly)*0.01)); lx = e.clientX; ly = e.clientY; }};
}}
function proj(pt, cx, cy, sc) {{
  const [x,y,z] = pt; const cyv=Math.cos(angY), syv=Math.sin(angY);
  const x1=x*cyv+z*syv, z1=-x*syv+z*cyv; const cxv=Math.cos(angX), sxv=Math.sin(angX);
  const y2=y*cxv-z1*sxv, z2=y*sxv+z1*cxv; const p=3.0/(3.6-z2);
  return [cx + x1*sc*p, cy - y2*sc*p, z2];
}}
function draw(now) {{
  if (playing) {{ angY += 0.012; if (now - lastStep > 1600) {{ slider.value = String((Number(slider.value)+1)%nFrames); lastStep = now; }} }}
  const si = Number(slider.value);
  const frRefList = DATA.arms[KEYS[0]].frames;
  document.getElementById("stageLabel").textContent = `Stage ${{si+1}}/${{nFrames}}: ${{frRefList[Math.min(si, frRefList.length-1)].stage}}`;
  KEYS.forEach((ak, idx) => {{
    const frList = DATA.arms[ak].frames;
    const fr = frList[Math.min(si, frList.length - 1)];
    document.getElementById("m"+idx).textContent = `<d>=${{fr.mean_deg.toFixed(2)}} | d2=${{(100*fr.frac_d2).toFixed(0)}}% d4=${{(100*fr.frac_d4).toFixed(0)}}% d6=${{(100*fr.frac_d6).toFixed(0)}}% | flat=${{(100*fr.frac_flat).toFixed(0)}}%`;
    const cv = document.getElementById("c"+idx); const ctx = cv.getContext("2d");
    ctx.clearRect(0, 0, cv.width, cv.height);
    const cx0 = fr.positions.reduce((a,p)=>a+p[0],0)/fr.positions.length;
    const cy0 = fr.positions.reduce((a,p)=>a+p[1],0)/fr.positions.length;
    const cz0 = fr.positions.reduce((a,p)=>a+p[2],0)/fr.positions.length;
    const cpts = fr.positions.map(p=>[p[0]-cx0,p[1]-cy0,p[2]-cz0]);
    const rmax = Math.max(1e-6, ...cpts.map(p=>Math.hypot(p[0],p[1],p[2])));
    const pts = cpts.map(p => proj([p[0]/rmax, p[1]/rmax, p[2]/rmax], cv.width/2, cv.height/2, 88));
    const edges = fr.edges.map((e, ei) => [0.5*(pts[e[0]][2]+pts[e[1]][2]), e[0], e[1], fr.edge_flat[ei]]);
    edges.sort((a,b) => a[0]-b[0]);
    for (const [, u, v, fl] of edges) {{
      ctx.strokeStyle = fl ? COLS[idx] : "#BCB6AC"; ctx.lineWidth = fl ? 2.0 : 1.0;
      ctx.beginPath(); ctx.moveTo(pts[u][0], pts[u][1]); ctx.lineTo(pts[v][0], pts[v][1]); ctx.stroke();
    }}
    const order = pts.map((_,i)=>i).sort((a,b)=>pts[a][2]-pts[b][2]);
    for (const u of order) {{
      ctx.fillStyle = fr.spin0[u] > 0 ? "#1B4D89" : "#C83E2B";
      ctx.beginPath(); ctx.arc(pts[u][0], pts[u][1], 3.8, 0, 2*Math.PI); ctx.fill();
    }}
  }});
  requestAnimationFrame(draw);
}}
requestAnimationFrame(draw);
</script>
</body>
</html>
"""
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Wrote EXP-054 interactive HTML ({OUT_HTML.stat().st_size:,} bytes) -> {OUT_HTML}")


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    render_gif(data)
    render_html(data)


if __name__ == "__main__":
    main()
