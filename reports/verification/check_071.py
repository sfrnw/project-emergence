"""Independent check of EXP-071 under the frozen protocol. No experiment imports.

States live on directed links (from, to) instead of ports at a dot, and the meeting rule is a
logical formula instead of a table. The surface test counts faces and Euler number from scratch.
"""
from collections import deque
import json
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parents[2]/"results/EXP-071"
SIZES = {36: 12, 48: 24, 64: 48}


def check(ok, *what):
    if not ok:
        raise ValueError(" ".join(map(str, what)))


def distances(A):
    n = len(A)
    out = np.full((n, n), -1)
    for s in range(n):
        out[s, s], todo = 0, deque([s])
        while todo:
            u = todo.popleft()
            for v in np.flatnonzero(A[u]):
                if out[s, v] < 0:
                    out[s, v] = out[s, u]+1
                    todo.append(v)
    return out


def flat(A):
    """Closed, connected, four squares in a ring at every dot, and as many squares as dots."""
    n = len(A)
    if (A != A.T).any() or A.diagonal().any() or (A.sum(1) != 4).any() or (distances(A) < 0).any():
        return False
    faces = set()
    for u in range(n):
        for v in np.flatnonzero(A[u]):
            for w in np.flatnonzero(A[v]):
                if w != u and not A[u, w]:
                    for x in np.flatnonzero(A[w] & A[u]):
                        if x != v and not A[x, v]:
                            faces.add(frozenset(map(int, (u, v, w, x))))
    if len(faces) != n or any(A[a, b] and A[b, c] and A[a, c] for a in range(n) for b in range(a) for c in range(b)):
        return False
    for u in range(n):
        ring = [f for f in faces if u in f]
        near = [int(v) for v in np.flatnonzero(A[u])]
        if len(ring) != 4 or any(sum(v in f for f in ring) != 2 for v in near):
            return False
        links = {v: {w for f in ring if v in f for w in near if w != v and w in f} for v in near}
        seen, todo = {near[0]}, [near[0]]
        while todo:
            for w in links[todo.pop()]-seen:
                seen.add(w)
                todo.append(w)
        if len(seen) != 4:
            return False
    return True


class Links:
    def __init__(self, A):
        self.n = n = len(A)
        self.pairs = [(u, int(v)) for u in range(n) for v in np.flatnonzero(A[u])]
        at = {p: i for i, p in enumerate(self.pairs)}
        self.unique = True
        mate, side = [], []
        for u, v in self.pairs:
            # Arriving at u from v. Straight on is the neighbor that shares only u with v.
            on = [int(w) for w in np.flatnonzero(A[u]) if w != v and (A[v] & A[w]).sum() == 1]
            if len(on) != 1:
                self.unique = False
                return
            mate.append(at[u, on[0]])
            side.append([at[u, int(w)] for w in np.flatnonzero(A[u]) if w not in (v, on[0])])
        self.mate, self.side = np.array(mate), np.array(side)
        self.flip = np.array([at[v, u] for u, v in self.pairs])
        self.home = np.array([u for u, _ in self.pairs])

    def meet(self, a, rule):
        """a[u,v] is a particle that came to u from v. Return who leaves u toward v."""
        own, mate, s, t = a, a[:, self.mate], a[:, self.side[:, 0]], a[:, self.side[:, 1]]
        out = mate.copy()
        if rule in ("main", "line"):
            out = np.where(own & mate & ~s & ~t, False, np.where(~own & ~mate & s & t, True, out))
        if rule == "main":
            corner = (own ^ mate) & (s ^ t)
            out = np.where(corner, own, out)
        return out

    def tick(self, a, rule):
        return self.meet(a, rule)[:, self.flip]

    def back(self, a, rule):
        # Each local rule undoes itself after swapping partners, which the formula shows directly.
        b = a[:, self.flip]
        mate, s, t = b[:, self.mate], b[:, self.side[:, 0]], b[:, self.side[:, 1]]
        out = mate.copy()
        if rule in ("main", "line"):
            out = np.where(b & mate & ~s & ~t, False, np.where(~b & ~mate & s & t, True, out))
        if rule == "main":
            out = np.where((b ^ mate) & (s ^ t), b, out)
        return out


def ports(A):
    """Port order used in the archive, needed only to repeat its random draws."""
    order = []
    for v in range(len(A)):
        near = [int(w) for w in np.flatnonzero(A[v])]
        first = near[0]
        mate = next(w for w in near if w != first and (A[first] & A[w]).sum() == 1)
        order.append([first, mate]+[w for w in near if w not in (first, mate)])
    return order


def initial(A, rng):
    n, L, D, order = len(A), Links(A), distances(A), ports(A)
    dot = rng.integers(n, size=64)
    side = np.zeros((64, n), bool)
    for r in range(64):
        tie = rng.random(n)
        side[r, sorted(range(n), key=lambda v: (D[dot[r], v], tie[v]))[:n//2]] = True
    draw = rng.random((64, n, 4)) < np.where(side, .95, .05)[..., None]
    first = rng.integers(4, size=64)
    toward = rng.integers(4, size=64)
    second = rng.integers(4, size=64)
    at = {p: i for i, p in enumerate(L.pairs)}
    x0 = np.zeros((64, 4*n), bool)
    for v in range(n):
        for i, w in enumerate(order[v]):
            x0[:, at[v, w]] = draw[:, v, i]
    p1 = np.array([at[int(d), order[d][i]] for d, i in zip(dot, first)])
    mates = [order[d][i] for d, i in zip(dot, toward)]
    p2 = np.array([at[m, order[m][i]] for m, i in zip(mates, second)])
    return L, D, dot, x0, p1, p2, side[:, L.home]


def examine(A, rng):
    n = len(A)
    L, D, dot, x0, p1, p2, near = initial(A, rng)
    def split(x):
        return ((x & near).sum(1)-(x & ~near).sum(1))/(2*n)
    start, r = split(x0), np.arange(64)
    out = dict(m0=start.mean())
    for rule in ("main", "line", "free"):
        x, m = x0, [start]
        for t in range(96):
            x = L.tick(x, rule)
            check((x.sum(1) == x0.sum(1)).all(), "particles", rule)
            m.append(split(x))
            if t == 63:
                kept = x
        m = np.array(m)
        one, two, plain = kept.copy(), kept.copy(), kept
        one[r, p1] ^= True
        two[r, p1] ^= True
        two[r, p2] ^= True
        for t in range(1, 65):
            plain, one, two = L.back(plain, rule), L.back(one, rule), L.back(two, rule)
            gap = D[dot][:, L.home]
            bad = (plain != one) & ((gap > t) | ((gap+t) % 2 == 1))
            check(not bad.any(), "cone or class", rule, t)
        check((plain == x0).all(), "rewind", rule)
        out[rule] = dict(peak=abs(m[33:]).max(0).mean(), drift=abs(m[33:].mean(1)).max(), one=np.mean(split(one)/start),
                         two=np.mean(split(two)/start), legacy_one=split(one).mean()/start.mean(),
                         legacy_two=split(two).mean()/start.mean(), changed_one=(one != x0).mean(), changed_two=(two != x0).mean(), curve=m.mean(1))
    x, m = x0, []
    for _ in range(96):
        x = L.back(x, "main")
        m.append(split(x))
    m = np.array(m)
    out["inverse"] = dict(peak=abs(m[32:]).max(0).mean(), drift=abs(m[32:].mean(1)).max(), curve=np.r_[start.mean(), m.mean(1)])
    return out


def main():
    report = json.loads((DATA/"summary.json").read_text(encoding="utf-8"))
    graphs, curves = np.load(DATA/"graphs.npz"), np.load(DATA/"curves.npz")
    names = [(n, j) for n, k in SIZES.items() for j in range(k)]
    _, walks = np.random.SeedSequence([71071, 311]).spawn(2)
    rows = {(r["n"], r["seed"]): r for r in report["runs"]}
    used, values = [], {}
    for (n, j), seq, note in zip(names, walks.spawn(len(names)), report["census"], strict=True):
        A = graphs[f"A_{n}_{j}"].astype(int)
        check((note["n"], note["seed"]) == (n, j) and len(A) == n, "census order")
        fine = flat(A) and Links(A).unique
        check(fine == note["used"] == ((n, j) in rows), "selection", n, j)
        if not fine:
            continue
        got, saved = examine(A, np.random.default_rng(seq)), rows[n, j]
        parity = distances(A)[0] % 2
        check(bool((parity[:, None] != parity[None, :])[A.astype(bool)].all()) == saved["bipartite"], "color")
        check(abs(got["m0"]-saved["m0"]) < 1e-12, "start", n, j)
        for rule, entry in got.items():
            if rule == "m0":
                continue
            check(np.allclose(curves[f"{n}_{j}_{rule}"], entry.pop("curve"), atol=1e-12, rtol=0), "curve", n, j, rule)
            for key, value in entry.items():
                check(abs(saved[rule][key]-value) < 1e-12, n, j, rule, key)
        used.append((n, j))
        values.setdefault(n, []).append(got)
    gate = {"H111b": True, "H111c": True}
    for n, group in values.items():
        mean = lambda rule, key: np.mean([g[rule][key] for g in group])
        main_, inv = mean("main", "peak"), mean("inverse", "peak")
        gate["H111b"] &= bool(max(main_, inv) <= .30 and abs(main_-inv) <= .05 and mean("free", "peak") > .80
                              and max(max(g["main"]["drift"], g["inverse"]["drift"]) for g in group) <= .18)
        gate["H111c"] &= bool(.42 <= mean("main", "one") <= .58 and -.10 <= mean("main", "two") <= .12 and mean("free", "one") >= .97
                              and all(g["free"]["one"] > g["main"]["one"] > g["main"]["two"] for g in group))
    enough = all(len(values.get(n, [])) >= k for n, k in ((36, 5), (48, 10), (64, 5)))
    check(enough == (report["H111b"] is not None), "sample rule")
    if enough:
        check(all(report[h] is v for h, v in gate.items()), "gates", gate)
        check(report["H111a"] is (sum(r["relabel"] for r in report["runs"]) == 0), "exactness")
    print(json.dumps(dict(surfaces={n: len(v) for n, v in values.items()}, gates=gate, enough=enough)))


if __name__ == "__main__":
    main()
