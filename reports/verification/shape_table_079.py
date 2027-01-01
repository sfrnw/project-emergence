"""Join the two locked tables with the fresh shape counts for inspection."""
from emergence.compute import full_speed
full_speed()
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[2]/"results/EXP-079"


def table():
    data = json.loads((OUT/"forecast.json").read_text())
    summary = json.loads((OUT/"summary.json").read_text())
    lines = ["# EXP-079 | Every door and every first closure", "",
             "D is disorder. Changed departures that first reach another shape are conversions.",
             "Rates per million attempted steps on a perfect sheet use the raw proportions.",
             "Intervals are marginal 95% Clopper-Pearson. Predictions use a half-count per",
             "outcome before normalization. The last three columns count sheets conditional",
             "on the number that closed. All measurements here use T = 0.43.", ""]
    for n, d in data.items():
        rows = d["records"]
        counts = summary["result"][n]["counts"]
        m, z = sum(counts), sum(1/r["aut"] for r in rows)
        lines.extend([f"## {n} dots", "",
                      "| Shape | Symmetries | D / changed | Conversions | Rate [95%] | Doors | Counting | Seen |",
                      "|---|---:|---:|---:|---:|---:|---:|---:|"])
        for r, p, k in zip(rows, d["p"], counts):
            a, b = [v*1e6 for v in r["ci"]]
            lines.append(f"| {r['key']} | {r['aut']} | {r['hits']}/{r['trials']} | {r['conversions']} | "
                         f"{1e6*r['rate']:.4f} [{a:.4f}, {b:.4f}] | {p*m:.2f} | {m/z/r['aut']:.2f} | {k} |")
        lines.extend(["", f"Equal shapes give {m/len(rows):.2f} each.", ""])
    return "\n".join(lines)


if __name__ == "__main__":
    Path(__file__).with_suffix(".md").write_text(table(), encoding="utf-8")
