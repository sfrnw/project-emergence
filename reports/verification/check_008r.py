"""Integer replay of EXP-008r. No experiment runner or Fraction arithmetic."""
import json
import numpy as np

from check_008m import check
from check_008p import check_rational, lattice, target, top_set
from check_008q import ROOT, CASES, advance, minimum_gap, verify_graphs

DATA = ROOT / "EXP-008r"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def run():
    with np.load(ROOT / "EXP-008p/4.npz") as f:
        p, w0, d0 = f["priority"], f["W"], f["drive"]
    with np.load(ROOT / "EXP-008n/long_4.npz") as f:
        mi = f["MI"][8]
    source = ROOT / "EXP-008q"
    with np.load(source / "graphs.npz") as f:
        masks, k, drives = f["selected"], f["K"], f["drive"]
    check(np.array_equal(p, p.T) and np.all(p >= 0) and not p.diagonal().any(), "priorities")
    ix = np.nonzero(np.triu(p, 1))
    ends = list(zip(*map(list, (ix[0].tolist(), ix[1].tolist()))))
    incidence = [{e for e, edge in enumerate(ends) if v in edge} for v in range(64)]
    priority = p[ix].tolist()
    check(len(set(priority)) == 320 and all(len(s) == 10 for s in incidence), "support")
    check(len(masks) == 2 and np.array_equal(d0, drives[0]), "baseline")
    keys, targets, err, marginal = verify_graphs((masks,k,drives), ix, ends,p,mi)
    original, switched = list(keys)
    diff = set(np.flatnonzero(drives[0][ix] != drives[1][ix]))
    groups = [original-switched, switched-original, diff-(original ^ switched)]
    check([len(g) for g in groups] == [1,1,31] and len(diff)==33, "group counts")

    def labels(indices):
        return [list(ends[i]) for i in sorted(indices)]

    summary = read(DATA / "summary.json")
    check([labels(g) for g in groups] == summary["groups"], "group labels")
    check(labels(groups[0]) == [[14,47]] and labels(groups[1]) == [[41,47]], "swap")
    check(0 < summary["elapsed_seconds"] <= 180 and
          sum(f.stat().st_size for f in DATA.iterdir()) < 10_000_000, "budget")
    paths = read(source / "paths.json")
    gaps = read(source / "summary.json")["exact_gaps"]
    initial = [float(x).as_integer_ratio() for x in w0[ix]]
    baseline = lattice(d0[ix])[0]
    starts = []
    for u,v,sign in CASES:
        pulse = [100*x for x in baseline]
        e = ends.index((u,v))
        pulse[e] += sign*baseline[e]
        starts.append(advance(initial, target(pulse, ends)))

    outcomes = {}
    counts = {}
    min_gap = float("inf")
    for number in range(8):
        arm = format(number,"03b")
        rows = read(DATA / f"arm_{arm}.json")
        check(len(rows)==6, arm)
        changed = set().union(*(g for bit,g in zip(arm, groups) if bit=="1"))
        # Normalize both endpoints over the entire hybrid array.
        d = [drives[int(e in changed),u,v] for e,(u,v) in enumerate(ends)]
        hybrid = target(lattice(d)[0], ends)
        outcomes[arm] = []
        counts[arm] = []
        for j,w in enumerate(starts):
            row = rows[j]
            path, changes, previous = [0], [], original
            for t in range(1,61):
                top = [top_set(es,w,priority) for es in incidence]
                mutual = frozenset(e for e,(u,v) in enumerate(ends) if e in top[u] and e in top[v])
                graph = keys[mutual]  # Third-graph exits would invalidate this completed panel.
                path.append(graph)
                if previous != mutual:
                    changes.append(dict(tick=t, added=labels(mutual-previous), removed=labels(previous-mutual)))
                    previous = mutual
                b = targets[0] if not graph else hybrid
                state = minimum_gap(w,top,incidence)
                goal = minimum_gap(b,top,incidence)
                if min(state[0],goal[0]) > 0:
                    break
                w = advance(w,b)
            else:
                raise ValueError(f"Unresolved {arm} case {j}")
            check(row["changes"] == changes and path == row["path"] and row["tick"]==t
                  and row["graph"]==graph and row["outcome"]==str(graph), (arm,j))
            for val,pair in zip(row["exact_gaps"],(state,goal),strict=True):
                check_rational(val,pair)
                min_gap = min(min_gap, pair[0]/pair[1])
            if number in (0,7):
                name = ("D" if number else "F")+str(j)
                check(path==paths[name] and row["exact_gaps"]==gaps[name], name)
            if j>=4:
                check(graph==0, "Control")
            outcomes[arm].append(graph)
            counts[arm].append(t)
    success = {a for a,r in outcomes.items() if all(r[:4])}
    minimal = {a:"minimal" for a in success if not any(
        set(i for i,c in enumerate(b) if c=="1") < set(i for i,c in enumerate(a) if c=="1")
        for b in success)}
    enough = "110" in success
    needed = not any(outcomes["001"][:4])
    def verdict(ok):
        return "observed" if ok else "refuted"
    check(summary["H053a_pass"] and summary["minimal"]==minimal and
          summary["sufficient"]==verdict(enough) and summary["necessary"]==verdict(needed)
          and summary["switched"]=={a:verdict(a in success) for a in outcomes}
          and summary["H053b"]==verdict(enough and needed), "decisions")
    return dict(paths=48, exact_terminal_gaps=96, min_gap=min_gap, outcomes=outcomes,
                ticks=counts, minimal=minimal, H053a=True, H053b=verdict(enough and needed),
                max_k_error=err, max_marginal_error=marginal)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
