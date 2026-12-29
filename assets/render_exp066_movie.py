"""Render warm print-magazine (#FAF7F0) real-data 3D rotating GIF for EXP-066:
Dense noisy all-to-all continuous weights W_ij(0) ~ Uniform(0.4, 0.6) on K_48 (1,128 links)
self-wiring into a 2D plaquette sheet directly in continuous Phase 1, then polishing under
100% strictly-local radius-3 moves (Phase 2) while retaining >50% of Phase-1 edges (shown in
deep teal vs newly rewired local edges in ochre), side-by-side with the beta=0 ablation and
Hebbian-positive (J > 0) control.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "results" / "EXP-066" / "movie_data.json"
OUT_GIF = ROOT / "assets" / "exp066-all-to-all-phase1-to-2d.gif"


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
        ("af_plaq_local", "Primary: AF + P3 Plaquette (beta=45)", (15, 118, 110)),
        ("af_ablate_b0", "Ablation: beta=0 (EXP-060 P1)", (139, 133, 121)),
        ("hebb_pos_plaq", "Control: Hebbian J>0 + P3", (200, 62, 43)),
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
            f"EXP-066 All-to-All K_48 Continuous Plaquette Self-Wiring -> Strictly-Local Phase 2 | Stage {si + 1}/{n_stages}: {fr0['stage']}",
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
                meta = f"<d>={fr['mean_deg']:.2f} | sq={fr['squares']} | rms={fr['rms_kappa']:.3f} | ret={100*fr['retention']:.0f}%"
            draw.text((x0, 52), meta, fill=(75, 85, 99), font=font)

            norm_pos = _normalize_positions(fr["positions"])
            pts = [project(p, ang_y, ang_x, cx, cy, 88.0) for p in norm_pos]
            spins = fr["spin0"]
            eret = fr["edge_retained"]
            weights = fr["weights"]
            edges = fr["edges"]
            step_e = max(1, len(edges) // 320)
            edge_items = [
                (0.5 * (pts[edges[ei][0]][2] + pts[edges[ei][1]][2]), edges[ei][0], edges[ei][1], eret[ei], weights[ei])
                for ei in range(0, len(edges), step_e)
            ]
            edge_items.sort(key=lambda e: e[0])
            for _, u, v, is_ret, wv in edge_items:
                if fr["is_continuous"]:
                    col = (212, 206, 194) if wv < 0.65 else accent
                    width = 1
                else:
                    col = accent if is_ret else (201, 138, 30)
                    width = 2 if is_ret else 1
                draw.line([pts[u][0], pts[u][1], pts[v][0], pts[v][1]], fill=col, width=width)

            for u in sorted(range(len(pts)), key=lambda u: pts[u][2]):
                px, py, _ = pts[u]
                col = (27, 77, 137) if spins[u] > 0 else (200, 62, 43)
                draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=col, outline=(250, 247, 240))

        draw.text(
            (14, H_img - 20),
            "Dense K_48 W0~U(0.4,0.6) (ZERO coordinates, ZERO target-4): thick=retained Phase-1 edge, ochre=local Phase-2 polish (ZERO global moves).",
            fill=(75, 85, 99),
            font=font,
        )
        pil_frames.append(img.convert("P", palette=Image.ADAPTIVE, colors=64))

    durations = [130] * len(pil_frames)
    durations[0] = 850
    durations[-1] = 2000
    OUT_GIF.parent.mkdir(parents=True, exist_ok=True)
    pil_frames[0].save(OUT_GIF, save_all=True, append_images=pil_frames[1:], duration=durations, loop=0, optimize=True)
    print(f"Wrote EXP-066 GIF ({OUT_GIF.stat().st_size:,} bytes, {len(pil_frames)} frames) -> {OUT_GIF}")


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    render_gif(data)


if __name__ == "__main__":
    main()
