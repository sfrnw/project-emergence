"""Fixed response to constant curvature. Specification frozen at 6951b8a."""
from fractions import Fraction as Q
import json
from pathlib import Path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"envelope"))
import analyze as env

T = (Q(0), Q(2, 3), Q(6, 7), Q(1))
WEIGHTS = (Q(19, 4), Q(63, 5), Q(147, 5))


def mix(raw, bulk, weight):
    # Old intercept = bulk - g*local, old slope = -g*neighbor.
    scale = weight/env.G
    return [[(scale*(a-b+bulk), bulk+scale*(b-bulk), w) for a, b, w in raw[k]]
            for k in env.GROUPS]


def margin(groups, t):
    x, y = (env.minimum(lines, t) for lines in groups)
    return y-x


def compare(collection):
    if not collection or any(not v for g in collection.values() for v in g):
        raise ValueError("Both classes required at every size")
    parts = {n: [env.hull(lines) for lines in groups] for n, groups in collection.items()}
    cuts = {Q(0), Q(1)}
    for pair in parts.values():
        cuts.update(x for x in env.cuts(pair) if 0 < x < 1)
    points = sorted(cuts)
    cells = []
    for lo, hi in zip(points, points[1:]+[None]):
        for t in ([lo] if hi is None else [lo, (lo+hi)/2]):
            row = {"cell": f"{{{lo}}}" if t == lo else f"({lo},{hi})", "sample": t}
            margins, witnesses = {}, {}
            for n, pair in parts.items():
                values = []
                witnesses[n] = []
                for p, full in zip(pair, collection[n]):
                    a, b, w = env.active(p, t)
                    value = a*t+b
                    assert value == env.minimum(full, t)
                    values.append(value)
                    witnesses[n].append(w)
                margins[n] = values[1]-values[0]
            cells.append(dict(**row, margins=margins, witnesses=witnesses,
                              contact=all(v > 0 for v in margins.values())))
    return cells


def main():
    start = perf_counter()
    data = json.loads((HERE.parent/"results.json").read_text())
    rows = data["graphs"]
    raw = {k: env.lines_for(k, r) for k, r in rows.items()}
    result = {}
    reference = {}
    for weight in WEIGHTS:
        per_graph = {k: mix(raw[k], Q(row["bulk"]), weight) for k, row in rows.items()}
        for k, pair in per_graph.items():
            for i, g in enumerate(env.GROUPS):
                if weight == WEIGHTS[0]:
                    assert env.minimum(pair[i], T[0]) == Q(rows[k]["point"][g])
                elif weight == WEIGHTS[1]:
                    assert env.minimum(pair[i], T[1]) == Q(rows[k]["neighbor"][g])
                else:
                    assert env.minimum(pair[i], T[2]) == env.minimum(raw[k][g], 6)
        counts = {}
        for t in T:
            values = [margin(pair, t)/weight for pair in per_graph.values()]
            assert values == reference.setdefault(t, values)
            counts[str(t)] = [sum(v > 0 for v in values), values.count(0), sum(v < 0 for v in values)]
        out = {"counts": counts}
        print(weight, counts)
        for scope in ("all", "restricted"):
            collection = {}
            for n in (36, 48):
                keys = [k for k, row in rows.items() if row["n"] == n
                        and (scope == "all" or row["restricted"])]
                collection[n] = [[l for k in keys for l in per_graph[k][i]] for i in range(2)]
            if weight == WEIGHTS[2]:
                out[scope] = {n: margin(pair, T[2]) for n, pair in collection.items()}
                assert out[scope][48] == Q(21, 20)
                assert out[scope][36] == (Q(87, 20) if scope == "all" else Q(15, 8))
            else:
                cells = compare(collection)
                out[scope] = cells
                print(scope, [(r["cell"], *map(str, r["margins"].values())) for r in cells])
        result[str(weight)] = out
    with (HERE/"results.json").open("x", encoding="utf-8") as file:
        json.dump(result, file, default=str, indent=2)
        file.write("\n")
    print(f"{perf_counter()-start:.2f} seconds")


if __name__ == "__main__":
    main()
