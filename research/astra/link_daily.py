"""Add an explicitly separate A04 replay footer to daily reports without editing their text."""
from pathlib import Path

DAILY = Path(__file__).resolve().parents[2]/"reports"/"daily"
FOOTER = """---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play A04](https://sfrnw.github.io/project-emergence/astra/a04.html) |
[A04 report](../../research/astra/A04/REPORT.md) |
[More animations](../../research/astra/README.md)
"""


def attach(path):
    original = path.read_bytes()
    if b"research/astra/A04/preview.gif" in original:
        return False
    newline = b"\r\n" if b"\r\n" in original else b"\n"
    sep = newline if original.endswith(b"\n") else newline*2
    with path.open("ab") as out:
        out.write(sep+FOOTER.encode("ascii").replace(b"\n", newline))
    return True


if __name__ == "__main__":
    files = sorted(DAILY.glob("20??-??-??_*.md"))
    print(f"Added A04 preview to {sum(attach(p) for p in files)} of {len(files)} daily reports")
