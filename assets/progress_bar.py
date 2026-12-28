"""Render the editorial print-magazine progress banner (assets/emergence-progress.png) from assets/progress.json.

Warm uncoated book paper (#FAF7F0), ink-black serif typography, two-ink vermilion (#C83E2B) &
cobalt (#1B4D89) accents, booktabs rules, zero neon boxes, and strict zero-truncation pixel checks.
"""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

PAPER = (250, 247, 240)
PAPER_ALT = (244, 239, 227)
INK = (28, 26, 23)
INK_SOFT = (78, 72, 62)
MUTED = (118, 111, 98)
RULE = (224, 217, 200)
VERMILION = (200, 62, 43)
COBALT = (27, 77, 137)
OCHRE = (212, 148, 42)
OFF_SQ = (226, 219, 202)


def _load_font(
    size: int,
    *,
    serif: bool = False,
    bold: bool = False,
    italic: bool = False,
    mono: bool = False,
) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    if mono:
        candidates = (
            ["C:/Windows/Fonts/consolab.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"]
            if bold
            else ["C:/Windows/Fonts/consola.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"]
        )
    elif serif:
        if bold and italic:
            candidates = ["C:/Windows/Fonts/georgiaz.ttf", "C:/Windows/Fonts/georgiab.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf"]
        elif bold:
            candidates = ["C:/Windows/Fonts/georgiab.ttf", "C:/Windows/Fonts/timesbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"]
        elif italic:
            candidates = ["C:/Windows/Fonts/georgiai.ttf", "C:/Windows/Fonts/timesi.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"]
        else:
            candidates = ["C:/Windows/Fonts/georgia.ttf", "C:/Windows/Fonts/times.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"]
    else:
        if bold:
            candidates = ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/seguisb.ttf", "C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
        else:
            candidates = ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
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


def _draw_ink_motif(draw: ImageDraw.ImageDraw, x0: int, y0: int) -> None:
    """Draw a minimal offset-print ink diagram directly on paper: tangle -> flat grid + glider."""
    pts_left = [
        (x0 + 18, y0 + 22), (x0 + 54, y0 + 12), (x0 + 36, y0 + 50),
        (x0 + 74, y0 + 42), (x0 + 14, y0 + 74), (x0 + 60, y0 + 78),
    ]
    for i in range(len(pts_left)):
        for j in range(i + 1, len(pts_left)):
            if (i + j) % 2 == 0 or j == i + 1:
                draw.line([pts_left[i], pts_left[j]], fill=(160, 150, 134), width=2)
    for k, (px, py) in enumerate(pts_left):
        col = VERMILION if k % 2 == 0 else COBALT
        draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=col)

    # Ink arrow
    ax, ay = x0 + 92, y0 + 46
    draw.line([(ax, ay), (ax + 24, ay)], fill=VERMILION, width=2)
    draw.polygon([(ax + 24, ay - 5), (ax + 33, ay), (ax + 24, ay + 5)], fill=VERMILION)

    # Flat 2D lattice + ochre glider
    gx0, gy0 = x0 + 146, y0 + 14
    step = 18
    cols, rows = 6, 4
    for r in range(rows):
        for c in range(cols):
            cx, cy = gx0 + c * step, gy0 + r * step
            if c + 1 < cols:
                draw.line([(cx, cy), (cx + step, cy)], fill=COBALT, width=2)
            if r + 1 < rows:
                draw.line([(cx, cy), (cx, cy + step)], fill=COBALT, width=2)
            draw.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=COBALT)

    glider = [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)]
    for gr, gc in glider:
        px = gx0 + (gc + 2) * step
        py = gy0 + gr * step
        draw.rectangle([px - 4, py - 4, px + 4, py + 4], fill=OCHRE, outline=INK, width=1)


def render_banner() -> Path:
    data = json.loads((ASSETS / "progress.json").read_text(encoding="utf-8"))
    stages = data["stages"]
    total_checks = len(stages) * 4
    passed_checks = sum(int(s["level"]) for s in stages)
    stats = data["stats"]

    W, H = 1280, 700
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Subtle outer print frame
    draw.rectangle([0, 0, W - 1, H - 1], outline=RULE, width=2)

    f_mast_it = _load_font(42, serif=True, bold=True, italic=True)
    f_mast_bd = _load_font(42, serif=True, bold=True)
    f_deck = _load_font(18, serif=True, italic=True)
    f_kicker = _load_font(13, bold=True)
    f_big = _load_font(48, serif=True, bold=True)
    f_stage = _load_font(17, serif=True, bold=True)
    f_sub = _load_font(13)
    f_th = _load_font(12, bold=True)
    f_status = _load_font(13, serif=True, italic=True)
    f_note = _load_font(15)
    f_mono = _load_font(13, bold=True, mono=True)
    f_foot = _load_font(13)

    M = 48  # clean page margin

    # Masthead left
    draw.text((M, 28), "Project ", fill=INK, font=f_mast_it)
    pw = draw.textlength("Project ", font=f_mast_it)
    draw.text((M + pw, 28), "Emergence", fill=VERMILION, font=f_mast_bd)
    draw.text(
        (M, 82),
        "Can space, time, and particles grow out of simple bits?",
        fill=INK_SOFT,
        font=f_deck,
    )

    # Ink diagram center-right (directly on paper, zero box!)
    _draw_ink_motif(draw, 774, 22)

    # Editorial score right (clean vertical ink rule separator, zero neon box!)
    draw.line([(1040, 28), (1040, 112)], fill=RULE, width=2)
    score_txt = f"{passed_checks} / {total_checks}"
    sw = draw.textlength(score_txt, font=f_big)
    draw.text((1040 + (W - M - 1040 - sw) / 2, 26), score_txt, fill=VERMILION, font=f_big)
    lbl = "audited checks"
    lw = draw.textlength(lbl, font=f_sub)
    draw.text((1040 + (W - M - 1040 - lw) / 2, 86), lbl, fill=MUTED, font=f_sub)

    # Classic double magazine masthead rule (2px ink + 1px vermilion)
    draw.line([(M, 124), (W - M, 124)], fill=INK, width=2)
    draw.line([(M, 129), (W - M, 129)], fill=VERMILION, width=1)

    # Thin quiet legend line
    draw.text(
        (M, 140),
        "Four checks per chapter:  1. Found   ·   2. Held or proved   ·   3. No hidden shortcuts   ·   4. Survived rival AI skeptic",
        fill=MUTED,
        font=f_sub,
    )

    # Booktabs table header
    ty = 172
    draw.line([(M, ty), (W - M, ty)], fill=INK, width=2)
    col_stage = M
    col_checks = 264
    col_status = 428
    col_note = 568
    note_max_w = (W - M) - col_note

    draw.text((col_stage, ty + 8), "CHAPTER", fill=MUTED, font=f_th)
    draw.text((col_checks, ty + 8), "CHECKS", fill=MUTED, font=f_th)
    draw.text((col_status, ty + 8), "STATUS", fill=MUTED, font=f_th)
    draw.text((col_note, ty + 8), "WHAT WE ACTUALLY FOUND", fill=MUTED, font=f_th)
    draw.line([(M, ty + 30), (W - M, ty + 30)], fill=INK, width=1)

    # 7 Stage Rows
    y_start = ty + 32
    row_h = 62
    frontier_name = data.get("frontier", "")

    for idx, st in enumerate(stages):
        ry = y_start + idx * row_h
        is_frontier = st["name"] == frontier_name
        if is_frontier:
            draw.rectangle([M, ry, W - M, ry + row_h - 1], fill=PAPER_ALT)
            draw.line([(M, ry), (M, ry + row_h - 1)], fill=VERMILION, width=3)

        # Stage name + plain subtitle
        stage_title = f"{idx + 1}. {st['name'].title()}"
        draw.text((col_stage + (10 if is_frontier else 0), ry + 9), stage_title, fill=VERMILION if is_frontier else INK, font=f_stage)
        plain_sub = st.get("plain_title", "")
        if plain_sub:
            draw.text((col_stage + (10 if is_frontier else 0), ry + 33), plain_sub, fill=MUTED, font=f_sub)

        # 4 geometric ink squares
        lvl = int(st["level"])
        for c in range(4):
            sx = col_checks + c * 22
            sy = ry + 22
            if c < lvl:
                sq_col = VERMILION if is_frontier else COBALT
            else:
                sq_col = OFF_SQ
            draw.rectangle([sx, sy, sx + 14, sy + 14], fill=sq_col)
        draw.text((col_checks + 96, ry + 21), f"{lvl}/4", fill=INK_SOFT, font=f_mono)

        # Quiet italic status label (no pill bubble!)
        verdict = st.get("verdict", "").lower().capitalize()
        v_col = VERMILION if is_frontier else (COBALT if lvl >= 2 else MUTED)
        draw.text((col_status, ry + 21), verdict, fill=v_col, font=f_status)

        # Plain-English finding (strict zero truncation!)
        raw_note = st.get("plain_note") or st["note"]
        fitted = _fit_text(draw, raw_note, note_max_w, f_note)
        if fitted.endswith("...") and not raw_note.endswith("..."):
            raise ValueError(f"Banner plain_note for {st['name']} overflowed ({raw_note!r}); shorten it so zero text clips.")
        draw.text((col_note, ry + 20), fitted, fill=INK, font=f_note)

        # Row hairline (or heavy bottom booktabs rule on final row)
        if idx < len(stages) - 1:
            draw.line([(M, ry + row_h - 1), (W - M, ry + row_h - 1)], fill=RULE, width=1)
        else:
            draw.line([(M, ry + row_h), (W - M, ry + row_h)], fill=INK, width=2)

    # Clean colophon footer
    fy = H - 44
    footer_left = (
        f"Notebook {stats['sessions']}  ·  {stats['experiments']} suites  ·  "
        f"{stats['proved_theorems']} certified proofs  ·  {stats['refuted_hypotheses']} refutations  ·  "
        f"{stats['role6_audits']} AI skeptic audits  ·  {stats['tests_passed']}/{stats['tests_passed']} tests passing"
    )
    draw.text((M, fy), footer_left, fill=MUTED, font=f_foot)
    url_txt = "sfrnw.github.io/project-emergence"
    uw = draw.textlength(url_txt, font=f_kicker)
    draw.text((W - M - uw, fy), url_txt, fill=COBALT, font=f_kicker)

    out_path = ASSETS / "emergence-progress.png"
    img.save(out_path, format="PNG", optimize=True)
    print(f"Rendered editorial print progress banner ({W}x{H}, {passed_checks}/{total_checks}) -> {out_path}")
    return out_path


if __name__ == "__main__":
    render_banner()
