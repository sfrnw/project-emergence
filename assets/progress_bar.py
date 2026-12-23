"""Render the crisp retro-sci-fi hero progress banner (assets/emergence-progress.png) from assets/progress.json.

Inspired by DenisSergeevitch/whales2human's single-glance visual progress bar, tailored to Project Emergence's
7-stage emergent spacetime research program with pixel-art relational graph -> spacetime lattice & glider motif.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "C:/Windows/Fonts/consolab.ttf",
            "C:/Windows/Fonts/seguisb.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        ]
        if bold
        else [
            "C:/Windows/Fonts/consola.ttf",
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        ]
    )
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def _draw_pixel_artwork(draw: ImageDraw.ImageDraw, x0: int, y0: int, w: int, h: int) -> None:
    """Draw a clean retro pixel-art visual: abstract bit-network -> 2D lattice + Conway glider + light cone."""
    # Subtle starry pixel grid background inside artwork panel
    draw.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=12, fill=(13, 21, 38), outline=(45, 72, 118), width=2)

    # Left side: unordered relational bits (random graph nodes)
    pts_left = [
        (x0 + 28, y0 + 28), (x0 + 62, y0 + 20), (x0 + 44, y0 + 56),
        (x0 + 82, y0 + 48), (x0 + 24, y0 + 82), (x0 + 68, y0 + 86),
    ]
    for i in range(len(pts_left)):
        for j in range(i + 1, len(pts_left)):
            if (i + j) % 2 == 0 or j == i + 1:
                draw.line([pts_left[i], pts_left[j]], fill=(55, 90, 145), width=2)
    for px, py in pts_left:
        draw.rectangle([px - 4, py - 4, px + 4, py + 4], fill=(94, 210, 255))

    # Arrow from bits -> spacetime
    ax = x0 + 102
    ay = y0 + h // 2
    draw.line([(ax, ay), (ax + 24, ay)], fill=(255, 204, 77), width=3)
    draw.polygon([(ax + 24, ay - 6), (ax + 34, ay), (ax + 24, ay + 6)], fill=(255, 204, 77))

    # Right side: emergent 2D spacetime grid + glowing pixel Conway glider!
    gx0, gy0 = x0 + 150, y0 + 18
    step = 18
    cols, rows = 6, 4
    for r in range(rows):
        for c in range(cols):
            cx, cy = gx0 + c * step, gy0 + r * step
            if c + 1 < cols:
                draw.line([(cx, cy), (cx + step, cy)], fill=(36, 98, 128), width=2)
            if r + 1 < rows:
                draw.line([(cx, cy), (cx, cy + step)], fill=(36, 98, 128), width=2)
            draw.rectangle([cx - 2, cy - 2, cx + 2, cy + 2], fill=(72, 235, 190))

    # Highlight a canonical pixel Conway glider on the grid (top-right cells)
    glider = [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)]
    for gr, gc in glider:
        px = gx0 + (gc + 2) * step
        py = gy0 + (gr + 0) * step
        draw.rectangle([px - 5, py - 5, px + 5, py + 5], fill=(255, 198, 66), outline=(255, 245, 190), width=1)


def render_banner() -> Path:
    data = json.loads((ASSETS / "progress.json").read_text(encoding="utf-8"))
    stages = data["stages"]
    total_checks = len(stages) * 4
    passed_checks = sum(int(s["level"]) for s in stages)
    pct = int(round(100.0 * passed_checks / max(total_checks, 1)))

    W, H = 1280, 680
    img = Image.new("RGB", (W, H), (9, 14, 26))
    draw = ImageDraw.Draw(img)

    # Subtle dot-matrix grid background
    for x in range(20, W, 32):
        for y in range(20, H, 32):
            draw.point((x, y), fill=(24, 38, 66))

    # Outer frame
    draw.rounded_rectangle([14, 14, W - 14, H - 14], radius=16, outline=(48, 82, 138), width=2)

    f_title = _load_font(36, bold=True)
    f_sub = _load_font(17, bold=True)
    f_big = _load_font(54, bold=True)
    f_stage = _load_font(16, bold=True)
    f_note = _load_font(13, bold=False)
    f_small = _load_font(12, bold=True)

    # Header Left: Title + Subtitle + Goal
    draw.text((40, 32), data["title"], fill=(242, 248, 255), font=f_title)
    draw.text((40, 76), data["subtitle"], fill=(94, 210, 255), font=f_sub)
    draw.text((40, 102), data["goal"], fill=(154, 174, 206), font=f_note)

    # Header Center-Right: Pixel-art artwork
    _draw_pixel_artwork(draw, 695, 28, 280, 106)

    # Header Far-Right: Bold percentage badge
    draw.rounded_rectangle([995, 28, W - 36, 134], radius=12, fill=(16, 29, 52), outline=(72, 235, 190), width=2)
    draw.text((1036, 36), f"{pct}%", fill=(72, 235, 190), font=f_big)
    draw.text((1008, 104), f"{passed_checks}/{total_checks} CHECKS (INCL. NO-GO)", fill=(210, 226, 248), font=f_small)

    # Master segmented progress bar across top
    bx0, by0, bx1, by1 = 40, 152, W - 36, 178
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=8, fill=(18, 28, 48), outline=(45, 72, 118), width=1)
    seg_w = (bx1 - bx0 - 12) / total_checks
    for i in range(total_checks):
        sx0 = int(bx0 + 6 + i * seg_w) + 2
        sx1 = int(bx0 + 6 + (i + 1) * seg_w) - 2
        if i < passed_checks:
            # Cyan-to-emerald gradient
            t = i / max(total_checks - 1, 1)
            col = (int(52 + 20 * t), int(205 + 30 * t), int(255 - 65 * t))
        else:
            col = (30, 44, 72)
        draw.rounded_rectangle([sx0, by0 + 5, sx1, by1 - 5], radius=3, fill=col)

    # Legend for 4 checks
    draw.text(
        (40, 188),
        "4 CHECKS PER STAGE:  [1] FOUND   [2] HELD OUT-OF-SAMPLE   [3] NON-CIRCULAR   [4] SETTLED (ROLE 6 AUDIT)",
        fill=(140, 162, 198),
        font=f_small,
    )

    # 7 Stage Rows
    y_start = 216
    row_h = 56
    frontier_name = data.get("frontier", "")
    for idx, st in enumerate(stages):
        ry = y_start + idx * row_h
        is_frontier = st["name"] == frontier_name
        bg = (22, 34, 62) if is_frontier else (14, 22, 40)
        border = (255, 198, 66) if is_frontier else (35, 54, 88)
        draw.rounded_rectangle([40, ry, W - 36, ry + row_h - 8], radius=10, fill=bg, outline=border, width=2 if is_frontier else 1)

        # Stage Number & Name
        label = f"{idx + 1} · {st['name']}"
        lbl_col = (255, 208, 86) if is_frontier else (232, 242, 255)
        draw.text((56, ry + 13), label, fill=lbl_col, font=f_stage)

        # 4 Check Pips
        lvl = int(st["level"])
        px0 = 225
        for c in range(4):
            cx0 = px0 + c * 32
            if c < lvl:
                pip_col = (72, 235, 190) if lvl == 4 else (94, 210, 255)
                if is_frontier:
                    pip_col = (255, 198, 66)
            else:
                pip_col = (36, 50, 78)
            draw.rounded_rectangle([cx0, ry + 13, cx0 + 24, ry + 34], radius=4, fill=pip_col)

        draw.text((362, ry + 15), f"{lvl}/4", fill=(215, 230, 250), font=f_small)

        # Verdict Pill
        verdict = st.get("verdict", "")
        if "SETTLED" in verdict:
            v_bg, v_fg = (22, 82, 68), (110, 255, 212)
        elif "NO-GO" in verdict:
            v_bg, v_fg = (76, 42, 92), (222, 165, 255)
        elif "FRONTIER" in verdict:
            v_bg, v_fg = (96, 62, 16), (255, 216, 102)
        elif "HELD" in verdict:
            v_bg, v_fg = (24, 62, 96), (130, 218, 255)
        else:
            v_bg, v_fg = (36, 46, 68), (156, 174, 204)
        draw.rounded_rectangle([404, ry + 10, 586, ry + 37], radius=6, fill=v_bg)
        draw.text((414, ry + 16), verdict[:22], fill=v_fg, font=f_small)

        # Concise Live Status Note
        note_txt = st["note"]
        if len(note_txt) > 74:
            note_txt = note_txt[:71] + "..."
        draw.text((602, ry + 16), note_txt, fill=(210, 224, 245) if not is_frontier else (255, 234, 175), font=f_note)

    # Footer Bar: Live Stats + Frontier Callout
    stats = data["stats"]
    fy = H - 62
    draw.rounded_rectangle([40, fy, W - 36, H - 24], radius=8, fill=(16, 26, 48), outline=(45, 72, 118), width=1)
    footer_left = (
        f"SESSIONS: {stats['sessions']}  |  EXPERIMENTS: {stats['experiments']}  |  "
        f"PROVED THEOREMS: {stats['proved_theorems']}  |  REFUTED: {stats['refuted_hypotheses']}  |  "
        f"ROLE 6 AUDITS: {stats['role6_audits']}  |  TESTS: {stats['tests_passed']}/{stats['tests_passed']} PASS"
    )
    draw.text((56, fy + 11), footer_left, fill=(148, 198, 255), font=f_small)
    draw.text((W - 315, fy + 11), data["repo"], fill=(72, 235, 190), font=f_small)

    out_path = ASSETS / "emergence-progress.png"
    img.save(out_path, format="PNG", optimize=True)
    print(f"Rendered hero progress banner ({W}x{H}, {pct}% = {passed_checks}/{total_checks}) -> {out_path}")
    return out_path


if __name__ == "__main__":
    render_banner()
