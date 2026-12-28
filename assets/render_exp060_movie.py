"""Render warm print-magazine (#FAF7F0) real-data 3D rotating GIF for EXP-060:
Dense noisy all-to-all continuous weights W_ij(0) ~ Uniform(0.4, 0.6) on K_48 (1,128 links)
self-pruning to exact binary {0, 1} and self-wiring into a flat 2D spatial manifold under
AF information-cost + Ricci flatness, side-by-side with paired Hebbian-positive controls.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "results" / "EXP-060" / "movie_data.json"
OUT_GIF = ROOT / "assets" / "exp060-all-to-all-self-wiring.gif"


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
    W_img, H_img = 900, 440
    font = ImageFont.load_default()
    panels = [
        ("af_info_ricci", "Primary: AF Info-Cost + Ricci (J = -98)", (15, 118, 110)),
        ("hebb_pos_ricci", "Control 1: Hebbian + Ricci (J = +98)", (200, 62, 43)),
        ("hebb_pos_pure", "Control 2: Pure Hebbian (gamma = 0)", (139, 133, 121)),
    ]
    n_stages = max(len(data["arms"][p[0]]["frames"]) for p in panels)
    sub_steps = 5
    pil_frames: list[Image.Image] = []

    for fi in range(n_stages * sub_steps):
        si = fi // sub_steps
        ang_y = 0.35 + 2.0 * math.pi * (fi / float(n_stages * sub_steps))
        ang_x = 0.28
        img = Image.new("RGB", (W_img, H_img), (250, 247, 240))
        draw = ImageDraw.Draw(img)

        fr0 = data["arms"][panels[0][0]]["frames"][min(si, len(data["arms"][panels[0][0]]["frames"]) - 1)]
        draw.text(
            (14, 10),
            f"EXP-060 Dense All-to-All K_48 Self-Wiring (W0 ~ U(0.4, 0.6)) | Stage {si + 1}/{n_stages}: {fr0['stage']}",
            fill=(26, 29, 36),
            font=font,
        )
        draw.line([(300, 34), (300, H_img - 28)], fill=(214, 208, 196), width=1)
        draw.line([(600, 34), (600, H_img - 28)], fill=(214, 208, 196), width=1)

        for idx, (arm_key, title, accent) in enumerate(panels):
            fr_list = data["arms"][arm_key]["frames"]
            fr = fr_list[min(si, len(fr_list) - 1)]
            x0 = 14 + idx * 300
            cx = 150 + idx * 300
            cy = 236
            draw.text((x0, 36), title, fill=accent, font=font)
            if fr["is_continuous"]:
                meta = f"W in [0,1] | <d>={fr['mean_deg']:.1f} | nb={fr['max_nonbin']:.2f} | E={len(fr['edges'])}"
            else:
                meta = f"<d>={fr['mean_deg']:.2f} | flat={100*fr['frac_flat']:.0f}% | sq={fr['squares']} | rms={fr['rms_kappa']:.3f}"
            draw.text((x0, 52), meta, fill=(75, 85, 99), font=font)

            norm_pos = _normalize_positions(fr["positions"])
            pts = [project(p, ang_y, ang_x, cx, cy, 88.0) for p in norm_pos]
            spins = fr["spin0"]
            eflat = fr["edge_flat"]
            weights = fr["weights"]

            # Subsample visually if dense all-to-all (>350 edges) for clean warm-paper readability
            edges = fr["edges"]
            step_e = max(1, len(edges) // 320)
            edge_items = [
                (0.5 * (pts[edges[ei][0]][2] + pts[edges[ei][1]][2]), edges[ei][0], edges[ei][1], eflat[ei], weights[ei])
                for ei in range(0, len(edges), step_e)
            ]
            edge_items.sort(key=lambda e: e[0])
            for _, u, v, is_fl, wv in edge_items:
                if fr["is_continuous"]:
                    col = (212, 206, 194) if wv < 0.65 else accent
                    width = 1
                else:
                    col = accent if is_fl else (196, 190, 180)
                    width = 2 if is_fl else 1
                draw.line([pts[u][0], pts[u][1], pts[v][0], pts[v][1]], fill=col, width=width)

            for u in sorted(range(len(pts)), key=lambda u: pts[u][2]):
                px, py, _ = pts[u]
                col = (27, 77, 137) if spins[u] > 0 else (200, 62, 43)
                draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=col, outline=(250, 247, 240))

        draw.text(
            (14, H_img - 20),
            "Paired dense K_48 start (1,128 active links, ZERO coordinates, ZERO target-4): AF info-cost + Ricci forms flat 2D space; Hebbian stays non-bipartite.",
            fill=(75, 85, 99),
            font=font,
        )
        pil_frames.append(img.convert("P", palette=Image.ADAPTIVE, colors=64))

    durations = [125] * len(pil_frames)
    durations[0] = 850
    durations[-1] = 2000
    OUT_GIF.parent.mkdir(parents=True, exist_ok=True)
    pil_frames[0].save(OUT_GIF, save_all=True, append_images=pil_frames[1:], duration=durations, loop=0, optimize=True)
    print(f"Wrote EXP-060 GIF ({OUT_GIF.stat().st_size:,} bytes, {len(pil_frames)} frames) -> {OUT_GIF}")


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    render_gif(data)


if __name__ == "__main__":
    main()
