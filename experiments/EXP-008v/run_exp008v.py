"""EXP-008v all-to-all backbone. Frozen design in SPECIFICATION.md."""
import json
import time
import traceback
from concurrent.futures import ProcessPoolExecutor

import networkx as nx
import numpy as np
import pandas as pd
from scipy.stats import binomtest

import engine as g
import obstruction as o

OUT = g.ROOT/"results/EXP-008v"
ARMS = {"A": (64, 16, 1.6, range(12)), "B": (128, 16, 1.6, range(6)), "C": (256, 16, 1.6, range(4)),
        "D": (64, 4, 1.6, range(12)), "E": (64, 16, 0., range(12)), "F": (64, 16, 1.6, range(100, 106))}
CHECKPOINTS = [80, 90, 100, 110, 120]
SAVED = [0, 1, 5, 6, *CHECKPOINTS[:-1], 119, 120]


def stream(n, seed, t):
    return int(np.random.SeedSequence([834, n, seed, t]).generate_state(1)[0])


def simulate(job):
    arm, seed = job
    n, slots, eta, _ = ARMS[arm]
    w, p = g.complete_start(n, seed, 833, spread=0. if arm == "F" else .03)
    hist, edges, cap = g.run(w, p, slots, 1.5, eta, "linear", "live", stream=lambda t: stream(n, seed, t))
    check(hist, edges, n)
    return arm, seed, hist[SAVED], p[edges], cap, (hist >= cap/2).sum(1)


def check(hist, edges, n):
    if not np.isfinite(hist).all() or (hist < 0).any():
        raise ValueError("Invalid weights")
    rows = np.zeros((len(hist), n))
    for t, w in enumerate(hist):
        rows[t] = np.bincount(np.concatenate(edges), np.tile(w, 2), minlength=n)
    if rows.max() > .8755+1e-12 or rows[1:].max() > .65*.0255+.85+1e-12:
        raise ValueError(f"Row budget {rows.max()}")


def measure(hist, cap, n, cut=.5, nulls=20):
    edges = np.triu_indices(n, 1)
    s = hist[[SAVED.index(t) for t in CHECKPOINTS]] >= cut*cap
    final = s[-1]
    if not final.any():
        raise ValueError("Empty backbone")
    a = g.dense(final, edges, n)
    big = g.largest(a)
    row = dict(edges=int(final.sum()), degree=float(2*final.sum()/n), component=len(big), C=len(big)/n,
               R=float(s.all(0).sum()/final.sum()), max_degree=int(a.sum(1).max()),
               at_cap=int(g.dense(hist[-1] >= cap*(1-1e-9), edges, n).sum(1).max()))
    if nulls:
        k = g.base()["curvature"](a)[edges][final]
        row.update(flat=float((abs(k) <= .15).mean()), curvature_sd=float(k.std()), curvature_mean=float(k.mean()),
                   clustering=nx.average_clustering(big))
        row.update(structure(big, nulls))
    return row


def structure(big, nulls=20):
    """Two-core index and distances against connected degree-preserving rewirings of the component."""
    mine, shape = o.summary(big), g.shape(big)
    out = dict(core=mine["core"], index=mine["index"], gap=mine["gap"], distance=mine["distance"],
               triangles=shape["triangles"], squares=shape["squares"], diameter=shape["diameter"])
    ref = []
    if big.number_of_nodes() > 17 and mine["core"] >= 3:
        for r in range(nulls):
            h = g.rewired(big, r)
            ref.append({**o.summary(h), **{k: v for k, v in g.shape(h).items() if k in ("triangles", "squares")}})
    for key in ("index", "distance", "triangles", "squares"):
        out["null_"+key] = float(np.mean([v[key] for v in ref])) if ref else None
    out["distance_ratio"] = out["distance"]/out["null_distance"] if ref else None
    return out


def interval(n, total):
    return list(binomtest(n, total).proportion_ci())


def decide(df):
    sizes = {a: len(ARMS[a][3]) for a in ARMS}
    if df.groupby("arm").seed.nunique().to_dict() != sizes or len(df) != sum(sizes.values()):
        raise ValueError("Incomplete runs")
    d = {a: df[df.arm == a] for a in ARMS}
    good = {a: int(((d[a].C >= .9) & (d[a].R >= .9) & (d[a].degree <= 6)).sum()) for a in "ABCF"}
    small = int((d["D"].component <= 16).sum())
    clique = int((d["E"].component <= 17).sum())
    near = {a: int((d[a].distance_ratio.astype(float) <= 1.05).sum()) for a in "ABC"}
    ratio = float(d["C"]["index"].median()/d["A"]["index"].median())
    return dict(H057a=dict(connected=good["A"], fragmented=small, ci=[interval(good["A"], 12), interval(small, 12)],
                           passed=good["A"] >= 11 and small >= 11),
                H057b=dict(B=good["B"], C=good["C"], ci=[interval(good["B"], 6), interval(good["C"], 4)],
                           passed=good["B"] >= 5 and good["C"] == 4),
                H057c=dict(count=clique, ci=interval(clique, 12), passed=clique >= 11),
                H057d=dict(near_random=near, index_ratio=ratio,
                           ci={a: interval(near[a], sizes[a]) for a in "ABC"},
                           passed=near["A"] >= 11 and near["B"] >= 5 and near["C"] == 4 and ratio >= .85),
                equal_start_reference=good["F"])


def controls():
    rows = []
    for dim, side in ((2, 8), (2, 12), (2, 16), (3, 4), (3, 6)):
        t = nx.convert_node_labels_to_integers(nx.grid_graph([side]*dim, periodic=True))
        rows.append(dict(name=f"torus{dim}", n=len(t), **structure(t)))
        if side > 4 and rows[-1]["distance_ratio"] <= 1.05:
            raise ValueError("Torus control not separated")
    for n in (64, 128, 256):
        rows.append(dict(name="random4", n=n, **structure(nx.random_regular_graph(4, n, seed=n))))
    return rows


def main(workers=8):
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    rows, cuts = [], []
    try:
        ref = controls()
        jobs = [(a, s) for a in "CBAFDE" for s in ARMS[a][3]]
        with ProcessPoolExecutor(workers) as pool:
            for arm, seed, hist, priority, cap, counts in pool.map(simulate, jobs):
                n = ARMS[arm][0]
                np.savez_compressed(OUT/f"{arm}_{seed}.npz", W=hist, epochs=SAVED, priority=priority, cap=cap,
                                    saturated_count=counts)
                rows.append(dict(arm=arm, seed=seed, n=n, **measure(hist, cap, n)))
                for cut in (.25, .75):
                    r = measure(hist, cap, n, cut, nulls=0)
                    cuts.append(dict(arm=arm, seed=seed, cut=cut, **{k: r[k] for k in ("degree", "component", "C", "R")}))
                print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in rows[-1].items()}, flush=True)
                if time.perf_counter()-start > 2400:
                    raise TimeoutError("Budget exceeded")
        df = pd.DataFrame(rows)
        summary = decide(df)
        df.to_csv(OUT/"decisions.csv", index=False)
        pd.DataFrame(cuts).to_csv(OUT/"sensitivity.csv", index=False)
        pd.DataFrame(ref).to_csv(OUT/"controls.csv", index=False)
        print(summary)
        summary.update(elapsed_seconds=time.perf_counter()-start, provenance=g.base()["base"]["collect_provenance"]())
        (OUT/"summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
    except Exception:
        (OUT/"failure.txt").write_text(traceback.format_exc())
        pd.DataFrame(rows).to_csv(OUT/"partial.csv", index=False)
        raise


if __name__ == "__main__":
    main()
