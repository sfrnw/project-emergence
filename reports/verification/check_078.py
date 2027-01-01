"""Independent check of EXP-078. Networks are dictionaries of sets, states are sets of live dots, and nothing is imported from the experiment.

It repeats every lone walker on every network and twin with live and frozen links, and every reader of two writers on each closed sheet.
"""
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"reports/verification"), str(ROOT/"src")]
from check_071 import flat

DATA = ROOT/"results/EXP-078"


def check(ok, *what):
    if not ok:
        raise ValueError(" ".join(map(str, what)))


def graph(A):
    return {v: set(map(int, np.flatnonzero(r))) for v, r in enumerate(A)}


def dots(G, old, new):
    near = {}
    for v in new:
        for w in G[v]:
            near[w] = near.get(w, 0)+1
    flag = {w for w, c in near.items() if c == 3 and w not in new} | {v for v in new if v not in near}
    return flag ^ old


def links(G, old, new):
    """Toggle in place. Born, gone and dark dots, and the pairs born-born, born-dark, gone-dark."""
    born, gone, stay = new-old, old-new, old & new
    dark = lambda v: v not in old and v not in new
    loose = lambda u, v: (u in born and (v in born or dark(v))) or (v in born and dark(u)) or (u in gone and dark(v)) or (v in gone and dark(u))
    pairs = set()
    for u in born | gone:
        for x in G[u]:
            if not loose(u, x):
                pairs |= {frozenset((u, w)) for w in G[x] if w != u and not loose(x, w) and loose(u, w)}
    for p in pairs:
        u, w = p
        if w in G[u]:
            G[u].remove(w)
            G[w].remove(u)
        else:
            G[u].add(w)
            G[w].add(u)
    return {x for p in pairs for x in p}


def history(G, old, new, ticks, frozen=False):
    G = G if frozen else {v: set(s) for v, s in G.items()}
    H = [frozenset(old), frozenset(new)]
    for t in range(ticks):
        H.append(frozenset(dots(G, H[-2], H[-1])))
        if not frozen and any(len(G[v]) > 40 for v in links(G, H[-2], H[-1])):
            return H, G, t+1
    return H, G, ticks


def back(G, H, ticks):
    old, new = set(H[-2]), set(H[-1])
    for _ in range(ticks):
        links(G, old, new)
        old, new = dots(G, new, old), old
    return G, old, new


def corners(G):
    """Starts in the order of the archive."""
    return [(v, a, b) for v in sorted(G) for a, b in combinations(sorted(G[v]), 2) if b not in G[a] and len(G[a] & G[b]) == 2]


def straight(G, x, w):
    out = [y for y in G[w] if y != x and len(G[x] & G[y]) == 1]
    return out[0] if len(out) == 1 else None


def forward(G, v, a, b):
    w = [x for x in G[a] & G[b] if x != v]
    if len(w) != 1:
        return None
    p, q = straight(G, a, w[0]), straight(G, b, w[0])
    return None if p is None or q is None or p == q else (w[0], q, p)


def bad(H, last, ticks):
    return last < ticks or max(map(len, H)) > 12


def lone(G):
    out = []
    for p in corners(G):
        H, K, last = history(G, {p[0]}, set(p[1:]), 320)
        F = history(G, {p[0]}, set(p[1:]), 320, True)[0]
        k, q = 0, forward(G, *p)
        while q and 8*k+8 <= last and H[8*k+8] == {q[0]} and H[8*k+9] == {q[1], q[2]}:
            k, q = k+1, forward(G, *q)
        out.append((k, bad(H, last, 320), sum(len(G[v] ^ K[v]) for v in G)//2, len(frozenset().union(*F))))
    return np.array(out, int).reshape(-1, 4)


def audit(job):
    from emergence.compute import full_speed
    full_speed()
    name, closed, A, twin, got, twin_got, R = job
    G, T = graph(A), graph(twin)
    check(flat(A) == closed, name, "closed")
    check(all(len(G[v]) == len(T[v]) for v in G) and twin.sum() == A.sum() and (A != twin).any(), name, "twin degrees")
    mine = lone(G)
    check((mine == got).all(), name, "lone walkers")
    check((lone(T) == twin_got).all(), name, "twin walkers")
    P, undone = corners(G), 0
    for p in P[::29]:
        H, K, last = history(G, {p[0]}, set(p[1:]), 320)
        L, old, new = back(K, H, last)
        check(L == G and old == {p[0]} and new == set(p[1:]), name, "return")
        undone += 1
    if not closed:
        return name, 0, undone, None
    table, seen = np.zeros((2, 3, 4), int), 0
    plain = {}
    for w in list(dict.fromkeys(R[:, 0]))[:2]:
        K = history(G, {P[w][0]}, set(P[w][1:]), 32)[1]
        marks = {frozenset((u, v)) for u in G for v in G[u] ^ K[u]}
        check(marks == {frozenset(q[1:]) for q in trace(G, P[w], 3)}, name, "one mark per square")
        shut = {x for m in marks for x in m}
        shut |= {y for x in shut for y in G[x]}
        rows = R[(R[:, 0] == w) & (R[:, 2] == 0)]
        check([P[i] for i in rows[:, 1]] == [p for p in P if not shut & set(p) and min(12, mine[P.index(p), 0])], name, "readers")
        for _, i, _, kind, k, L, tau, end in rows:
            p = P[i]
            if i not in plain:
                plain[i] = history(G, {p[0]}, set(p[1:]), 144)[0]
            H, _, last = history(K, {p[0]}, set(p[1:]), 8*L+48)
            guess = (0, -1)
            for j in range(L):
                v, now = plain[i][8*j], plain[i][8*j+1]
                v2, now2 = plain[i][8*j+8], plain[i][8*j+9]
                if (v | v2) in marks or any(len(m & now) == len(m & now2) == 1 and len(G[min(m)] & G[max(m)]) == 2 for m in marks):
                    guess = (1, j)
                    break
                if now in marks:
                    guess = (2, j)
                    break
            check(L == min(12, mine[i, 0]) and guess == (kind, k), name, "prediction", i, guess, kind, k)
            left = next((q-1 for q, (x, y) in enumerate(zip(H, plain[i])) if x != y), -1)
            if bad(H, last, 8*L+48):
                fate = 3
            elif left < 0:
                fate = 0
            else:
                lit = set().union(*H[:left+1]) | {x for q in trace(G, p, 7, True) for x in q}
                s = min(left+48, 8*L+48)
                fate = 1 if (H[s] | H[s+1]) <= lit else 2
            check((left, fate) == (tau, end), name, "reader", i, left, fate, tau, end)
            table[0, kind, end] += 1
            seen += 1
    return name, seen, undone, table[0].tolist()


def trace(G, p, n, reverse=False):
    """The start and the next n places, or the n places behind the start."""
    out = [p]
    for _ in range(n):
        if reverse:
            v, a, b = out[-1]
            x, y = straight(G, a, v), straight(G, b, v)
            u = [z for z in G[x] & G[y] if z != v] if x is not None and y is not None and x != y else []
            q = (u[0], y, x) if len(u) == 1 else None
        else:
            q = forward(G, *out[-1])
        if q is None:
            break
        out.append(q)
    return out


def main():
    S = json.loads((DATA/"summary.json").read_text(encoding="utf-8"))
    with np.load(DATA/"runs.npz") as z, np.load(ROOT/"results/EXP-075/runs.npz") as y:
        D = {k: z[k] for k in z.files}
        A = {r["name"]: y["A_"+r["name"]].astype(int) for r in S["networks"]}
    jobs = [(r["name"], r["closed"], A[r["name"]], D["twin_"+r["name"]].astype(int), D["alone_"+r["name"]], D["twin_alone_"+r["name"]], D.get("readers_"+r["name"])) for r in S["networks"]]
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as pool:
        done = list(pool.map(audit, jobs))
    shut, wide = [r["name"] for r in S["networks"] if r["closed"]], [r["name"] for r in S["networks"] if not r["closed"]]
    R = np.concatenate([D["readers_"+n] for n in shut])
    W = R[R[:, 2] == 0]
    cross, free = W[W[:, 3] == 1], W[W[:, 3] == 0]
    good = (cross[:, 7] == 1) & np.isin(cross[:, 6]-8*cross[:, 4], (-2, 6))
    calm = (free[:, 7] != 3) & ((free[:, 6] < 0) | (free[:, 6] >= 8*free[:, 5]-2))
    share = lambda X: float(np.mean(X[:, 0] >= 3)) if len(X) else 0.
    full = sum(((D["readers_"+n][:, 2] == 0) & (D["readers_"+n][:, 3] == 1)).sum() >= 100 for n in shut)
    a = len(shut) == 39 and min(D["alone_"+n][:, 0].min() for n in shut) >= 3 and max(D["alone_"+n][:, 3].max() for n in shut) == 3 and np.mean([r["scattered"]/40 for r in S["networks"] if r["closed"]]) <= .05
    b = good.mean() >= .99 and calm.mean() >= .99 and (W[:, 7] == 3).mean() <= .01 and full >= 30
    open_three = np.mean([share(D["alone_"+n]) for n in wide])
    c = len(wide) == 57 and open_three >= .2 and np.mean([share(D["twin_alone_"+n]) for n in A]) <= .02 and np.concatenate([D["alone_"+n] for n in wide])[:, 1].mean() <= .05
    check([bool(a), bool(b), bool(c)] == [S["H119a"], S["H119b"], S["H119c"]], "gates", a, b, c)
    check(abs(good.mean()-S["cross_right"]) < 1e-12 and abs(calm.mean()-S["free_right"]) < 1e-12 and abs(open_three-S["open_three"]) < 1e-12, "numbers")
    print(json.dumps(dict(networks=len(done), readers_repeated=sum(d[1] for d in done), runs_undone=sum(d[2] for d in done), cross=int(len(cross)), cross_back=int(good.sum()), free=int(len(free)), free_kept=int(calm.sum()), gates=[bool(a), bool(b), bool(c)])))


if __name__ == "__main__":
    main()
