"""After the outcome of EXP-080. A fixed sheet with one bit per link, run from the archived starts, and the wear of the sheet by kind of pair.

The rival was proposed by the independent reviewer and is written here anew. Nobody moves a link. A walker crosses its link and flips the bit of that
link. If the link on its hand side is then marked, it steps across it, keeps its direction and changes hands. Every tick can be undone.
"""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"reports/verification"), str(ROOT/"experiments/EXP-080"), str(ROOT/"src")]
from check_080 import Net, parted
TICKS, WEAR = 60, 30


def name(link, a):
    return frozenset(((a[0], a[2]), (link[a][0], link[a][2])))


def aside(link, marked, w):
    """Step across a marked link on the hand side. Its own inverse."""
    arm = w[0], w[1], (w[2]+w[1]) % 4
    if name(link, arm) not in marked:
        return w
    x, side, q = link[arm]
    return x, -side, (q+side) % 4


def tick(link, marked, walkers):
    crossed = [name(link, w) for w in walkers]
    ends = [link[w] for w in walkers]
    for c in crossed:
        marked ^= {c}
    return [aside(link, marked, (v, s, (q+2) % 4)) for v, s, q in ends]


def untick(link, marked, walkers):
    back = []
    for w in walkers:
        v, s, p = aside(link, marked, w)
        back.append(link[v, s, (p+2) % 4])
    for w in back:
        marked ^= {name(link, w)}
    return back


def course(link, walkers):
    marked, out = set(), [walkers]
    for _ in range(TICKS):
        out.append(tick(link, marked, out[-1]))
    w = out[-1]
    for _ in range(TICKS):
        w = untick(link, marked, w)
    if marked or w != walkers:
        raise ValueError("not undone")
    return [[x[i][0] for x in out] for i in range(len(walkers))]


def line(link, w):
    """Dots and directions of the closed line through a walker."""
    out, a = set(), w
    while True:
        out.add((a[0], a[2] % 2))
        v, s, q = link[a]
        a = v, s, (q+2) % 4
        if (a[0], a[2]) == (w[0], w[2]):
            return out


def sheet(job):
    from emergence.compute import full_speed
    import run_exp080 as study
    full_speed()
    label, A, starts, free, two = job
    net, far, rows = Net(A), None, []
    partner, sign, good = study.ports(A.astype(np.int64))
    far = study.distances(A)
    for rows_, old in zip(starts, free):
        s = net.start(rows_)
        both, one = course(net.link, s), [course(net.link, [w])[0] for w in s]
        change = [parted(x, y) for x, y in zip(both, one)]
        end = max(change) if min(change) >= 0 else TICKS
        gap = min(net.far[a][b] for a, b in zip(both[0][:end+1], both[1][:end+1]))
        leap = max(net.far[a][b] for c in both for a, b in zip(c, c[1:]))
        lines = [line(net.link, w) for w in s]
        cross = any((v, 1-p) in lines[1] for v, p in lines[0])
        wear = [-1, -1, -1]
        if len(rows) < WEAR:
            P, S, W, t, wear = partner.copy(), sign.copy(), rows_.copy(), 0, []
            for stop in (100, 1000, 10000):
                study.forward(P, S, good, W, stop-t, far)
                t = stop
                wear.append(study.corners(P, good)/(4*len(A)))
        rows.append([min(change) >= 0, max(change) >= 0, min(change) >= 0 and gap >= 3, leap, cross, min(old[:2]) >= 0, *wear])
    return label, two, np.array(rows, float)


def main():
    nets = [r for r in json.loads((ROOT/"results/EXP-080/summary.json").read_text(encoding="utf-8"))["networks"] if r["closed"]]
    with np.load(ROOT/"results/EXP-080/runs.npz") as z, np.load(ROOT/"results/EXP-075/runs.npz") as y:
        jobs = [(r["name"], y["A_"+r["name"]].astype(int), z["starts_"+r["name"]], z["free_"+r["name"]], bool(z["two_sided_"+r["name"]])) for r in nets]
    with ProcessPoolExecutor(3) as pool:
        done = list(pool.map(sheet, jobs))
    X = np.concatenate([d[2] for d in done])
    out = dict(pairs=len(X), undone="every run", bits_apart=float(np.mean([d[2][:, 2].mean() for d in done])), bits_apart_least=float(min(d[2][:, 2].mean() for d in done)), bits_mutual_of_changed=float(X[X[:, 1] > 0, 0].mean()), bits_longest_step=int(X[:, 3].max()))
    for two in (True, False):
        Y = np.concatenate([d[2] for d in done if d[1] is two])
        for cross in (1, 0):
            Q = Y[Y[:, 4] == cross]
            worn = Q[Q[:, 6] >= 0]
            out[("two-sided" if two else "one-sided")+(" crossing" if cross else " parallel")] = dict(pairs=len(Q), links_mutual=int(Q[:, 5].sum()), bits_mutual=int(Q[:, 0].sum()), worn_pairs=len(worn), corners_left=[float(x) for x in worn[:, 6:].mean(0)] if len(worn) else None)
    (ROOT/"reports/verification/bits_080.json").write_text(json.dumps(out, indent=1)+"\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
