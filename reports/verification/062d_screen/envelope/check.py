"""Independent solution by feasible intervals of individual candidate lines."""
import importlib.util
import json
import math
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
loader = importlib.util.spec_from_file_location("lpcheck", HERE.parent / "check.py")
lp = importlib.util.module_from_spec(loader)
loader.loader.exec_module(lp)
nx, np = lp.nx, lp.np
J = Q(21, 5)


def feasible(lines):
    """Intersect all pairwise non-strict constraints, retaining even singletons."""
    heights = {}
    for b, m in lines:
        heights[m] = min(heights.get(m, b), b)
    active = {}
    for m, b in heights.items():
        left, right = Q(0), None
        for slope, value in heights.items():
            if slope == m:
                continue
            x = (value - b) / (m - slope)
            if slope > m:
                left = max(left, x)
            elif right is None or x < right:
                right = x
            if right is not None and left > right:
                break
        else:
            active[b, m] = left, right
    return active


def probe(groups):
    if not all(groups):
        raise ValueError("Missing feasible class")
    envelopes = [feasible(lines) for lines in groups]
    points = {x for env in envelopes + [feasible(groups[0] + groups[1])]
              for bounds in env.values() for x in bounds if x is not None}
    signs = []
    for x, y in zip(sorted(points), sorted(points)[1:] + [None]):
        for sample in (x, x + 1 if y is None else (x + y) / 2):
            scores = []
            for full, envelope in zip(groups, envelopes):
                best = min(b + m * sample for b, m in full)
                active = [(b, m) for (b, m), (lo, hi) in envelope.items()
                          if lo <= sample and (hi is None or sample <= hi)]
                assert active and all(b + m * sample == best for b, m in active)
                if y is None and sample > x:
                    assert all(m == min(slope for _, slope in full) for _, m in active)
                scores.append(best)
            sign = "contact" if scores[0] < scores[1] else "tie" if scores[0] == scores[1] else "apart"
            signs.append((x, x if sample == x else y, sign))
    return envelopes, signs


def sources():
    pools = {(size, group): ([], []) for size in (36, 48) for group in ("all", "restricted")}
    pools[48, "b5"] = ([], [])
    for archive in "bc":
        with np.load(lp.ROOT / "results" / f"EXP-062{archive}" / "final_graphs.npz") as data:
            for n, k in ((36, 10), (48, 8)):
                for seed in range(k):
                    key = f"coupled_2p_N{n}_s{seed}__"
                    g = nx.from_numpy_array(data[key + "A"])
                    spin = data[key + "S"][0]
                    _, raw, squares = lp.geometry(g)
                    avg = {u: sum(raw[w] for w in g[u]) / g.degree[u] for u in g}
                    spin_products = [int(spin[u]) * int(spin[v]) for u, v in g.edges]
                    bulk = Q(13, 2) * sum(spin_products) + 5 * squares
                    bulk += 11 * sum((deg - 4)**2 for _, deg in g.degree)
                    bulk += 2 * sum(max(0, len(set(g[u]) & set(g[v])) - 2)**2
                                    for u, v in nx.non_edges(g))
                    groups = ["all"]
                    if all(d == 4 for _, d in g.degree) and max(spin_products) == -1:
                        groups.append("restricted")
                    if (archive, n, seed) == ("b", 48, 5):
                        groups.append("b5")
                    for u, v in combinations(g, 2):
                        b = bulk - J * (raw[u] + raw[v])
                        m = -J * (avg[u] + avg[v])
                        for label in groups:
                            pools[n, label][int(v not in g[u])].append((b, m))
    return pools


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    crossing = probe(([(Q(0), Q(1))], [(Q(1), Q(0))]))[1]
    assert [s for _, _, s in crossing] == ["contact", "contact", "tie", "apart"]
    tie = probe(([(Q(1), Q(0))], [(Q(1), Q(0))]))[1]
    assert all(s == "tie" for _, _, s in tie)
    pools = sources()
    previous = json.loads((HERE.parent / "results.json").read_text(encoding="utf-8"))
    wins = {}
    for (size, label), pair in pools.items():
        env, signs = probe(pair)
        wins[size, label] = [(a, b) for a, b, s in signs if s == "contact"]
        row = (previous["graphs"]["b/48/5"]["neighbor"] if label == "b5"
               else previous["summary"]["neighbor"][str(size)][label])
        print(size, label, "graphs", sum(map(len, pair)) // math.comb(size, 2))
        for name, lines, active in zip(("adjacent", "separated"), pair, env):
            prev = row[name] if label == "b5" else row[name]["energy"]
            assert min(b + 2 * m for b, m in lines) == Q(prev)
            print(name, [(str(b), str(m), str(lo), str(hi)) for (b, m), (lo, hi) in active.items()])
        print([(str(a), str(b), s) for a, b, s in signs])
    for label in ("all", "restricted"):
        cuts = sorted({v for size in (36, 48) for bounds in wins[size, label]
                       for v in bounds if v is not None} | {Q(0)})
        def good(x):
            return all(any(a == b == x or (a < x and (b is None or x < b))
                           for a, b in wins[size, label]) for size in (36, 48))
        print(label, "simultaneous strict contact",
              [(str(x), str(y), good(x), good(x + 1 if y is None else (x + y) / 2))
               for x, y in zip(cuts, cuts[1:] + [None])])


if __name__ == "__main__":
    main()
