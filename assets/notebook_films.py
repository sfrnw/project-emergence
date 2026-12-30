"""Package the archived GIFs for native pause, scrubbing and full screen."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "films"


def encode(gif):
    # Keep the original variable frame times, including the first and last holds.
    subprocess.run([
        "ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-ignore_loop", "1",
        "-i", str(gif), "-an", "-fps_mode", "passthrough", "-enc_time_base", "1:1000",
        "-c:v", "libvpx-vp9", "-threads", "2", "-row-mt", "1", "-cpu-used", "4",
        "-crf", "32", "-b:v", "0", "-pix_fmt", "yuv420p",
        str(OUT / (gif.stem + ".webm")),
    ], check=True)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for path in sorted((ROOT / "assets").glob("*.gif")):
        encode(path)

