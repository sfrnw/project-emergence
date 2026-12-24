"""EXP-008q independent integer state replay and shortest-path transport check."""
import csv
import json
from math import gcd
from pathlib import Path

import numpy as np

from check_008m import check, compare, curvature
from check_008p import check_rational, lattice, target, top_set

ROOT = Path(__file__).resolve().parents[2] / "results"
DATA = ROOT / "EXP-008q"
CASES = [(14, 27, 1), (14, 47, -1), (22, 41, -1),
         (41, 47, 1), (14, 27, 0), (41, 47, -1)]


def reduced(a, b):
    div = gcd(a, b)
    return a//div, b//div


def advance(w, b):
    # Independent integer numerators and denominators, reduced per edge.
    return [reduced(13*x*v+7*u*y, 20*y*v) for (x, y), (u, v) in zip(w, b)]


def minimum_gap(values, memberships, incidence):
    # Test every included/excluded pair explicitly, not just sorted cutoffs.
    best = None
    for inside, all_edges in zip(memberships, incidence):
        outside = all_edges - inside
        for i in inside:
            a, b = values[i]
            for j in outside:
                c, d = values[j]
                x, y = a*d-b*c, b*d
                if best is None or x*best[1] < best[0]*y:
                    best = x, y
    return reduced(*best)


def decoded(value):
    return value.lower() in ("true", "1")


def verify_graphs(archives, ix, ends, p, mi):
    selected, k, drives = archives
    n = len(selected)
    check(selected.shape == k.shape == drives.shape == (n, 64, 64)
          and selected.dtype == bool, "Invalid graph arrays")
    keys, targets = {}, []
    max_k = max_margin = 0.
    for idx, (a, old, coeff) in enumerate(zip(selected, k, drives)):
        check(np.array_equal(a, a.T) and not a[p == 0].any()
              and a.sum(axis=1).max() <= 6, "Invalid mutual mask")
        key = frozenset(np.flatnonzero(a[ix]))
        check(key and key not in keys, "Missing or duplicate graph")
        keys[key] = idx
        fresh, err = curvature(a)
        compare(old, fresh, f"K graph {idx}", 1e-8)
        max_k = max(max_k, float(abs(old-fresh).max()))
        max_margin = max(max_margin, err)
        recomputed = (mi+1e-6)**1.5 * np.exp(-1.6*old) * (p > 0)
        check(np.array_equal(coeff, recomputed) and np.array_equal(coeff, coeff.T)
              and np.isfinite(coeff).all() and (coeff[ix] > 0).all(), "Drive source")
        targets.append(target(lattice(coeff[ix])[0], ends))
    return keys, targets, max_k, max_margin


def run():
    with np.load(ROOT / "EXP-008p" / "4.npz") as f:
        initial, p, nominal = f["W"], f["priority"], f["drive"]
    with np.load(ROOT / "EXP-008n" / "long_4.npz") as f:
        mi = f["MI"][8]
    with np.load(DATA / "graphs.npz") as f:
        arrays = (f["selected"], f["K"], f["drive"])
    check(np.array_equal(arrays[2][0], nominal), "Nominal coefficient mismatch")
    ix = np.nonzero(np.triu(p, 1))
    ends = list(zip(ix[0].tolist(), ix[1].tolist()))
    check(len(ends) == 320, "Candidate count")
    priority = p[ix].tolist()
    incidence = [set() for _ in range(64)]
    for e, (i, j) in enumerate(ends):
        incidence[i].add(e)
        incidence[j].add(e)
    keys, targets, max_k, max_margin = verify_graphs(arrays, ix, ends, p, mi)
    w0 = [float(x).as_integer_ratio() for x in initial[ix]]
    d0, _ = lattice(nominal[ix])

    def memberships(w):
        direct = [top_set(edges, w, priority) for edges in incidence]
        mutual = frozenset(e for e, (i, j) in enumerate(ends)
                           if e in direct[i] and e in direct[j])
        return direct, mutual

    start, original = memberships(w0)
    check(keys[original] == 0, "Graph zero")
    removed, added = ends.index((14, 47)), ends.index((41, 47))
    check(removed in original and added not in original, "Initial switched edges")
    paths = json.loads((DATA / "paths.json").read_text(encoding="utf-8"))
    summary = json.loads((DATA / "summary.json").read_text(encoding="utf-8"))
    check(0 < summary["elapsed_seconds"] <= 180, "Time budget")
    check(sum(f.stat().st_size for f in DATA.rglob("*") if f.is_file()) < 10_000_000,
          "Primary storage budget")
    with (DATA / "decisions.csv").open(encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    table = {r["arm"]+r["case"]: r for r in rows}
    check(len(rows) == len(table) == len(paths) == 12, "Invalid case count")
    outcomes = {}
    seen = {0}
    for case, (i, j, sign) in enumerate(CASES):
        pulse = [100*x for x in d0]
        pulse[ends.index((i, j))] += sign*d0[ends.index((i, j))]
        first = advance(w0, target(pulse, ends))
        first_dir, first_mut = memberships(first)
        check((first_dir != start) == (case != 4), "First directed outcome")
        check((first_mut ^ original) == ({removed, added} if case < 4 else set()),
              "First mutual outcome")
        for arm in "DF":
            label = arm+str(case)
            row = table[label]
            path = [0]
            w = first
            for tick in range(1, 61):
                direct, mutual = memberships(w)
                graph = keys[mutual]
                path.append(graph)
                seen.add(graph)
                choice = targets[graph if arm == "D" else 0]
                state = minimum_gap(w, direct, incidence)
                goal = minimum_gap(choice, direct, incidence)
                certified = state[0] > 0 and goal[0] > 0
                if certified or tick == 60:
                    break
                w = advance(w, choice)
            check(path == paths[label], label + " path")
            check_rational(summary["exact_gaps"][label][0], state)
            check_rational(summary["exact_gaps"][label][1], goal)
            check(tick == int(row["tick"]) and graph == int(row["graph"]) and
                  certified == decoded(row["certified"]), label + " certificate")
            for key, (x, y) in (("state_gap", state), ("target_gap", goal)):
                check(x/y == float(row[key]), label + " " + key)
            changed = sorted(mutual ^ original)
            switched = removed not in mutual and added in mutual
            check(len(changed) == int(row["difference"]) and switched == decoded(row["switched"]),
                  label + " terminal status")
            outcomes[label] = dict(tick=tick, certified=certified, graph=graph,
                                   changes=[t for t in range(1, len(path)) if path[t] != path[t-1]],
                                   state_gap=state[0]/state[1], target_gap=goal[0]/goal[1],
                                   switched=switched, added=[ends[e] for e in changed if e in mutual],
                                   removed=[ends[e] for e in changed if e in original])
    check(seen == set(range(len(keys))), "Unused graph")
    controls = all(r["certified"] and r["graph"] == 0 for key, r in outcomes.items()
                   if key.startswith("F") or key in ("D4", "D5"))
    witnesses = [outcomes[f"D{i}"] for i in range(4)]
    hits = sum(r["certified"] and r["switched"] for r in witnesses)
    open_cases = [key for key, r in outcomes.items() if not r["certified"]]
    outcome = ("blocked" if not controls else
               "refuted" if any(r["certified"] and not r["switched"] for r in witnesses)
               else "observed" if hits == 4 else "unresolved")
    check(controls == summary["H052a_pass"] and outcome == summary["H052b"], "Summary")
    return dict(graphs=len(keys), max_k_error=max_k, max_margin_error=max_margin,
                H052a=controls, H052b=outcome, D_retained=hits, open_cases=open_cases, outcomes=outcomes)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
