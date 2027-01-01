"""EXP-078. One reversible rule for dots and links on the networks of EXP-075. See SPECIFICATION.md."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import time

import numba as nb
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-072"), str(ROOT/"experiments/EXP-048"), str(ROOT/"src")]
OUT = ROOT/"results/EXP-078"
TICKS, STEPS, WRITERS, WRITE, REACH, AFTER = 320, 40, 12, 4, 12, 48
LIVE_MAX, LINK_MAX = 12, 40
KINDS, ENDS = ("free", "cross", "along"), ("kept", "back", "elsewhere", "melt")


@nb.njit(cache=True)
def kind(x, y):
    """0 dark, 1 born, 2 gone, 3 stayed, from the previous and the present state."""
    return 2*x+y


@nb.njit(cache=True)
def movable(p, q):
    return (p+q == 1 or p+q == 2) and p < 3 and q < 3 or p == q == 1


@nb.njit(cache=True)
def rewire(A, before, now):
    """Toggle every movable pair with a common neighbor over links that do not join a movable pair. Returns the number of toggles."""
    n, m = len(A), 0
    k = np.array([kind(before[v], now[v]) for v in range(n)])
    us, ws = np.empty(n*n//2, np.int32), np.empty(n*n//2, np.int32)
    seen = np.full(n, -1)
    for u in range(n):
        if k[u] == 1 or k[u] == 2:
            for x in range(n):
                if A[u, x] and not movable(k[u], k[x]):
                    for w in range(n):
                        if A[x, w] and w != u and seen[w] != u and movable(k[u], k[w]) and not movable(k[x], k[w]) and (k[w] == 0 or w < u):
                            seen[w] = u
                            us[m], ws[m] = u, w
                            m += 1
    for i in range(m):
        A[us[i], ws[i]] ^= 1
        A[ws[i], us[i]] ^= 1
    return m


@nb.njit(cache=True)
def flags(A, now):
    n = len(A)
    c = np.zeros(n, np.int64)
    for v in range(n):
        if now[v]:
            for w in range(n):
                c[w] += A[v, w]
    return np.array([c[v] == 0 if now[v] else c[v] == 3 for v in range(n)])


@nb.njit(cache=True)
def run(A, before, now, ticks, links=True):
    """States S[q+1] at ticks q = -1, 0, ..., the final links, and the last tick reached. Stops when a dot has too many links."""
    A, n = A.copy(), len(A)
    S = np.zeros((ticks+2, n), np.bool_)
    S[0], S[1] = before, now
    for t in range(ticks):
        S[t+2] = flags(A, S[t+1]) ^ S[t]
        if links and rewire(A, S[t+1], S[t+2]):
            for v in range(n):
                if A[v].sum() > LINK_MAX:
                    return S[:t+3], A, t+1
    return S, A, ticks


@nb.njit(cache=True)
def rewind(A, before, now, ticks):
    A, before, now = A.copy(), before.copy(), now.copy()
    for _ in range(ticks):
        rewire(A, before, now)
        before, now = flags(A, before) ^ now, before
    return A, before, now


def begin(n, place):
    before, now = np.zeros(n, bool), np.zeros(n, bool)
    before[place[0]] = now[list(place[1:])] = True
    return before, now


def places(A):
    """Every (v, a, b) with a, b linked to v, not to each other, and exactly two common neighbors."""
    C = A @ A
    return [(v, int(a), int(b)) for v in range(len(A)) for a in np.flatnonzero(A[v]) for b in np.flatnonzero(A[v]) if a < b and C[a, b] == 2 and not A[a, b]]


def only(x):
    return int(x[0]) if len(x) == 1 else None


def ahead(A, C, place):
    """The next place (w; b', a') of the course, or None where the network does not define it."""
    v, a, b = place
    w = only([x for x in np.flatnonzero(A[a] & A[b]) if x != v])
    if w is None:
        return None
    on = lambda x: only([y for y in np.flatnonzero(A[w]) if y != x and C[x, y] == 1])
    a2, b2 = on(b), on(a)
    return None if a2 is None or b2 is None or a2 == b2 else (w, a2, b2)


def behind(A, C, place):
    v, a, b = place
    on = lambda x: only([y for y in np.flatnonzero(A[v]) if y != x and C[x, y] == 1])
    a2, b2 = on(b), on(a)
    u = only([x for x in np.flatnonzero(A[a2] & A[b2]) if x != v]) if a2 is not None and b2 is not None and a2 != b2 else None
    return None if u is None else (u, a2, b2)


def chain(step, A, C, place, n):
    out = [place]
    while len(out) <= n and (q := step(A, C, out[-1])) is not None:
        out.append(q)
    return out


def steps(A, C, place, S, last):
    """Complete steps in a row."""
    k = 0
    for q in chain(ahead, A, C, place, last//8)[1:]:
        x, y = S[8*k+8], S[8*k+9]
        if not (x.sum() == 1 and y.sum() == 2 and x[q[0]] and y[q[1]] and y[q[2]]):
            break
        k += 1
    return k


def melted(S, last, ticks):
    return last < ticks or bool((S.sum(1) > LIVE_MAX).any())


def alone(A):
    C, n, out = A @ A, len(A), []
    for place in places(A):
        S, B, last = run(A, *begin(n, place), TICKS)
        F, _, _ = run(A, *begin(n, place), TICKS, False)
        out.append((steps(A, C, place, S, last), melted(S, last, TICKS), int((A != B).sum()//2), int(F.any(0).sum())))
    return np.array(out, int).reshape(-1, 4)


def scattered(A, place, rng):
    """One step's time under the same dot rule with equally many toggles at random pairs that share a neighbor."""
    B, (before, now) = A.copy(), begin(len(A), place)
    for _ in range(8):
        before, now = now, flags(B, now) ^ before
        m = rewire(B.copy(), before, now)
        P = np.argwhere(np.triu(B.astype(int) @ B > 0, 1))
        for u, v in P[rng.choice(len(P), min(m, len(P)), replace=False)]:
            B[u, v] ^= 1
            B[v, u] ^= 1
    q = ahead(A, A @ A, place)
    return q is not None and before.sum() == 1 and now.sum() == 2 and bool(before[q[0]] and now[q[1]] and now[q[2]])


def predict(course, marks, L):
    """Kind and first step. The second entry of the next place lies diagonally ahead of the present second entry, likewise the third."""
    for k in range(L):
        (v, a, b), (v2, a2, b2) = course[k], course[k+1]
        if marks & {frozenset((v, v2)), frozenset((a, a2)), frozenset((b, b2))}:
            return 1, k
        if frozenset((a, b)) in marks:
            return 2, k
    return 0, -1


def read(A, C, H, place, L, plain):
    """Compare a reader on the marked links H with its history on the unmarked sheet."""
    ticks = 8*L+AFTER
    S, _, last = run(H, *begin(len(A), place), ticks)
    n = min(len(S), len(plain))
    other = np.flatnonzero((S[:n] != plain[:n]).any(1))
    tau = int(other[0])-1 if len(other) else -1
    if melted(S, last, ticks):
        return tau, 3
    if tau < 0:
        return tau, 0
    known = S[:tau+1].any(0)
    known[[x for q in chain(behind, A, C, place, 7)[1:] for x in q]] = True
    return tau, 2 if (S[min(tau+AFTER, ticks):min(tau+AFTER, ticks)+2].any(0) & ~known).any() else 1


def readers(A, rng):
    """Rows of writer, reader, arm (0 written, 1 random), kind, first step k, L, tick of departure, end."""
    C, n, P, rows = A @ A, len(A), places(A), []
    plain = [run(A, *begin(n, q), 8*REACH+AFTER)[0] for q in P]
    far = [min(REACH, steps(A, C, q, S, 8*REACH)) for q, S in zip(P, plain)]
    course = [chain(ahead, A, C, q, REACH) for q in P]
    squares = sorted({tuple(sorted(q[1:])) for q in P})
    able = [i for i in range(len(P)) if far[i] >= WRITE]
    for w in rng.choice(able, min(WRITERS, len(able)), replace=False):
        written = run(A, *begin(n, P[w]), 8*WRITE)[1]
        count = int((written != A).sum()//2)
        random = A.copy()
        for i in rng.choice(len(squares), count, replace=False):
            u, v = squares[i]
            random[u, v] = random[v, u] = 1
        for arm, H in enumerate((written, random)):
            marks = {frozenset(map(int, e)) for e in np.argwhere(H != A)}
            shut = np.zeros(n, bool)
            shut[[x for e in marks for x in e]] = True
            shut |= A[shut].any(0)
            for i, q in enumerate(P):
                if not shut[list(q)].any() and far[i]:
                    kind_, k = predict(course[i], marks, far[i])
                    tau, end = read(A, C, H, q, far[i], plain[i])
                    rows.append((w, i, arm, kind_, k, far[i], tau, end))
    return np.array(rows, int).reshape(-1, 8)


def distances(A):
    D, reach, d = np.where(np.eye(len(A), dtype=bool), 0, 99), np.eye(len(A), dtype=bool), 0
    while not reach.all():
        d += 1
        new = (reach.astype(np.float32) @ A.astype(np.float32) > 0) & ~reach
        D[new], reach = d, reach | new
    return D


def together(A, rng, pairs=100):
    """Two walkers at once: melted, tick of the first influence (-1 for none), smallest distance of live dots up to then."""
    n, P, D, out = len(A), places(A), distances(A), []
    while len(out) < pairs:
        p, q = (P[i] for i in rng.choice(len(P), 2, replace=False))
        if len({*p, *q}) < 6:
            continue
        both = [x | y for x, y in zip(begin(n, p), begin(n, q))]
        S, _, last = run(A, *both, TICKS)
        one, two = (run(A, *begin(n, r), TICKS)[0][:len(S)] for r in (p, q))
        m = min(len(one), len(two), len(S))
        other = np.flatnonzero((S[:m] != one[:m] | two[:m]).any(1))
        tau = int(other[0])-1 if len(other) else -1
        near = min((int(D[np.ix_(x, y)].min()) for x, y in zip(one[:m if tau < 0 else tau+1], two[:m]) if x.any() and y.any()), default=99)
        out.append((melted(S, last, TICKS), tau, near))
    return np.array(out, int)


def returns(A, rng):
    """Starts whose dots and links come back exactly when 320 ticks are undone, out of five."""
    n, P, good = len(A), places(A), 0
    for i in rng.choice(len(P), 5, replace=False):
        s = begin(n, P[i])
        S, B, last = run(A, *s, TICKS)
        C, x, y = rewind(B, S[last], S[last+1], last)
        good += (C == A).all() and (x == s[0]).all() and (y == s[1]).all()
    return int(good)


def network(job):
    from emergence.compute import full_speed
    import run_exp072 as older
    full_speed()
    name, A, closed, seed = job
    A = A.astype(np.int64)
    a, b, c, d, e = (np.random.default_rng(s) for s in seed.spawn(5))
    twin = older.shuffled(A.astype(np.int8), a).astype(np.int64)
    out = dict(name=name, closed=closed, alone=alone(A), twin=twin, twin_alone=alone(twin), returns=returns(A, b))
    if closed:
        P = places(A)
        out.update(scattered=int(sum(scattered(A, P[i], c) for i in c.choice(len(P), 40, replace=False))), readers=readers(A, d), together=together(A, e))
    return out


def judge(rows):
    sheets, open_ = [r for r in rows if r["closed"]], [r for r in rows if not r["closed"]]
    three = lambda x: float((x[:, 0] >= 3).mean()) if len(x) else 0.
    R = [r["readers"][r["readers"][:, 2] == 0] for r in sheets]
    every, random = np.concatenate(R), np.concatenate([r["readers"][r["readers"][:, 2] == 1] for r in sheets])

    def table(X):
        return {k: {e: int(((X[:, 3] == i) & (X[:, 7] == j)).sum()) for j, e in enumerate(ENDS)} for i, k in enumerate(KINDS)}

    def right(X, k):
        X = X[X[:, 3] == k]
        ok = (X[:, 7] == 1) & ((X[:, 6] == 8*X[:, 4]-2) | (X[:, 6] == 8*X[:, 4]+6)) if k else (X[:, 7] != 3) & ((X[:, 6] < 0) | (X[:, 6] >= 8*X[:, 5]-2))
        return float(ok.mean()) if len(X) else 0.
    two = np.concatenate([r["together"] for r in sheets])
    walkers = np.concatenate([r["alone"] for r in open_])
    out = dict(sheets=len(sheets), starts=int(sum(len(r["alone"]) for r in sheets)), shortest=int(min(r["alone"][:, 0].min() for r in sheets)), frozen_most=int(max(r["alone"][:, 3].max() for r in sheets)),
               scattered=float(np.mean([r["scattered"]/40 for r in sheets])), cross_right=right(every, 1), free_right=right(every, 0), melt_readers=float((every[:, 7] == 3).mean()),
               full_sheets=int(sum((x[:, 3] == 1).sum() >= 100 for x in R)), written=table(every), random=table(random), random_cross_right=right(random, 1), open=len(open_),
               open_three=float(np.mean([three(r["alone"]) for r in open_])), twin_three=float(np.mean([three(r["twin_alone"]) for r in rows])), open_melt=float(walkers[:, 1].mean()), open_starts=len(walkers),
               sheet_melt=float(np.concatenate([r["alone"] for r in sheets])[:, 1].mean()), two_melt=float(two[:, 0].mean()), two_free=float((two[:, 1] < 0).mean()), silent=int(((two[:, 1] >= 0) & (two[:, 2] >= 5)).sum()),
               returns=[sum(r["returns"] for r in rows), 5*len(rows)], open_changed=float((walkers[:, 2] > 0).mean()))
    out.update(H119a=out["shortest"] >= 3 and out["frozen_most"] == 3 and out["scattered"] <= .05,
               H119b=out["cross_right"] >= .99 and out["free_right"] >= .99 and out["melt_readers"] <= .01 and out["full_sheets"] >= 30,
               H119c=out["open_three"] >= .2 and out["twin_three"] <= .02 and out["open_melt"] <= .05)
    return out


def main():
    start = time.perf_counter()
    OUT.mkdir(exist_ok=True)
    if (OUT/"summary.json").exists():
        raise FileExistsError("EXP-078 has run")
    runs = json.loads((ROOT/"results/EXP-075/summary.json").read_text(encoding="utf-8"))["runs"]
    listed, jobs = [(a, r) for a in runs for r in runs[a]], []
    with np.load(ROOT/"results/EXP-075/runs.npz") as z:
        for (arm, r), seed in zip(listed, np.random.SeedSequence([78078, 353]).spawn(len(listed))):
            jobs.append((f"{arm}_{r['start']}", z[f"A_{arm}_{r['start']}"], bool(r["closed"]), seed))
    rows = []
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 7) as pool:
        for row in pool.map(network, jobs):
            rows.append(row)
            print(len(rows), row["name"], round(time.perf_counter()-start), flush=True)
    data = {f"{key}_{r['name']}": r[key].astype(np.int8 if key == "twin" else np.int16) for r in rows for key in ("alone", "twin", "twin_alone", "readers", "together") if key in r}
    np.savez_compressed(OUT/"runs.npz", **data)
    report = dict(**judge(rows), networks=[dict(name=r["name"], closed=r["closed"], returns=r["returns"], scattered=r.get("scattered")) for r in rows], seconds=time.perf_counter()-start)
    (OUT/"summary.json").write_text(json.dumps(report)+"\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "networks"}))


if __name__ == "__main__":
    main()
