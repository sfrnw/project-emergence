"""Render real-data 3D rotating animated GIF and interactive HTML5 viewer for EXP-022
coordinate-free bijective causal wave on archived EXP-017 N=80 torus vs matched N=80 RRG-4.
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
DATA_PATH = ROOT / "results" / "EXP-022" / "causal_wave_3d_data.json"
OUT_GIF = ROOT / "assets" / "exp022-3d-causal-wave.gif"
OUT_HTML = ROOT / "visualizations" / "interactive" / "exp022_3d_causal_wave.html"


def project(pt: list[float], ang_y: float, ang_x: float, cx: float, cy: float, scale: float) -> tuple[float, float, float]:
    x, y, z = pt
    cy_v, sy_v = math.cos(ang_y), math.sin(ang_y)
    x1 = x * cy_v + z * sy_v
    z1 = -x * sy_v + z * cy_v
    cx_v, sx_v = math.cos(ang_x), math.sin(ang_x)
    y2 = y * cx_v - z1 * sx_v
    z2 = y * sx_v + z1 * cx_v
    persp = 3.0 / (3.4 - z2)
    return cx + x1 * scale * persp, cy - y2 * scale * persp, z2


def render_gif(data: dict) -> None:
    W_img, H_img = 920, 500
    font = _editorial_font(12)
    g_surf = data["graphs"]["surface_80"]
    g_rrg = data["graphs"]["rrg4_80"]
    n_t = len(g_surf["frames"])
    # 4 rotation sub-steps per causal tick -> smooth 3D rotation while the causal wave spreads!
    sub_steps = 4
    pil_frames: list[Image.Image] = []

    for fi in range(n_t * sub_steps):
        ti = fi // sub_steps
        ang_y = 0.4 + 2.0 * math.pi * (fi / float(n_t * sub_steps))
        ang_x = 0.35
        img = Image.new("RGB", (W_img, H_img), (250, 247, 240))
        draw = ImageDraw.Draw(img)
        draw.text((16, 12), f"EXP-022 Coordinate-Free 1-Bit Bijective Causal Wave (N=80) | Step t = {ti:2d} / {n_t-1} | 3D layout from path lengths only", fill=(28, 26, 23), font=font)

        for panel_idx, (rec, title) in enumerate([(g_surf, "Crystallized Torus (EXP-017 two-square_80_6001)"), (g_rrg, "Matched Random 4-Regular Bipartite (rrg4_80_6001)")]):
            cx = 230 + panel_idx * 460
            cy = 275
            fr = rec["frames"][ti]
            dmg_set = set(fr["damaged"])
            draw.text((24 + panel_idx * 460, 38), title, fill=(27, 77, 137) if panel_idx == 0 else (200, 62, 43), font=font)
            draw.text((24 + panel_idx * 460, 54), f"Damaged: {fr['n_damaged']:2d} / {rec['n']} ({100*fr['n_damaged']/rec['n']:.1f}%)   max geodesic r = {fr['r_max']} <= t={ti}", fill=(110, 104, 92), font=font)

            pts = [project(p, ang_y, ang_x, cx, cy, 155.0) for p in rec["positions"]]
            # Draw edges sorted back-to-front
            edge_items = []
            for u, v in rec["edges"]:
                zm = 0.5 * (pts[u][2] + pts[v][2])
                both_d = (u in dmg_set) and (v in dmg_set)
                edge_items.append((zm, u, v, both_d))
            edge_items.sort(key=lambda e: e[0])
            for _, u, v, both_d in edge_items:
                col = (200, 62, 43) if both_d else (198, 190, 174)
                draw.line([pts[u][0], pts[u][1], pts[v][0], pts[v][1]], fill=col, width=2 if both_d else 1)

            # Draw vertices sorted back-to-front
            verts = sorted(range(rec["n"]), key=lambda u: pts[u][2])
            for u in verts:
                px, py, z = pts[u]
                rad = 5 if u == rec["seed_vertex"] else (4 if u in dmg_set else 3)
                if u == rec["seed_vertex"]:
                    col = (196, 132, 24)
                elif u in dmg_set:
                    col = (200, 62, 43)
                else:
                    col = (27, 77, 137)
                draw.ellipse([px - rad, py - rad, px + rad, py + rad], fill=col, outline=(250, 247, 240))

        pil_frames.append(img.convert("P", palette=Image.ADAPTIVE, colors=64))

    durations = [100] * len(pil_frames)
    durations[0] = 500
    durations[-1] = 1200
    OUT_GIF.parent.mkdir(parents=True, exist_ok=True)
    pil_frames[0].save(OUT_GIF, save_all=True, append_images=pil_frames[1:], duration=durations, loop=0, optimize=True)
    print(f"Wrote 3D causal wave GIF ({OUT_GIF.stat().st_size:,} bytes, {len(pil_frames)} frames) -> {OUT_GIF}")


def render_html(data: dict) -> None:
    payload = json.dumps(data, separators=(",", ":"))
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EXP-022 3D Rotating Coordinate-Free Reversible Causal Wave</title>
<style>
  body {{ margin:0; padding:20px; background:#FAF7F0; color:#1C1A17; font-family:system-ui,-apple-system,sans-serif; }}
  .wrap {{ max-width:1040px; margin:0 auto; }}
  h1 {{ font-size:20px; margin:0 0 6px; }}
  p.sub {{ margin:0 0 14px; color:#6E685C; font-size:13px; }}
  .ctrl {{ display:flex; gap:12px; align-items:center; flex-wrap:wrap; margin-bottom:14px; background:#F5F1E6; padding:10px 14px; border-radius:10px; }}
  button {{ background:#1B4D89; color:#fff; border:0; padding:7px 14px; border-radius:6px; cursor:pointer; font-weight:600; }}
  input[type=range] {{ flex:1; min-width:200px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(360px,1fr)); gap:16px; }}
  .card {{ background:#F5F1E6; border-radius:10px; padding:12px; border:1px solid #DCD4C2; }}
  .card h2 {{ font-size:15px; margin:0 0 4px; }}
  .meta {{ font-size:12px; color:#6E685C; margin-bottom:8px; font-variant-numeric:tabular-nums; }}
  canvas {{ width:100%; aspect-ratio:1/1; background:#F3EEE1; border-radius:8px; border:1px solid #DCD4C2; cursor:grab; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>EXP-022 Coordinate-Free 1-Bit Bijective Causal Wave (Archived N=80 Torus vs Matched RRG-4)</h1>
  <p class="sub">Real data from <code>results/EXP-022/causal_wave_3d_data.json</code>. 3D vertex positions come purely from shortest-path stress majorization (for display only; zero coordinates enter the automaton). Yellow = flipped origin bit; Red = damaged cone; Cyan = unperturbed vertices.</p>
  <div class="ctrl">
    <button id="playBtn">Pause</button>
    <input id="slider" type="range" min="0" max="14" value="0">
    <span id="status" style="font-size:13px;min-width:160px;">t = 0 / 14</span>
  </div>
  <div class="grid">
    <div class="card"><h2>Crystallized Torus (EXP-017 two-square_80_6001)</h2><div class="meta" id="m_surf"></div><canvas id="c_surf" width="440" height="440"></canvas></div>
    <div class="card"><h2>Matched Random 4-Regular Bipartite (rrg4_80_6001)</h2><div class="meta" id="m_rrg"></div><canvas id="c_rrg" width="440" height="440"></canvas></div>
  </div>
</div>
<script>
const DATA = {payload};
const slider = document.getElementById("slider"), statusEl = document.getElementById("status"), playBtn = document.getElementById("playBtn");
const cSurf = document.getElementById("c_surf").getContext("2d"), cRrg = document.getElementById("c_rrg").getContext("2d");
const mSurf = document.getElementById("m_surf"), mRrg = document.getElementById("m_rrg");
let tStep = 0, angY = 0.4, playing = !window.matchMedia("(prefers-reduced-motion: reduce)").matches, frameCount = 0;
playBtn.textContent = playing ? "Pause" : "Play";

function proj(p, ay) {{
  const cy = Math.cos(ay), sy = Math.sin(ay), ax = 0.35, cx = Math.cos(ax), sx = Math.sin(ax);
  const x1 = p[0]*cy + p[2]*sy, z1 = -p[0]*sy + p[2]*cy;
  const y2 = p[1]*cx - z1*sx, z2 = p[1]*sx + z1*cx;
  const sc = 165 * (3.0 / (3.4 - z2));
  return [220 + x1*sc, 220 - y2*sc, z2];
}}

function drawGraph(ctx, metaEl, rec, ti) {{
  const fr = rec.frames[ti], dmg = new Set(fr.damaged);
  metaEl.textContent = `Damaged: ${{fr.n_damaged}} / ${{rec.n}} (${{(100*fr.n_damaged/rec.n).toFixed(1)}}%) | max geodesic r = ${{fr.r_max}} <= t=${{ti}}`;
  ctx.fillStyle = "#F3EEE1"; ctx.fillRect(0, 0, 440, 440);
  const pts = rec.positions.map(p => proj(p, angY));
  const edges = rec.edges.map(([u, v]) => [0.5*(pts[u][2]+pts[v][2]), u, v, dmg.has(u) && dmg.has(v)]).sort((a,b) => a[0]-b[0]);
  for (const [, u, v, bd] of edges) {{
    ctx.strokeStyle = bd ? "#C83E2B" : "#DCD4C2"; ctx.lineWidth = bd ? 2 : 1;
    ctx.beginPath(); ctx.moveTo(pts[u][0], pts[u][1]); ctx.lineTo(pts[v][0], pts[v][1]); ctx.stroke();
  }}
  const verts = Array.from({{length: rec.n}}, (_, i) => i).sort((a,b) => pts[a][2]-pts[b][2]);
  for (const u of verts) {{
    ctx.fillStyle = u === rec.seed_vertex ? "#facc15" : (dmg.has(u) ? "#C83E2B" : "#1B4D89");
    const r = u === rec.seed_vertex ? 5.5 : (dmg.has(u) ? 4.5 : 3.2);
    ctx.beginPath(); ctx.arc(pts[u][0], pts[u][1], r, 0, Math.PI*2); ctx.fill();
  }}
}}

function render() {{
  statusEl.textContent = `t = ${{tStep}} / ${{DATA.T_max}}`;
  drawGraph(cSurf, mSurf, DATA.graphs.surface_80, tStep);
  drawGraph(cRrg, mRrg, DATA.graphs.rrg4_80, tStep);
}}
slider.addEventListener("input", () => {{ tStep = Number(slider.value); render(); }});
playBtn.addEventListener("click", () => {{ playing = !playing; playBtn.textContent = playing ? "Pause" : "Play"; }});
function loop() {{
  if (playing) {{
    angY += 0.014;
    frameCount++;
    if (frameCount % 28 === 0) {{ tStep = (tStep + 1) % (DATA.T_max + 1); slider.value = String(tStep); }}
  }}
  render();
  requestAnimationFrame(loop);
}}
render();
requestAnimationFrame(loop);
</script>
</body>
</html>
"""
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Wrote 3D causal wave HTML viewer ({OUT_HTML.stat().st_size:,} bytes) -> {OUT_HTML}")


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    render_gif(data)
    render_html(data)


if __name__ == "__main__":
    main()
