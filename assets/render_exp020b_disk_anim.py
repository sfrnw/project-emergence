"""Render real-data circular-disk Loschmidt echo GIF & interactive HTML5 viewer for EXP-020b
(satisfies AGENTS.md 'Show It Moving' rule using bit-verified disk_echo_animation_data.json).
"""

from __future__ import annotations

import json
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
DATA_PATH = ROOT / "results" / "EXP-020b" / "disk_echo_animation_data.json"
OUT_GIF = ROOT / "assets" / "exp020b-disk-echo.gif"
OUT_HTML = ROOT / "visualizations" / "interactive" / "exp020b_disk_echo_live.html"


def render_gif(data: dict) -> None:
    L = int(data["L"])
    T_fwd = int(data["T_fwd"])
    R = float(data["radius"])
    order = [
        ("critters", "Critters (T-Scrambler)"),
        ("c4comp_1_1_0_3", "c4comp 1_1_0_3 (r2d=1)"),
        ("margolus_gas", "Margolus Gas (2L-Invar)"),
        ("free_shift_null", "Free Shift (Null)"),
    ]
    scale = 4
    tile = L * scale
    pad = 16
    top_bar = 44
    label_h = 34
    W_img = 2 * tile + 3 * pad
    H_img = top_bar + 2 * (tile + label_h + pad) + pad

    n_frames = len(data["rules"]["critters"]["frames"])
    pil_frames: list[Image.Image] = []
    font = _editorial_font(12)
    ctr = (L / 2.0 - 0.5) * scale + scale / 2.0
    r_px = R * scale

    for fi in range(n_frames):
        img = Image.new("RGB", (W_img, H_img), (250, 247, 240))
        draw = ImageDraw.Draw(img)
        f0 = data["rules"]["critters"]["frames"][fi]
        t_disp = int(f0["t_display"])
        phase = f0["phase"]
        if t_disp == T_fwd:
            banner = f"EXP-020b Non-Cartesian Disk (L=64) | t = {t_disp} | 1-BIT FLIP AT (32, 32) -> REWIND"
            bcol = (200, 62, 43)
        elif phase == "forward":
            banner = f"EXP-020b Non-Cartesian Disk (L=64) | Forward t = {t_disp:3d} / {T_fwd} (disk expanding)"
            bcol = (27, 77, 137)
        else:
            banner = f"EXP-020b Non-Cartesian Disk (L=64) | Rewind t = {t_disp:3d} / {2*T_fwd} (red = 1-bit damage)"
            bcol = (180, 100, 24)
        draw.text((pad, 14), banner, fill=bcol, font=font)

        for idx, (rid, title) in enumerate(order):
            row, col = divmod(idx, 2)
            x0 = pad + col * (tile + pad)
            y0 = top_bar + row * (tile + label_h + pad)
            fr = data["rules"][rid]["frames"][fi]
            draw.text((x0, y0), title, fill=(28, 26, 23), font=font)
            draw.text((x0, y0 + 14), f"S_B4={fr['S_B4']:.3f}  diff={fr['damage_bits']} bits", fill=(110, 104, 92), font=font)
            gy0 = y0 + label_h
            draw.rectangle([x0 - 1, gy0 - 1, x0 + tile, gy0 + tile], fill=(243, 238, 225), outline=(198, 190, 174))
            draw.ellipse([x0 + ctr - r_px, gy0 + ctr - r_px, x0 + ctr + r_px, gy0 + ctr + r_px], outline=(182, 174, 158))

            diff_set = set(fr["diff"])
            for pos in fr["live"]:
                if pos in diff_set:
                    continue
                r, c = divmod(pos, L)
                draw.rectangle([x0 + c * scale, gy0 + r * scale, x0 + c * scale + scale - 1, gy0 + r * scale + scale - 1], fill=(27, 77, 137))
            for pos in fr["diff"]:
                r, c = divmod(pos, L)
                draw.rectangle([x0 + c * scale, gy0 + r * scale, x0 + c * scale + scale - 1, gy0 + r * scale + scale - 1], fill=(200, 62, 43))
            if t_disp == T_fwd:
                fx = x0 + (L // 2) * scale
                fy = gy0 + (L // 2) * scale
                draw.rectangle([fx - 3, fy - 3, fx + scale + 2, fy + scale + 2], outline=(196, 132, 24), width=2)

        pil_frames.append(img.convert("P", palette=Image.ADAPTIVE, colors=64))

    durations = [110] * len(pil_frames)
    durations[0] = 600
    durations[T_fwd // 2] = 750
    durations[-1] = 1600
    OUT_GIF.parent.mkdir(parents=True, exist_ok=True)
    pil_frames[0].save(OUT_GIF, save_all=True, append_images=pil_frames[1:], duration=durations, loop=0, optimize=True)
    print(f"Wrote disk echo GIF ({OUT_GIF.stat().st_size:,} bytes, {len(pil_frames)} frames) -> {OUT_GIF}")


def render_html(data: dict) -> None:
    payload = json.dumps(data, separators=(",", ":"))
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EXP-020b Non-Cartesian Disk Loschmidt Echo Viewer</title>
<style>
  body {{ margin:0; padding:20px; background:#FAF7F0; color:#1C1A17; font-family:system-ui,-apple-system,sans-serif; }}
  .wrap {{ max-width:1080px; margin:0 auto; }}
  h1 {{ font-size:20px; margin:0 0 6px; }}
  p.sub {{ margin:0 0 14px; color:#6E685C; font-size:13px; }}
  .ctrl {{ display:flex; gap:12px; align-items:center; flex-wrap:wrap; margin-bottom:14px; background:#F5F1E6; padding:10px 14px; border-radius:10px; }}
  button {{ background:#1B4D89; color:#fff; border:0; padding:7px 14px; border-radius:6px; cursor:pointer; font-weight:600; }}
  input[type=range] {{ flex:1; min-width:220px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); gap:14px; }}
  .card {{ background:#F5F1E6; border-radius:10px; padding:10px; border:1px solid #DCD4C2; }}
  .card h2 {{ font-size:14px; margin:0 0 4px; }}
  .meta {{ font-size:12px; color:#6E685C; margin-bottom:8px; font-variant-numeric:tabular-nums; }}
  canvas {{ width:100%; aspect-ratio:1/1; image-rendering:pixelated; background:#F3EEE1; border-radius:6px; border:1px solid #DCD4C2; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>EXP-020b Non-Cartesian Circular Disk Loschmidt Echo (L=64, R=18, T=60 Forward &rarr; 1-Bit Flip &rarr; 60 Rewind)</h1>
  <p class="sub">Bit-verified trajectories from <code>results/EXP-020b/disk_echo_animation_data.json</code>. Positions are the supplied 64&times;64 periodic lattice. Even after breaking the Cartesian box invariant, Margolus Gas refocuses inside the circle (2L line momenta conserved), while Critters and c4comp_1_1_0_3 shatter across the torus.</p>
  <div class="ctrl">
    <button id="playBtn">Pause</button>
    <input id="slider" type="range" min="0" max="60" value="0">
    <span id="status" style="font-size:13px;min-width:240px;">t = 0 (forward)</span>
  </div>
  <div class="grid" id="grid"></div>
</div>
<script>
const DATA = {payload};
const ORDER = [
  ["critters", "Critters (T-Scrambler)"],
  ["c4comp_1_1_0_3", "c4comp 1_1_0_3 (r2d=1)"],
  ["margolus_gas", "Margolus Gas (2L-Invar)"],
  ["free_shift_null", "Free Shift (Null)"]
];
const L = DATA.L, T = DATA.T_fwd, R = DATA.radius;
const grid = document.getElementById("grid");
const canvases = {{}}, metas = {{}};
for (const [rid, title] of ORDER) {{
  const c = document.createElement("div"); c.className = "card";
  c.innerHTML = `<h2>${{title}}</h2><div class="meta" id="m_${{rid}}"></div><canvas id="c_${{rid}}" width="256" height="256"></canvas>`;
  grid.appendChild(c);
  canvases[rid] = document.getElementById("c_" + rid).getContext("2d");
  metas[rid] = document.getElementById("m_" + rid);
}}
const nFrames = DATA.rules.critters.frames.length;
const slider = document.getElementById("slider");
slider.max = String(nFrames - 1);
const statusEl = document.getElementById("status");
const playBtn = document.getElementById("playBtn");
let idx = 0, playing = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
playBtn.textContent = playing ? "Pause" : "Play";

function drawFrame(fi) {{
  const f0 = DATA.rules.critters.frames[fi];
  statusEl.textContent = f0.t_display === T ? `t = ${{T}} (1-BIT FLIP AT CENTER -> REWIND)` : `t = ${{f0.t_display}} / ${{2*T}} (${{f0.phase}})`;
  for (const [rid] of ORDER) {{
    const fr = DATA.rules[rid].frames[fi];
    metas[rid].textContent = `S_B4 = ${{fr.S_B4.toFixed(3)}} bits/site | diff = ${{fr.damage_bits}} bits`;
    const ctx = canvases[rid];
    ctx.fillStyle = "#F3EEE1"; ctx.fillRect(0, 0, 256, 256);
    ctx.strokeStyle = "#B6AE9E"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.arc(128, 128, R * 4, 0, Math.PI * 2); ctx.stroke();
    const diffSet = new Set(fr.diff);
    ctx.fillStyle = "#1B4D89";
    for (const pos of fr.live) {{
      if (diffSet.has(pos)) continue;
      ctx.fillRect((pos % L) * 4, Math.floor(pos / L) * 4, 4, 4);
    }}
    ctx.fillStyle = "#C83E2B";
    for (const pos of fr.diff) {{
      ctx.fillRect((pos % L) * 4, Math.floor(pos / L) * 4, 4, 4);
    }}
    if (f0.t_display === T) {{
      ctx.strokeStyle = "#facc15"; ctx.lineWidth = 2; ctx.strokeRect(126, 126, 8, 8);
    }}
  }}
}}
slider.addEventListener("input", () => {{ idx = Number(slider.value); drawFrame(idx); }});
playBtn.addEventListener("click", () => {{ playing = !playing; playBtn.textContent = playing ? "Pause" : "Play"; }});
drawFrame(0);
setInterval(() => {{
  if (!playing) return;
  idx = (idx + 1) % nFrames;
  slider.value = String(idx);
  drawFrame(idx);
}}, 140);
</script>
</body>
</html>
"""
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Wrote disk echo HTML viewer ({OUT_HTML.stat().st_size:,} bytes) -> {OUT_HTML}")


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    render_gif(data)
    render_html(data)


if __name__ == "__main__":
    main()
