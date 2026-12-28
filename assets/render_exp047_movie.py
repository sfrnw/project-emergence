"""Render real-data 3D rotating causal-wave GIF & interactive HTML5 viewer for EXP-047:
Bijective coordinate-free bipartite CA 1-bit damage wave (t = 0..16) on an EXP-046 single-rule
self-crystallized N = 48 compact flat torus (s5: torus-48-7-1) vs. matched bipartite RRG-4 (s5).

3D vertex positions come purely from shortest-path stress majorization (layout3d.py) for
display only; zero coordinates enter the crystallization or reversible CA dynamics.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "results" / "EXP-047" / "wave_movie_data.json"
OUT_GIF = ROOT / "assets" / "exp047-single-rule-causal-wave.gif"
OUT_HTML = ROOT / "visualizations" / "interactive" / "exp047_single_rule_causal_wave_live.html"


def _font(size: int = 12):
    for p in ("C:/Windows/Fonts/segoeui.ttf", "segoeui.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default()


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
    W, H = 880, 440
    f_title = _font(13)
    f_sub = _font(11)
    tr_c = data["traces"]["local_zsw_8w_eta20_N48_s5"]
    tr_r = data["traces"]["matched_bip_rrg4_N48_s5"]
    cls_label = tr_c.get("a01_class") or "torus-48-7-1"
    panels = [
        (tr_r, "Matched Bipartite RRG-4 (N=48, s5)", 220, (200, 62, 43)),
        (tr_c, f"EXP-046 Single-Rule Flat Crystal ({cls_label}, N=48, s5)", 660, (27, 77, 137)),
    ]
    n_t = len(tr_c["frames"])  # 17 (t=0..16)
    sub_steps = 3
    total_f = n_t * sub_steps
    pil_frames: list[Image.Image] = []

    for fi in range(total_f):
        ti = fi // sub_steps
        ang_y = 0.35 + 2.0 * math.pi * (fi / float(total_f))
        ang_x = 0.32
        img = Image.new("RGB", (W, H), (250, 247, 240))
        draw = ImageDraw.Draw(img)

        draw.text(
            (16, 10),
            f"EXP-047 Bijective Causal Light Cone on Single-Rule EXP-046 Crystal vs. RRG-4 | Step t = {ti:02d} / 16",
            fill=(28, 26, 23),
            font=f_title,
        )

        for tr, title, cx, accent in panels:
            fr = tr["frames"][ti]
            draw.text((cx - 200, 36), title, fill=accent, font=f_sub)
            draw.text(
                (cx - 200, 52),
                f"Damaged bits: {fr['mass']:2d}/48 ({100*fr['mass']/48:4.1f}%) | max geodesic r = {fr['r_max']} <= t={ti}",
                fill=(108, 100, 88),
                font=f_sub,
            )
            pts = [project(p, ang_y, ang_x, cx, 248, 128.0) for p in tr["positions"]]
            diff = fr["diff"]
            edges = sorted(((0.5 * (pts[u][2] + pts[v][2]), u, v) for u, v in tr["edges"]), key=lambda e: e[0])
            for _, u, v in edges:
                active_edge = diff[u] and diff[v]
                col = (200, 62, 43) if active_edge else (188, 180, 166)
                draw.line([pts[u][0], pts[u][1], pts[v][0], pts[v][1]], fill=col, width=2 if active_edge else 1)
            for u in sorted(range(len(pts)), key=lambda i: pts[i][2]):
                px, py, _ = pts[u]
                if u == tr["x0"]:
                    col, r = (201, 138, 30), 5.5
                elif diff[u]:
                    col, r = (200, 62, 43), 4.6
                else:
                    col, r = (27, 77, 137), 3.1
                draw.ellipse([px - r, py - r, px + r, py + r], fill=col, outline=(250, 247, 240))

        draw.text(
            (16, H - 22),
            "Gold = 1-bit flip origin x0 | Vermilion = damaged causal cone (0 rev errors, 0 superluminal violations) | 3D layout display-only",
            fill=(110, 104, 92),
            font=f_sub,
        )
        pil_frames.append(img.convert("P", palette=Image.ADAPTIVE, colors=64))

    durations = [120] * len(pil_frames)
    durations[0] = 650
    durations[-1] = 1400
    OUT_GIF.parent.mkdir(parents=True, exist_ok=True)
    pil_frames[0].save(OUT_GIF, save_all=True, append_images=pil_frames[1:], duration=durations, loop=0, optimize=True)


def render_html(data: dict) -> None:
    payload = json.dumps(data, separators=(",", ":"))
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>EXP-047 | Reversible Causal Wave on Single-Rule EXP-046 Flat Crystal</title>
<style>
  body {{ margin:0; background:#FAF7F0; color:#1C1A17; font-family: Georgia, "Times New Roman", serif; }}
  .wrap {{ max-width: 920px; margin: 20px auto; padding: 0 18px; }}
  h1 {{ font-size: 1.4rem; margin: 0 0 6px; }}
  .sub {{ font-family: system-ui, sans-serif; font-size: 0.88rem; color: #5C5549; margin-bottom: 12px; }}
  .bar {{ display:flex; gap:12px; align-items:center; flex-wrap:wrap; margin-bottom:10px; font-family: system-ui, sans-serif; font-size: 0.88rem; }}
  button {{ background:#1B4D89; color:#FAF7F0; border:0; border-radius:4px; padding:6px 12px; cursor:pointer; }}
  canvas {{ width:100%; height:auto; border:1px solid #D8D0C0; border-radius:4px; background:#FAF7F0; cursor:grab; }}
  .foot {{ font-family: system-ui, sans-serif; font-size: 0.8rem; color:#6E685C; margin-top:8px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>EXP-047 — Bijective Causal Wave on Single-Rule EXP-046 Flat 2D Crystal (N = 48) vs. Matched RRG-4</h1>
  <div class="sub">Real-data 1-bit damage wave (t = 0..16, exact 0-error reversible bipartite CA). Drag to rotate in 3D; use the slider to scrub time t.</div>
  <div class="bar">
    <button id="toggle">Pause</button>
    <label>Step t: <input id="slider" type="range" min="0" max="16" step="1" value="0" /> <span id="readout"></span></label>
  </div>
  <canvas id="cv" width="880" height="440"></canvas>
  <div class="foot">Positions come from shortest-path stress majorization (layout3d.py) purely for display. Zero coordinates enter the dynamics.</div>
</div>
<script>
const DATA = {payload};
const trR = DATA.traces["matched_bip_rrg4_N48_s5"], trC = DATA.traces["local_zsw_8w_eta20_N48_s5"];
const cv = document.getElementById('cv'), ctx = cv.getContext('2d');
const slider = document.getElementById('slider'), readout = document.getElementById('readout'), btn = document.getElementById('toggle');
let playing = true, angY = 0.35, angX = 0.32, dragging = false, lastX = 0, lastY = 0, tick = 0;

btn.onclick = () => {{ playing = !playing; btn.textContent = playing ? 'Pause' : 'Play'; }};
cv.onmousedown = e => {{ dragging = true; lastX = e.clientX; lastY = e.clientY; }};
window.onmouseup = () => dragging = false;
window.onmousemove = e => {{
  if (!dragging) return;
  angY += (e.clientX - lastX) * 0.01; angX += (e.clientY - lastY) * 0.01;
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

function drawPanel(tr, title, cx, accent, t) {{
  const fr = tr.frames[t];
  ctx.fillStyle = accent; ctx.font = '13px system-ui,sans-serif';
  ctx.fillText(title, cx - 200, 30);
  ctx.fillStyle = '#6C6458'; ctx.font = '11px system-ui,sans-serif';
  ctx.fillText(`Damaged: ${{fr.mass}}/48 (${{(100*fr.mass/48).toFixed(1)}}%) | max r = ${{fr.r_max}} <= t=${{t}}`, cx - 200, 48);
  const pts = tr.positions.map(p => proj(p, cx, 248, 128));
  tr.edges.forEach(([u, v]) => {{
    const act = fr.diff[u] && fr.diff[v];
    ctx.strokeStyle = act ? '#C83E2B' : '#BCB4A6';
    ctx.lineWidth = act ? 2.0 : 1.0;
    ctx.beginPath(); ctx.moveTo(pts[u][0], pts[u][1]); ctx.lineTo(pts[v][0], pts[v][1]); ctx.stroke();
  }});
  pts.forEach(([px, py], u) => {{
    ctx.fillStyle = u === tr.x0 ? '#C98A1E' : (fr.diff[u] ? '#C83E2B' : '#1B4D89');
    const r = u === tr.x0 ? 5.5 : (fr.diff[u] ? 4.5 : 3.0);
    ctx.beginPath(); ctx.arc(px, py, r, 0, 6.283); ctx.fill();
  }});
}}

function draw() {{
  if (playing && !dragging) {{
    angY += 0.016; tick++;
    if (tick % 24 === 0) slider.value = (Number(slider.value) + 1) % 17;
  }}
  const t = Number(slider.value);
  readout.textContent = `t=${{t}} | RRG-4=${{trR.frames[t].mass}}/48 vs Crystal=${{trC.frames[t].mass}}/48`;
  ctx.fillStyle = '#FAF7F0'; ctx.fillRect(0, 0, cv.width, cv.height);
  drawPanel(trR, 'Matched Bipartite RRG-4 (N=48, s5)', 220, '#C83E2B', t);
  drawPanel(trC, `EXP-046 Single-Rule Flat Crystal (${{trC.a01_class || 'torus-48-7-1'}}, N=48, s5)`, 660, '#1B4D89', t);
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
    d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    render_gif(d)
    render_html(d)
    print(f"Rendered {OUT_GIF} ({OUT_GIF.stat().st_size} B) and {OUT_HTML} ({OUT_HTML.stat().st_size} B)")
