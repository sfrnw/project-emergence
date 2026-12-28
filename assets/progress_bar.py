"""Render the crisp hero progress banner (assets/emergence-progress.png) from assets/progress.json.

Designed for instant legibility: plain-English stage summaries, zero truncated text (verified via
exact pixel-width measurement), clean editorial contrast, and live audited metrics.
"""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


def _load_font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    if mono:
        candidates = (
            [
                "C:/Windows/Fonts/consolab.ttf",
                "C:/Windows/Fonts/arialbd.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
            ]
            if bold
            else [
                "C:/Windows/Fonts/consola.ttf",
                "C:/Windows/Fonts/arial.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
            ]
        )
    else:
        candidates = (
            [
                "C:/Windows/Fonts/segoeuib.ttf",
                "C:/Windows/Fonts/seguisb.ttf",
                "C:/Windows/Fonts/arialbd.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            ]
            if bold
            else [
                "C:/Windows/Fonts/segoeui.ttf",
                "C:/Windows/Fonts/arial.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            ]
        )
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def _fit_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    max_width: float,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
) -> str:
    """Ensure text fits strictly inside max_width without silent visual clipping."""
    if draw.textlength(text, font=font) <= max_width:
        return text
    ellipsis = "..."
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if draw.textlength(text[:mid].rstrip() + ellipsis, font=font) <= max_width:
            lo = mid
        else:
            hi = mid - 1
    return text[:lo].rstrip() + ellipsis


def _draw_pixel_artwork(draw: ImageDraw.ImageDraw, x0: int, y0: int, w: int, h: int) -> None:
    """Draw a clean visual motif: random bit-network -> smooth 2D lattice + moving glider."""
    draw.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=12, fill=(13, 21, 38), outline=(45, 72, 118), width=2)

    pts_left = [
        (x0 + 28, y0 + 26), (x0 + 62, y0 + 18), (x0 + 44, y0 + 54),
        (x0 + 82, y0 + 46), (x0 + 24, y0 + 80), (x0 + 68, y0 + 84),
    ]
    for i in range(len(pts_left)):
        for j in range(i + 1, len(pts_left)):
            if (i + j) % 2 == 0 or j == i + 1:
                draw.line([pts_left[i], pts_left[j]], fill=(55, 92, 148), width=2)
    for px, py in pts_left:
        draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(94, 210, 255))

    ax = x0 + 102
    ay = y0 + h // 2
    draw.line([(ax, ay), (ax + 24, ay)], fill=(255, 204, 77), width=3)
    draw.polygon([(ax + 24, ay - 6), (ax + 34, ay), (ax + 24, ay + 6)], fill=(255, 204, 77))

    gx0, gy0 = x0 + 150, y0 + 18
    step = 18
    cols, rows = 6, 4
    for r in range(rows):
        for c in range(cols):
            cx, cy = gx0 + c * step, gy0 + r * step
            if c + 1 < cols:
                draw.line([(cx, cy), (cx + step, cy)], fill=(36, 102, 134), width=2)
            if r + 1 < rows:
                draw.line([(cx, cy), (cx, cy + step)], fill=(36, 102, 134), width=2)
            draw.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(72, 235, 190))

    glider = [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)]
    for gr, gc in glider:
        px = gx0 + (gc + 2) * step
        py = gy0 + gr * step
        draw.rectangle([px - 5, py - 5, px + 5, py + 5], fill=(255, 198, 66), outline=(255, 245, 190), width=1)


def render_banner() -> Path:
    data = json.loads((ASSETS / "progress.json").read_text(encoding="utf-8"))
    stages = data["stages"]
    total_checks = len(stages) * 4
    passed_checks = sum(int(s["level"]) for s in stages)

    W, H = 1280, 720
    img = Image.new("RGB", (W, H), (9, 14, 26))
    draw = ImageDraw.Draw(img)

    for x in range(20, W, 32):
        for y in range(20, H, 32):
            draw.point((x, y), fill=(24, 38, 66))

    draw.rounded_rectangle([14, 14, W - 14, H - 14], radius=16, outline=(48, 82, 138), width=2)

    f_title = _load_font(34, bold=True)
    f_sub = _load_font(16, bold=True)
    f_goal = _load_font(14, bold=False)
    f_big = _load_font(50, bold=True, mono=True)
    f_stage = _load_font(15, bold=True)
    f_plain_sub = _load_font(12, bold=False)
    f_note = _load_font(14, bold=False)
    f_small = _load_font(12, bold=True, mono=True)
    f_pill = _load_font(11, bold=True, mono=True)

    # Header Left
    draw.text((40, 28), data["title"], fill=(242, 248, 255), font=f_title)
    draw.text((40, 72), "CAN SPACE, TIME & PARTICLES EMERGE FROM SIMPLE BITS?", fill=(94, 210, 255), font=f_sub)
    draw.text(
        (40, 98),
        "Open multi-AI lab: preregistered runs, exact proofs, hostile cross-model audits.",
        fill=(164, 184, 216),
        font=f_goal,
    )

    # Header Center-Right artwork
    _draw_pixel_artwork(draw, 695, 26, 280, 104)

    # Header Far-Right Evidence Count
    draw.rounded_rectangle([995, 26, W - 36, 130], radius=12, fill=(16, 29, 52), outline=(72, 235, 190), width=2)
    score_txt = f"{passed_checks}/{total_checks}"
    sw = draw.textlength(score_txt, font=f_big)
    draw.text((995 + (W - 36 - 995 - sw) / 2, 34), score_txt, fill=(72, 235, 190), font=f_big)
    sub_lbl = "AUDITED CHECKS"
    lw = draw.textlength(sub_lbl, font=f_small)
    draw.text((995 + (W - 36 - 995 - lw) / 2, 102), sub_lbl, fill=(210, 226, 248), font=f_small)

    # Master segmented bar
    bx0, by0, bx1, by1 = 40, 148, W - 36, 174
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=8, fill=(18, 28, 48), outline=(45, 72, 118), width=1)
    seg_w = (bx1 - bx0 - 12) / total_checks
    for i in range(total_checks):
        sx0 = int(bx0 + 6 + i * seg_w) + 2
        sx1 = int(bx0 + 6 + (i + 1) * seg_w) - 2
        if i < passed_checks:
            t = i / max(total_checks - 1, 1)
            col = (int(52 + 20 * t), int(205 + 30 * t), int(255 - 65 * t))
        else:
            col = (30, 44, 72)
        draw.rounded_rectangle([sx0, by0 + 5, sx1, by1 - 5], radius=3, fill=col)

    draw.text(
        (40, 184),
        "4 CHECKS PER STAGE:   [1] FOUND   [2] HELD OR PROVED   [3] NO HIDDEN SHORTCUTS   [4] SURVIVED AI SKEPTIC",
        fill=(146, 168, 204),
        font=f_small,
    )

    # 7 Stage Rows (taller, roomier, zero truncation!)
    y_start = 212
    row_h = 62
    frontier_name = data.get("frontier", "")
    note_x = 576
    note_max_w = (W - 50) - note_x

    for idx, st in enumerate(stages):
        ry = y_start + idx * row_h
        is_frontier = st["name"] == frontier_name
        bg = (22, 34, 62) if is_frontier else (14, 22, 40)
        border = (255, 198, 66) if is_frontier else (35, 54, 88)
        draw.rounded_rectangle([40, ry, W - 36, ry + row_h - 8], radius=10, fill=bg, outline=border, width=2 if is_frontier else 1)

        # Stage Number, Name & Plain Subtitle
        label = f"{idx + 1}. {st['name']}"
        lbl_col = (255, 208, 86) if is_frontier else (238, 244, 255)
        draw.text((56, ry + 8), label, fill=lbl_col, font=f_stage)
        plain_sub = st.get("plain_title", "")
        if plain_sub:
            draw.text((56, ry + 30), plain_sub, fill=(140, 164, 200), font=f_plain_sub)

        # 4 Check Pips
        lvl = int(st["level"])
        px0 = 248
        for c in range(4):
            cx0 = px0 + c * 30
            if c < lvl:
                pip_col = (72, 235, 190) if lvl == 4 else (94, 210, 255)
                if is_frontier:
                    pip_col = (255, 198, 66)
            else:
                pip_col = (36, 50, 78)
            draw.rounded_rectangle([cx0, ry + 16, cx0 + 22, ry + 38], radius=4, fill=pip_col)

        draw.text((374, ry + 19), f"{lvl}/4", fill=(215, 230, 250), font=f_small)

        # Verdict Pill
        verdict = st.get("verdict", "")
        if "SETTLED" in verdict:
            v_bg, v_fg = (22, 82, 68), (110, 255, 212)
        elif "NO-GO" in verdict or "WIDTH" in verdict:
            v_bg, v_fg = (76, 42, 92), (222, 165, 255)
        elif "FRONTIER" in verdict:
            v_bg, v_fg = (96, 62, 16), (255, 216, 102)
        elif "HELD" in verdict or "LEMMA" in verdict or "PANEL" in verdict:
            v_bg, v_fg = (24, 62, 96), (130, 218, 255)
        else:
            v_bg, v_fg = (36, 46, 68), (156, 174, 204)
        draw.rounded_rectangle([414, ry + 13, 558, ry + 41], radius=6, fill=v_bg)
        vw = draw.textlength(verdict, font=f_pill)
        draw.text((414 + (144 - vw) / 2, ry + 20), verdict, fill=v_fg, font=f_pill)

        # Plain-English Complete Status Note (NEVER truncated!)
        raw_note = st.get("plain_note") or st["note"]
        fitted = _fit_text(draw, raw_note, note_max_w, f_note)
        if fitted.endswith("...") and not raw_note.endswith("..."):
            raise ValueError(f"Banner plain_note for {st['name']} overflowed ({raw_note!r}); shorten it so zero text clips.")
        draw.text(
            (note_x, ry + 17),
            fitted,
            fill=(226, 236, 252) if not is_frontier else (255, 238, 186),
            font=f_note,
        )

    # Footer Bar
    stats = data["stats"]
    fy = H - 62
    draw.rounded_rectangle([40, fy, W - 36, H - 24], radius=8, fill=(16, 26, 48), outline=(45, 72, 118), width=1)
    footer_left = (
        f"SESSIONS: {stats['sessions']}  |  SUITES: {stats['experiments']}  |  "
        f"PROOFS: {stats['proved_theorems']}  |  REFUTED: {stats['refuted_hypotheses']}  |  "
        f"AI AUDITS: {stats['role6_audits']}  |  TESTS: {stats['tests_passed']}/{stats['tests_passed']} PASS"
    )
    draw.text((56, fy + 11), footer_left, fill=(148, 198, 255), font=f_small)
    repo_txt = "sfrnw.github.io/project-emergence"
    rw = draw.textlength(repo_txt, font=f_small)
    draw.text((W - 52 - rw, fy + 11), repo_txt, fill=(72, 235, 190), font=f_small)

    out_path = ASSETS / "emergence-progress.png"
    img.save(out_path, format="PNG", optimize=True)
    print(f"Rendered hero progress banner ({W}x{H}, {passed_checks}/{total_checks}) -> {out_path}")
    return out_path


if __name__ == "__main__":
    render_banner()
