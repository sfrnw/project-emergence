"""Render real-data 3D rotating animated GIF and interactive HTML5 viewer for EXP-050
(seed 0, N=64) in unified warm print-magazine palette (#FAF7F0 paper, cobalt #1B4D89,
vermilion #C83E2B, ochre #C98A1E), comparing unconstrained-topology matched -3|E| control
(J=0, mu=3) vs single-rule AF-spin free_conn_b8w_eta20 (J=-3, mu=0) with ZERO global
connectivity guard (displaying live n_components & LCC self-healing).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "results" / "EXP-050" / "free_movie_data.json"
OUT_GIF = ROOT / "assets" / "exp050-free-topology-n64.gif"
OUT_HTML = ROOT / "visualizations" / "interactive" / "exp050_free_topology_n64_live.html"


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
    W_img, H_img = 840, 440
    font = ImageFont.load_default()
    arm_specs = [
        ("free_conn_edge_ctrl", "Unconstrained -3|E| Control (J=0, mu=3, free topology)", (201, 138, 30)),
        ("free_conn_b8w_eta20", "Unconstrained AF-Spin Single-Rule (J=-3, zero conn guard)", (27, 77, 137)),
    ]
    n_stages = len(data["arms"]["free_conn_b8w_eta20"]["frames"])
    sub_steps = 5
    pil_frames: list[Image.Image] = []

    for fi in range(n_stages * sub_steps):
        si = fi // sub_steps
        ang_y = 0.35 + 2.0 * math.pi * (fi / float(n_stages * sub_steps))
        ang_x = 0.32
        img = Image.new("RGB", (W_img, H_img), (250, 247, 240))
        draw = ImageDraw.Draw(img)

        fr0 = data["arms"]["free_conn_b8w_eta20"]["frames"][si]
        draw.text(
            (16, 10),
            f"EXP-050 Unconstrained-Topology N=64 Crystallization (seed=0, zero conn guard) | "
            f"Stage: {fr0['stage']} (T={fr0['T']:.2f}, step={fr0['step']:,})",
            fill=(26, 29, 36),
            font=font,
        )
        draw.line([(420, 32), (420, H_img - 28)], fill=(214, 208, 196), width=1)

        for idx, (arm_key, title, accent) in enumerate(arm_specs):
            fr = data["arms"][arm_key]["frames"][si]
            cx = 210 + idx * 420
            cy = 248
            bip_str = "BIP" if fr["is_bipartite"] else "non-bip"
            draw.text((20 + idx * 420, 34), title, fill=accent, font=font)
            draw.text(
                (20 + idx * 420, 50),
                f"comps={fr['n_components']} lcc={fr['lcc_size']}/64 | flat={100*fr['frac_flat']:.0f}% rms={fr['rms_kappa']:.3f} {bip_str}",
                fill=(75, 85, 99),
                font=font,
            )

            pts = [project(p, ang_y, ang_x, cx, cy, 128.0) for p in fr["positions"]]
            spins = fr["spin0"]
            eflat = fr["edge_flat"]
            edge_items = [
                (0.5 * (pts[u][2] + pts[v][2]), u, v, eflat[ei])
                for ei, (u, v) in enumerate(fr["edges"])
            ]
            edge_items.sort(key=lambda e: e[0])
            for _, u, v, is_fl in edge_items:
                col = (27, 77, 137) if is_fl else (180, 175, 165)
                draw.line([pts[u][0], pts[u][1], pts[v][0], pts[v][1]], fill=col, width=2 if is_fl else 1)

            verts = sorted(range(len(pts)), key=lambda u: pts[u][2])
            for u in verts:
                px, py, _ = pts[u]
                col = (27, 77, 137) if spins[u] > 0 else (200, 62, 43)
                draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=col, outline=(250, 247, 240))

        draw.text(
            (16, H_img - 22),
            "Cobalt edges = exact Ricci-flat (kappa_OR = 0) | Nodes = spin (+1 cobalt / -1 vermilion) | Zero hard connectivity, deg-4, bip, or coords",
            fill=(75, 85, 99),
            font=font,
        )
        pil_frames.append(img.convert("P", palette=Image.ADAPTIVE, colors=64))

    durations = [110] * len(pil_frames)
    durations[0] = 700
    durations[-1] = 1700
    OUT_GIF.parent.mkdir(parents=True, exist_ok=True)
    pil_frames[0].save(
        OUT_GIF,
        save_all=True,
        append_images=pil_frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    print(f"Wrote EXP-050 GIF ({OUT_GIF.stat().st_size:,} bytes, {len(pil_frames)} frames) -> {OUT_GIF}")


def render_html(data: dict) -> None:
    payload = json.dumps(data, separators=(",", ":"))
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EXP-050 Unconstrained-Topology N=64 Crystallization (3D Interactive)</title>
<style>
  body {{ margin:0; padding:22px; background:#FAF7F0; color:#1A1D24; font-family:Georgia,'Times New Roman',serif; }}
  h1 {{ font-size:1.3rem; margin:0 0 6px; }}
  .sub {{ color:#4B5563; font-size:0.9rem; margin-bottom:14px; max-width:960px; line-height:1.45; font-family:system-ui,-apple-system,sans-serif; }}
  .controls {{ display:flex; gap:12px; align-items:center; flex-wrap:wrap; margin-bottom:14px; font-family:system-ui,-apple-system,sans-serif; }}
  button {{ background:#1B4D89; color:#FAF7F0; border:none; border-radius:6px; padding:6px 14px; cursor:pointer; font-size:0.85rem; }}
  button:hover {{ background:#153B6B; }}
  input[type=range] {{ width:260px; accent-color:#1B4D89; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(360px, 1fr)); gap:16px; max-width:960px; }}
  .card {{ background:#F3EFE4; border:1px solid #D6D0C4; border-radius:10px; padding:12px; }}
  .card h2 {{ margin:0 0 4px; font-size:0.98rem; }}
  .meta {{ color:#4B5563; font-size:0.78rem; margin-bottom:8px; font-family:ui-monospace,monospace; }}
  canvas {{ width:100%; height:340px; background:#FAF7F0; border:1px solid #E5E0D5; border-radius:6px; display:block; }}
</style>
</head>
<body>
<h1>EXP-050: Unconstrained-Topology (Zero Hard Connectivity) N = 64 Crystallization</h1>
<div class="sub">Real archived trajectories (N=64, seed=0, 2,066,000 exact detailed-balance MC steps on ALL simple graphs without any global connectivity guard). Drag to orbit in 3D; cobalt links have exact Ollivier-Ricci curvature 0.</div>
<div class="controls">
  <button id="playBtn">Pause</button>
  <label>Stage: <input id="stageSlider" type="range" min="0" max="10" value="0"></label>
  <span id="stageLabel" style="font-family:ui-monospace,monospace;font-size:0.85rem;color:#1B4D89"></span>
</div>
<div class="grid">
  <div class="card">
    <h2 style="color:#C98A1E">Unconstrained -3|E| Control (J=0, mu=3)</h2>
    <div id="meta0" class="meta"></div>
    <canvas id="cv0" width="460" height="340"></canvas>
  </div>
  <div class="card">
    <h2 style="color:#1B4D89">Unconstrained AF-Spin Single-Rule (J=-3, mu=0)</h2>
    <div id="meta1" class="meta"></div>
    <canvas id="cv1" width="460" height="340"></canvas>
  </div>
</div>
<script>
const DATA = {payload};
const ARMS = ["free_conn_edge_ctrl", "free_conn_b8w_eta20"];
const nFrames = DATA.arms[ARMS[1]].frames.length;
const slider = document.getElementById("stageSlider");
slider.max = String(nFrames - 1);
let playing = true, angY = 0.35, angX = 0.32, dragging = false, lx = 0, ly = 0, lastStep = 0;

document.getElementById("playBtn").onclick = () => {{
  playing = !playing;
  document.getElementById("playBtn").textContent = playing ? "Pause" : "Play";
}};
for (const cid of ["cv0", "cv1"]) {{
  const cv = document.getElementById(cid);
  cv.onpointerdown = e => {{ dragging = true; lx = e.clientX; ly = e.clientY; cv.setPointerCapture(e.pointerId); }};
  cv.onpointerup = () => {{ dragging = false; }};
  cv.onpointermove = e => {{
    if (!dragging) return;
    angY += (e.clientX - lx) * 0.01;
    angX = Math.max(-1.3, Math.min(1.3, angX + (e.clientY - ly) * 0.01));
    lx = e.clientX; ly = e.clientY;
  }};
}}

function proj(pt, cx, cy, sc) {{
  const [x, y, z] = pt;
  const cyv = Math.cos(angY), syv = Math.sin(angY);
  const x1 = x * cyv + z * syv, z1 = -x * syv + z * cyv;
  const cxv = Math.cos(angX), sxv = Math.sin(angX);
  const y2 = y * cxv - z1 * sxv, z2 = y * sxv + z1 * cxv;
  const p = 3.0 / (3.5 - z2);
  return [cx + x1 * sc * p, cy - y2 * sc * p, z2];
}}

function draw(now) {{
  if (playing) {{
    angY += 0.012;
    if (now - lastStep > 1400) {{
      slider.value = String((Number(slider.value) + 1) % nFrames);
      lastStep = now;
    }}
  }}
  const si = Number(slider.value);
  const frRef = DATA.arms[ARMS[1]].frames[si];
  document.getElementById("stageLabel").textContent = `${{frRef.stage}} (T=${{frRef.T.toFixed(2)}}, step=${{frRef.step.toLocaleString()}})`;
  ARMS.forEach((ak, idx) => {{
    const fr = DATA.arms[ak].frames[si];
    document.getElementById("meta" + idx).textContent =
      `comps=${{fr.n_components}} lcc=${{fr.lcc_size}}/64 | flat=${{(100*fr.frac_flat).toFixed(0)}}% rms=${{fr.rms_kappa.toFixed(3)}} <d>=${{fr.mean_dist.toFixed(2)}} ${{fr.is_bipartite ? "BIP" : "non-bip"}}`;
    const cv = document.getElementById("cv" + idx);
    const ctx = cv.getContext("2d");
    ctx.clearRect(0, 0, cv.width, cv.height);
    const pts = fr.positions.map(p => proj(p, cv.width / 2, cv.height / 2, 128));
    const edges = fr.edges.map((e, ei) => [0.5 * (pts[e[0]][2] + pts[e[1]][2]), e[0], e[1], fr.edge_flat[ei]]);
    edges.sort((a, b) => a[0] - b[0]);
    for (const [, u, v, fl] of edges) {{
      ctx.strokeStyle = fl ? "#1B4D89" : "#B4AFA5";
      ctx.lineWidth = fl ? 2.0 : 1.0;
      ctx.beginPath(); ctx.moveTo(pts[u][0], pts[u][1]); ctx.lineTo(pts[v][0], pts[v][1]); ctx.stroke();
    }}
    const order = pts.map((_, i) => i).sort((a, b) => pts[a][2] - pts[b][2]);
    for (const u of order) {{
      ctx.fillStyle = fr.spin0[u] > 0 ? "#1B4D89" : "#C83E2B";
      ctx.beginPath(); ctx.arc(pts[u][0], pts[u][1], 4.2, 0, 2 * Math.PI); ctx.fill();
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
    print(f"Wrote EXP-050 interactive HTML ({OUT_HTML.stat().st_size:,} bytes) -> {OUT_HTML}")


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    render_gif(data)
    render_html(data)


if __name__ == "__main__":
    main()
