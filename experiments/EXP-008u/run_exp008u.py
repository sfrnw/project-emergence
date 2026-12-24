"""EXP-008u saturated versus vanished links. Frozen design 1b5e099."""
import json
import runpy
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import exact_information as x

OUT = ROOT/"results/EXP-008u"
SEEDS = range(6, 18)
ARMS = ("S", "L", "E")
CAP = .2125
KEEP = (0, 79, 119)
CHECKPOINTS = (80, 90, 100, 110, 120)


@lru_cache
def rule():
    return runpy.run_path(str(ROOT/"experiments/EXP-008m/run_exp008m.py"))


def stream(seed, t):
    return int(np.random.SeedSequence([832, seed, t]).generate_state(1)[0])


def information(w, p, arm, s):
    m = rule()
    if arm == "E":
        return x.information_matrix(w, p, 3500, s)[0]
    h = m["base"]["_weighted_glauber_numba"](w, 50, 350 if arm == "S" else 3500, 2, s)
    return m["base"]["compute_pairwise_information_stats"](h)["MI"]


def checked(w, p, t):
    a = rule()["select"](w, p, "L")
    if (not np.isfinite(w).all() or not np.array_equal(w, w.T) or w[p == 0].any() or np.any(w[p > 0] <= 0)
            or w.sum(1).max() > .85+.05*.65**t+1e-12 or a.sum(1).max() > 6 or not a.any()):
        raise ValueError(f"Invalid state at {t}")
    return a


def trajectory(job):
    arm, seed = job
    m = rule()
    w, p = m["initialize"](seed)
    ix = np.nonzero(np.triu(p, 1))
    weights, masks, infos, curv, cache = [], [], [], [], {}
    for t in range(121):
        a = checked(w, p, t)
        weights.append(w[ix])
        masks.append(a[ix])
        if t == 120:
            break
        key = masks[-1].tobytes()
        if key not in cache:
            cache[key] = m["curvature"](a)
        mi = information(w, p, arm, stream(seed, t))
        if t in KEEP:
            infos.append(mi[ix])
            curv.append(cache[key][ix])
        w = m["update"](w, p, mi, cache[key])
    return arm, seed, dict(edges=np.array(ix), priority=p[ix], W=np.array(weights), selected=np.array(masks),
                           MI=np.array(infos), K=np.array(curv))


def largest(edges, keep):
    g = nx.Graph()
    g.add_nodes_from(range(64))
    g.add_edges_from(edges[:, keep].T.tolist())
    return max(map(len, nx.connected_components(g)))


def retention(sets):
    if not sets[-1].any():
        raise ValueError("Empty final set")
    return float(sets.all(0).sum()/sets[-1].sum())


def measure(run, strong=.5, weak=.01):
    w, a = run["W"], run["selected"]
    at = list(CHECKPOINTS)
    s = w[at] >= strong*CAP
    change = a[81:121] ^ a[80:120]
    faint = np.maximum(w[81:121], w[80:120]) < weak
    total = int(change.sum())
    return dict(strong_retained=retention(s), selected_retained=retention(a[at]), strong=int(s[-1].sum()),
                component=largest(run["edges"], s[-1]), selected_component=largest(run["edges"], a[-1]),
                selected=int(a[-1].sum()), changes=total, faint_changes=int((change & faint).sum()),
                faint_share=float((change & faint).sum()/total) if total else 0.,
                faint_selected=int((a[-1] & (w[-1] < weak)).sum()))


def decide(df):
    if len(df) != 36 or any(sorted(df[df.arm == a].seed) != list(SEEDS) for a in ARMS) or df.isna().any().any():
        raise ValueError("Incomplete runs")
    out = {}
    arm = {a: df[df.arm == a] for a in ARMS}
    tests = dict(H056a={a: arm[a].strong_retained >= .9 for a in "LE"},
                 H056b=dict(L=(arm["L"].changes > 0) & (arm["L"].faint_share >= .95)),
                 H056c={a: arm[a].component <= 16 for a in "LE"})
    for name, parts in tests.items():
        counts = {a: int(v.sum()) for a, v in parts.items()}
        out[name] = dict(counts=counts, ci={a: list(binomtest(n, 12).proportion_ci()) for a, n in counts.items()},
                         passed=all(n >= 11 for n in counts.values()))
    return out


def controls():
    errors = []
    for degree, n, scale in ((4, 12, .2), (6, 14, .13), (10, 14, .085)):
        a = nx.to_numpy_array(nx.random_regular_graph(degree, n, seed=3), nodelist=range(n))
        w = np.triu(np.random.default_rng(5).uniform(.5, 1, (n, n)), 1)*scale*a
        w += w.T
        i, j = np.nonzero(np.triu(a, 1))
        c, se = x.pair_correlations(w, i, j, x.neighbor_table(a), 50, 20000, 2, 17)
        z = abs(c-x.enumerate_correlations(w)[i, j])/se
        if z.max() > 5:
            raise ValueError("Conditional estimator disagrees with enumeration")
        errors.append(float(z.max()))
    return errors


def main(workers=8):
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    rows, sens = [], []
    try:
        if len({stream(s, t) for s in SEEDS for t in range(120)}) != 1440:
            raise ValueError("Stream collision")
        check = controls()
        with ProcessPoolExecutor(workers) as pool:
            for arm, seed, run in pool.map(trajectory, [(a, s) for s in SEEDS for a in ARMS]):
                np.savez_compressed(OUT/f"{arm}_{seed}.npz", **run)
                rows.append(dict(arm=arm, seed=seed, **measure(run)))
                for strong in (.25, .5, .75):
                    for weak in (.002, .005, .01, .02):
                        r = measure(run, strong, weak)
                        sens.append(dict(arm=arm, seed=seed, strong_cut=strong, weak_cut=weak,
                                         **{k: r[k] for k in ("strong_retained", "component", "faint_share")}))
                print(rows[-1], flush=True)
                if time.perf_counter()-start > 420:
                    raise TimeoutError("Budget exceeded")
        df = pd.DataFrame(rows)
        summary = decide(df)
        df.to_csv(OUT/"decisions.csv", index=False)
        pd.DataFrame(sens).to_csv(OUT/"sensitivity.csv", index=False)
        summary.update(control_max_z=check, elapsed_seconds=time.perf_counter()-start,
                       provenance=rule()["base"]["collect_provenance"]())
        (OUT/"summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
        print({k: summary[k] for k in ("H056a", "H056b", "H056c")}, summary["elapsed_seconds"])
    except Exception:
        (OUT/"failure.txt").write_text(traceback.format_exc())
        pd.DataFrame(rows).to_csv(OUT/"partial.csv", index=False)
        raise


if __name__ == "__main__":
    main()
