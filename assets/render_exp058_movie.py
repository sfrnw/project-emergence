"""Render warm print-magazine (#FAF7F0) real-data 4-panel N=64 animated GIF for EXP-058:
  Side-by-side real trajectories on:
    1. Self-Grown Orientable Torus (N=64)
    2. Self-Grown Axial Klein Bottle (N=64)
    3. Self-Grown Diagonal Klein Bottle (N=64)
    4. Paired Shuffled Bip-RRG4 Control (N=64, 100%-active R-PG & CF-Q2R)
  Each panel simultaneously displays:
    - The CF-Q2R Lieb-Robinson causal wave (vermilion damaged sites spreading inside
      the 2D lightcone vs small-world flooding the random web), AND
    - A real 2-particle parallel plaquette soliton (two bright gold/teal particles
      connected by a bold gold bond maintaining exact d_G = 1 across the emergent
      surfaces vs shattering to d_G > 1 on the random web).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "results" / "EXP-058" / "wave_movie_data.json"
OUT_GIF = ROOT / "assets" / "exp058-unified-reality-wave.gif"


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


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    panels_cfg = [
        ("torus_N64", (27, 77, 137)),
        ("axial_N64", (161, 98, 7)),
        ("diag_N64", (15, 118, 110)),
        ("ctrl_N64", (180, 62, 43)),
    ]

    W_img, H_img = 880, 580
    font = ImageFont.load_default()
    n_ticks = 13
    sub_steps = 4
    pil_frames: list[Image.Image] = []

    for fi in range(n_ticks * sub_steps):
        ti = fi // sub_steps
        ang_y = 0.35 + 2.0 * math.pi * (fi / float(n_ticks * sub_steps))
        ang_x = 0.28
        img = Image.new("RGB", (W_img, H_img), (250, 247, 240))
        draw = ImageDraw.Draw(img)

        draw.text(
            (16, 10),
            f"EXP-058 Coordinate-Free Reversible Reality (N=64 Real Trajectories) | Step t = {ti:02d} / 12",
            fill=(26, 29, 36),
            font=font,
        )
        draw.line([(440, 32), (440, H_img - 28)], fill=(214, 208, 196), width=1)
        draw.line([(12, 294), (W_img - 12, 294)], fill=(214, 208, 196), width=1)

        for idx, (pkey, accent) in enumerate(panels_cfg):
            pdat = data["panels"][pkey]
            qfr = pdat["q2r_frames"][ti]
            sfr = pdat["sol_frames"][ti]
            col_i = idx % 2
            row_i = idx // 2
            x0 = 18 + col_i * 440
            y0 = 36 + row_i * 262
            cx = 220 + col_i * 440
            cy = 180 + row_i * 262

            draw.text((x0, y0), pdat["label"], fill=accent, font=font)
            sol_status = f"2p soliton d_G={sfr['dist']}" + (" (LOCKED)" if sfr["dist"] == 1 else " (SHATTERED)")
            draw.text(
                (x0, y0 + 14),
                f"CF-Q2R wave: {qfr['mass']:2d}/64 ({100.0 * qfr['mass'] / 64.0:4.1f}%) | {sol_status}",
                fill=(75, 85, 99),
                font=font,
            )

            pts = [project(pt, ang_y, ang_x, cx, cy, 80.0) for pt in pdat["positions"]]
            diff = qfr["diff"]
            su, sv = int(sfr["u"]), int(sfr["v"])
            src = int(pdat["src"])

            # Draw graph edges sorted back-to-front
            e_items = [(0.5 * (pts[u][2] + pts[v][2]), u, v) for u, v in pdat["edges"]]
            e_items.sort(key=lambda e: e[0])
            for _, u, v in e_items:
                both_dmg = (diff[u] == 1 and diff[v] == 1)
                col_e = (224, 130, 112) if both_dmg else (208, 202, 192)
                draw.line([pts[u][0], pts[u][1], pts[v][0], pts[v][1]], fill=col_e, width=2 if both_dmg else 1)

            # Highlight coherent 2-particle soliton bond (gold if locked d=1, dashed/red if shattered)
            bond_col = (217, 119, 6) if sfr["dist"] == 1 else (185, 28, 28)
            draw.line([pts[su][0], pts[su][1], pts[sv][0], pts[sv][1]], fill=bond_col, width=3)

            # Draw vertices sorted back-to-front
            for u in sorted(range(len(pts)), key=lambda k: pts[k][2]):
                px, py, _ = pts[u]
                if u == su or u == sv:
                    r = 6.0
                    fill_c = (245, 158, 11) if sfr["dist"] == 1 else (185, 28, 28)
                    draw.ellipse([px - r, py - r, px + r, py + r], fill=fill_c, outline=(26, 29, 36), width=2)
                elif u == src:
                    r = 5.0
                    draw.ellipse([px - r, py - r, px + r, py + r], fill=(27, 77, 137), outline=(250, 247, 240), width=1)
                elif diff[u] == 1:
                    r = 4.2
                    draw.ellipse([px - r, py - r, px + r, py + r], fill=(200, 62, 43), outline=(250, 247, 240))
                else:
                    r = 2.6
                    draw.ellipse([px - r, py - r, px + r, py + r], fill=(148, 154, 164), outline=(250, 247, 240))

        draw.text(
            (16, H_img - 20),
            "Red = CF-Q2R Lieb-Robinson causal damage cone | Gold pair = ISPG 2-particle parallel soliton (locked d=1 on all 3 surfaces vs shattered on ctrl)",
            fill=(75, 85, 99),
            font=font,
        )
        pil_frames.append(img.convert("P", palette=Image.ADAPTIVE, colors=64))

    durations = [110] * len(pil_frames)
    durations[0] = 700
    durations[-1] = 1600
    OUT_GIF.parent.mkdir(parents=True, exist_ok=True)
    pil_frames[0].save(OUT_GIF, save_all=True, append_images=pil_frames[1:], duration=durations, loop=0, optimize=True)
    print(f"Wrote EXP-058 real-data GIF ({OUT_GIF.stat().st_size:,} bytes, {len(pil_frames)} frames) -> {OUT_GIF}")


if __name__ == "__main__":
    main()
