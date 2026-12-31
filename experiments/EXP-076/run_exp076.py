"""EXP-076. One reversible rule, one particle, and the networks of EXP-075. See SPECIFICATION.md."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import time

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-072"), str(ROOT/"experiments/EXP-048"), str(ROOT/"src")]
OUT = ROOT/"results/EXP-076"
BORN = np.zeros(64, bool)
BORN[[2, 3, 5, 6, 7]] = True
TICKS, SHORT = 200, 40
CLASSES = [("head-on", gap, off, (off, gap), (0, -1)) for gap in (4, 5) for off in range(-2, 3)]+[("crossing", 4, off, (-4, 4+off), (1, 0)) for off in (-1, 0, 1)]


def close(A):
    """Linked dots, and unlinked dots with at least two common neighbors."""
    A = A.astype(int)
    shared = A @ A
    np.fill_diagonal(shared, 0)
    return ((A > 0) | (shared >= 2)).astype(np.int32)


def tick(before, now, M):
    return now, (~now & BORN[now.astype(np.int32) @ M]) ^ before


def dominoes(A):
    """All (tail, tail, head, head): squares u, x, y, v with links u-v and x-y, once for each direction of motion."""
    shared, out = A.astype(int) @ A.astype(int), []
    for u in range(len(A)):
        for v in np.flatnonzero(A[u]):
            for x in np.flatnonzero(A[u]):
                if x > u and x != v and not A[x, v]:
                    out += [(u, int(x), int(v), int(y)) for y in np.flatnonzero(A[v] & A[x]) if y != u and not A[u, y] and shared[v, x] == 2 and shared[u, y] == 2]
    return out


def lives(A, bent=None):
    """Ticks each domino stays on its predicted path. With bent links also whether one was near at the end."""
    A = A.astype(int)
    M, shared, D, n = close(A), A @ A, dominoes(A), len(A)
    before, now = np.zeros((len(D), n), bool), np.zeros((len(D), n), bool)
    for i, (u, x, v, y) in enumerate(D):
        before[i, [u, x]] = now[i, [v, y]] = True
    life, near, place = np.full(len(D), TICKS), np.zeros(len(D), bool), np.array(D, int).reshape(-1, 4)
    alive = np.ones(len(D), bool)
    ahead = {(u, v): [int(w) for w in np.flatnonzero(A[v]) if w != u and shared[u, w] == 1] for u in range(n) for v in np.flatnonzero(A[u])}
    for t in range(TICKS):
        if not alive.any():
            break
        before, now = tick(before, now, M)
        for i in np.flatnonzero(alive):
            u, x, v, y = map(int, place[i])
            p, q = ahead[u, v], ahead[x, y]
            if len(p) == len(q) == 1 and p != q and now[i].sum() == 2 and now[i, p[0]] and now[i, q[0]] and A[p[0], q[0]]:
                place[i] = v, y, p[0], q[0]
            else:
                alive[i], life[i] = False, t
                if bent is not None:
                    dots = np.zeros(n, bool)
                    dots[[u, x, v, y, *p, *q]] = True
                    near[i] = bent[dots | (dots.astype(np.int32) @ M > 0)].any()
    return life, near


def grid_run(kind, size=48):
    """Course of one class on a grid large enough that nothing returns. Returns states, room and tick of separation."""
    _, _, _, (x, y), (dx, dy) = kind
    before, now, o = np.zeros((size, size), bool), np.zeros((size, size), bool), size//2
    for (i, j), (di, dj) in (((o, o), (0, 1)), ((o+x, o+y), (dx, dy))):
        for k in (0, 1):
            head = (i+k, j) if di == 0 else (i, j+k)
            now[head] = before[head[0]-di, head[1]-dj] = True
    states, touched = [(before, now)], False
    for _ in range(20):
        c = sum(np.roll(now, (i, j), (0, 1)).astype(int) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j)
        before, now = now, (~now & BORN[c]) ^ before
        states.append((before, now))
        parts = pieces(before | now)
        whole = len(parts) == 2 and all(is_domino(before, now, p) for p in parts)
        touched |= not whole
        if touched and whole:
            break
    else:
        raise ValueError("no separation")
    used = np.any([a | b for a, b in states], 0)
    room = np.any([np.roll(used, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)], 0)
    cells = lambda s: [tuple(int(v) for v in q-o) for q in np.argwhere(s)]
    return [(cells(a), cells(b)) for a, b in states], cells(room)


def pieces(live):
    left, out = set(map(tuple, np.argwhere(live))), []
    while left:
        todo = [left.pop()]
        part = list(todo)
        while todo:
            i, j = todo.pop()
            for q in [(i+a, j+b) for a in (-1, 0, 1) for b in (-1, 0, 1)]:
                if q in left:
                    left.remove(q)
                    todo.append(q)
                    part.append(q)
        out.append(part)
    return out


def is_domino(before, now, part):
    a, b = ([q for q in part if s[q]] for s in (before, now))
    if len(a) != 2 or len(b) != 2:
        return False
    (p, q), (r, s) = np.array(sorted(a)), np.array(sorted(b))
    return abs(q-p).sum() == 1 and (r-p == s-q).all() and abs(r-p).sum() == 1 and (r-p) @ (q-p) == 0


def compass(A):
    """Neighbors of each dot, and the dot straight on for each directed link of a flat sheet."""
    shared, near = A @ A, [set(map(int, np.flatnonzero(r))) for r in A]
    return near, {(u, v): next(w for w in near[v] if w != u and shared[u, w] == 1) for v in range(len(A)) for u in near[v]}


def unroll(guide, v, a, b, span=9):
    """Dots at grid places reached from v with first axis v-a and second axis v-b."""
    near, on = guide
    fourth = lambda p, q, o: next(w for w in near[p] & near[q] if w != o)
    P = {(0, 0): v, (1, 0): a, (0, 1): b, (-1, 0): on[a, v]}
    for i in range(2, span+1):
        P[i, 0], P[-i, 0] = on[P[i-2, 0], P[i-1, 0]], on[P[2-i, 0], P[1-i, 0]]
    for s in (1, -1):
        for i in range(1, span+1):
            P[s*i, 1] = fourth(P[s*(i-1), 1], P[s*i, 0], P[s*(i-1), 0])
    for i in range(-span, span+1):
        P[i, -1] = on[P[i, 1], P[i, 0]]
        for j in range(2, span+1):
            P[i, j], P[i, -j] = on[P[i, j-2], P[i, j-1]], on[P[i, 2-j], P[i, 1-j]]
    return P


def collide(A, courses):
    """For each class counts of (placements, with room, right, right with room)."""
    A = A.astype(int)
    M, shared, n, guide = close(A), A @ A, len(A), compass(A)
    maps = [unroll(guide, v, int(a), int(b)) for v in range(n) for a in np.flatnonzero(A[v]) for b in np.flatnonzero(A[v]) if a != b and shared[a, b] == 2]
    out = []
    for states, room in courses:
        lay = lambda P, cells: [P[q] for q in cells]
        before, now, want = (np.zeros((len(maps), n), bool) for _ in range(3))
        last, plain, wide = np.zeros((len(maps), n), bool), np.ones(len(maps), bool), np.zeros(len(maps), bool)
        for i, P in enumerate(maps):
            for state, cells in ((before, states[0][0]), (now, states[0][1]), (last, states[-1][0]), (want, states[-1][1])):
                dots = lay(P, cells)
                state[i, dots] = True
                plain[i] &= len(set(dots)) == len(dots)
            dots = lay(P, room)
            wide[i] = len(set(dots)) == len(dots)
        for _ in states[1:]:
            before, now = tick(before, now, M)
        right = plain & (before == last).all(1) & (now == want).all(1)
        out.append([len(maps), int(wide.sum()), int(right.sum()), int((right & wide).sum())])
    return out


def network(job):
    from emergence.compute import full_speed
    import run_exp048 as law
    full_speed()
    name, A, twin, courses = job
    k = law._compute_full_state(A.copy())[3]
    bent = ((abs(k) > 1e-9) & (A > 0)).any(1)
    life, near = lives(A, bent)
    row = dict(name=name, closed=twin is not None, life=life.tolist(), near=near.tolist())
    if twin is not None:
        row.update(twin=lives(twin)[0].tolist(), collisions=collide(A, courses))
    return row


def judge(rows):
    sheets, open_ = [r for r in rows if r["closed"]], [r for r in rows if not r["closed"]]
    hits = np.array([r["collisions"] for r in sheets])
    long = lambda life: float(np.mean(np.array(life) >= SHORT)) if len(life) else 0.
    deaths = np.concatenate([np.array(r["near"])[np.array(r["life"]) < SHORT] for r in open_])
    head = hits[:, :10, 2].sum(1)/hits[:, :10, 0].sum(1)
    out = dict(sheets=len(sheets), always=sum(min(r["life"]) == TICKS and len(r["life"]) > 0 for r in sheets), with_room=int(hits[..., 1].sum()), right_with_room=int(hits[..., 3].sum()),
               roomy_sheets=int((hits[..., 1] > 0).all(1).sum()), head_on=float(head.mean()), crossing=float((hits[:, 10:, 2].sum(1)/hits[:, 10:, 0].sum(1)).mean()),
               open=len(open_), open_long=float(np.mean([long(r["life"]) for r in open_])), open_median=float(np.median(np.concatenate([r["life"] for r in open_]))),
               twin_long=float(np.mean([long(r["twin"]) for r in sheets])), deaths=len(deaths), deaths_near_bent=float(deaths.mean()))
    out.update(H117a=out["always"] == out["sheets"], H117b=out["with_room"] == out["right_with_room"] and out["roomy_sheets"] >= 10 and out["head_on"] >= .75,
               H117c=out["open_long"] <= .25 and out["twin_long"] <= .01 and out["deaths_near_bent"] >= .95)
    return out


def main():
    begin = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    import run_exp072 as older
    runs = json.loads((ROOT/"results/EXP-075/summary.json").read_text(encoding="utf-8"))["runs"]
    courses, seeds, jobs, twins = [grid_run(c) for c in CLASSES], np.random.SeedSequence([76076, 349]).spawn(96), [], {}
    with np.load(ROOT/"results/EXP-075/runs.npz") as z:
        for (arm, r), seed in zip([(a, r) for a in runs for r in runs[a]], seeds):
            name, A = f"{arm}_{r['start']}", z[f"A_{arm}_{r['start']}"]
            twin = older.shuffled(A, np.random.default_rng(seed)) if r["closed"] else None
            if twin is not None:
                twins[name] = twin
            jobs.append((name, A, twin, courses))
    with ProcessPoolExecutor(8) as pool:
        rows = list(pool.map(network, jobs))
    np.savez_compressed(OUT/"twins.npz", **twins)
    report = dict(classes=[c[:3] for c in CLASSES], ticks=[len(s)-1 for s, _ in courses], **judge(rows), networks=rows, seconds=time.perf_counter()-begin)
    (OUT/"summary.json").write_text(json.dumps(report)+"\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "networks"}))


if __name__ == "__main__":
    main()
