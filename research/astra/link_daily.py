"""Publish a subject index and the related replay footer. Preserve the report body."""
from pathlib import Path

DAILY = Path(__file__).resolve().parents[2]/"reports"/"daily"
FOOTER = """---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
"""


def attach(path):
    original = path.read_bytes()
    newline = b"\r\n" if b"\r\n" in original else b"\n"
    marker = b"### Project replay | After the split (A04)"
    if b"research/astra/A04/preview.gif" in original:
        head, found, tail = original.partition(marker)
        if not found or not tail.rstrip().endswith(b"[More animations](../../research/astra/README.md)"):
            return False
        new_tail = FOOTER.encode("ascii").split(marker, 1)[1].replace(b"\n", newline)
        path.write_bytes(head + marker + new_tail)
        return True
    sep = newline if original.endswith(b"\n") else newline*2
    with path.open("ab") as out:
        out.write(sep+FOOTER.encode("ascii").replace(b"\n", newline))
    return True


# One primary section per study, including results with only a technical note.
SECTIONS = {
    "Measurement and distance": "7 8 9 13 14 19 25 exp047",
    "Objects and collisions": "11 17 18 21 22 23 exp076 exp078 exp080 exp081",
    "Locality and persistent links": "10 12 24 26 27 28 29 30 31 32 33 exp022b exp060 exp066 exp066b",
    "Curvature and competing surfaces": "15 16 34 35 36 37 38 39 40 41 exp019 87 88 90 91 92 94 96 99 104",
    "Crystallization and scaling": "20 exp024 exp026 exp028 exp030 exp032 exp034 exp036 exp038 exp040 exp042 exp044 exp046 exp048 exp050 exp052 exp054 exp056 exp064 exp072 exp073 exp074 exp075 exp077 exp079 exp083 exp084",
    "Exchange between copies": "exp068 exp070 exp070b exp070c exp070d exp070e exp070f exp070g exp070h exp070i exp070j",
    "Matter and curvature": "exp062 exp062b exp062c exp062d exp062e",
    "Combined tests": "exp058",
    "Time and reversibility": "exp020 exp020b exp020c exp071 exp071b exp071c exp071d",
}


def public_reports():
    """Private translation drafts are outside the English publication set."""
    return sorted(p for p in DAILY.glob("20??-??-??_*.md") if not p.name.endswith("_ru.md"))


def index(files):
    studies = {}
    for path in files:
        key, kind = path.stem[11:].rsplit("_", 1)
        studies.setdefault(key, []).append(f"[{kind}](daily/{path.name})")
    lines = ["# Reports by subject", "",
             "[Research questions](../research/) | [Geometry](../research/geometry/) | "
             "[Transport](../research/transport/) | [Time](../research/time/)", "",
             "Read the summary for the finding and the technical report for the controls. "
             "Earlier scores reflect the record at the time of each study. "
             "See the [current ledger](../README.md) and [independent reviews](negative_results/).", "",
             "[Numbered notebook](../docs/notebook/index.html) | [Order and sources](notebook/README.md)"]
    extra = {
        "Objects and collisions": "[Moving Links and Fixed Cells, draft review](negative_results/adversarial_review_paper15.md) | "
            "[Simulator](verification/paper15_check.py)",
        "Curvature and competing surfaces": "[Flat surface census](../research/astra/A01/REPORT.md) | "
            "[Counts and reversal heights](../research/geometry/)",
        "Locality and persistent links": "[One flipped bit](../research/astra/A02/REPORT.md) | "
            "[Matching circuit lengths](../research/astra/A03/REPORT.md) | "
            "[After the split](../research/astra/A04/REPORT.md)",
        "Time and reversibility": "[When does the gas remember?](../research/astra/A05/REPORT.md)",
    }
    for code, links in studies.items():
        review = DAILY.parent/"negative_results"/f"adversarial_review_{code}.md"
        if review.exists():
            links.append(f"[review](negative_results/{review.name})")
    for section, keys in SECTIONS.items():
        lines.extend(["", "## "+section, ""])
        if section in extra:
            lines.extend([extra[section], ""])
        for key in keys.split():
            code = "session"+key if key.isdigit() else key
            if code in studies:
                name = "Session "+key if key.isdigit() else "EXP-"+key[3:]
                lines.append("- "+name+" | "+" | ".join(studies.pop(code)))
    if studies:
        lines.extend(["", "## Recent reports", ""])
        for code, links in studies.items():
            lines.append("- "+code+" | "+" | ".join(links))
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    files = public_reports()
    print(f"Updated replay links in {sum(attach(p) for p in files)} of {len(files)} reports")
    (DAILY.parent/"README.md").write_text(index(files), encoding="utf8", newline="\n")
