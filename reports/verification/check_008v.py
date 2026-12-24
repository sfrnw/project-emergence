"""EXP-008v audit. Own sampler replay, estimator, transport, ranks, two-core, distances and rewirings."""
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from numba import njit
from scipy.sparse.csgraph import connected_components, shortest_path

from check_008m import by_rank, check, compare, curvature
from check_008u import binary_information

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT/"results/EXP-008v"
ARMS = {"A": (64, 16, 1.6, range(12)), "B": (128, 16, 1.6, range(6)), "C": (256, 16, 1.6, range(4)),
        "D": (64, 4, 1.6, range(12)), "E": (64, 16, 0., range(12)), "F": (64, 16, 1.6, range(100, 106))}
REPLAY = {"A": (0, 5, 11), "B": (0, 5), "C": (0, 3), "D": (0, 7), "E": (0, 7), "F": (100,)}


@njit
def chain(spins, sites, logits, w):
    out = np.empty((len(sites), len(w)), np.int8)
    for t in range(len(sites)):
        for u in range(len(w)):
            i = sites[t, u]
            h = 0.
            for j in range(len(w)):
                h += w[i, j]*spins[j]
            spins[i] = 1 if 2*h > logits[t, u] else -1
        out[t] = spins
    return out


def history(w, seed):
    n = len(w)
    rng = np.random.RandomState(seed)
    spins = np.where(rng.random_sample(n) < .5, 1, -1).astype(np.int8)
    raw = rng.randint(2**32, size=(7050, n, 3), dtype=np.uint32)
    u = ((raw[:, :, 1] >> 5)*2.**26+(raw[:, :, 2] >> 6))*2.**-53
    with np.errstate(divide="ignore"):
        logits = np.log(u)-np.log1p(-u)
    return chain(spins, (raw[:, :, 0] & (n-1)).astype(np.int64), logits, w)[50::2].astype(float)


def correlations(s, w, i, j):
    """Boltzmann weights of the four joint states given the other spins, block by block."""
    field, out = s @ w, np.empty(len(i))
    for b in range(0, len(i), 400):
        a, c = i[b:b+400], j[b:b+400]
        x, y, q = field[:, a]-w[a, c]*s[:, c], field[:, c]-w[a, c]*s[:, a], w[a, c]
        same, diff = np.cosh(x+y)*np.exp(q), np.cosh(x-y)*np.exp(-q)
        out[b:b+400] = ((same-diff)/(same+diff)).mean(0)
    return out


def square(v, n):
    out = np.zeros((n, n), v.dtype)
    ix = np.triu_indices(n, 1)
    out[ix] = v
    return out | out.T if v.dtype == bool else out+out.T


def replay(job):
    arm, seed = job
    n, slots, eta, _ = ARMS[arm]
    i, j = np.triu_indices(n, 1)
    q, worst = .85/slots, 0.
    with np.load(DATA/f"{arm}_{seed}.npz") as f:
        w, epochs, pr = f["W"], f["epochs"].tolist(), f["priority"]
    p = square(pr, n)
    for t in (0, 5, 119):
        now = square(w[epochs.index(t)], n)
        c = correlations(history(now, int(np.random.SeedSequence([834, n, seed, t]).generate_state(1)[0])), now, i, j)
        info = square(binary_information(c), n)
        factor = 1.
        if eta:
            live = by_rank_dense(now, p) & (now >= .05*q)
            factor = np.exp(-eta*curvature(live)[0])
        d = (info+1e-6)**1.5*factor
        np.fill_diagonal(d, 0)
        total = d.sum(1)
        target = np.minimum(q, .85*d/np.maximum(total[:, None], total))
        after = .65*now+.35*target
        diff = abs(after[i, j]-w[epochs.index(t+1)]).max()
        check(diff < 1e-9, (arm, seed, t, diff))
        worst = max(worst, float(diff))
    return arm, seed, worst


def by_rank_dense(w, p):
    """Vectorized strict superior counts for complete candidate lists."""
    n = len(w)
    out = np.zeros((n, n), bool)
    for u in range(n):
        better = (w[u][:, None] > w[u]) | ((w[u][:, None] == w[u]) & (p[u][:, None] > p[u]))
        better[u] = False
        out[u] = better.sum(0) < 6
        out[u, u] = False
    return out & out.T


def peel(a):
    keep = np.ones(len(a), bool)
    while True:
        low = keep & (a[:, keep].sum(1) < 2)
        if not low.any():
            return keep
        keep &= ~low


def biggest(a):
    label = connected_components(a, directed=False)[1]
    return label == np.bincount(label).argmax()


def geometry(a):
    keep = peel(a)
    c = a[np.ix_(keep, keep)].astype(float)
    if len(c) < 3:
        return 0, None, None
    deg = c.sum(1)
    pi = deg/deg.sum()
    lam = np.sort(np.linalg.eigvals(c/deg[:, None]).real)[-2]
    dist = float(pi @ shortest_path(c, unweighted=True) @ pi)
    return len(c), float((1-lam)*dist), dist


def switched(a, rng):
    a = a.copy()
    e = np.argwhere(np.triu(a, 1))
    done = tries = 0
    while done < 10*len(e) and tries < 2000*len(e):
        tries += 1
        x, y = rng.integers(len(e), size=2)
        (p, q), (r, s) = e[x], e[y]
        if rng.random() < .5:
            r, s = s, r
        if len({p, q, r, s}) < 4 or a[p, s] or a[r, q]:
            continue
        a[p, q] = a[q, p] = a[r, s] = a[s, r] = False
        a[p, s] = a[s, p] = a[r, q] = a[q, r] = True
        if connected_components(a, directed=False)[0] > 1:
            a[p, q] = a[q, p] = a[r, s] = a[s, r] = True
            a[p, s] = a[s, p] = a[r, q] = a[q, r] = False
            continue
        e[x], e[y] = (p, s), (r, q)
        done += 1
    check(done == 10*len(e), "switches")
    return a


def score(job):
    arm, seed = job
    n, slots, _, _ = ARMS[arm]
    q = .85/slots
    with np.load(DATA/f"{arm}_{seed}.npz") as f:
        w, epochs = f["W"], f["epochs"].tolist()
        check(abs(float(f["cap"])-q) < 1e-15, "cap")
    s = np.array([w[epochs.index(t)] >= q/2 for t in (80, 90, 100, 110, 120)])
    a = square(s[-1], n)
    check(square(w[-1] >= q*(1-1e-9), n).sum(1).max() <= slots-1, (arm, seed, "capacity lemma"))
    check(all(square(v, n).sum(1).max() <= .8755+1e-12 for v in w) and (w >= 0).all(), "budget")
    mask = biggest(a)
    big = a[np.ix_(mask, mask)]
    out = dict(component=int(mask.sum()), C=mask.mean(), R=s.all(0).sum()/s[-1].sum(), degree=a.sum()/n)
    core, index, dist = geometry(big)
    ratio = None
    if arm in "ABCF":
        rng = np.random.default_rng([77, n, seed])
        ratio = dist/np.mean([geometry(switched(big, rng))[2] for _ in range(8 if n > 128 else 20)])
    return arm, seed, out, core, index, dist, ratio


def run(workers=8):
    rows = {(r["arm"], int(r["seed"])): r for r in csv.DictReader((DATA/"decisions.csv").open())}
    summary = json.loads((DATA/"summary.json").read_text())
    check(len(rows) == 52 and 0 < summary["elapsed_seconds"] <= 2400, "coverage or budget")
    check(sum(f.stat().st_size for f in DATA.iterdir()) < 40_000_000, "storage")
    table, ratios = {}, {}
    with ProcessPoolExecutor(workers) as pool:
        a = pool.map(replay, [(k, s) for k in "CBAFDE" for s in REPLAY[k]])
        b = pool.map(score, [(k, s) for k in "CBAFDE" for s in ARMS[k][3]])
        errors = [list(x) for x in a]
        for arm, seed, out, core, index, dist, ratio in b:
            row = rows[arm, seed]
            for key, val in out.items():
                compare(float(row[key]), float(val), (arm, seed, key), 1e-12)
            check(int(row["core"]) == core, (arm, seed, "core"))
            if core:
                compare([float(row["index"]), float(row["distance"])], [index, dist], (arm, seed, "index"), 1e-9)
            table[arm, seed] = dict(out, index=index, ratio=ratio, archived_ratio=row["distance_ratio"])
    good = {a: sum(table[a, s]["C"] >= .9 and table[a, s]["R"] >= .9 and table[a, s]["degree"] <= 6
                   for s in ARMS[a][3]) for a in "ABCF"}
    small = sum(table["D", s]["component"] <= 16 for s in ARMS["D"][3])
    clique = sum(table["E", s]["component"] <= 17 for s in ARMS["E"][3])
    near = {a: sum(table[a, s]["ratio"] <= 1.05 for s in ARMS[a][3]) for a in "ABC"}
    ratio = float(np.median([table["C", s]["index"] for s in ARMS["C"][3]])
                  / np.median([table["A", s]["index"] for s in ARMS["A"][3]]))
    verdict = dict(H057a=good["A"] >= 11 and small >= 11, H057b=good["B"] >= 5 and good["C"] == 4,
                   H057c=clique >= 11, H057d=near["A"] >= 11 and near["B"] >= 5 and near["C"] == 4 and ratio >= .85)
    compare(ratio, summary["H057d"]["index_ratio"], "index ratio", 1e-9)
    check(good["A"] == summary["H057a"]["connected"] and small == summary["H057a"]["fragmented"]
          and clique == summary["H057c"]["count"] and good["F"] == summary["equal_start_reference"], "counts")
    for h, v in verdict.items():
        check(bool(v) == summary[h]["passed"], h)
    diff = max(abs(table[a, s]["ratio"]-float(table[a, s]["archived_ratio"])) for a in "ABC" for s in ARMS[a][3])
    return dict(replayed_updates=3*len(errors), max_weight_error=max(e[2] for e in errors), good=good,
                fragmented=int(small), cliques=int(clique), near_random={k: int(v) for k, v in near.items()},
                index_ratio=ratio, own_rewiring_max_ratio_difference=diff,
                own_ratios={a: [round(table[a, s]["ratio"], 4) for s in ARMS[a][3]] for a in "ABC"},
                **{h: bool(v) for h, v in verdict.items()})


if __name__ == "__main__":
    out = run()
    out["good"] = {k: int(v) for k, v in out["good"].items()}
    print(json.dumps(out, indent=2, allow_nan=False))
