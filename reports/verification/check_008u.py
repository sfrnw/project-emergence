"""EXP-008u audit. Raw-word histories, KL information, dual transport, direct ranks, cluster correlations."""
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from numba import njit
from scipy.sparse.csgraph import connected_components
from scipy.stats import beta

from check_008m import by_rank, check, compare, curvature
from check_008n import mutual_information, reconstruct, step, validate_weights

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT/"results/EXP-008u"
SEEDS, ARMS = range(6, 18), "SLE"
CAP = .85/4


@njit
def cluster_pairs(w, ei, ej, sweeps, seed):
    """Swendsen-Wang. Pair correlation equals the probability of a common cluster."""
    np.random.seed(seed)
    n = len(w)
    s = np.ones(n)
    hits = np.zeros((n, n))
    root = np.empty(n, np.int64)
    for t in range(sweeps+100):
        for u in range(n):
            root[u] = u
        for e in range(len(ei)):
            i, j = ei[e], ej[e]
            if s[i] == s[j] and np.random.random() < 1-np.exp(-2*w[i, j]):
                a, b = i, j
                while root[a] != a:
                    a = root[a]
                while root[b] != b:
                    b = root[b]
                root[max(a, b)] = min(a, b)
        for u in range(n):
            root[u] = root[root[u]]
        flip = np.random.random(n)
        for u in range(n):
            s[u] = 1. if flip[root[u]] < .5 else -1.
        if t >= 100:
            for e in range(len(ei)):
                hits[ei[e], ej[e]] += root[ei[e]] == root[ej[e]]
    return hits/sweeps


def conditional(states, w, i, j):
    s = 2.*states-1
    field = s @ w
    a = field[:, i]-w[i, j]*s[:, j]
    b = field[:, j]-w[i, j]*s[:, i]
    # Difference of the two aligned minus two opposed Boltzmann factors.
    up, down = np.cosh(a+b)*np.exp(w[i, j]), np.cosh(a-b)*np.exp(-w[i, j])
    c = (up-down)/(up+down)
    return c.mean(0), c.std(0)/np.sqrt(len(c))


def binary_information(c):
    out = np.zeros_like(c)
    for sign in (1, -1):
        q = (1+sign*c)/4
        out += 2*q*np.log2(4*q)
    return out


def dense(values, i, j):
    out = np.zeros((64, 64), values.dtype)
    out[i, j] = out[j, i] = values
    return out


def largest(mask, i, j):
    labels = connected_components(dense(mask, i, j), directed=False)[1]
    return int(np.bincount(labels).max())


def audit(job):
    arm, seed = job
    with np.load(DATA/f"{arm}_{seed}.npz") as f:
        (i, j), pr, w, sel, mi, k = [f[x] for x in ("edges", "priority", "W", "selected", "MI", "K")]
    check(w.shape == sel.shape == (121, 320) and mi.shape == k.shape == (3, 320), "shape")
    p = dense(pr, i, j)
    check((np.count_nonzero(p, axis=1) == 10).all() and sorted(pr) == list(range(1, 321)), "support")
    err = dict(mi=0., w=0., k=0., margin=0.)
    for n, t in enumerate((0, 79, 119)):
        now = dense(w[t], i, j)
        s = int(np.random.SeedSequence([832, seed, t]).generate_state(1)[0])
        h = reconstruct(now, s)
        if arm == "E":
            c, se = conditional(h, now, i, j)
            fresh = binary_information(c)
        else:
            fresh = mutual_information(h[:350 if arm == "S" else 3500])[i, j]
        compare(fresh, mi[n], (arm, seed, t, "MI"), 1e-10)
        curv, margin = curvature(dense(sel[t], i, j))
        compare(curv[i, j], k[n], (arm, seed, t, "K"), 1e-8)
        after = step(now, dense(fresh, i, j), curv)
        compare(after[i, j], w[t+1], (arm, seed, t, "W"), 1e-9)
        for name, val in (("mi", abs(fresh-mi[n]).max()), ("k", abs(curv[i, j]-k[n]).max()),
                          ("w", abs(after[i, j]-w[t+1]).max()), ("margin", margin)):
            err[name] = max(err[name], float(val))
    for t in range(121):
        now = dense(w[t], i, j)
        if t >= 80:
            validate_weights(now, p)
        np.testing.assert_array_equal(by_rank(now, p)[i, j], sel[t])
    z = None
    if arm == "E":
        now = dense(w[119], i, j)
        n = 150000
        ref = cluster_pairs(now, i, j, n, 9000+seed)[i, j]
        c, se = conditional(reconstruct(now, s), now, i, j)
        z = (c-ref)/np.sqrt(se**2+np.maximum(ref, 1/n)*(1-ref)/n)
        check(abs(z).max() < 5, (seed, "cluster", abs(z).max()))
        z = [float(abs(z).max()), float(np.sqrt((z**2).mean()))]
    at = [80, 90, 100, 110, 120]
    s = w[at] >= CAP/2
    top = sel[at]
    changes = faint = 0
    for t in range(80, 120):
        for e in np.flatnonzero(sel[t] != sel[t+1]):
            changes += 1
            faint += bool(w[t, e] < .01 and w[t+1, e] < .01)
    return arm, seed, err, z, dict(
        strong_retained=s.all(0).sum()/s[-1].sum(), selected_retained=top.all(0).sum()/top[-1].sum(),
        strong=int(s[-1].sum()), component=largest(s[-1], i, j), selected_component=largest(top[-1], i, j),
        selected=int(top[-1].sum()), changes=changes, faint_changes=faint, faint_share=faint/changes,
        faint_selected=int((top[-1] & (w[-1] < .01)).sum()))


def run(workers=8):
    rows = {(r["arm"], int(r["seed"])): r for r in csv.DictReader((DATA/"decisions.csv").open())}
    summary = json.loads((DATA/"summary.json").read_text())
    check(len(rows) == 36 and 0 < summary["elapsed_seconds"] <= 420, "coverage or budget")
    check(sum(f.stat().st_size for f in DATA.iterdir()) < 30_000_000, "storage")
    errors, zs, score = dict(mi=0., w=0., k=0., margin=0.), {}, {}
    with ProcessPoolExecutor(workers) as pool:
        for arm, seed, err, z, mine in pool.map(audit, [(a, s) for a in ARMS for s in SEEDS]):
            errors = {k: max(errors[k], err[k]) for k in errors}
            if z:
                zs[seed] = z
            for key, val in mine.items():
                compare(float(rows[arm, seed][key]), float(val), (arm, seed, key), 1e-12)
            score[arm, seed] = mine
    first = {s: set() for s in SEEDS}
    for (arm, seed) in score:
        with np.load(DATA/f"{arm}_{seed}.npz") as f:
            first[seed].add(f["W"][0].tobytes()+f["edges"].tobytes()+f["priority"].tobytes())
    check(all(len(v) == 1 for v in first.values()) and len(set.union(*first.values())) == 12, "paired starts")
    counts = dict(H056a={a: int(sum(score[a, s]["strong_retained"] >= .9 for s in SEEDS)) for a in "LE"},
                  H056b=dict(L=int(sum(score["L", s]["faint_share"] >= .95 for s in SEEDS))),
                  H056c={a: int(sum(score[a, s]["component"] <= 16 for s in SEEDS)) for a in "LE"})
    verdict = {}
    for name, c in counts.items():
        check(c == summary[name]["counts"], name)
        for a, n in c.items():
            ci = [beta.ppf(.025, n, 13-n) if n else 0, beta.ppf(.975, n+1, 12-n) if n < 12 else 1]
            compare(ci, summary[name]["ci"][a], name, 1e-9)
        verdict[name] = bool(min(c.values()) >= 11)
        check(verdict[name] == summary[name]["passed"], name)
    table = {a: {k: [min(v), float(np.median(v)), max(v)] for k in score[a, 6]
                 for v in [[float(score[a, s][k]) for s in SEEDS]]} for a in ARMS}
    return dict(updates_replayed=108, masks_checked=36*121, max_errors=errors,
                cluster_z={str(k): v for k, v in zs.items()}, counts=counts, **verdict, min_median_max=table)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
