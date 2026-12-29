"""Verify normalized preferences by exact feasibility and integral transport LPs."""
import importlib.util
import json
import math
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
loader = importlib.util.spec_from_file_location("intervals", HERE.parent / "envelope" / "check.py")
intervals = importlib.util.module_from_spec(loader)
loader.loader.exec_module(intervals)
nx, np, lp = intervals.nx, intervals.np, intervals.lp
WEIGHTS = (Q(19, 4), Q(63, 5), Q(147, 5))
SAMPLES = (Q(0), Q(2, 3), Q(6, 7), Q(1))


def records():
    for suffix in "bc":
        with np.load(lp.ROOT / "results" / f"EXP-062{suffix}" / "final_graphs.npz") as data:
            for n, count in ((36, 10), (48, 8)):
                for i in range(count):
                    tag = f"coupled_2p_N{n}_s{i}__"
                    g = nx.from_numpy_array(data[tag + "A"])
                    s = data[tag + "S"][0]
                    _, raw, z = lp.geometry(g)
                    avg = {u: sum(raw[v] for v in g[u]) / g.degree[u] for u in g}
                    f = sum(int(s[u] == s[v]) for u, v in g.edges)
                    bulk = Q(13, 2) * (2 * f - g.number_of_edges()) + 5 * z
                    bulk += 11 * sum((d - 4)**2 for _, d in g.degree)
                    bulk += 2 * sum(max(0, len(set(g[u]) & set(g[v])) - 2)**2
                                    for u, v in nx.non_edges(g))
                    sector = f == 0 and all(d == 4 for _, d in g.degree)
                    fields = ([], [])
                    for u, v in combinations(g, 2):
                        fields[int(v not in g[u])].append((raw[u] + raw[v], avg[u] + avg[v]))
                    assert all(fields)
                    yield f"{suffix}/{n}/{i}", n, sector, bulk, fields


def integer_lines(lines):
    """Keep every line. Clear denominators jointly for the two classes."""
    scale = math.lcm(*(x.denominator for group in lines for pair in group for x in pair))
    return scale, [[(int(b * scale), int(m * scale)) for b, m in group] for group in lines]


def minimum(lines, t):
    d, k = t.denominator, t.numerator
    return min(d * b + k * m for b, m in lines)


def margin(whole, t):
    scale, (adj, sep) = whole
    return Q(minimum(sep, t) - minimum(adj, t), scale * t.denominator)


def compare(pair):
    assert all(pair)
    full = integer_lines(pair)
    faces = [intervals.feasible(group) for group in pair + [pair[0] + pair[1]]]
    cuts = {Q(0), Q(1)}
    for env in faces:
        cuts.update(x for bounds in env.values() for x in bounds if x is not None and 0 <= x <= 1)
    def test(t):
        scale, complete = full
        vals = [Q(minimum(group, t), scale * t.denominator) for group in complete]
        for expected, env in zip(vals + [min(vals)], faces):
            scores = {b + m * t for (b, m), (lo, hi) in env.items()
                      if lo <= t and (hi is None or t <= hi)}
            assert scores == {expected}
        return vals[1] - vals[0]
    return cuts, test


def label(delta):
    return "contact" if delta > 0 else "tie" if delta == 0 else "separated"


def describe(cuts, test):
    xs = sorted(cuts)
    out = []
    for i, t in enumerate(xs):
        out.append((str(t), label(test(t))))
        if i + 1 < len(xs):
            y = xs[i + 1]
            out.append((f"({t},{y})", label(test((t + y) / 2))))
    return out


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    archive = list(records())
    assert len(archive) == 36
    saved = json.loads((HERE.parent / "results.json").read_text(encoding="utf-8"))["graphs"]
    ratios = {}
    for weight in WEIGHTS:
        pools = {(n, mode): [[], []] for n in (36, 48) for mode in ("full", "restricted")}
        counts = {t: Counter() for t in SAMPLES}
        for code, size, sector, bulk, fields in archive:
            pair = [[(bulk - weight * raw, weight * (raw - avg)) for raw, avg in group]
                    for group in fields]
            full = integer_lines(pair)
            for t in SAMPLES:
                delta = margin(full, t)
                assert delta / weight == ratios.setdefault((code, t), delta / weight)
                counts[t][label(delta)] += 1
            if weight != WEIGHTS[2]:
                model, t = ("point", Q(0)) if weight == WEIGHTS[0] else ("neighbor", Q(2, 3))
                for side, lines in zip(("adjacent", "separated"), full[1]):
                    assert Q(minimum(lines, t), full[0] * t.denominator) == Q(saved[code][model][side])
            for mode in (("full", "restricted") if sector else ("full",)):
                for group, lines in zip(pools[size, mode], pair):
                    group.extend(lines)
        print("weight", weight, [(str(t), dict(counts[t])) for t in SAMPLES])
        for mode in ("full", "restricted"):
            for n, k in ((36, 7 if mode == "restricted" else 20),
                         (48, 4 if mode == "restricted" else 16)):
                pair = pools[n, mode]
                assert sum(map(len, pair)) == math.comb(n, 2) * k
            if weight == WEIGHTS[2]:
                d = [margin(integer_lines(pools[n, mode]), Q(6, 7)) for n in (36, 48)]
                assert d == [Q(87, 20) if mode == "full" else Q(15, 8), Q(21, 20)]
                print("positive control", mode, d)
                continue
            a, x = compare(pools[36, mode])
            b, y = compare(pools[48, mode])
            print(mode, 36, describe(a, x))
            print(mode, 48, describe(b, y))
            print(mode, "smaller margin across sizes", describe(a | b, lambda t: min(x(t), y(t))))
            print(mode, "margins", [(str(t), str(x(t)), str(y(t))) for t in SAMPLES])


if __name__ == "__main__":
    main()
