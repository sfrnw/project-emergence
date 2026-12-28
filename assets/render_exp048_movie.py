"""Render volumetric print-magazine 3D rotating animated GIF and interactive HTML5 viewer
for EXP-048 (seed 0, N=64) comparing matched linear edge-reward control edge_reward_j0_ctrl
(J=0, mu=3) vs single-rule AF-spin local_zsw_b8w_eta20 (J=-3, mu=0) across 2,016,000 exact
detailed-balance MC steps (Phase 0 + 8 Burgers-resetting glide waves + terminal quench).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "results" / "EXP-048" / "burgers8_movie_data.json"
OUT_GIF = ROOT / "assets" / "exp048-n64-burgers-scaling.gif"
OUT_HTML = ROOT / "visualizations" / "interactive" / "exp048_n64_burgers_scaling_live.html"

# Living print-magazine palette
PAPER = (250, 247, 240)
PAPER_TINT = (243, 238, 225)
PAPER_PLATE = (246, 242, 232)
RULE = (216, 208, 190)
INK = (28, 26, 23)
INK_SOFT = (74, 69, 61)
MUTED = (114, 108, 96)
COBALT = (27, 77, 137)
COBALT_LIGHT = (95, 145, 200)
VERMILION = (200, 62, 43)
VERMILION_LIGHT = (232, 128, 108)
OCHRE = (196, 132, 24)
BACK_EDGE = (196, 189, 174)


def _font(size: int, style: str = "sans") -> ImageFont.ImageFont:
    candidates = {
        "serif_bold": (
            "C:/Windows/Fonts/georgiab.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        ),
        "serif": (
            "C:/Windows/Fonts/georgia.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        ),
        "sans_bold": (
            "C:/Windows/Fonts/segoeuib.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ),
        "sans": (
            "C:/Windows/Fonts/segoeui.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ),
        "mono": (
            "C:/Windows/Fonts/consola.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        ),
    }[style]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _lerp_rgb(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(round(a[0] + (b[0] - a[0]) * t)),
        int(round(a[1] + (b[1] - a[1]) * t)),
        int(round(a[2] + (b[2] - a[2]) * t)),
    )


def _find_4cycles(n_nodes: int, edges: list[list[int]], edge_flat: list[bool]) -> list[tuple[int, int, int, int, bool]]:
    """Find chordless 4-cycles (emergent 2D square plaquettes) for translucent surface shading."""
    adj: list[set[int]] = [set() for _ in range(n_nodes)]
    flat_map: dict[tuple[int, int], bool] = {}
    for (u, v), fl in zip(edges, edge_flat):
        adj[u].add(v)
        adj[v].add(u)
        flat_map[(min(u, v), max(u, v))] = bool(fl)

    seen: set[tuple[int, int, int, int]] = set()
    quads: list[tuple[int, int, int, int, bool]] = []
    for u in range(n_nodes):
        nu = sorted(adj[u])
        for i in range(len(nu)):
            a = nu[i]
            if a <= u:
                continue
            for j in range(i + 1, len(nu)):
                c = nu[j]
                if c <= u or c in adj[a]:
                    continue
                common = adj[a] & adj[c]
                for w in common:
                    if w <= u or w in adj[u]:
                        continue
                    key = tuple(sorted((u, a, w, c)))
                    if key in seen:
                        continue
                    seen.add(key)
                    all_flat = (
                        flat_map.get((min(u, a), max(u, a)), False)
                        and flat_map.get((min(a, w), max(a, w)), False)
                        and flat_map.get((min(w, c), max(w, c)), False)
                        and flat_map.get((min(c, u), max(c, u)), False)
                    )
                    quads.append((u, a, w, c, all_flat))
    return quads


def _rotate_project(
    pt: list[float], ang_y: float, ang_x: float, cx: float, cy: float, scale: float
) -> tuple[float, float, float, float, float, float]:
    x, y, z = pt
    cy_v, sy_v = math.cos(ang_y), math.sin(ang_y)
    x1 = x * cy_v + z * sy_v
    z1 = -x * sy_v + z * cy_v
    cx_v, sx_v = math.cos(ang_x), math.sin(ang_x)
    y2 = y * cx_v - z1 * sx_v
    z2 = y * sx_v + z1 * cx_v
    persp = 3.15 / (3.65 - z2)
    return cx + x1 * scale * persp, cy - y2 * scale * persp, z2, x1, y2, persp


def _stage_story(stage: str, flat_af: float, flat_ctrl: float) -> str:
    if stage == "init":
        return "01 / Start · Both 64-dot webs begin tangled at the same random starting state."
    if stage.startswith("p0"):
        return f"02 / Initial cooling · Spin rule folds into local flat squares ({100*flat_af:.0f}% flat vs {100*flat_ctrl:.0f}% control)."
    if stage.startswith("w1") or stage.startswith("w2") or stage.startswith("w3"):
        return f"03 / Early warm waves · Gentle heat pulses untangle seams while spins keep a 2D sheet ({100*flat_af:.0f}% flat)."
    if stage.startswith("w4") or stage.startswith("w5") or stage.startswith("w6"):
        return f"04 / Glide healing · Local swaps repair grain boundaries; edge-reward control stays crumpled ({100*flat_ctrl:.0f}%)."
    return f"05 / Final crystal · Single spin rule locks a compact 2D torus ({100*flat_af:.0f}% flat vs {100*flat_ctrl:.0f}% control)."


def _draw_shadow_ellipse(canvas: Image.Image, cx: int, cy: int, rx: int, ry: int) -> None:
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for k in range(5, 0, -1):
        frac = k / 5.0
        alpha = int(15 * (1.0 - 0.72 * frac)) + 4
        od.ellipse(
            [cx - rx * frac, cy - ry * frac, cx + rx * frac, cy + ry * frac],
            fill=(110, 100, 82, alpha),
        )
    canvas.alpha_composite(ov)


def _draw_sparkline_panel(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    title: str,
    ctrl_vals: list[float],
    af_vals: list[float],
    cur_t: float,
    ymin: float,
    ymax: float,
    y_fmt: str,
    f_kicker: ImageFont.ImageFont,
    f_mono: ImageFont.ImageFont,
    ss: int,
) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle([x0, y0, x1, y1], fill=PAPER_PLATE, outline=RULE, width=ss)
    draw.text((x0 + 10 * ss, y0 + 6 * ss), title, fill=INK, font=f_kicker)

    # Legend at top-right of sparkline box
    draw.line([(x1 - 178 * ss, y0 + 13 * ss), (x1 - 160 * ss, y0 + 13 * ss)], fill=COBALT, width=2 * ss)
    draw.text((x1 - 155 * ss, y0 + 6 * ss), "AF-Spin", fill=COBALT, font=f_mono)
    draw.line([(x1 - 92 * ss, y0 + 13 * ss), (x1 - 74 * ss, y0 + 13 * ss)], fill=OCHRE, width=2 * ss)
    draw.text((x1 - 69 * ss, y0 + 6 * ss), "-3|E| Ctrl", fill=OCHRE, font=f_mono)

    px0, py0, px1, py1 = x0 + 40 * ss, y0 + 26 * ss, x1 - 14 * ss, y1 - 18 * ss
    # Horizontal guide lines
    for frac in (0.0, 0.5, 1.0):
        gy = py1 - frac * (py1 - py0)
        val = ymin + frac * (ymax - ymin)
        draw.line([(px0, gy), (px1, gy)], fill=RULE, width=ss)
        draw.text((x0 + 6 * ss, gy - 6 * ss), y_fmt.format(val), fill=MUTED, font=f_mono)

    n = len(af_vals)

    def to_xy(idx: float, v: float) -> tuple[float, float]:
        tx = idx / max(1, n - 1)
        ty = max(0.0, min(1.0, (v - ymin) / max(1e-9, ymax - ymin)))
        return px0 + tx * (px1 - px0), py1 - ty * (py1 - py0)

    # Draw control series (ochre)
    pts_c = [to_xy(i, v) for i, v in enumerate(ctrl_vals)]
    for i in range(len(pts_c) - 1):
        draw.line([pts_c[i], pts_c[i + 1]], fill=OCHRE, width=2 * ss)

    # Draw AF-Spin series (cobalt)
    pts_a = [to_xy(i, v) for i, v in enumerate(af_vals)]
    for i in range(len(pts_a) - 1):
        draw.line([pts_a[i], pts_a[i + 1]], fill=COBALT, width=int(2.6 * ss))

    # Moving vermilion cursor at fractional stage index cur_t
    cx, _ = to_xy(cur_t, ymin)
    draw.line([(cx, py0 - 2 * ss), (cx, py1 + 2 * ss)], fill=VERMILION, width=int(1.6 * ss))

    i0 = min(n - 1, int(cur_t))
    i1 = min(n - 1, i0 + 1)
    frac_i = cur_t - i0
    va = af_vals[i0] + (af_vals[i1] - af_vals[i0]) * frac_i
    vc = ctrl_vals[i0] + (ctrl_vals[i1] - ctrl_vals[i0]) * frac_i
    ax, ay = to_xy(cur_t, va)
    bx, by = to_xy(cur_t, vc)
    r = 3.8 * ss
    draw.ellipse([bx - r, by - r, bx + r, by + r], fill=OCHRE, outline=PAPER, width=ss)
    draw.ellipse([ax - r, ay - r, ax + r, ay + r], fill=VERMILION, outline=PAPER, width=ss)

    draw.text((px0, py1 + 3 * ss), "Step 0", fill=MUTED, font=f_mono)
    draw.text((px1 - 66 * ss, py1 + 3 * ss), "2.02M steps", fill=MUTED, font=f_mono)


def render_gif(data: dict) -> None:
    ss = 2  # 2x supersampling for crisp print-grade anti-aliasing
    W_out, H_out = 960, 560
    W, H = W_out * ss, H_out * ss

    f_title = _font(17 * ss, "serif_bold")
    f_sub = _font(11 * ss, "sans")
    f_arm = _font(13 * ss, "sans_bold")
    f_mono = _font(10 * ss, "mono")
    f_kicker = _font(10 * ss, "sans_bold")
    f_story = _font(11 * ss, "serif")

    arm_specs = [
        ("edge_reward_j0_ctrl", "A · Matched −3|E| Control (spins off: J=0, μ=3)", OCHRE),
        ("local_zsw_b8w_eta20", "B · Single-Rule AF-Spin (J=−3, μ=0, 8 glide waves)", COBALT),
    ]
    af_frames = data["arms"]["local_zsw_b8w_eta20"]["frames"]
    ctrl_frames = data["arms"]["edge_reward_j0_ctrl"]["frames"]
    n_stages = len(af_frames)
    sub_steps = 5

    # Precompute 4-cycles (emergent square faces) per arm & stage
    quad_cache: dict[tuple[str, int], list[tuple[int, int, int, int, bool]]] = {}
    for arm_key, _, _ in arm_specs:
        for si, fr in enumerate(data["arms"][arm_key]["frames"]):
            quad_cache[(arm_key, si)] = _find_4cycles(len(fr["positions"]), fr["edges"], fr["edge_flat"])

    af_flat_series = [100.0 * f["frac_flat"] for f in af_frames]
    ctrl_flat_series = [100.0 * f["frac_flat"] for f in ctrl_frames]
    af_rms_series = [f["rms_kappa"] for f in af_frames]
    ctrl_rms_series = [f["rms_kappa"] for f in ctrl_frames]

    light_dir = (-0.42, 0.58, 0.70)
    pil_frames: list[Image.Image] = []
    total_frames = n_stages * sub_steps

    for fi in range(total_frames):
        si = fi // sub_steps
        cur_t = min(float(n_stages - 1), fi / float(sub_steps))
        ang_y = 0.42 + 2.0 * math.pi * (fi / float(total_frames))
        ang_x = 0.34 + 0.06 * math.sin(2.0 * math.pi * fi / float(total_frames))

        canvas = Image.new("RGBA", (W, H), (*PAPER, 255))
        draw = ImageDraw.Draw(canvas)

        # Header band + double typographic rule
        draw.rectangle([0, 0, W, 52 * ss], fill=(*PAPER_TINT, 255))
        fr0 = af_frames[si]
        draw.text(
            (18 * ss, 8 * ss),
            "EXP-048 · Scaling Flat 2D Surfaces to N = 64 vs Matched −3|E| Control",
            fill=INK,
            font=f_title,
        )
        draw.text(
            (18 * ss, 30 * ss),
            f"Real archived Monte Carlo trajectory (seed 0) · Stage {fr0['stage']} · T = {fr0['T']:.2f} · Step {fr0['step']:,} / 2,016,000",
            fill=INK_SOFT,
            font=f_sub,
        )
        draw.line([(18 * ss, 52 * ss), (W - 18 * ss, 52 * ss)], fill=INK, width=2 * ss)
        draw.line([(18 * ss, 56 * ss), (W - 18 * ss, 56 * ss)], fill=VERMILION, width=ss)

        # Vertical hairline between the two 3D chambers
        draw.line([(W // 2, 66 * ss), (W // 2, 396 * ss)], fill=RULE, width=ss)

        for idx, (arm_key, title, accent) in enumerate(arm_specs):
            fr = data["arms"][arm_key]["frames"][si]
            x_left = 18 * ss + idx * (W // 2)
            cx = (W // 4) + idx * (W // 2)
            cy = 248 * ss

            bip_str = "Bipartite" if fr["is_bipartite"] else "Non-bipartite"
            draw.text((x_left, 64 * ss), title, fill=accent, font=f_arm)
            draw.text(
                (x_left, 84 * ss),
                f"Flat {100*fr['frac_flat']:4.0f}%  ·  RMS κ {fr['rms_kappa']:.3f}  ·  <d> {fr['mean_dist']:.2f}  ·  {bip_str}",
                fill=MUTED,
                font=f_mono,
            )

            # Soft sculptural ground shadow beneath the floating 3D object
            _draw_shadow_ellipse(canvas, cx, 370 * ss, 118 * ss, 20 * ss)

            pts = [_rotate_project(p, ang_y, ang_x, cx, cy, 134.0 * ss) for p in fr["positions"]]
            z_vals = [p[2] for p in pts]
            z_min, z_max = min(z_vals), max(z_vals)
            z_span = max(0.01, z_max - z_min)

            # 1. Translucent Lambert-lit 4-cycle plaquettes (the secret to 3D surface volume!)
            quads = quad_cache[(arm_key, si)]
            face_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            fd = ImageDraw.Draw(face_ov)
            face_items = []
            for a, b, c_i, d_i, all_flat in quads:
                zm = 0.25 * (pts[a][2] + pts[b][2] + pts[c_i][2] + pts[d_i][2])
                # Compute 3D surface normal from rotated coordinates
                ax, ay, az = pts[a][3], pts[a][4], pts[a][2]
                bx, by, bz = pts[b][3], pts[b][4], pts[b][2]
                dx, dy, dz = pts[d_i][3], pts[d_i][4], pts[d_i][2]
                ux, uy, uz = bx - ax, by - ay, bz - az
                vx, vy, vz = dx - ax, dy - ay, dz - az
                nx = uy * vz - uz * vy
                ny = uz * vx - ux * vz
                nz = ux * vy - uy * vx
                nlen = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
                lambert = abs((nx * light_dir[0] + ny * light_dir[1] + nz * light_dir[2]) / nlen)
                face_items.append((zm, a, b, c_i, d_i, all_flat, lambert))
            face_items.sort(key=lambda item: item[0])

            for zm, a, b, c_i, d_i, all_flat, lambert in face_items:
                depth_t = (zm - z_min) / z_span  # 0=back, 1=front
                base_col = COBALT if all_flat else OCHRE
                alpha = int((14 + 34 * lambert) * (0.45 + 0.65 * depth_t))
                poly = [(pts[a][0], pts[a][1]), (pts[b][0], pts[b][1]), (pts[c_i][0], pts[c_i][1]), (pts[d_i][0], pts[d_i][1])]
                fd.polygon(poly, fill=(*base_col, alpha))
            canvas.alpha_composite(face_ov)
            draw = ImageDraw.Draw(canvas)

            # 2. Depth-cued edges (painter's order back-to-front)
            spins = fr["spin0"]
            eflat = fr["edge_flat"]
            edge_items = [
                (0.5 * (pts[u][2] + pts[v][2]), u, v, bool(eflat[ei]))
                for ei, (u, v) in enumerate(fr["edges"])
            ]
            edge_items.sort(key=lambda e: e[0])
            for zm, u, v, is_fl in edge_items:
                depth_t = (zm - z_min) / z_span  # 0=back, 1=front
                if is_fl:
                    col = _lerp_rgb(BACK_EDGE, COBALT, 0.28 + 0.72 * depth_t)
                    w_px = max(1, int(round((1.1 + 1.45 * depth_t) * ss)))
                else:
                    col = _lerp_rgb((222, 216, 204), (156, 146, 132), 0.25 + 0.75 * depth_t)
                    w_px = max(1, int(round((0.7 + 0.75 * depth_t) * ss)))
                draw.line([(pts[u][0], pts[u][1]), (pts[v][0], pts[v][1])], fill=col, width=w_px)

            # 3. Depth-shaded volumetric 3D nodes (back-to-front)
            verts = sorted(range(len(pts)), key=lambda u: pts[u][2])
            for u in verts:
                px, py, pz, _, _, persp = pts[u]
                depth_t = (pz - z_min) / z_span
                rad = (2.8 + 2.3 * depth_t) * ss
                base = COBALT if spins[u] > 0 else VERMILION
                hi = COBALT_LIGHT if spins[u] > 0 else VERMILION_LIGHT
                body = _lerp_rgb(PAPER_TINT, base, 0.40 + 0.60 * depth_t)
                # Subtle paper halo for clean 3D depth separation
                draw.ellipse(
                    [px - rad - ss, py - rad - ss, px + rad + ss, py + rad + ss],
                    fill=PAPER,
                )
                draw.ellipse([px - rad, py - rad, px + rad, py + rad], fill=body)
                # Specular top-left highlight dot for ceramic 3D volume
                if depth_t > 0.28:
                    hr = max(1.1 * ss, rad * 0.34)
                    hx, hy = px - rad * 0.30, py - rad * 0.30
                    draw.ellipse(
                        [hx - hr, hy - hr, hx + hr, hy + hr],
                        fill=_lerp_rgb(body, hi, 0.75),
                    )

        # Synchronized bottom telemetry strip (2 live sparklines + vermilion cursor)
        panel_y0, panel_y1 = 406 * ss, 514 * ss
        _draw_sparkline_panel(
            draw,
            (18 * ss, panel_y0, W // 2 - 8 * ss, panel_y1),
            "01 · FLAT 2D LINKS (%)",
            ctrl_flat_series,
            af_flat_series,
            cur_t,
            0.0,
            100.0,
            "{:3.0f}%",
            f_kicker,
            f_mono,
            ss,
        )
        _draw_sparkline_panel(
            draw,
            (W // 2 + 8 * ss, panel_y0, W - 18 * ss, panel_y1),
            "02 · CURVATURE ERROR (RMS κ → 0)",
            ctrl_rms_series,
            af_rms_series,
            cur_t,
            0.0,
            0.36,
            "{:.2f}",
            f_kicker,
            f_mono,
            ss,
        )

        # Bottom story bar
        draw.rectangle([0, 524 * ss, W, H], fill=(*PAPER_TINT, 255))
        draw.line([(0, 524 * ss), (W, 524 * ss)], fill=RULE, width=ss)
        story = _stage_story(fr0["stage"], fr0["frac_flat"], ctrl_frames[si]["frac_flat"])
        draw.text((18 * ss, 533 * ss), story, fill=INK, font=f_story)
        draw.text(
            (W - 295 * ss, 534 * ss),
            "Cobalt = flat square links · Blue/Red = ±1 spins",
            fill=MUTED,
            font=f_mono,
        )

        down = canvas.convert("RGB").resize((W_out, H_out), Image.Resampling.LANCZOS)
        pil_frames.append(down.convert("P", palette=Image.ADAPTIVE, colors=128))

    durations = [115] * len(pil_frames)
    durations[0] = 750
    durations[-1] = 1800
    OUT_GIF.parent.mkdir(parents=True, exist_ok=True)
    pil_frames[0].save(
        OUT_GIF,
        save_all=True,
        append_images=pil_frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    print(f"Wrote volumetric EXP-048 GIF ({OUT_GIF.stat().st_size:,} bytes, {len(pil_frames)} frames) -> {OUT_GIF}")


def render_html(data: dict) -> None:
    payload = json.dumps(data, separators=(",", ":"))
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EXP-048 · N = 64 Scaling vs Matched −3|E| Edge-Reward Control (Volumetric 3D)</title>
<style>
  :root {{
    --paper:#FAF7F0; --tint:#F3EEE1; --plate:#F6F2E8; --rule:#DCD4C2;
    --ink:#1C1A17; --soft:#4A453D; --muted:#6E685C;
    --blue:#1B4D89; --red:#C83E2B; --ochre:#C48418;
  }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; padding:24px; background:var(--paper); color:var(--ink); font-family:"IBM Plex Sans",system-ui,-apple-system,sans-serif; }}
  .wrap {{ max-width:1040px; margin:0 auto; }}
  header {{ border-bottom:2px solid var(--ink); padding-bottom:10px; margin-bottom:14px; box-shadow:0 3px 0 0 var(--paper), 0 4px 0 0 var(--red); }}
  h1 {{ font-family:Georgia,"Newsreader",serif; font-size:1.5rem; margin:0 0 4px; letter-spacing:-0.01em; }}
  .sub {{ color:var(--soft); font-size:0.9rem; line-height:1.45; margin:0; }}
  .controls {{ display:flex; gap:14px; align-items:center; flex-wrap:wrap; margin:16px 0 14px; padding:10px 14px; background:var(--tint); border:1px solid var(--rule); }}
  button {{ background:var(--paper); color:var(--ink); border:1px solid var(--ink); padding:5px 14px; cursor:pointer; font-size:0.84rem; font-weight:600; }}
  button:hover {{ background:var(--ink); color:var(--paper); }}
  input[type=range] {{ width:260px; accent-color:var(--red); }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(420px, 1fr)); gap:18px; }}
  .panel {{ border-top:1.5px solid var(--ink); border-bottom:1px solid var(--rule); padding:10px 0 6px; }}
  .panel h2 {{ margin:0 0 4px; font-size:0.98rem; font-weight:700; }}
  .meta {{ color:var(--muted); font-size:0.78rem; margin-bottom:6px; font-family:"IBM Plex Mono",Consolas,monospace; }}
  canvas {{ width:100%; height:370px; background:var(--paper); display:block; cursor:grab; }}
  canvas:active {{ cursor:grabbing; }}
  .telemetry {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(360px, 1fr)); gap:16px; margin-top:14px; }}
  .tbox {{ background:var(--plate); border:1px solid var(--rule); padding:8px 10px; }}
  .tbox h3 {{ margin:0 0 4px; font-size:0.76rem; letter-spacing:0.05em; text-transform:uppercase; color:var(--ink); }}
  svg {{ width:100%; height:110px; display:block; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>EXP-048 · Scaling Flat 2D Surfaces to N = 64 vs Matched −3|E| Control</h1>
    <p class="sub">Real archived trajectories (seed 0, 2,016,000 exact detailed-balance MC steps). Drag either 3D surface to orbit. Translucent square plaquettes highlight emergent 2D patches; cobalt links have exact Ollivier–Ricci curvature 0.</p>
  </header>
  <div class="controls">
    <button id="playBtn">Pause</button>
    <label style="font-size:0.85rem">Stage: <input id="stageSlider" type="range" min="0" max="10" value="0"></label>
    <span id="stageLabel" style="font-family:Consolas,monospace;font-size:0.84rem;color:var(--blue);font-weight:600"></span>
  </div>
  <div class="grid">
    <div class="panel">
      <h2 style="color:var(--ochre)">A · Matched −3|E| Control (spins off: J = 0, μ = 3)</h2>
      <div id="meta0" class="meta"></div>
      <canvas id="cv0" width="920" height="740"></canvas>
    </div>
    <div class="panel">
      <h2 style="color:var(--blue)">B · Single-Rule AF-Spin Burgers-8w (J = −3, μ = 0)</h2>
      <div id="meta1" class="meta"></div>
      <canvas id="cv1" width="920" height="740"></canvas>
    </div>
  </div>
  <div class="telemetry">
    <div class="tbox"><h3>01 · Flat 2D Links (%) — Cobalt = AF-Spin, Ochre = Control</h3><svg id="svgFlat" viewBox="0 0 440 110"></svg></div>
    <div class="tbox"><h3>02 · Curvature Error (RMS κ → 0)</h3><svg id="svgRms" viewBox="0 0 440 110"></svg></div>
  </div>
</div>
<script>
const DATA = {payload};
const ARMS = ["edge_reward_j0_ctrl", "local_zsw_b8w_eta20"];
const nFrames = DATA.arms[ARMS[1]].frames.length;
const slider = document.getElementById("stageSlider");
slider.max = String(nFrames - 1);
let playing = true, angY = 0.42, angX = 0.34, dragging = false, lx = 0, ly = 0, lastStep = 0;

function find4Cycles(n, edges, edgeFlat) {{
  const adj = Array.from({{length: n}}, () => new Set());
  const fm = new Map();
  edges.forEach(([u, v], i) => {{ adj[u].add(v); adj[v].add(u); fm.set(Math.min(u,v)*1000+Math.max(u,v), !!edgeFlat[i]); }});
  const seen = new Set(), out = [];
  for (let u = 0; u < n; u++) {{
    const nu = [...adj[u]].sort((a,b) => a - b);
    for (let i = 0; i < nu.length; i++) {{
      const a = nu[i]; if (a <= u) continue;
      for (let j = i + 1; j < nu.length; j++) {{
        const c = nu[j]; if (c <= u || adj[a].has(c)) continue;
        for (const w of adj[a]) {{
          if (w <= u || !adj[c].has(w) || adj[u].has(w)) continue;
          const k = [u, a, w, c].sort((p,q) => p - q).join(",");
          if (seen.has(k)) continue;
          seen.add(k);
          const fl = fm.get(Math.min(u,a)*1000+Math.max(u,a)) && fm.get(Math.min(a,w)*1000+Math.max(a,w)) &&
                     fm.get(Math.min(w,c)*1000+Math.max(w,c)) && fm.get(Math.min(c,u)*1000+Math.max(c,u));
          out.push([u, a, w, c, fl]);
        }}
      }}
    }}
  }}
  return out;
}}

const QUADS = {{}};
for (const ak of ARMS) {{
  QUADS[ak] = DATA.arms[ak].frames.map(fr => find4Cycles(fr.positions.length, fr.edges, fr.edge_flat));
}}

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
  const p = 3.15 / (3.65 - z2);
  return [cx + x1 * sc * p, cy - y2 * sc * p, z2, x1, y2];
}}

function renderSpark(svgId, cVals, aVals, si, yMin, yMax, fmt) {{
  const x0 = 36, x1 = 428, y0 = 10, y1 = 92;
  const X = i => x0 + (i / (aVals.length - 1)) * (x1 - x0);
  const Y = v => y1 - Math.max(0, Math.min(1, (v - yMin) / (yMax - yMin))) * (y1 - y0);
  const path = arr => arr.map((v, i) => (i ? "L" : "M") + X(i).toFixed(1) + " " + Y(v).toFixed(1)).join("");
  document.getElementById(svgId).innerHTML =
    `<line x1="${{x0}}" y1="${{y1}}" x2="${{x1}}" y2="${{y1}}" stroke="#DCD4C2"/>` +
    `<line x1="${{x0}}" y1="${{y0}}" x2="${{x1}}" y2="${{y0}}" stroke="#E6DEC8"/>` +
    `<text x="4" y="${{y0+6}}" fill="#6E685C" font-size="10" font-family="monospace">${{fmt(yMax)}}</text>` +
    `<text x="4" y="${{y1+2}}" fill="#6E685C" font-size="10" font-family="monospace">${{fmt(yMin)}}</text>` +
    `<path d="${{path(cVals)}}" fill="none" stroke="#C48418" stroke-width="2" stroke-dasharray="5 3"/>` +
    `<path d="${{path(aVals)}}" fill="none" stroke="#1B4D89" stroke-width="2.4"/>` +
    `<line x1="${{X(si).toFixed(1)}}" y1="${{y0-3}}" x2="${{X(si).toFixed(1)}}" y2="${{y1+3}}" stroke="#C83E2B" stroke-width="1.6"/>` +
    `<circle cx="${{X(si).toFixed(1)}}" cy="${{Y(cVals[si]).toFixed(1)}}" r="3.6" fill="#C48418" stroke="#FAF7F0"/>` +
    `<circle cx="${{X(si).toFixed(1)}}" cy="${{Y(aVals[si]).toFixed(1)}}" r="4" fill="#C83E2B" stroke="#FAF7F0"/>`;
}}

const cFlat = DATA.arms[ARMS[0]].frames.map(f => 100 * f.frac_flat);
const aFlat = DATA.arms[ARMS[1]].frames.map(f => 100 * f.frac_flat);
const cRms = DATA.arms[ARMS[0]].frames.map(f => f.rms_kappa);
const aRms = DATA.arms[ARMS[1]].frames.map(f => f.rms_kappa);

function draw(now) {{
  if (playing) {{
    angY += 0.01;
    if (now - lastStep > 1400) {{
      slider.value = String((Number(slider.value) + 1) % nFrames);
      lastStep = now;
    }}
  }}
  const si = Number(slider.value);
  const frRef = DATA.arms[ARMS[1]].frames[si];
  document.getElementById("stageLabel").textContent = `${{frRef.stage}} · T = ${{frRef.T.toFixed(2)}} · step ${{frRef.step.toLocaleString()}}`;
  renderSpark("svgFlat", cFlat, aFlat, si, 0, 100, v => `${{v.toFixed(0)}}%`);
  renderSpark("svgRms", cRms, aRms, si, 0, 0.36, v => v.toFixed(2));

  ARMS.forEach((ak, idx) => {{
    const fr = DATA.arms[ak].frames[si];
    document.getElementById("meta" + idx).textContent =
      `Flat ${{(100*fr.frac_flat).toFixed(0)}}% · RMS κ ${{fr.rms_kappa.toFixed(3)}} · ⟨d⟩ ${{fr.mean_dist.toFixed(2)}} · ${{fr.is_bipartite ? "Bipartite" : "Non-bipartite"}}`;
    const cv = document.getElementById("cv" + idx);
    const ctx = cv.getContext("2d");
    const W = cv.width, H = cv.height;
    ctx.clearRect(0, 0, W, H);

    // Ground shadow ellipse
    const sh = ctx.createRadialGradient(W/2, H*0.86, 12, W/2, H*0.86, W*0.26);
    sh.addColorStop(0, "rgba(110,100,82,0.16)");
    sh.addColorStop(1, "rgba(110,100,82,0)");
    ctx.save(); ctx.translate(W/2, H*0.86); ctx.scale(1, 0.22);
    ctx.fillStyle = sh; ctx.beginPath(); ctx.arc(0, 0, W*0.26, 0, 7); ctx.fill(); ctx.restore();

    const pts = fr.positions.map(p => proj(p, W/2, H*0.47, 250));
    let zMin = Infinity, zMax = -Infinity;
    for (const p of pts) {{ if (p[2] < zMin) zMin = p[2]; if (p[2] > zMax) zMax = p[2]; }}
    const zSpan = Math.max(0.01, zMax - zMin);

    // Translucent 4-cycle surface plaquettes
    const faces = QUADS[ak][si].map(([a, b, c, d, fl]) => {{
      const zm = 0.25 * (pts[a][2] + pts[b][2] + pts[c][2] + pts[d][2]);
      const ux = pts[b][3]-pts[a][3], uy = pts[b][4]-pts[a][4], uz = pts[b][2]-pts[a][2];
      const vx = pts[d][3]-pts[a][3], vy = pts[d][4]-pts[a][4], vz = pts[d][2]-pts[a][2];
      const nx = uy*vz - uz*vy, ny = uz*vx - ux*vz, nz = ux*vy - uy*vx;
      const lamb = Math.abs((-0.42*nx + 0.58*ny + 0.70*nz) / (Math.hypot(nx, ny, nz) + 1e-9));
      return [zm, a, b, c, d, fl, lamb];
    }}).sort((p, q) => p[0] - q[0]);
    for (const [zm, a, b, c, d, fl, lamb] of faces) {{
      const dt = (zm - zMin) / zSpan;
      const alpha = (0.05 + 0.14 * lamb) * (0.45 + 0.65 * dt);
      ctx.fillStyle = fl ? `rgba(27,77,137,${{alpha.toFixed(3)}})` : `rgba(196,132,24,${{alpha.toFixed(3)}})`;
      ctx.beginPath();
      ctx.moveTo(pts[a][0], pts[a][1]); ctx.lineTo(pts[b][0], pts[b][1]);
      ctx.lineTo(pts[c][0], pts[c][1]); ctx.lineTo(pts[d][0], pts[d][1]);
      ctx.closePath(); ctx.fill();
    }}

    // Depth-cued edges
    const edges = fr.edges.map((e, ei) => [0.5*(pts[e[0]][2]+pts[e[1]][2]), e[0], e[1], fr.edge_flat[ei]]).sort((a,b) => a[0] - b[0]);
    ctx.lineCap = "round";
    for (const [zm, u, v, fl] of edges) {{
      const dt = (zm - zMin) / zSpan;
      ctx.globalAlpha = fl ? (0.24 + 0.74 * dt) : (0.14 + 0.42 * dt);
      ctx.strokeStyle = fl ? "#1B4D89" : "#9E9585";
      ctx.lineWidth = fl ? (1.8 + 2.4 * dt) : (1.1 + 1.1 * dt);
      ctx.beginPath(); ctx.moveTo(pts[u][0], pts[u][1]); ctx.lineTo(pts[v][0], pts[v][1]); ctx.stroke();
    }}
    ctx.globalAlpha = 1;

    // Volumetric 3D shaded nodes
    const order = pts.map((_, i) => i).sort((a, b) => pts[a][2] - pts[b][2]);
    for (const u of order) {{
      const [px, py, pz] = pts[u];
      const dt = (pz - zMin) / zSpan;
      const r = 4.5 + 3.8 * dt;
      const isPos = fr.spin0[u] > 0;
      ctx.fillStyle = "#FAF7F0";
      ctx.beginPath(); ctx.arc(px, py, r + 1.6, 0, 7); ctx.fill();
      const grad = ctx.createRadialGradient(px - r*0.32, py - r*0.32, r*0.1, px, py, r);
      grad.addColorStop(0, isPos ? "#74A9DF" : "#EE8B79");
      grad.addColorStop(0.55, isPos ? "#1B4D89" : "#C83E2B");
      grad.addColorStop(1, isPos ? "#12345E" : "#8F291C");
      ctx.globalAlpha = 0.48 + 0.52 * dt;
      ctx.fillStyle = grad;
      ctx.beginPath(); ctx.arc(px, py, r, 0, 7); ctx.fill();
    }}
    ctx.globalAlpha = 1;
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
    print(f"Wrote volumetric EXP-048 interactive HTML ({OUT_HTML.stat().st_size:,} bytes) -> {OUT_HTML}")


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    render_gif(data)
    render_html(data)


if __name__ == "__main__":
    main()
