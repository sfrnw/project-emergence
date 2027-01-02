"""Independent check of EXP-080. Nothing is imported from the experiment.

Signs are replaced by a two-sided cover. Every dot has a front and a back with the ring in opposite turning order. A walker with a right hand
lives on the front and one with a left hand on the back, and links lead from side to side. All pairs, twins, tied runs and lone walkers are repeated.
"""
from collections import Counter, deque
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"reports/verification"), str(ROOT/"src")]
from check_071 import flat

DATA = ROOT/"results/EXP-080"


def check(ok, *what):
    if not ok:
        raise ValueError(" ".join(map(str, what)))


class Net:
    """link maps (dot, side, port) to (dot, side, port). Side +1 is the front."""

    def __init__(self, A):
        near = {v: sorted(map(int, np.flatnonzero(r))) for v, r in enumerate(A)}
        sets = {v: set(x) for v, x in near.items()}
        self.first, self.sets, self.ring, slots = near, sets, {}, {}
        for v, x in near.items():
            common = {(i, j): len(sets[i] & sets[j]) for i in x for j in x if i != j}
            loners = [(i, j) for (i, j), c in common.items() if c == 1 and i < j]
            rest = [(i, j) for (i, j), c in common.items() if i < j and (i, j) not in loners]
            good = len(x) == 4 and len(loners) == 2 and len({*loners[0], *loners[1]}) == 4 and all(common[p] == 2 for p in rest) and not any(j in sets[i] for i in x for j in x)
            self.ring[v] = good
            slots[v] = x
            if good:
                other = next(j if i == x[0] else i for i, j in loners if x[0] in (i, j))
                b, d = [y for y in x if y not in (x[0], other)]
                slots[v] = [x[0], b, other, d]
        self.slots, self.link = slots, {}
        for v in near:
            for p, w in enumerate(slots[v]):
                q = slots[w].index(v)
                same = True
                if self.ring[v] and self.ring[w]:
                    corner = (sets[slots[v][(p+1) % 4]] & sets[w])-{v}
                    check(len(corner) == 1, "corner")
                    same = slots[w][(q+3) % 4] in corner
                for side in (1, -1):
                    self.link[v, side, p] = (w, side if same else -side, q)
        self.far = [self.reach(v) for v in near]

    def reach(self, v):
        d, todo = {v: 0}, deque([v])
        while todo:
            u = todo.popleft()
            for w in self.sets[u]:
                if w not in d:
                    d[w] = d[u]+1
                    todo.append(w)
        return d

    def go(self, link, walkers, writes, tied=False):
        """One tick in place. A walker is (dot, side, port)."""
        pairs = []
        for i, a in enumerate(walkers):
            w, side, q = link[a]
            walkers[i] = (w, side, (q+2) % 4) if self.ring[w] else (w, side, q)
            pairs.append((a, (w, side, q)))
        for i, (a, c) in enumerate(pairs):
            mine = {a[0], c[0]}
            if not writes[i] or len(mine) < 2 or not (self.ring[a[0]] and self.ring[c[0]]) or any(mine & {b[0], d[0]} for j, (b, d) in enumerate(pairs) if j != i):
                continue
            one, two = (a[0], a[1], (a[2]+a[1]) % 4), (c[0], c[1], (c[2]+2+c[1]) % 4)
            x, y = link[one], link[two]
            if (x[0], x[2]) == (two[0], two[2]):    # the two ports are linked to each other, on either side
                continue
            if tied and any(self.far[s[0]][t[0]] > 3 for s in (one, two) for t in (x, y)):
                continue
            for s, t in ((one, y), (two, x)):
                link[s], link[t] = t, s
                s, t = (s[0], -s[1], s[2]), (t[0], -t[1], t[2])
                link[s], link[t] = t, s

    def start(self, rows):
        return [(int(a)//8, int(h), int(a) % 8) for a, h in rows]

    def walk(self, walkers, writes, ticks, tied=False):
        link, walkers, out = dict(self.link), list(walkers), [tuple(w[0] for w in walkers)]
        for _ in range(ticks):
            self.go(link, walkers, writes, tied)
            out.append(tuple(w[0] for w in walkers))
        return out

    def partners(self, link):
        out = {v: [] for v in self.sets}
        for (v, side, _), (w, _, _) in link.items():
            if side == 1:
                out[v].append(w)
        return out

    def squares(self, link):
        """Corners at dots with a ring whose two links lie on a cycle of four."""
        near = self.partners(link)
        total = 0
        for v, good in self.ring.items():
            if good:
                arms = [link[v, 1, p][0] for p in range(4)]
                total += sum(any(w != v and arms[(p+1) % 4] in near[w] for w in near[arms[p]]) for p in range(4))
        return total


def gap(near, x, y):
    seen, todo, d = {x}, [x], 0
    while todo:
        if y in seen:
            return d
        todo = list({w for u in todo for w in near[u]}-seen)
        seen.update(todo)
        d += 1
    return len(near)


def parted(a, b):
    return next((t for t, (x, y) in enumerate(zip(a, b)) if x != y), -1)


def pair(net, rows, tied):
    s = net.start(rows)
    single = [[x[0] for x in net.walk([w], [True], 60, tied)] for w in s]
    both = net.walk(s, [True, True], 60, tied)
    change = [parted([x[i] for x in both], single[i]) for i in (0, 1)]
    end = max(change) if min(change) >= 0 else 60
    link, w = dict(net.link), list(s)
    near = gap(net.partners(link), w[0][0], w[1][0])
    for _ in range(end):
        net.go(link, w, [True, True], tied)
        near = min(near, gap(net.partners(link), w[0][0], w[1][0]))
    jump = max(net.far[x[i]][y[i]] for x, y in zip(both, both[1:]) for i in (0, 1))
    check(all(link[b] == a and b != a for a, b in link.items()), "links go both ways")
    silent = [parted([x[i] for x in net.walk(s, [i == 0, i == 1], 60, tied)], single[i]) for i in (0, 1)]
    return [*change, near, jump, net.squares(link), *silent]


def audit(job):
    from emergence.compute import full_speed
    full_speed()
    name, closed, A, part = job
    check(flat(A) == closed, name, "closed")
    T, net = part["twin"].astype(int), Net(A)
    check((T.sum(1) == A.sum(1)).all() and (T != A).any(), name, "twin")
    check(sum(net.ring.values()) == part["good"] and (not closed or all(net.ring.values())), name, "rings")
    for key in ("free", "tied") if closed else ("free",):
        for rows, row in zip(part["starts"], part[key]):
            check(pair(net, rows, key == "tied") == row.tolist(), name, key, rows.tolist(), row.tolist())
    twin = Net(T)
    check(sum(twin.ring.values()) == part["twin_good"], name, "twin rings")
    for rows, row in zip(part["twin_starts"][::4], part["twin_free"][::4]):
        check(pair(twin, rows, False) == row.tolist(), name, "twin pair")
    if not closed:
        return name, None, None
    side, todo = {0: 1}, [0]
    while todo:
        v = todo.pop()
        for p in range(4):
            w, s, _ = net.link[v, side[v], p]
            if w not in side:
                side[w] = s
                todo.append(w)
    two = all(net.link[v, side[v], p][1] == side[net.link[v, side[v], p][0]] for v in side for p in range(4))
    check(two == bool(part["two_sided"]), name, "sides")
    eight = Counter()
    for L, when, again, least, other, strict in part["alone"]:
        eight[int(L), int(when), int(again), int(least), int(other), int(strict)] += 1
    mine, seen = Counter(), {}
    rng = np.random.default_rng(1)
    for _ in range(25):
        w = [(int(rng.integers(len(A))), int(rng.choice([-1, 1])), int(rng.integers(4)))]
        link, x, L = dict(net.link), w[0], 0
        while True:
            d, s, q = link[x]
            x, L = (d, s, (q+2) % 4), L+1
            if (x[0], x[2]) == (w[0][0], w[0][2]):
                break
        counts, B = [], None
        for t in range(2*(L-1)):
            net.go(link, w, [True])
            counts.append(net.squares(link))
            if B is None and counts[-1] == 4*len(A):
                near = net.partners(link)
                B = np.array([[near[v].count(u) for u in range(len(A))] for v in range(len(A))])
        when = next((t+1 for t, c in enumerate(counts) if c == 4*len(A)), 0)
        other = int(B is not None and not np.allclose(np.linalg.eigvalsh(B.astype(float)), np.linalg.eigvalsh(A.astype(float)), atol=1e-5))
        mine[L, when, int(counts[-1] == 4*len(A)), min(counts), other, int(B is not None and B.max() == 1 and flat(B))] += 1
        seen[L] = when
        if two:
            check(when == L-1 and counts[-1] == 4*len(A) and min(counts) >= 4*len(A)-12, name, "slip", L, when, min(counts))
    return name, two, dict(archive=sorted(eight.items()), fresh=sorted(mine.items()))


def main():
    S = json.loads((DATA/"summary.json").read_text(encoding="utf-8"))
    jobs, keys = [], ("twin", "good", "starts", "free", "twin_good", "twin_starts", "twin_free", "two_sided", "tied", "alone", "late")
    with np.load(DATA/"runs.npz") as z, np.load(ROOT/"results/EXP-075/runs.npz") as y:
        for r in S["networks"]:
            jobs.append((r["name"], r["closed"], y["A_"+r["name"]].astype(int), {k: z[f"{k}_{r['name']}"] for k in keys if f"{k}_{r['name']}" in z.files}))
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 3) as pool:
        done = []
        for x in pool.map(audit, jobs):
            done.append(x)
            print(len(done), x[0], flush=True)
    shut, wide = [j for j in jobs if j[1]], [j for j in jobs if not j[1]]
    good = lambda X: (X[:, 0] >= 0) & (X[:, 1] >= 0) & (X[:, 2] >= 3)
    rate = [good(j[3]["free"]).mean() for j in shut]
    lone = [(*row, 4*len(j[2])) for j in shut if j[3]["two_sided"] for row in j[3]["alone"].tolist()]
    a = all(w == L-1 and g and m >= n-12 for L, w, g, m, _, _, n in lone) and np.mean([x[4] for x in lone]) >= .9
    X = np.concatenate([j[3]["free"] for j in shut])
    moved, calm = X[(X[:, :2] >= 0).any(1)], X[good(X)]
    quiet = np.mean([all(s < 0 or s > max(r[:2]) for s in r[5:]) for r in calm.tolist()])
    b = np.mean(rate) >= .05 and sum(x >= .01 for x in rate) >= 35 and (moved[:, :2] >= 0).all(1).mean() >= .9 and quiet >= .99
    left = [[j[3][k][good(j[3][k]), 4].mean()/(4*len(j[2])) for k in ("free", "tied")] for j in shut]
    c = np.mean([(j[3]["free"][:, 3] > 3).mean() for j in shut]) >= .25 and np.nanmean([x[0] for x in left]) >= .85 and sum(x > y for x, y in left) >= 35
    open_ = np.mean([good(j[3]["free"]).mean() for j in wide])
    d = .01 <= open_ < np.mean(rate) and np.mean([(j[3]["twin_free"][:, :2] >= 0).any(1).mean() for j in jobs]) <= .001
    check([bool(x) for x in (a, b, c, d)] == [S["H120"+x] for x in "abcd"], "gates", a, b, c, d)
    check(abs(np.mean(rate)-S["apart"]) < 1e-12 and abs(open_-S["open_apart"]) < 1e-12, "means")
    print(json.dumps(dict(networks=len(done), pairs=int(sum(len(j[3]["free"]) for j in jobs)), contactless=len(calm), gates=[bool(x) for x in (a, b, c, d)], fresh_one_sided=[x[2]["fresh"] for x in done if x[1] is False][:3])))


if __name__ == "__main__":
    main()
