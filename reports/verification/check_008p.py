"""EXP-008p verifier. Integer lattice coordinates, no Fraction or runner imports."""
import csv
import json
from pathlib import Path

import numpy as np
from scipy.stats import beta

ROOT = Path(__file__).resolve().parents[2] / "results"
DATA = ROOT / "EXP-008p"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def lattice(arr):
    """Scale all binary64 values into one exact integer coordinate system."""
    pairs = [float(x).as_integer_ratio() for x in arr]
    q = max(b for _, b in pairs)
    return [a*(q//b) for a, b in pairs], q


def less(a, b):
    return a[0]*b[1] < a[1]*b[0]


def difference(a, b):
    return a[0]*b[1] - a[1]*b[0], a[1]*b[1]


def extreme(values, minimum):
    it = iter(values)
    best = next(it)
    for item in it:
        if less(item, best) == minimum:
            best = item
    return best


def target(d, ends, factor=0, scale=1):
    """Signed simultaneous own-edge and competitor extremes. Scale cancels."""
    sums = [0]*64
    for x, (i, j) in zip(d, ends):
        sums[i] += x
        sums[j] += x
    out = []
    for x, (i, j) in zip(d, ends):
        own = x*(scale + factor)
        # Taking the larger incident total implements the smaller proposal.
        competitors = max(sums[i], sums[j])-x
        total = own + competitors*(scale - factor)
        out.append((17, 80) if 4*own >= total else (17*own, 20*total))
    return out


def gaps(included, excluded, low, high):
    return [difference(extreme((low[e] for e in yes), True),
                       extreme((high[e] for e in no), False))
            for yes, no in zip(included, excluded)]


def top_set(edges, values, priorities):
    selected = set()
    for e in edges:
        a, b = values[e]
        superior = 0
        for f in edges:
            x, y = values[f]
            diff = x*b - a*y
            if diff > 0 or (diff == 0 and priorities[f] > priorities[e]):
                superior += 1
        if superior < 6:
            selected.add(e)
    return selected


def census(w, q, d, ends, priority, incoming, yes, no, mutual, edge, sign):
    changed = [100*x for x in d]
    changed[edge] += sign*d[edge]
    b = target(changed, ends)
    # Vertices with strictly preserved target memberships are certified at
    # every intermediate time. Re-rank the remaining vertices at every tick.
    uncertain = [i for i, g in enumerate(gaps(yes, no, b, b)) if g[0] <= 0]
    if not uncertain:
        return 0, 0
    touched = set().union(*(incoming[i] for i in uncertain))
    directed = 0
    for t in range(1, 41):
        r = 13**t
        u = q*(20**t-r)
        # W(t) multiplied by q*20**t preserves comparisons.
        values = {e: (r*w[e]*b[e][1] + u*b[e][0], b[e][1]) for e in touched}
        current = yes.copy()
        for i in uncertain:
            current[i] = top_set(incoming[i], values, priority)
        if current == yes:
            continue
        directed = directed or t
        for e in touched:
            i, j = ends[e]
            if (e in current[i] and e in current[j]) != (e in mutual):
                return directed, t
    return directed, 0


def check_rational(text, pair):
    a, _, b = text.partition("/")
    check(int(a)*pair[1] == int(b or "1")*pair[0], f"Exact gap {text}")


def audit_seed(seed, row, interventions, summary):
    with np.load(ROOT / "EXP-008o" / f"D_{seed}.npz") as source:
        initial = source["W"][100]
        k = source["K"][100]
        mask = source["selected"][100]
    with np.load(ROOT / "EXP-008n" / f"long_{seed}.npz") as source:
        p, mi = source["priority"], source["MI"][8]
    raw = np.where(p > 0, (mi+1e-6)**1.5 * np.exp(-1.6*k), 0.)
    with np.load(DATA / f"{seed}.npz") as saved:
        for key, src in (("W", initial), ("priority", p), ("drive", raw)):
            check(np.array_equal(saved[key], src), f"{seed} {key} source")
            check(np.array_equal(src, src.T) and np.isfinite(src).all() and
                  np.all(src[p > 0] > 0) and np.all(src[p == 0] == 0), key)
    ix = np.nonzero(np.triu(p, 1))
    ends = list(zip(ix[0].tolist(), ix[1].tolist()))
    priority = p[ix].tolist()
    check(len(ends) == len(set(priority)) == 320, "Candidate count or priority collision")
    w, q = lattice(initial[ix])
    d, _ = lattice(raw[ix])
    incoming = [set() for _ in range(64)]
    for e, (i, j) in enumerate(ends):
        incoming[i].add(e)
        incoming[j].add(e)
    start = [(x, q) for x in w]
    yes = [top_set(edges, start, priority) for edges in incoming]
    no = [edges - keep for edges, keep in zip(incoming, yes)]
    check(all(len(x) == 6 and len(y) == 4 for x, y in zip(yes, no)), "Support")
    mutual = {e for e, (i, j) in enumerate(ends) if e in yes[i] and e in yes[j]}
    check(mutual == set(np.flatnonzero(mask[ix])) and len(mutual)*2 == mask.sum(), "W100 ranks")
    start_gap = extreme(gaps(yes, no, start, start), True)
    check(start_gap[0] > 0, "Initial cutoff tie")
    check(summary["seed"] == seed, "Seed order")
    check_rational(summary["initial_gap"], start_gap)
    guard = {}
    for scale in [1] + [10**j for j in range(12, 0, -1)]:
        sign = int(scale > 1)
        lo = target(d, ends, -sign, scale)
        hi = target(d, ends, sign, scale)
        guard[scale] = extreme([start_gap, *gaps(yes, no, lo, hi)], True)
        key = "0" if scale == 1 else f"1/{scale}"
        check_rational(summary["exact_gaps"][key], guard[scale])
    passing = [1/den for den, value in guard.items() if den > 1 and value[0] > 0]
    margins = dict(start_gap=start_gap, nominal_gap=guard[1], guard_gap=guard[10**8])
    report = {name: x/y for name, (x, y) in margins.items()}
    report["radius"] = max(passing, default=0.)
    for name, value in report.items():
        check(float(row[name]) == value, f"{seed} {name} mismatch: {row[name]} vs {value}")
    report["grid_gap"] = {("0" if den == 1 else f"1/{den}"): x/y for den, (x, y) in guard.items()}
    report["exact_gaps"] = {name: list(pair) for name, pair in margins.items()}
    count_d = count_m = 0
    witness = None
    for e, (i, j) in enumerate(ends):
        for sign in (-1, 1):
            ticks = census(w, q, d, ends, priority, incoming, yes, no, mutual, e, sign)
            expected = interventions[seed, i, j, sign]
            check(ticks == expected, f"{seed} edge {i},{j} sign {sign}: {ticks} vs {expected}")
            count_d += int(ticks[0] > 0)
            count_m += int(ticks[1] > 0)
            if ticks[1] and witness is None:
                witness = dict(i=i, j=j, sign=sign, directed=ticks[0], mutual=ticks[1])
    check(count_d == int(row["directed_count"]) and count_m == int(row["mutual_count"]),
          f"Seed {seed} perturbation counts")
    check(summary["first_witness"] == (list(witness.values()) if witness else None),
          f"Seed {seed} first witness")
    report.update(directed_count=count_d, mutual_count=count_m, first_witness=witness)
    return report


def read(name):
    with (DATA / name).open(encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def run():
    summary = json.loads((DATA / "summary.json").read_text(encoding="utf-8"))
    check(0 < summary["elapsed_seconds"] <= 180, "Primary time budget")
    check(sum(f.stat().st_size for f in DATA.rglob("*") if f.is_file()) < 10_000_000,
          "Primary storage budget")
    # Eight-node control has six drives of 1 and one of 1/4 per row.
    # Its crossed endpoints' target difference is 0.102, initial gap 0.75.
    swap = next(t for t in range(1, 41) if 750*13**t < 102*(20**t-13**t))
    check(summary["swap_tick"] == swap, "Swap control")
    check(gaps([{0}], [{1}], [(1, 1)]*2, [(1, 1)]*2)[0][0] == 0, "Tie control")
    rows = read("decisions.csv")
    table = {int(row["seed"]): row for row in rows}
    check(len(rows) == len(table) == 6, "Seed coverage")
    rows = read("perturbations.csv")
    interventions = {tuple(int(row[k]) for k in ("seed", "i", "j", "sign")):
                     (int(row["directed"]), int(row["mutual"])) for row in rows}
    check(len(interventions) == len(rows) == 3840, "Perturbation coverage")
    results = [audit_seed(s, table[s], interventions, summary["seeds"][s]) for s in range(6)]
    n = sum(r["mutual_count"] > 0 for r in results)
    interval = [float(beta.ppf(.025, n, 7-n)) if n else 0,
                float(beta.ppf(.975, n+1, 6-n)) if n < 6 else 1]
    certified = all(r["exact_gaps"]["guard_gap"][0] > 0 for r in results)
    check(summary["H051a_certified"] == certified and summary["H051b_count"] == n
          and summary["H051b_pass"] == (n >= 5), "Summary verdict")
    check(np.allclose(summary["interval"], interval, atol=1e-12, rtol=0), "Interval")
    return dict(seeds=results, perturbations=len(rows), H051b_count=n, interval=interval,
                H051a_certified=certified, exact_grid_comparisons=78, swap_tick=swap)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
