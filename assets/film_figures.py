"""Film an interactive figure for places that cannot run scripts, such as the GitHub README.

Usage: python assets/film_figures.py <film name> <output.gif> [cover]
Needs Playwright with Chrome, and ffmpeg. The figure itself lives in docs/notebook.
"""
from pathlib import Path
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
name, target, cover = sys.argv[1], Path(sys.argv[2]), "cover" in sys.argv[3:]
page = f"""<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="notebook.css">
<style>body{{background:#FBF9F3;margin:0;width:560px;padding:12px}} .film-read,.film-bar{{display:none}} #when{{text-align:center;font:600 15px 'IBM Plex Sans','Segoe UI';margin-top:4px}}</style>
<div class="film {'cover-film' if cover else ''}" data-film="{name}" data-src="data/{name}.js" {'data-ground="1" data-pitch="0.8"' if cover else ''}></div><div id="when"></div>
<script src="figures.js"></script><script>openFilms()</script>"""
host = ROOT/f"docs/notebook/_film_{name}.html"
try:
    host.write_text(page, encoding="utf-8")
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
        chrome = pw.chromium.launch(channel="chrome")
        tab = chrome.new_page(viewport={"width": 584, "height": 560})
        tab.goto(host.as_uri())
        tab.wait_for_function("films.length === 1")
        tab.evaluate("document.fonts.ready")
        last = tab.evaluate("(films[0].play = false, films[0].tick = () => {}, films[0].data.labels.length - 1)")
        moving, rest = 66, 24
        for i in range(moving + rest):
            at = last*min(1, i/moving)
            tab.evaluate("""([at, yaw]) => { const f = films[0]; f.at = at; f.panels.forEach(p => { p.yaw = yaw; }); f.paint();
              document.getElementById('when').textContent = f.label.textContent; }""", [at, .6 + .035*i])
            tab.locator("body").screenshot(path=f"{tmp}/{i:03}.png")
        chrome.close()
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-framerate", "11", "-i", f"{tmp}/%03d.png", "-vf",
                        "split[a][b];[a]palettegen=stats_mode=full:max_colors=200[p];[b][p]paletteuse=dither=none:diff_mode=rectangle", str(target)], check=True)
finally:
    host.unlink(missing_ok=True)
print(target, f"{target.stat().st_size/1e6:.1f} MB")
