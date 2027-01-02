"""Inline notebook illustrations. Keep the measurements readable without scripts."""
from __future__ import annotations

import csv
from html import escape as h
import json
from pathlib import Path
import numpy as np

from emergence.film_data import film
from emergence.occupancy_panel import crossed_panel, marked_panel, occupancy_panel
from emergence.passage_panel import passage_panel
from emergence.walker_panel import walker_panel

ROOT = Path(__file__).resolve().parents[2]


def figure(title, graphic, caption, url, link="Source"):
    return f"""<figure class="plate">
<h3>{h(title)}</h3>
{graphic}
<figcaption>{h(caption)} <a href="{h(url)}">{h(link)} ↗</a></figcaption>
</figure>"""


def bar(scale, label, value, style=""):
    """Zero-based bars, floating ranges or counts with one mark per trial."""
    marks = ""
    if isinstance(value, list):
        low, high, *unit = value
        shown = f"{low}–{high}" + "".join(unit)
    else:
        shown = str(value)
        low = 0
        if "/" in shown:
            a, b = map(int, shown.split("/"))
            if not 0 <= a <= b:
                raise ValueError(shown)
            high = a / b
            if b <= 36:
                marks = "".join("<i></i>" if j < a else "<i class=empty></i>" for j in range(b))
        else:
            high = float(shown.lstrip("≈≥").rstrip("%"))
    if not 0 <= low <= high <= scale:
        raise ValueError((label, value, scale))
    if not marks:
        marks = f'<i style="margin-left:{100*low/scale:.4f}%;width:{100*(high-low)/scale:.4f}%"></i>'
    return (f'<div class="measure {style}"><span>{h(label)}</span>'
            f'<span aria-hidden="true" class="track">{marks}</span><b>{h(shown)}</b></div>')


def chart(spec, url):
    title, scale, caption, rows = spec
    return figure(title, "".join(bar(scale, *r) for r in rows), caption, url)


def diagram(n, url):
    if n == 14:
        rows = "".join(f'<div data-a="{a}" data-b="{b}"><span>{a}</span> ⊕ <span>{b}</span> = <b>{a ^ b}</b></div>'
                       for a in range(2) for b in range(2))
        return figure("When the first two bits differ, the third lights up",
                      f'<div class="bits" data-xor>{rows}</div>',
                      "All four inputs are equally likely. Cover either input and the output becomes a coin toss.", url)
    fixed = n == 28
    cases = ([("Fixed shape", 14), ("Updated shape", 41)] if fixed else
             [("Old link only", 41), ("New link only", 41), ("Other 31 only", 14), ("No updates", 14)])
    parts = []
    for label, other in cases:
        parts.append(f'<div><span>{label}</span><b>47</b><i></i><b>{other}</b></div>')
    return figure("Which neighbor did point 47 keep?", '<div class="wires">' + "".join(parts) + '</div>',
                  "The line shows the final choice between 14 and 41 after the pulse. Other neighbors are omitted.", url)


def films(note, caption, gh):
    links = [url for _, url in note["links"] if url.endswith(".gif")]
    parts = []
    for i, url in enumerate(links):
        name = Path(url).stem
        source = film(name)["source"]
        title = "Disk starting pattern" if i else "Recorded run" if note["n"] != 56 else "Two saved shapes"
        text = caption
        if note["n"] != 42:
            text += " Dot positions help display the links. They do not measure physical distance."
        box = f'<div class="film" data-film="{h(name)}" data-src="data/{h(name)}.js"></div>'
        plate = figure(title, box, text, gh+source, "Recorded data")
        if i:
            plate = f'<details><summary>See the second starting pattern</summary>{plate}</details>'
        parts.append(plate)
    if not parts:
        raise ValueError(f"No film for {note['n']}")
    return "".join(parts)


def csv_rows(rel):
    with (ROOT / rel).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def signed_plot(groups, scale, baseline=65):
    """Keep archived start order and a common vertical scale across panels."""
    panels = []
    for size, values in groups.items():
        cols = []
        for v in values:
            label = f"{v:+}" if v else "0"
            side = "loss" if v < 0 else "gain" if v > 0 else "tie"
            if abs(v) > scale:
                raise ValueError(v)
            cols.append(f'<span class="{side}" style="--height:{abs(v)*baseline/scale:.4f}%">'
                        f'<b>{label}</b></span>')
        panels.append(f'<div><strong>{size} dots</strong><div class="changes">{"".join(cols)}</div></div>')
    return '<div class="paired">' + "".join(panels) + '</div>'


def late_exchange(url):
    rows = crossed_panel(ROOT)
    panels = []
    modes = [
        ("Combined", [("AA", "AO"), ("OA", "OO")]),
        ("Early off", [("OA", "OO")]),
        ("Early on", [("AA", "AO")]),
    ]
    for i, (title, pairs) in enumerate(modes):
        groups = {n: [sum(sum(r[a])-sum(r[b]) for a, b in pairs) for r in runs]
                  for n, runs in rows.items()}
        values = [v for group in groups.values() for v in group]
        wins, losses = sum(v > 0 for v in values), sum(v < 0 for v in values)
        score = (f'<div class="result"><b>{sum(values):+} passes</b> · {wins} better · '
                 f'{losses} worse · {values.count(0)} tied</div>')
        checked = " checked" if i == 0 else ""
        panels.append(f'<input type="radio" name="early" id="view{i}"{checked}>'
                      f'<label for="view{i}">{title}</label>'
                      f'<div class="view">{score}{signed_plot(groups, 16)}</div>')
    return figure("What changed in the last ten rounds?",
                  '<fieldset class="switch"><legend>Exchanges during the first 65 rounds</legend>' + "".join(panels) + '</fieldset>',
                  "Each bar shows the change in passing rounds for one start when late exchanges were switched on. Cyan rises for more passes, pink drops for fewer. "
                  "Combined adds both ten-round comparisons. The statistical test covered only that total.", url, "All 96 records")


def matrix(title, rows):
    grid = "".join('<div>' + "".join(f'<i class="bit{bit}"></i>' for bit in row) + '</div>' for row in rows)
    return f'<div><strong>{h(title)}</strong><div class="matrix" data-rounds="66" aria-hidden="true">{grid}</div></div>'


def history(url):
    parts = []
    for n, runs in occupancy_panel(ROOT).items():
        sides = []
        for i, name in enumerate(("Exchanges on", "Exchanges off")):
            rows = [run[i][1] for run in runs]
            sides.append(matrix(f"{name} · {sum(map(sum, rows))}", rows))
        parts.append(f'<div><b>{n} dots</b><div class="paired">{"".join(sides)}</div></div>')
    return figure("Which rounds passed both checks?", '<div class="paired history">' + "".join(parts) + '</div>',
                  "Read each row from round 66 to 75. Cyan marks a pass after the exchange step. "
                  "Compare matching rows across the two runs from each start.", url, "Recorded sequences")


def marked_history(url):
    """Passing rounds in the selected pairs, split by whether a marked copy held the top slot."""
    parts = []
    totals = {"on": 0, "marked": 0, "off": 0}
    for n, runs in marked_panel(ROOT).items():
        runs = [r for r in runs if r["eligible"]]
        on = [[0 if not ok else 1 if own else 2 for ok, own in zip(r["OA"], r["trace"])] for r in runs]
        # Without exchanges the marked copies never leave their lower slots.
        off = [[2*ok for ok in r["OO"]] for r in runs]
        counts = [sum(v > 0 for row in side for v in row) for side in (on, off)]
        totals["on"] += counts[0]
        totals["off"] += counts[1]
        totals["marked"] += sum(v == 1 for row in on for v in row)
        sides = matrix(f"Exchanges on · {counts[0]}", on) + matrix(f"Exchanges off · {counts[1]}", off)
        parts.append(f'<div><b>{n} dots · {len(runs)} starts</b><div class="paired">{sides}</div></div>')
    if totals != {"on": 103, "marked": 99, "off": 5}:
        raise ValueError(f"Update the caption for note 79: {totals}")
    return figure("Who held the top slot when it passed?", '<div class="paired history">' + "".join(parts) + '</div>',
                  "Read each row from round 66 to 75. Cyan marks a pass by a copy we had marked. "
                  "Yellow marks a pass by any other copy. Marked copies account for 99 of the 103 passes with exchanges on.",
                  url, "Recorded sequences")


def mixing(url):
    """Signed contrasts of the two halves, averaged within start banks then over surfaces."""
    import numpy as np
    folder = ROOT / "results/EXP-071"
    report = json.loads((folder/"summary.json").read_text(encoding="utf-8"))
    plots = []
    with np.load(folder/"curves.npz") as archive:
        for n in (36, 48, 64):
            keys = [f"{n}_{r['seed']}" for r in report["runs"] if r["n"] == n]
            name = f"{n} sites · {len(keys)} surfaces"
            svg = [f'<text x="40" y="16">{name}</text>']
            for v in (0, .5, 1):
                y = 124 - 96*v
                svg.append(f'<path class="rule" d="M40 {y:g}h384"/><text x="33" y="{y+4:g}" text-anchor="end">{v:g}</text>')
            for t in (0, 24, 48, 72, 96):
                svg.append(f'<text x="{40+4*t}" y="168" text-anchor="middle">{t}</text>')
            for rule, css, label, x in (("free", "alt", "Free", 270), ("main", "fix", "With collisions", 315)):
                a = np.mean([archive[key+"_"+rule] for key in keys], axis=0)
                if a.shape != (97,) or not np.all((-0.25 <= a) & (a <= 1)):
                    raise ValueError(f"Check axis range for {name}")
                points = " ".join(f"{40+4*t},{124-96*v:.3f}" for t, v in enumerate(a))
                svg.append(f'<g class="{css}"><text x="{x}" y="16">{label}</text><polyline points="{points}"/></g>')
            plots.append(f'<svg class="lines" data-reveal="40 424 96" viewBox="0 0 448 178" role="img" '
                         f'aria-label="{name}. The initial contrast repeatedly returns under free motion. '
                         f'With collisions it stays near zero after mixing.">{"".join(svg)}</svg>')
    return figure("How do collisions change the contrast going forward?", "".join(plots),
                  "The curves show the average filling difference between the two halves over 96 rounds. "
                  "Pink shows free motion. Blue shows collisions. Each surface contributes 64 starts. "
                  "These are forward runs, before any deliberate reversal.", url, "Recorded curves")


def one_law(gh):
    """Difference of the order measure between large and small networks for three rules, with its zeros."""
    import numpy as np
    folder = ROOT / "results/EXP-072"
    report = json.loads((folder/"summary.json").read_text(encoding="utf-8"))
    census = json.loads((ROOT/"results/EXP-071/summary.json").read_text(encoding="utf-8"))["census"]
    size, plots = np.array([c["n"] for c in census]), []
    with np.load(folder/"moments.npz") as archive:
        m = archive["moments"].mean(-2)
    order = 1 - m[..., 2]/(3*m[..., 1]**2)
    def x(t):
        return 40 + 960*(t - .68)
    def y(v):
        return 92 - 520*v
    for r, name in enumerate(("Two-state magnet", "Noisy majority", "Three-state magnet")):
        svg = [f'<text x="40" y="16">{name}</text>', f'<path class="rule" d="M40 {y(0):g}h384"/>', f'<path class="known" d="M{x(1):g} 26V150"/>']
        svg += [f'<text x="33" y="{y(v)+4:g}" text-anchor="end">{label}</text>' for v, label in ((-.1, "−0.1"), (0, "0"), (.05, "+0.05"))]
        svg += [f'<text x="{x(t):g}" y="168" text-anchor="middle">{t:.2f}</text>' for t in report["t"]]
        for g, css, label, at in ((1, "alt", "Shuffled", 250), (0, "fix", "Grown", 330)):
            block = order[84*g:84*(g+1), r]
            gap = block[size == 64].mean(0) - block[size == 36].mean(0)
            if not ((-.12 <= gap) & (gap <= .07)).all():
                raise ValueError("Check axis range")
            points = [(x(t), y(v)) for t, v in zip(report["t"], gap)]
            zero = report["estimate"][g][r][0]
            svg.append(f'<g class="{css}"><text x="{at}" y="16">{label}</text><polyline points="' + " ".join(f"{a:.2f},{b:.3f}" for a, b in points) + '"/>'
                       + f'<circle class="zero" data-zero="{zero:.4f}" cx="{x(zero):.2f}" cy="{y(0):g}" r="6"/></g>')
        plots.append(f'<svg class="lines" data-reveal="40 424 100" data-values="0.68 1.08" data-unit="coupling" viewBox="0 0 448 178" role="img" '
                     f'aria-label="{name}. The curve for grown networks crosses zero near coupling 1. The curve for shuffled networks crosses earlier.">{"".join(svg)}</svg>')
    law = figure("Where does size stop mattering?", "".join(plots),
                 "Each curve compares order on 64 dots with order on 36 dots. At the circle the two sizes agree. "
                 "Coupling 1 marks the known turning point of an endless square grid. We did not fit it.",
                 gh+"results/EXP-072/moments.npz", "Recorded averages")
    spins = figure("Raise the coupling on one network", '<div class="film" data-film="exp072-spins" data-src="data/exp072-spins.js"></div>',
                   "Red and blue are the two states of the two-state magnet. One recorded replay on a grown network and its shuffled twin. "
                   "It illustrates the rule and enters no average. Positions help display the links.",
                   gh+"reports/verification/snapshots_072.json", "Recorded replay")
    return spins + law


def walkers(gh):
    """One walker with and without an old trail ahead, what a written link does, and who can walk."""
    report = json.loads((ROOT/"results/EXP-078/summary.json").read_text(encoding="utf-8"))
    movie = figure("The same walker, twice", '<div class="film" data-pitch="1.2" data-film="exp078-walkers" data-src="data/exp078-walkers.js"></div>',
                   "Black dots are live now, yellow dots were live one tick ago. Thick yellow links are extra. On the right another walker "
                   "has passed before and left four of them. We removed its dots and kept its links. "
                   "The closed sheet is cut open here and laid flat. Links across the cut are not drawn.",
                   gh+"reports/verification/walkers_078.json", "Recorded runs")
    written, share = report["written"], lambda a, b: f"{100*a/b:.0f}%"
    cross, free = written["cross"], written["free"]
    rows = [("Old link across the path", share(report["cross_right"], 1), "accent"),
            ("No old link in the way", share(1 - report["free_right"], 1))]
    turn = figure("Who left the expected path on the tested stretch?", "".join(bar(100, *q) for q in rows),
                  f"All {sum(cross.values()):,} walkers meeting a mark turned at one of two predicted ticks. "
                  f"All {sum(free.values()):,} with a clear path stayed on course for the tested stretch. "
                  f"Later {free['back']:,} of those turned back.", gh+"results/EXP-078/summary.json", "Every walker")
    rows = [("Perfect sheets", "100%", "accent"), ("Networks with bent links", f"{100*report['open_three']:.0f}%"), ("Shuffled links", f"{100*report['twin_three']:.0f}%"),
            ("Perfect sheets, links frozen", "0%")]
    if not (report["shortest"] >= 3 and report["frozen_most"] == 3 and free["melt"] == 0 == cross["kept"]):
        raise ValueError("The archive no longer supports the displayed shares")
    return movie + turn + figure("Who can take three steps?", "".join(bar(100, *q) for q in rows),
                                 "Every starting place on 39 sheets and 57 networks with bent links, averaged over networks. With frozen links the three dots blink in place.",
                                 gh+"results/EXP-078/summary.json", "Every walker")


def l1_funnel_256(gh):
    """Flat-link cure, 256-dot trip comparison, and opposite L1 vs L2 spin Binder failures."""
    rel = "results/EXP-086/summary.json"
    summary = json.loads((ROOT / rel).read_text(encoding="utf-8"))
    size = summary["family_size_summary"]
    flat_rows = []
    for n in ("64", "100", "144", "256"):
        flat_rows += [
            bar(100, f"{n} dots, squared rule (L2)", f"{100*size['grown_L2'][n]['flat_frac']:.1f}%"),
            bar(100, f"{n} dots, absolute rule (L1)", f"{100*size['grown_L1'][n]['flat_frac']:.1f}%", "accent"),
        ]
    flat_plate = figure(
        "Share of flat (zero-curvature) links across 64 to 256 dots",
        "".join(flat_rows),
        "Matched 160k·N step budgets on the same random starts (8 pairs per size). At 256 dots the absolute rule won 8/8 pairs (94.5% vs 79.7%) and eliminated every degree-5 hub (0/32 networks).",
        gh + rel,
        "Every size",
    )
    trips = [
        ("Flat square sheet", size["flat_torus"]["256"]["mean_dist"], ""),
        ("Lean 4 flat-2D floor", 1925 / 255, ""),
        ("Sheet with matched flaws", size["shortcut_torus_L1"]["256"]["mean_dist"], ""),
        ("Grown L1 (absolute rule)", size["grown_L1"]["256"]["mean_dist"], "accent"),
        ("Grown L2 (squared rule)", size["grown_L2"]["256"]["mean_dist"], ""),
        ("3D diamond crystal", size["diamond_3d"]["256"]["mean_dist"], ""),
        ("Shuffled links", size["shuffled_twin_L1"]["256"]["mean_dist"], ""),
    ]
    trip_plate = figure(
        "Average trip length at 256 dots",
        "".join(bar(8.5, name, f"{v:.2f}", style) for name, v, style in trips),
        "Grown L1 beat grown L2 in 8/8 pairs (+0.82 links) and lifted the four-size slope from 0.33 to 0.43, though narrow two-to-fourteen-link necks inflated the longest trips.",
        gh + rel,
        "Every comparison",
    )
    sm = np.load(ROOT / "results/EXP-086/spin_moments.npz", allow_pickle=True)
    def u106(fam, n):
        a = sm[f"{fam}_N{n}"][:, 0, :, :, :]
        m2 = a[..., 1].mean(axis=2)
        m4 = a[..., 2].mean(axis=2)
        return float((1.0 - m4 / (3.0 * m2 * m2)).mean(axis=0)[-1])
    spin_rows = [
        bar(0.70, "Flat torus · 144 dots", f"{u106('flat_torus', 144):.3f}"),
        bar(0.70, "Flat torus · 256 dots (crosses at 0.99)", f"{u106('flat_torus', 256):.3f}"),
        bar(0.70, "Grown L2 · 144 dots", f"{u106('grown_L2', 144):.3f}"),
        bar(0.70, "Grown L2 · 256 dots (early cross at 0.90)", f"{u106('grown_L2', 256):.3f}"),
        bar(0.70, "Grown L1 · 144 dots", f"{u106('grown_L1', 144):.3f}", "accent"),
        bar(0.70, "Grown L1 · 256 dots (no cross by 1.06)", f"{u106('grown_L1', 256):.3f}", "accent"),
    ]
    spin_plate = figure(
        "Ising order score U at the top of the test window (t = 1.06)",
        "".join(spin_rows),
        "Opposite spin failures at 256 dots: shortcuts make L2 order too early (t* = 0.90), while pinched two-to-fourteen-link necks decouple L1 lobes so U(256) stays 0.050 below U(144) through t = 1.06.",
        gh + "results/EXP-086/spin_moments.npz",
        "Spin moments",
    )
    return flat_plate + trip_plate + spin_plate


def patience_256(gh):
    """The first long run at 256 dots, average trips by size, and the same number beside known spaces."""
    rel = "results/EXP-085/summary.json"
    size = json.loads((ROOT/rel).read_text(encoding="utf-8"))["family_size_summary"]
    film = figure("256 dots, twenty million steps", '<div class="film" data-film="exp085-growth" data-src="data/exp085-growth.js"></div>',
                  "The first of the twelve long runs. Red and blue are the two signs that steer the growth. Solid tiles would mean a closed sheet. "
                  "Positions help display the links.", gh+"reports/verification/growth_085.json", "Recorded run")
    rows = []
    for n in ("64", "100", "144", "256"):
        rows += [bar(8.5, f"{n} dots, flat square sheet", f"{size['flat_torus'][n]['mean_dist']:.2f}"),
                 bar(8.5, f"{n} dots, grown slowly", f"{size['grown_long'][n]['mean_dist']:.2f}", "accent")]
    trips = figure("How many links is the average trip?", "".join(rows),
                   "Small grown networks keep up with a flat sheet. Large ones fall behind, because shortcuts make trips short. Averages over 16 networks each, 12 at 256 dots.",
                   gh+rel, "Every size")
    known = [("Flat square sheet", size["flat_torus"]["256"]["mean_dist"], ""), ("Shortest possible on any flat sheet", 1925/255, ""),
             ("Flat sheet with a few shortcuts", size["shortcut_torus"]["256"]["mean_dist"], ""), ("Grown slowly", size["grown_long"]["256"]["mean_dist"], "accent"),
             ("Solid crystal", size["diamond_3d"]["256"]["mean_dist"], ""), ("Shuffled links", size["shuffled_twin"]["256"]["mean_dist"], "")]
    return film + trips + figure("What else has trips like that?", "".join(bar(8.5, name, f"{v:.2f}", style) for name, v, style in known),
                                 "All with 256 dots. The second bar is a proved limit for every flat sheet, wide or narrow. All twelve slowly grown networks lie below it.",
                                 gh+rel, "Every comparison")


def memory(gh):
    """One start without and with the discount for strong starters, how many runs closed, and how many early links survive."""
    rel = "results/EXP-066d/summary.json"
    report = json.loads((ROOT/rel).read_text(encoding="utf-8"))
    closed, mean = report["paired_tests"]["closures"], report["aggregates"]
    film = figure("Same start, with and without memory", '<div class="film" data-film="exp066d-memory" data-src="data/exp066d-memory.js"></div>',
                  "Thick yellow links were there at the start. Both networks end as perfect sheets of 64 dots. We show the start with 64 dots where both closed and memory kept the most. "
                  "The pictures come faster at the beginning, when most links change. Positions help display the links.",
                  gh+"reports/verification/memory_066d.json", "Recorded runs")
    rows = [("No memory", "mem0_total", ""), ("Small discount", "mem_int_total", "accent"), ("Small discount, scrambled start", "shuf_mem_int_total", ""),
            ("Small discount, start without squares", "ablate_b0_mem_int_total", ""), ("Large discount", "mem_over_total", "")]
    sheets = figure("How many closed into a perfect sheet?", "".join(bar(1, name, f"{closed[key]}/24", style) for name, key, style in rows),
                    "Each mark is one run, half of them with 48 dots and half with 64. The small discount is 6.5 and the large one 22. A proof puts the limit at 12.5.",
                    gh+rel, "Every run")
    kept = []
    for n, chance in (("48", "16.7%"), ("64", "12.5%")):
        kept += [bar(45, f"{n} dots, pure chance", chance), bar(45, f"{n} dots, no memory", f"{100*mean[f'mem0_N{n}']['closed_ret_mean']:.1f}%"),
                 bar(45, f"{n} dots, small discount", f"{100*mean[f'mem_int_N{n}']['closed_ret_mean']:.1f}%", "accent")]
    return film + sheets + figure("How many early links are still there?", "".join(kept), "Average over the runs that ended as perfect sheets.", gh+rel, "All measurements")


def slip(gh):
    """A lone walker that slips the sheet, a pair beside one of the two alone, and the same score on a fixed sheet with marks."""
    report = json.loads((ROOT/"results/EXP-080/summary.json").read_text(encoding="utf-8"))
    bits = json.loads((ROOT/"reports/verification/bits_080.json").read_text(encoding="utf-8"))
    data = gh+"reports/verification/slip_080.json"
    film = lambda stem: f'<div class="film" data-pitch="1.2" data-film="{stem}" data-src="data/{stem}.js"></div>'
    first = figure("The ground slips behind it", film("exp080-slip"),
                   "The black dot is the walker. Yellow links are new, and the old ones they replace have gone. At the end every square is closed again. "
                   "The closed sheet is cut open here and laid flat. Links across the cut are not drawn.", data, "Recorded run")
    second = figure("Alone and together", film("exp080-pair"),
                    "Both pictures start from the same sheet and the same black walker. On the right a second walker, in yellow, shifts the ground first.", data, "Recorded runs")
    rows = [("Walkers move links", f"{100*report['apart']:.0f}%", "accent"), ("Walkers only leave marks", f"{100*bits['bits_apart']:.0f}%"),
            ("Shuffled links", f"{100*report['twin_change']:.0f}%")]
    return first + second + figure("How often do both lose their way?", "".join(bar(100, *q) for q in rows),
                                   "Random pairs that changed each other's path and never came closer than three links, averaged over 39 sheets. "
                                   "In the second row the sheet stays fixed. That test was added by the reviewer.", gh+"results/EXP-080/summary.json", "Every pair")


def crash(gh):
    """Two recorded crashes, the table of ends that fit, and the counts on the plane and on the sheets."""
    report = json.loads((ROOT/"results/EXP-081/summary.json").read_text(encoding="utf-8"))
    sheets = report["sheets"]
    placed, back = sum(s["placements"] for s in sheets), sum(s["rewound"] for s in sheets)
    movie = figure("A crash that undoes itself", '<div class="film" data-pitch="1.2" data-film="exp081-crash" data-src="data/exp081-crash.js"></div>',
                   "A line of three and a line of five run into each other. Black dots are live now, yellow dots were live one tick ago. "
                   "The closed sheet is cut open here and laid flat. Links across the cut are not drawn.",
                   gh+"reports/verification/crash_081.json", "Recorded runs")
    good, bad = sum(report["good"].values()), sum(report["bad"].values())
    rows = [("Both ends fit", "100%", "accent"), ("An end does not fit", "0%"), ("Both fit, on our grown sheets", f"{100*back/placed:.0f}%", "accent")]
    parts = "".join(bar(100, *q) for q in rows)
    return movie + figure("How many crashes ran backward?", parts,
                          f"The first two rows count {good} and {bad:,} kinds of head-on crash on an endless grid, with lines of 3 to 24 and of 3 to 12 dots. "
                          f"The third row counts {placed//4:,} different starts on 39 sheets.", gh+"results/EXP-081/summary.json", "Every crash")


def first_shapes(gh):
    """The fastest closed run and the forecast against the fresh counts for the shapes of 64 dots."""
    forecast = json.loads((ROOT/"results/EXP-079/forecast.json").read_text(encoding="utf-8"))["64"]
    found = json.loads((ROOT/"results/EXP-079/summary.json").read_text(encoding="utf-8"))["result"]["64"]["counts"]
    keys, total = [r["key"] for r in forecast["records"]], sum(found)
    movie = figure("One of the 49", '<div class="film" data-film="exp079-first" data-src="data/exp079-first.js"></div>',
                   "The fastest of the 100 runs. It closed into the twisted square after 558,250 steps. Red and blue are the two signs that steer the growth. "
                   "Positions help display the links.", gh+"reports/verification/growth_079.json", "Recorded run")
    names = {"diagonal-8-8-0": "Twisted square", "axial-8-8-0": "Square with a plain twist", "diagonal-16-4-0": "Long twisted band", "torus-64-5-1": "Ring that falls apart most easily"}
    parts = "".join(bar(60, f"{label}, forecast", f"{total*forecast['p'][keys.index(k)]:.1f}") + bar(60, f"{label}, grown", str(found[keys.index(k)]), "accent") for k, label in names.items())
    return movie + figure("What we expected and what grew", parts, "Four of the 17 shapes with 64 dots. We picked the three that miss the forecast by most and the second commonest.",
                          gh+"reports/verification/shape_table_079.md", "Every shape")


def shapes(gh):
    """Three grown sheets, and the number of sheets by shortest loop against the count without fitted numbers."""
    report = json.loads((ROOT/"results/EXP-077/summary.json").read_text(encoding="utf-8"))["result"]
    movie = figure("All of these are perfectly flat", '<div class="film" data-film="exp077-shapes" data-src="data/exp077-shapes.js"></div>',
                   "Every dot has four links and four squares around it in all three. They differ only in how they close. "
                   "The loop is the shortest way around. Positions help display the links.", gh+"results/EXP-077/graphs.npz", "All sheets")
    parts = []
    for n in ("100", "64"):
        rows, top = report[n]["loops"], 1.08*max(max(q) for q in report[n]["loops"].values())
        parts.append(f'<h4 class="rule-name">{n} dots, {report[n]["sheets"]} sheets</h4>' + "".join(
            bar(top, f"Loop {k}, predicted", f"{b:.0f}") + bar(top, f"Loop {k}, grown", str(a), "accent") for k, (a, b) in rows.items()))
    names = {"diagonal-10-10-0": "Twisted square", "torus-10-0-10": "Plain ring", "torus-10-2-10": "Ring shifted by two", "torus-100-39-1": "Slanted ring"}
    rows = report["100"]["shapes"]
    odd = "".join(bar(60, f"{label}, predicted", f"{rows[k][1]:.1f}") + bar(60, f"{label}, grown", str(rows[k][0]), "accent") for k, label in names.items())
    return (movie + figure("How wide are the sheets?", "".join(parts), "The prediction counts how many ways each shape can be put together. No number was fitted.",
                           gh+"results/EXP-077/summary.json", "Every run")
            + figure("Where counting fails", odd, "Four of the 25 shapes with 100 dots, all with a loop of 10. We picked them because they miss the prediction.",
                     gh+"results/EXP-077/summary.json", "Every shape"))


def particles(gh):
    """Two recorded particle runs, the share that keeps a straight path, and the fate of the others."""
    report = json.loads((ROOT/"results/EXP-076/summary.json").read_text(encoding="utf-8"))
    lost = json.loads((ROOT/"reports/verification/lost_076.json").read_text(encoding="utf-8"))
    movie = figure("A particle on a network that wired itself", '<div class="film" data-film="exp076-particles" data-src="data/exp076-particles.js"></div>',
                   "Black dots are live now, yellow dots were live one tick ago. On the left two particles meet head-on and leave sideways. "
                   "On the right a particle vanishes for one tick at bent links and comes back the way it went. Positions help display the links.",
                   gh+"reports/verification/particles_076.json", "Recorded runs")
    share = lambda v: f"{100*v:.0f}%"
    rows = [("Perfect sheets", share(report["always"]/report["sheets"]), "accent"), ("Networks with bent links", share(report["open_long"])), ("Shuffled links", share(report["twin_long"]))]
    first = figure("Who still runs straight after 40 ticks?", "".join(bar(100, *q) for q in rows),
                   "Every possible starting place and direction on 39 sheets and 57 networks with bent links, averaged over networks.", gh+"results/EXP-076/summary.json", "Every particle")
    total = lost["lost"]
    rows = [("Thrown back exactly", share(lost["thrown back"]/total), "accent"), ("Spreads out", share(lost["grows"]/total)), ("Stays small", share(lost["small, other"]/total))]
    return movie + first + figure("What do bent links do to a particle?", "".join(bar(100, *q) for q in rows),
                                  f"The {total:,} particles that left the straight path. Thrown back means that within 20 ticks the particle retraced its path. "
                                  "The other two groups show the state after 100 ticks. We counted this after the main test.", gh+"reports/verification/lost_076.json", "All counts")


def handles(gh):
    """One recorded run with the rims of its larger faces, and grown networks against damaged sheets."""
    base = "research/astra/valence/handles/"
    rows = json.loads((ROOT/base/"along.json").read_text(encoding="utf-8"))
    movie = figure("Flaws come, gather and go", '<div class="film" data-film="handles-run" data-src="data/handles-run.js" data-speed="1.2"></div>',
                   "One recorded run at a fixed temperature, one network per million steps. Yellow links form the rims of faces with more than four sides. "
                   "The count adds two for a handle and one for a crosscap, a patch sewn in with a twist. We chose a run that came close to a perfect sheet, moved away and closed later. "
                   "Positions help display the links.", gh+base+"film.json", "Recorded run")
    pair = json.loads((ROOT/base/"swapped.json").read_text(encoding="utf-8"))
    rows = []
    for key, name, top in (("faces", "Larger faces", 6), ("bent", "Bent links", 42)):
        rows += [bar(top, f"{name}, grown networks", f"{pair[key]['grown']:.1f}"), bar(top, f"{name}, damaged sheets", f"{pair[key]['swapped']:.1f}", "accent")]
    return movie+figure("The same count, a different kind of damage", "".join(rows),
                        f"Averages over {pair['pairs']} pairs of networks with 100 dots. Each grown network is compared with a perfect sheet in which we swapped nearby links at random until it had the same number of extra handles. "
                        "The comparison was made after the review.", gh+base+"swapped.json", "All pairs")


def sheet_limit(gh):
    """A sheet that dissolves, the fate of two sizes at one temperature and the switch temperature of four sizes."""
    import numpy as np
    base = "research/astra/valence/limit/"
    movie = figure("A perfect sheet falls apart", '<div class="film" data-film="sheet-dissolves" data-src="data/sheet-dissolves.js" data-speed="1.6"></div>',
                   "One recorded run of our growth rule, started from a perfect sheet of 144 dots and held at temperature 0.50. It was the first of twelve to dissolve. "
                   "Positions help display the links.", gh+base+"film.json", "Recorded run")
    plots = []
    for n, limit, runs in ((48, 100, (("sheet_1", "fix", "Started perfect", 215), ("hot_0", "alt", "Started in disorder", 325))),
                           (144, 400, (("sheet_6", "fix", "Started perfect", 215), ("hot_0", "alt", "Started in disorder", 325)))):
        svg = [f'<text x="40" y="16">{n} dots</text>']
        svg += [f'<path class="rule" d="M40 {150-250*v:g}h384"/><text x="33" y="{154-250*v:g}" text-anchor="end">{100*v:.0f}%</text>' for v in (0, .2, .4)]
        svg += [f'<text x="{40+96*k}" y="172" text-anchor="middle">{limit*k//4}</text>' for k in range(5)]
        for name, css, label, at in runs:
            with np.load(ROOT/base/"fates"/f"{n}_{name}.npz") as z:
                bent = z["bent"].reshape(-1, len(z["bent"])//200).mean(1)
            line = " ".join(f"{40+384*(k+.5)/200:.1f},{150-250*min(b, .5):.1f}" for k, b in enumerate(bent))
            svg.append(f'<g class="{css}"><text x="{at}" y="16">{label}</text><polyline points="{line}"/></g>')
        plots.append(f'<svg class="lines" data-reveal="40 424 {limit}" data-values="0 100" data-unit="percent of the run" viewBox="0 0 448 182" role="img" '
                     f'aria-label="{n} dots. Share of bent links over {limit} million steps from two starts.">{"".join(svg)}</svg>')
    fate = figure("Same temperature, opposite fates", "".join(plots),
                  "Share of bent links in four runs at temperature 0.50, averaged over short stretches. Time is in million steps. All sixteen small networks were perfect sheets for most of the second half. "
                  "All twelve large sheets dissolved and none came back within 400 million steps.", gh+base+"fates.json", "All forty runs")
    kept = json.loads((ROOT/base/"judged.json").read_text(encoding="utf-8"))
    rows = [(f"{n} dots", t) for n, (t, _) in kept["switch"].items()]
    return movie+fate+figure("How cold must it be?", "".join(bar(.55, name, f"{t:.2f}") for name, t in rows),
                             "Below this temperature a perfect sheet is the more likely state, above it a network with flaws. We grew our sheets at 0.43. "
                             "This compares states in balance and does not say how long a sheet lasts.", gh+base+"judged.json", "All runs")


def waiting(gh):
    """The recorded growth of a closed sheet of 144 dots and the share closed by every moment."""
    report = json.loads((ROOT/"results/EXP-075/summary.json").read_text(encoding="utf-8"))
    movie = figure("How 144 dots became a perfect sheet", '<div class="film" data-film="exp075-waiting" data-src="data/exp075-waiting.js"></div>',
                   "One recorded run, the only one of 24 that closed. The network was held at one temperature after a short hot start. "
                   "Positions help display the links.", gh+"reports/verification/growth_075.json", "Recorded run")
    plots = []
    for title, arms in (("100 dots", (("moving", "fix", "Signs may change", 215), ("fixed", "alt", "Signs fixed", 345))), ("144 dots", (("large", "fix", "Signs may change", 215),))):
        svg = [f'<text x="40" y="16">{title}</text>']
        svg += [f'<path class="rule" d="M40 {150-120*v:g}h384"/><text x="33" y="{154-120*v:g}" text-anchor="end">{100*v:.0f}%</text>' for v in (0, .5, 1)]
        svg += [f'<text x="{40+384*t/200:g}" y="172" text-anchor="middle">{t}</text>' for t in (0, 50, 100, 150, 200)]
        for arm, css, label, at in arms:
            runs, y, points = report["runs"][arm], 0, [(0., 0.)]
            for t in sorted(r["closed"]/1e6 for r in runs if r["closed"]):
                points += [(t, y), (t, y+1/len(runs))]
                y += 1/len(runs)
            points.append((report["limits"][arm]/1e6, y))
            svg.append(f'<g class="{css}"><text x="{at}" y="16">{label}</text><polyline points="' + " ".join(f"{40+384*a/200:.2f},{150-120*b:.3f}" for a, b in points) + '"/></g>')
        plots.append(f'<svg class="lines" data-reveal="40 424 100" data-values="0 200" data-unit="million steps" viewBox="0 0 448 182" role="img" '
                     f'aria-label="{title}. Share of networks that had closed by each moment.">{"".join(svg)}</svg>')
    return movie + figure("How many had closed by then?", "".join(plots),
                          "Each step up is one network closing into a perfect sheet. The runs of 100 dots stopped at 120 million steps and those of 144 at 200 million.",
                          gh+"results/EXP-075/summary.json", "Every run")


def patience(gh):
    """A matched pair of recorded runs and the share of closed sheets in every arm."""
    report = json.loads((ROOT/"results/EXP-074/summary.json").read_text(encoding="utf-8"))
    pair = figure("Same start, different patience", '<div class="film" data-film="exp074-patience" data-src="data/exp074-patience.js"></div>',
                  "Two recorded runs from the same 64 dots and links. The usual cooling left bent links. The slow one closed. "
                  "We chose the first start with this outcome. Positions help display the links.",
                  gh+"reports/verification/growth_074.json", "Recorded runs")
    rows = [(name, "{}/{}".format(*report["closed"][arm][:2]), style) for name, arm, style in (
        ("64 dots, usual cooling", "short", ""), ("64 dots, 8 times longer", "long", "accent"), ("64 dots, 8 times longer, no signs", "control", ""),
        ("100 dots, usual cooling", "large_short", ""), ("100 dots, 16 times longer", "large_long", "accent"))]
    extra = json.loads((ROOT/"reports/verification/variants_074.json").read_text(encoding="utf-8"))["schedule_64"]
    rows += [(name, "{closed}/{of}".format(**extra[key]), "") for name, key in (
        ("Later test · signs fixed for good", "frozen_signs"), ("Later test · longer in the cold only", "coldonly"), ("Later test · longer in the heat only", "hotonly"))]
    return pair + figure("How many networks closed into a perfect sheet?", "".join(bar(1, *q) for q in rows),
                         "Every network counts. A perfect sheet has four squares in a ring around every dot and no open edge. The later tests used 64 dots and 8 times more steps after we knew the main result.",
                         gh+"results/EXP-074/summary.json", "Every run")


def growth(gh):
    """The recorded growth of one large network and the growth exponent against flat and solid references."""
    import numpy as np
    report = json.loads((ROOT/"results/EXP-073/summary.json").read_text(encoding="utf-8"))
    solid = np.array(report["rivals"], float)[..., 1]
    film_box = figure("Watch 144 dots wire themselves", '<div class="film" data-film="exp073-growth" data-src="data/exp073-growth.js"></div>',
                      "One recorded run. Red and blue are the two signs that steer the growth. Tiles appear where four dots close a square. "
                      "Positions help display the links.", gh+"reports/verification/growth_073.json", "Recorded run")
    parts = []
    for r, name in enumerate(("Two-state magnet", "Noisy majority", "Three-state magnet")):
        rows = [("Flat grid", f"{report['flat'][0][r][1]:.2f}"), ("Grown network", f"{report['estimate'][r][1]:.2f}", "accent"),
                ("Solid crystal, highest of 12", f"{np.nanmax(solid[..., r]):.2f}"),
                ("Shuffled links", f"{report['twin'][r][1]:.2f}")]
        parts.append(f'<h4 class="rule-name">{name}</h4>' + "".join(bar(1, *q) for q in rows))
    d = json.loads((ROOT/"reports/verification/distances_073.json").read_text(encoding="utf-8"))
    parts.append('<h4 class="rule-name">Average distance between dots</h4>' + "".join(
        bar(1, name, f"{d[key]:.2f}", style) for name, key, style in (("Flat grid", "flat", ""), ("Grown network", "grown", "accent"),
                                                                    ("Solid crystal, same sizes", "solid", ""), ("Shuffled links", "shuffled", ""))))
    return film_box + figure("Order grows as on a sheet, distance does not", "".join(parts),
                             "The numbers are growth exponents between 64 and 144 dots. For the magnets a higher number means that order spreads faster with size. "
                             "In the last group a lower number means trips lengthen more slowly as the network grows.", gh+"results/EXP-073/summary.json", "Every estimate")


def cut_map(gh):
    """Minimum reversal energy for each absent original link, on a side-fourteen crop."""
    rel = "research/astra/valence/anycut/side14.json"
    data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
    best = {}
    for a, b, _, _, k, c in data:
        points = [divmod(i, 14) for i in (a, b)]
        for turn in range(4):
            for sign in (-1, 1):
                edge = tuple((x % 14, sign*y % 14) for x, y in points)
                price = 103680+k+2880*c
                best[edge] = min(price, best.get(edge, price))
            points = [(y, -x) for x, y in points]
    if len(best) != 388:
        raise ValueError("Missing or repeated cut locations")
    palette = [("#A92A1C", 7), ("#A8A392", 2), ("#1F56A5", 4), ("#1B1A18", 6)]
    levels = sorted(set(best.values()))
    ink = dict(zip(levels, palette, strict=True))
    def xy(x, y):
        return 37+40*((y+7)%14-7+3), 24+40*((x+7)%14-7+3)
    svg = ['<svg role="img" aria-label="Eight lowest-cost cuts in red around site zero" '
           'viewBox="0 0 314 345" width="100%" style="max-width:31rem;display:block;margin:auto">']
    for (a, b), units in sorted(best.items()):
        x, y = xy(*a)
        u, v = xy(*b)
        if min(x,y,u,v) < 20 or max(x,y,u,v) > 280:
            if units != levels[1]:
                raise ValueError("A nonstandard edge lies outside the crop")
            continue
        color, width = ink[units]
        svg.append(f'<path data-cut="{14*a[0]+a[1]}-{14*b[0]+b[1]}" data-units="{units}" '
                   f'd="M{x} {y}L{u} {v}" stroke="{color}" stroke-width="{width}">'
                   f'<title>Remove {14*a[0]+a[1]} to {14*b[0]+b[1]}, minimum {units/1440:.3f}</title></path>')
    for x in range(-3,4):
        for y in range(-3,4):
            u,v = xy(x,y)
            if x or y:
                svg.append(f'<circle cx="{u}" cy="{v}" r="3" fill="#1B1A18"/>')
    svg.append('<text x="157" y="150" font-size="17" text-anchor="middle">0</text>')
    for i, units in enumerate(levels):
        color, width = ink[units]
        x, y = 16+145*(i%2), 293+28*(i//2)
        count = list(best.values()).count(units)
        svg.append(f'<path d="M{x} {y}h22" stroke="{color}" stroke-width="{width}"/>'
                   f'<text x="{x+29}" y="{y+4}" font-size="12">{units/1440:.3f} ({count})</text>')
    svg.append("</svg>")
    return figure("Which link should open?", "\n".join(svg),
                  "Each line shows the least reversal energy if that link is missing. The thick red "
                  "links give the lowest value. The numbers in parentheses count all 388 possible cuts "
                  "on the 14 by 14 grid. The map shows the central seven rows and columns around dot 0. "
                  "All core links outside the map have the gray value. Links at dot 0 can change freely and are omitted.",
                  gh + rel, "All positions")


def curvature_map(gh):
    """Static curvature values on the original grid coordinates, cut at row and column six."""
    rel = "research/astra/valence/curvature/checked.json"
    data = json.loads((ROOT / rel).read_text(encoding="utf-8"))["N64"]
    values = {**data["nonzero"], **dict(zip(("0-1", "0-18"), data["incident"]))}
    xy = {i: (25+40*((i%8+2)%8), 25+40*((i//8+2)%8)) for i in range(64)}
    svg = ['<svg role="img" aria-label="Two flat links at site zero and nineteen curved links elsewhere" '
           'viewBox="0 0 330 330" width="100%" style="max-width:31rem;display:block;margin:auto">']
    for i, (x, y) in xy.items():
        for j in (8*(i//8)+(i+1)%8, (i+8)%64):
            a, b = xy[j]
            pair = tuple(sorted((i, j)))
            if (abs(x-a)+abs(y-b) == 40 and pair not in {(0, 7), (0, 8), (0, 56), (18, 26)}):
                svg.append(f'<path stroke="#CFC8B8" fill="none" d="M{x} {y} L {a} {b}"/>')
    for edge, k in values.items():
        i, j = map(int, edge.split("-"))
        x, y = xy[i]
        a, b = xy[j]
        segment = "Q105 185" if edge == "0-18" else "L"
        ink = "#143B78" if k == "0" else "#A92A1C"
        svg.append(f'<path data-edge="{edge}" data-curvature="{k}" stroke="{ink}" '
                   f'stroke-width="4" fill="none" d="M{x} {y} {segment} {a} {b}">'
                   f'<title>Link {i} to {j}, curvature {k}</title></path>')
    for i, (x, y) in xy.items():
        if i in (0, 1, 18):
            svg.append(f'<circle cx="{x}" cy="{y}" r="11" fill="#143B78"/>'
                       f'<text x="{x}" y="{y+4}" text-anchor="middle" fill="#fff" font-size="12">{i}</text>')
        else:
            svg.append(f'<circle cx="{x}" cy="{y}" r="3" fill="#1B1A18"/>')
    svg.append("</svg>")
    return figure("Where the curvature cost falls", "\n".join(svg),
                  "The two blue links at dot 0 cost nothing in curvature. The 19 red links carry the "
                  "entire cost. Positions follow the original square grid. Opposite sides join, with "
                  "flat links across the cut omitted. Crossings without a dot are not junctions.",
                  gh + rel, "Exact values")


def spacing_visits(url):
    """Cumulative first visits in ten late exchange rounds. Repeated visits count once."""
    report = json.loads((ROOT/"results/EXP-070j/summary.json").read_text(encoding="utf-8"))
    observed = {}
    for n in (36, 48):
        for arm in ("OLD", "NEW"):
            rows = [r for r in report["runs"] if (r["n"], r["arm"]) == (n, arm)]
            hits = [r["first"][5] for r in rows if r["first"][5] is not None]
            counts = [sum(t <= 65+i for t in hits) for i in range(11)]
            if (len(rows) != 96 or {r["seed"] for r in rows} != set(range(1000, 1096))
                    or counts[0] or counts[-1] != report["sizes"][str(n)][arm]["visits"]):
                raise ValueError(f"Check EXP-070j visit records for {n} {arm}")
            observed[n, arm] = counts
    top = max(4, 4*((max(v[-1] for v in observed.values())+3)//4))
    panels = []
    for n in (36, 48):
        svg = [f'<text x="34" y="17">{n} sites · 96 starts</text>']
        for level in range(0, top+1, top//4):
            y = 152 - 116*level/top
            svg.append(f'<path class="rule" d="M34 {y:g}h380"/><text x="26" text-anchor="end" y="{y+4:g}">{level}</text>')
        for i in range(11):
            svg.append(f'<text x="{34+38*i}" y="173" text-anchor="middle">{i}</text>')
        for arm, css, label, x, dash in (("OLD", "fix", "Original", 234, ""),
                                         ("NEW", "alt", "Adjusted", 336, ' stroke-dasharray="5 3"')):
            vals = observed[n, arm]
            path = ["34,152"]
            for i in range(1,11):
                path.extend(f"{34+38*i},{152-116*v/top:.3f}" for v in vals[i-1:i+1])
            svg.append(f'<g class="{css}"><text x="{x}" y="17">{label}</text>'
                       f'<polyline{dash} points="{" ".join(path)}"/></g>')
        desc = (f'{n} sites. Out of 96 starts the original spacing had {observed[n,"OLD"][-1]} '
                f'arrivals and the adjusted spacing had {observed[n,"NEW"][-1]}.')
        panels.append(f'<svg class="lines" data-reveal="34 414 10" viewBox="0 0 442 185" '
                      f'role="img" aria-label="{desc}">{"".join(svg)}</svg>')
    return figure("How many copies reached slot zero?", "".join(panels),
                  "Each line counts first arrivals from slot five over ten rounds of trades. "
                  "Solid blue shows the original spacing. Dashed pink shows the adjusted spacing. "
                  "The two schedules start with the same networks and use the same number of updates.",
                  url, "All visits")


def arrival(url):
    """Exact chance of a first visit from slot 5 of seven, by round."""
    grid = passage_panel(ROOT)
    def x(i):
        return 52 + 44*i
    def y(v):
        return 222 - 200*v
    svg = "".join(f'<path class="rule" d="M52 {y(v):g}h396"/><text x="44" y="{y(v)+4:g}" text-anchor="end">{100*v:g}%</text>'
                  for v in (0, .25, .5, .75))
    svg += "".join(f'<text x="{x(i)}" y="246" text-anchor="middle">{i+1}</text>' for i in range(10))
    for order, name in (("FIX", "Same order"), ("ALT", "Changing order")):
        values = grid[f"7:4/5:{order}:5"]
        points = " ".join(f"{x(i)},{y(v):.2f}" for i, v in enumerate(values))
        svg += (f'<g class="{order.lower()}"><polyline points="{points}"/>'
                + "".join(f'<circle cx="{x(i)}" cy="{y(v):.2f}" r="4"/>' for i, v in enumerate(values))
                + f'<text x="{x(9)}" y="{y(values[-1])-12:.2f}" text-anchor="end">{name} · {100*values[-1]:.2f}%</text></g>')
    plot = (f'<svg class="lines" data-reveal="52 448 10" viewBox="0 36 470 220" role="img" aria-label="Chance of arrival by round. '
            f'The same order each round reaches {100*grid["7:4/5:FIX:5"][-1]:.2f}% by round ten and the changing order '
            f'{100*grid["7:4/5:ALT:5"][-1]:.2f}%.">{svg}</svg>')
    return figure("How likely was a visit to slot zero by each round?", plot,
                  "The label starts in slot 5 of seven and each trade succeeds four times in five. "
                  "The two rules differ only in the order of the offers. Dots give calculated probabilities by round.",
                  url, "Exact fractions")


def walker_paths(url):
    """Slot of the followed copy before the first trade and after each of ten rounds."""
    parts = []
    total = {"FIX": 0, "ALT": 0}
    for n, arms in walker_panel(ROOT).items():
        slots = 7 if n == "36" else 8
        sides = []
        for arm, name in (("FIX", "Fixed order"), ("ALT", "Changing order")):
            def y(s):
                return 12 + s*150/(slots-1)
            svg = "".join(f'<path class="rule axis" d="M16 {y(s):.1f}h200"/><text x="10" y="{y(s)+4:.1f}" text-anchor="end">{s}</text>'
                          for s in range(slots))
            hits = 0
            for j, run in enumerate(arms[arm]):
                hits += run["arrival"] is not None
                points = " ".join(f"{16+20*i},{y(s)+(j-7.5)*.6:.1f}" for i, s in enumerate(run["path"]))
                svg += f'<polyline class="{"hit" if run["arrival"] else "miss"}" points="{points}"/>'
            total[arm] += hits
            sides.append(f'<div><strong>{name} · {hits} of 16</strong><svg class="lines" data-reveal="16 216 10" viewBox="0 0 222 174" aria-hidden="true">'
                         f'<g class="{arm.lower()}">{svg}</g></svg></div>')
        parts.append(f'<div><b>{n} dots</b><div class="paired">{"".join(sides)}</div></div>')
    if total != {"FIX": 4, "ALT": 4}:
        raise ValueError(f"Update note 81: {total}")
    return figure("Which copies reached slot zero?", '<div class="paired history walks">' + "".join(parts) + '</div>',
                  "Each line follows one copy from slot five through ten rounds, left to right. Slot zero is at the top. "
                  "Bold lines arrived. Lines are shifted slightly so that they do not hide one another.",
                  url, "Recorded runs")


def differences(n, rel, gh):
    control = "ctrl_pt_B8_2p" if n == 73 else "ctrl_pt_B16_2p"
    rows = csv_rows(rel)
    d = {(int(r["n"]), int(r["seed_idx"]), r["arm"]): float(r["mean_d12"])
         for r in rows if r["arm"] in (control, "coupled_2p")}
    groups = {size: [round(d[size, j, control]-d[size, j, "coupled_2p"], 2) for j in range(count)]
              for size, count in [(36, 10), (48, 8)]}
    weight = "half" if n == 73 else "equal"
    return figure("How many steps closer did the particles get?", '<div class="distance">' + signed_plot(groups, 4.5, 78) + '</div>',
                  f"Each bar compares one pair of runs. Cyan means the neighborhood rule shortened the mean path. "
                  f"Pink means it lengthened it. The site-only rule used {weight} weight.", gh+rel, "Run data")


def spectral_shape(gh):
    """Keep the first two grids fixed and switch only the last one's shape."""
    rel = "results/EXP-083/slopes.csv"
    with (ROOT / rel).open(encoding="utf-8") as f:
        slopes = {(r["group"], int(r["start"]), int(r["end"])): float(r["slope"])
                  for r in csv.DictReader(f) if r["metric"] == "low8"}
    first = slopes["square", 64, 144]
    assert first == slopes["narrow", 64, 144]

    def panel(group, rows):
        cols = 256 // rows
        x, y = (32-cols)*5+10, (16-rows)*5+10
        grid = "".join(f"M{x+i*10} {y}v{(rows-1)*10}" for i in range(cols))
        grid += "".join(f"M{x} {y+j*10}h{(cols-1)*10}" for j in range(rows))
        dots = "".join(f'<circle cx="{x+i*10}" cy="{y+j*10}" r="2.4"/>'
                       for i in range(cols) for j in range(rows))
        second = slopes[group, 144, 256]
        change = second-first
        bars = "".join(f'<div class="mode-row"><span>{label}</span>'
                       f'<i style="--score:{100*score:.6f}%"></i><b>{score:.3f}</b></div>'
                       for label, score in (("64 → 144", first), ("144 → 256", second)))
        return f"""<div class="mode-panel mode-{group}">
<svg viewBox="0 0 330 170" role="img" aria-label="{rows} rows of {cols} dots, with opposite edges joined">
<path d="{grid}" fill="none" stroke="currentColor" stroke-width=".8"/>
<g fill="currentColor">{dots}</g></svg>
<div class="mode-scores">{bars}<strong>Score {'rises' if change > 0 else 'falls'} by {abs(change):.2f}</strong></div>
</div>"""

    controls = f"""<fieldset class="mode-choice"><legend>Arrange the last 256 dots</legend>
<input type="radio" name="shape105" id="wide105"><label for="wide105">16 × 16</label>
<input type="radio" name="shape105" id="long105" checked><label for="long105">8 × 32</label>
{panel("square", 16)}{panel("narrow", 8)}</fieldset>"""
    return figure("Same number of dots, different shape", controls,
                  "Start with an 8 by 8 square, then a 12 by 12 square. Switch the last sheet. "
                  "Opposite edges join up. We left those links out of the drawing. "
                  "The first bar shows the score from 64 to 144 dots. The second shows what happens next. "
                  "A full bar stands for a score of one.",
                  gh+rel, "Measured slopes")


def rewind_spread(gh):
    rel = "results/EXP-071d/summary.json"
    report = json.loads((ROOT/rel).read_text(encoding="utf-8"))
    counts = [0]*32
    for value in report["reference"]:
        i = int((value-.92)*200)
        if not .92 <= value < 1.08:
            raise ValueError(value)
        counts[i] += 1
    x = 32 + 3600*(report["ratio"]-.92)
    bars = ['<svg viewBox="0 0 640 259" width="100%" role="img" '
            'aria-label="Histogram of 1999 shuffle trials with observed variance at 98.18 percent">']
    for i, count in enumerate(counts):
        height = 152*count/max(counts)
        bars.append(f'<rect x="{33+18*i}" y="{214-height:.2f}" width="16" height="{height:.2f}" '
                    f'fill="#187c7b"><title>{92+i/2:g} to {92.5+i/2:g}% · {count} trials</title></rect>')
    bars.append(f'<path d="M{x:.2f} 39V218" stroke="#bc3456" stroke-width="4"/>'
                f'<text x="{x:.2f}" y="28" fill="currentColor" text-anchor="middle" font-size="21">'
                f'Gas {100*report["ratio"]:.2f}%</text>')
    for i in range(5):
        bars.append(f'<text x="{32+i*144}" y="248" text-anchor="middle" fill="currentColor" '
                    f'font-size="19">{92+4*i}%</text>')
    bars.append("</svg>")
    intro = ('<p id="spread-test">In a second test we ran 11,264 fresh trials on the same 22 sheets. '
             'We compared runs with the same two counts and the same number of black dots in the crowded half. '
             'How widely did the final counts in that half vary around their group average? '
             'The bars show what happened when we scattered particles at random within each color.</p>')
    return figure("Does the gas vary as much as the shuffle predicts?", intro + "".join(bars),
                  "The line marks the variance of the gas as a percentage of the prediction. Of 1,999 shuffles, 224 gave smaller values. This test gives no reason to reject the shuffle. "
                  "Each bar covers half a percentage point. A perfect match would be 100%.",
                  gh + rel, "All 1,999 reference values")


def illustration(note, gh, charts, movies):
    n = note["n"]
    review = next(url for label, url in note["links"] if label.startswith("Independent review"))
    if n == 7:
        review = dict(note["links"])["Week one review"]
    if n in (15, 16, 17):
        review = dict(note["links"])["Numerical corrections"]
    if n == 1:
        rel = "results/EXP-001/main_summary.csv"
        names = {"lattice_2d":"Grid", "tree":"Tree", "regular":"Equal degree", "small_world":"Small world",
                 "scale_free":"Scale free", "erdos_renyi":"Random", "dynamic_rewiring":"Changing links"}
        rows = [(names[r["family"]], f'{float(r["spearman_geo_mean"]):.3f}')
                for r in csv_rows(rel) if r["metric"] == "d_NVI"]
        return chart(("How well did the distance rankings agree?", 1,
                      "We compare the order of distances from switch histories with the order from paths. Each bar averages 30 starts. A score of 1 means perfect agreement.",
                      sorted(rows, key=lambda x: x[1], reverse=True)), gh+rel)
    if n in (14, 28, 29):
        return diagram(n, review)
    if str(n) in charts:
        return chart(charts[str(n)], review)
    data = gh + "results/" + note["ref"] + "/"
    if n == 105:
        return sheet_limit(gh)
    if n == 99:
        return handles(gh)
    if n == 96:
        base = "research/astra/valence/"
        def minimum(path):
            rows = json.loads((ROOT / base / path).read_text(encoding="utf-8"))
            return min(103680 + row[-2] + 2880*row[-1] for row in rows)
        prices = [minimum("paired/"+name+".json") for name in ("delete", "original", "insert", "both")]
        prices.append(min(minimum(f"oneadd/part{i}.json") for i in range(8)))
        labels = ["One cut", "Unchanged", "One new link", "New and one cut", "New and two cuts"]
        rows = [bar(1.1, label, f"{(cost-min(prices))/1440:.3f}") for label, cost in zip(labels, prices)]
        return figure("Extra energy at the flip", "\n".join(rows),
                      "Each bar compares the cheapest flip under the indicated changes away from dot 0 "
                      "with the best one-cut route. Zero means the route already reaches that cost. "
                      "The five groups include every candidate below 76 on the eight by eight grid.",
                      gh + base + "oneadd/REPORT.md", "Costs and states")
    if n == 94:
        return cut_map(gh)
    if n == 92:
        rel = "research/astra/valence/lift/side8.json"
        routes = json.loads((ROOT / rel).read_text(encoding="utf-8"))["routes"]
        lengths = [len(seq)-1 for seq in routes.values()]
        counts = [bar(28, f"{k} moves", lengths.count(k)) for k in sorted(set(lengths))]
        return figure("Eight moves to join the common route",
                      '<div class="film" data-film="reversal-starts" data-src="data/reversal-starts.js" data-speed="0.9"></div>',
                      "The longest approach on the eight by eight grid, then the ten shared moves. "
                      "Red and blue mark signs. The yellow link opens on move ten and returns on move fifteen. "
                      "Positions help display the measured links. Energy is rounded to three decimal places.",
                      gh + rel, "All 56 starts") + figure("How many starts need each approach?",
                      "".join(counts), "Each bar counts starts by their shortest approach to the common triple "
                      "using two to four links to dots two steps away. One start is already there.",
                      gh + rel, "Path certificates")
    if n == 91:
        return figure("Ten moves to a balanced grid",
                      '<div class="film" data-film="reversal-detour" data-src="data/reversal-detour.js"></div>',
                      "Red and blue mark the signs. The yellow link between 1 and 9 is absent from "
                      "moves two through six. The drawing follows the links in each recorded state. "
                      "Positions are for display. The energy is rounded to three decimal places.",
                      gh + "research/astra/valence/paired/route.json", "All eleven states")
    if n == 90:
        rel = "research/astra/valence/squares/checked.json"
        groups = json.loads((ROOT / rel).read_text(encoding="utf-8"))["groups"]
        case, = [g for g in groups if g["units"] == 631]
        degree, inward = case["A"][1]
        across = [t for t in case["cross"][1] if t >= 0]
        if degree != 5 or len(across) != 1 or case["outside"] != [0, 0]:
            raise ValueError("Check the second row in the 631-unit case")
        # No outside threes. Each remaining link joins a five to a four.
        counts = [inward, *across, 3, 3, 3]
        rows = [bar(3, label, value) for label, value in zip(
            ("To P", "Across", "Outward 1", "Outward 2", "Outward 3"), counts)]
        return figure("Squares on five links at one dot", "\n".join(rows),
                      f"These counts add to {sum(counts)}. The first two come from the second row "
                      "of the 631-unit pattern. Each of the other links goes to a dot with four "
                      "neighbors and needs three squares to stay under the energy limit. "
                      "An odd total makes this pattern impossible.", gh + rel, "Three cases")
    if n == 88:
        rel = "research/astra/valence/shell/bounds.json"
        table = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        rows = [bar(800, " and ".join(pair.split("-")), min(map(int, row["histogram"])))
                for pair, row in table.items()]
        return figure("The smallest extra cost for each pair", "\n".join(rows),
                      "The labels give the number of links at P and Q when they do not touch. "
                      "Each unit adds 1/1440 to the energy above 72. The shortest bar gives "
                      "486 units, or 0.3375. If P and Q touch, one link alone adds at least 900 units.",
                      gh + rel, "All counts")
    if n == 87:
        return curvature_map(gh)
    if note["ref"] == "EXP-070j":
        return spacing_visits(data + "summary.json")
    if n == 98:
        rel = "results/EXP-071b/summary.json"
        records = json.loads((ROOT/rel).read_text(encoding="utf-8"))["rows"]
        dots = ['<svg viewBox="0 0 640 274" role="img" aria-label="Change in the return gap in percentage points. '
                'One of forty changes exceeds five points.">',
                '<rect x="162" y="12" width="360" height="212" fill="#148585" opacity=".10"/>',
                '<path d="M342 12V224" stroke="currentColor" opacity=".5"/>']
        for k in (-5, 0, 5):
            x = 342 + 36*k
            dots.append(f'<text x="{x}" y="253" text-anchor="middle" fill="currentColor">{k:+d}</text>')
        for i, size in enumerate((36, 48, 64)):
            y = 46 + 70*i
            dots.append(f'<text x="5" y="{y+5}" fill="currentColor">{size} dots</text>')
            group = [(key, r) for key, r in records.items() if key.startswith(f"A_{size}_")]
            for j, (key, r) in enumerate(group):
                change = 100*(r["random"]["G"] - r["intrinsic"]["G"])
                x = 342 + 36*change
                offset = 52*((j+.5)/len(group)-.5)
                color = "#117777" if r["pass"] else "#bd355a"
                dots.append(f'<circle cx="{x:.2f}" cy="{y+offset:.2f}" r="4" fill="{color}">'
                            f'<title>{key} {change:+.2f} points</title></circle>')
        dots.append("</svg>")
        return figure("How much did drawing lots change the gap?", "".join(dots),
                      "Each dot is one test of 64 rewinds per rule. The shaded band allows a change of five "
                      "percentage points either way. The red dot at right moved by 6.67 points.",
                      gh + rel, "All 40 tests")
    if n == 102:
        rel = "results/EXP-071c/summary.json"
        records = json.loads((ROOT/rel).read_text(encoding="utf-8"))["rows"]
        rows = []
        for arm, label in (("balanced", "12 and 12"), ("natural", "Nearest half"), ("enriched", "16 and 8")):
            for field, name in (("forecast", "forecast"), ("return", "measured")):
                mean = sum(r[arm][field] for r in records.values()) / len(records)
                rows.append(bar(12, label + " · " + name, round(100*mean, 2)))
        return figure("How much of the starting difference came back?", "".join(rows),
                      "Percent of the original contrast, averaged across 22 sheets. Each sheet had 512 starts "
                      "per preparation. Two sheets missed the one percentage point tolerance in one preparation.",
                      gh + rel, "Every forecast and outcome") + rewind_spread(gh)
    if n == 104:
        rel = "results/EXP-066c/summary.json"
        aggs = json.loads((ROOT / rel).read_text(encoding="utf-8"))["aggregates"]
        film_plate = figure(
            "One 64-dot start: keep links or close the sheet",
            '<div class="film" data-film="exp066c-closure-wall" data-src="data/exp066c-closure-wall.js"></div>',
            "Recorded graphs from seed 0 at 64 dots. Stage one collapses all-to-all weights to 129 binary links; "
            "the cool stage keeps 48.8% with flaws; holding one temperature closes an exact 8x8 Klein bottle "
            "while link overlap drops to 13.3% (12.5% chance). Dot positions help display the links only.",
            gh + "results/EXP-066c/final_graphs.npz",
            "Recorded networks",
        )
        ret_rows = [
            bar(100, "48 dots · cool (0/8 closed)", f"{100 * aggs['af_plaq_cool_N48']['edge_retention_mean']:.1f}%"),
            bar(100, "48 dots · healed (4/8 closed)", f"{100 * aggs['af_plaq_heal_N48']['edge_retention_mean']:.1f}%", "accent"),
            bar(100, "64 dots · cool (0/8 closed)", f"{100 * aggs['af_plaq_cool_N64']['edge_retention_mean']:.1f}%"),
            bar(100, "64 dots · healed (5/8 closed)", f"{100 * aggs['af_plaq_heal_N64']['edge_retention_mean']:.1f}%", "accent"),
            bar(100, "80 dots · cool (5.0x chance)", f"{100 * aggs['af_plaq_cool_N80']['edge_retention_mean']:.1f}%"),
        ]
        rho_rows = [
            bar(1.0, "48 dots · cool distance match", f"{aggs['af_plaq_cool_N48']['rho_S_mean']:.3f}"),
            bar(1.0, "48 dots · closed sheets (4)", f"{aggs['af_plaq_heal_N48']['closed_rho_S_mean']:.3f}", "accent"),
            bar(1.0, "64 dots · cool distance match", f"{aggs['af_plaq_cool_N64']['rho_S_mean']:.3f}"),
            bar(1.0, "64 dots · closed sheets (5)", f"{aggs['af_plaq_heal_N64']['closed_rho_S_mean']:.3f}", "accent"),
            bar(1.0, "80 dots · cool distance match", f"{aggs['af_plaq_cool_N80']['rho_S_mean']:.3f}"),
        ]
        bars_plate = figure(
            "Early links kept and distance match (80 fresh runs)",
            "".join(ret_rows) + "".join(rho_rows),
            "Top five bars: percent of final links already present after stage one (random floor is 16.7%, 12.5%, 10.0%). "
            "Bottom five bars: Spearman correlation of all pairwise distances with stage one. Every one of 16 paired runs dropped under healing.",
            gh + rel,
            "All 80 runs",
        )
        return film_plate + bars_plate
    if n == 106:
        return spectral_shape(gh)
    if n == 111:
        return l1_funnel_256(gh)
    if n == 110:
        return memory(gh)
    if n == 109:
        return patience_256(gh)
    if n == 108:
        rel = "research/geometry/matched/data/recovery.csv"
        rows = [r for r in csv_rows(rel) if r["kind"] == "parity" and r["k"] == "1"]
        if [int(r["n"]) for r in rows] != [64, 100, 144]:
            raise ValueError("Missing or repeated recovery comparison")
        bars = []
        for r in rows:
            for field, label in (("chosen", "chosen"), ("included", "among nearest")):
                bars.append(bar(1, f'{r["n"]} dots, {label}', f'{r[field]}/{r["count"]}'))
        return figure("How often did we find the original sheet?", "".join(bars),
                      "Each pair of bars covers one size after a single distant swap. The first accepts "
                      "one answer in a fixed order. The second accepts every tied answer. Full width means "
                      "all trials. We used 24 swaps on separate copies of each starting shape.",
                      gh + rel, "Recovery counts")
    if n == 107:
        return slip(gh)
    if n == 103:
        return crash(gh)
    if n == 101:
        return first_shapes(gh)
    if n == 100:
        return walkers(gh)
    if n == 97:
        return shapes(gh)
    if n == 95:
        return particles(gh)
    if n == 93:
        return waiting(gh)
    if n == 89:
        return patience(gh)
    if n == 85:
        return growth(gh)
    if n == 84:
        return one_law(gh)
    if n == 83:
        return mixing(data + "curves.npz")
    if n == 81:
        return walker_paths(data + "summary.json")
    if n == 80:
        return arrival(data + "summary.json")
    if n == 79:
        return marked_history(data + "summary.json")
    if n == 78:
        return late_exchange(data + "summary.json")
    if n == 77:
        return history(data + "summary.json")
    if n in (73, 74):
        return differences(n, f"results/{note['ref']}/runs.csv", gh)
    if n in (75, 76):
        path = ROOT / "results" / note["ref"] / "summary.json"
        rows = json.loads(path.read_text(encoding="utf-8"))["runs"]
        arms = ("on" if n == 75 else "alt", "off")
        series = []
        for size in (36, 48):
            for arm in arms:
                runs = [r for r in rows if r["n"] == size and r["arm"] == arm]
                passes = sum(r["final_M"] == 0 and (n == 75 or r["final_F"] == 0) for r in runs)
                label = {"alt":"alternating", "on":"on", "off":"off"}[arm]
                series.append((f"{size} dots · {label}", f"{passes}/{len(runs)}", "accent" if arm == "off" else ""))
        title = "Balanced at the finish" if n == 75 else "Passing both sign checks at round 75"
        return chart((title, 1, "Each mark counts one run. Filled marks show successes, grouped by outcome.", series),
                     data + "summary.json")
    if n == 70:
        rel = "results/EXP-066b/runs.csv"
        rows = [r for r in csv_rows(rel) if r["arm"] == "af_plaq_local"]
        groups = []
        for size in ("48", "64"):
            values = [float(r["edge_retention"])*100 for r in rows if r["n"] == size]
            groups.extend([(size+" dots · mean", f"{sum(values)/len(values):.1f}%"),
                           (size+" dots · lowest", f"{min(values):.1f}%", "accent")])
        return chart(("How many final links came from the first stage?", 100, "Each size had eight runs. Even the lowest share exceeded 42%.", groups), gh+rel)
    if str(n) in movies:
        return films(note, movies[str(n)], gh)
    raise ValueError(f"Choose a figure for notebook entry {n}")

