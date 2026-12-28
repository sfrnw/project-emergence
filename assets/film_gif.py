"""Join the frames stored by film_dashboard.mjs into a looping GIF with editorial print captions.

Usage: python assets/film_gif.py <frame folder> <output.gif>
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

folder, target = Path(sys.argv[1]), sys.argv[2]
SIZE = (640, 480)


def font(size, serif_bold=False):
    candidates = (
        ("C:/Windows/Fonts/georgiab.ttf", "georgiab.ttf", "DejaVuSerif-Bold.ttf")
        if serif_bold
        else ("C:/Windows/Fonts/segoeui.ttf", "segoeui.ttf", "DejaVuSans.ttf")
    )
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


big, small, frames = font(24, serif_bold=True), font(14), []
for path in sorted(folder.glob("f*.png")):
    title, stats = path.with_suffix(".txt").read_text(encoding="utf-8").split("\n")[:2]
    net = Image.open(path).convert("RGBA")
    net.thumbnail((SIZE[0], SIZE[1] - 78))
    page = Image.new("RGBA", SIZE, "#FAF7F0")
    page.alpha_composite(net, ((SIZE[0] - net.width) // 2, 74))
    pen = ImageDraw.Draw(page)
    pen.rectangle([0, 0, SIZE[0] - 1, SIZE[1] - 1], outline="#DCD4C2", width=1)
    pen.line([(20, 68), (SIZE[0] - 20, 68)], fill="#1C1A17", width=1)
    pen.line([(20, 71), (SIZE[0] - 20, 71)], fill="#C83E2B", width=1)
    pen.text((22, 12), title, font=big, fill="#1C1A17")
    pen.text((22, 44), stats, font=small, fill="#6E685C")
    frames.append(page.convert("RGB"))
# One palette for all frames keeps colors steady. It is taken from the first, middle and last frame.
sheet = Image.new("RGB", (SIZE[0], SIZE[1] * 3))
for k, frame in enumerate((frames[0], frames[len(frames) // 2], frames[-1])):
    sheet.paste(frame, (0, k * SIZE[1]))
palette = sheet.quantize(64)
flat = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
flat[0].save(target, save_all=True, append_images=flat[1:], duration=[90] * (len(flat) - 1) + [1800], loop=0, optimize=True)
print(target, len(flat), "frames", Path(target).stat().st_size // 1024, "KB")
