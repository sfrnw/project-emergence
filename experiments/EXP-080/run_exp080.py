"""EXP-080. Walkers that exchange link ends on the closed sheets of EXP-075. See SPECIFICATION.md."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import time

import numba as nb
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-072"), str(ROOT/"experiments/EXP-048"), str(ROOT/"src"), str(ROOT/"reports/verification")]
OUT = ROOT/"results/EXP-080"
TICKS, PAIRS, GAP, TETHER, LONE, SPAN = 60, 400, 3, 3, 40, 8


def ring(A, C, v):
    """Neighbors of v in turning order if they form two pairs that share v only and four pairs that share v and one more dot, else None."""
    near = [int(x) for x in np.flatnonzero(A[v])]
    if len(near) != 4:
        return None
    across = [x for x in near[1:] if C[near[0], x] == 1]
    if len(across) != 1:
        return None
    b, d = (x for x in near[1:] if x != across[0])
    order = [near[0], b, across[0], d]
    fine = C[b, d] == 1 and all(C[order[i], order[i-1]] == 2 and not A[order[i], order[i-1]] for i in range(4)) and not A[near[0], across[0]] and not A[b, d]
    return order if fine else None


def ports(A):
    """Partner port and sign of every port SPAN*dot+p, and the dots with a ring. Where there is a ring, ports p and p+2 are opposite. Empty ports have partner -1."""
    n, C = len(A), A @ A
    order = [ring(A, C, v) for v in range(n)]
    good = np.array([o is not None for o in order])
    order = [o if o is not None else [int(x) for x in np.flatnonzero(A[v])] for v, o in enumerate(order)]
    partner, sign = np.full(SPAN*n, -1), np.ones(SPAN*n, np.int64)
    for v in range(n):
        for p, x in enumerate(order[v]):
            q = order[x].index(v)
            partner[SPAN*v+p] = SPAN*x+q
            if good[v] and good[x] and not A[order[v][(p+1) % 4], order[x][(q-1) % 4]]:
                sign[SPAN*v+p] = -1
    return partner, sign, good


@nb.njit(cache=True)
def ahead(a, good):
    """The opposite port of the same dot. A dot without a ring sends the walker back through the port it came from."""
    v = a//SPAN
    return SPAN*v+(a-SPAN*v+2) % 4 if good[v] else a


@nb.njit(cache=True)
def exchange(partner, sign, good, left, walkers, active, far, tether, back):
    """Each free active walker exchanges the partners of the hand-side ports of its last two dots. Its own inverse. The order matters only with a tether."""
    for k in range(len(walkers)):
        i = len(walkers)-1-k if back else k
        u, v = left[i]//SPAN, walkers[i, 0]//SPAN
        free = active[i] and u != v and good[u] and good[v]
        for j in range(len(walkers)):
            if j != i and (left[j]//SPAN == u or left[j]//SPAN == v or walkers[j, 0]//SPAN == u or walkers[j, 0]//SPAN == v):
                free = False
        if not free:
            continue
        s = sign[left[i]]
        a, b = SPAN*u+(left[i]-SPAN*u+walkers[i, 1]*s) % 4, SPAN*v+(walkers[i, 0]-SPAN*v+walkers[i, 1]) % 4
        x, y = partner[a], partner[b]
        if x == b or tether and max(far[u, x//SPAN], far[v, y//SPAN], far[u, y//SPAN], far[v, x//SPAN]) > tether:
            continue
        at_x, at_y = sign[a]*s, sign[b]*s
        partner[b], partner[x], partner[a], partner[y] = x, b, y, a
        sign[b], sign[x], sign[a], sign[y] = at_x, at_x, at_y, at_y


@nb.njit(cache=True)
def tick(partner, sign, good, walkers, active, far, tether):
    left = walkers[:, 0].copy()
    for i in range(len(walkers)):
        walkers[i, 0], walkers[i, 1] = ahead(partner[left[i]], good), walkers[i, 1]*sign[left[i]]
    exchange(partner, sign, good, left, walkers, active, far, tether, False)


@nb.njit(cache=True)
def untick(partner, sign, good, walkers, active, far, tether):
    left = np.array([partner[ahead(a, good)] for a in walkers[:, 0]])
    exchange(partner, sign, good, left, walkers, active, far, tether, True)
    for i in range(len(walkers)):
        walkers[i, 0], walkers[i, 1] = left[i], walkers[i, 1]*sign[left[i]]


@nb.njit(cache=True)
def distance(partner, x, y):
    n = len(partner)//SPAN
    d, queue, head, tail = np.full(n, -1), np.empty(n, np.int64), 0, 1
    d[x], queue[0] = 0, x
    while head < tail:
        u = queue[head]
        head += 1
        if u == y:
            return d[u]
        for p in range(SPAN):
            w = partner[SPAN*u+p]//SPAN
            if w >= 0 and d[w] < 0:
                d[w], queue[tail] = d[u]+1, w
                tail += 1
    return n


@nb.njit(cache=True)
def corners(partner, good):
    """Number of corners (two ports p, p+1 of a dot with a ring) whose links belong to a cycle of four."""
    count = 0
    for v in range(len(good)):
        for p in range(4 if good[v] else 0):
            x, y, found = partner[SPAN*v+p]//SPAN, partner[SPAN*v+(p+1) % 4]//SPAN, False
            for i in range(SPAN):
                w = partner[SPAN*x+i]//SPAN
                if w != v and w >= 0:
                    for j in range(SPAN):
                        found |= partner[SPAN*w+j]//SPAN == y
            count += found
    return count


@nb.njit(cache=True)
def course(partner, sign, good, walkers, active, ticks, far, tether):
    partner, sign, walkers = partner.copy(), sign.copy(), walkers.copy()
    out = np.zeros((ticks+1, len(walkers)), np.int64)
    out[0] = walkers[:, 0]
    for t in range(ticks):
        tick(partner, sign, good, walkers, active, far, tether)
        out[t+1] = walkers[:, 0]
    return out


@nb.njit(cache=True)
def first(one, two):
    """First tick at which two courses are at different dots, or -1."""
    for t in range(len(one)):
        if one[t]//SPAN != two[t]//SPAN:
            return t
    return -1


@nb.njit(cache=True)
def meet(partner, sign, good, far, starts, ticks, tether):
    """Per pair: first change of each course, smallest gap up to the later one (or to the end), largest original distance crossed in one tick,
    corners at the later change (or at the end), and first change of each course when the other walker does not exchange."""
    out, yes = np.zeros((len(starts), 7), np.int64), np.ones(2, np.bool_)
    for k in range(len(starts)):
        two = starts[k]
        alone = [course(partner, sign, good, two[i:i+1], yes[:1], ticks, far, tether)[:, 0] for i in (0, 1)]
        both = course(partner, sign, good, two, yes, ticks, far, tether)
        change = [first(both[:, i], alone[i]) for i in (0, 1)]
        end = max(change) if min(change) >= 0 else ticks
        P, S, W = partner.copy(), sign.copy(), two.copy()
        gap, jump = distance(P, W[0, 0]//SPAN, W[1, 0]//SPAN), 0
        for t in range(ticks):
            tick(P, S, good, W, yes, far, tether)
            for i in (0, 1):
                jump = max(jump, far[both[t, i]//SPAN, both[t+1, i]//SPAN])
            if t < end:
                gap = min(gap, distance(P, W[0, 0]//SPAN, W[1, 0]//SPAN))
            if t == end-1:
                out[k, 4] = corners(P, good)
        out[k, 0], out[k, 1], out[k, 2], out[k, 3] = change[0], change[1], gap, jump
        for i in (0, 1):
            quiet = yes.copy()
            quiet[1-i] = False
            out[k, 5+i] = first(course(partner, sign, good, two, quiet, ticks, far, tether)[:, i], alone[i])
    return out


@nb.njit(cache=True)
def solo(partner, sign, good, far, walker, ticks):
    """Corners after every tick of a lone walker."""
    partner, sign, walker, out = partner.copy(), sign.copy(), walker.copy(), np.zeros(ticks, np.int64)
    for t in range(ticks):
        tick(partner, sign, good, walker, np.ones(1, np.bool_), far, 0)
        out[t] = corners(partner, good)
    return out


def distances(A):
    reach, D, d = np.eye(len(A), dtype=bool), np.where(np.eye(len(A), dtype=bool), 0, len(A)), 0
    while True:
        d += 1
        new = (reach.astype(np.float32) @ (A > 0).astype(np.float32) > 0) & ~reach
        if not new.any():
            return D
        D[new], reach = d, reach | new


def links(partner):
    n = len(partner)//SPAN
    A = np.zeros((n, n), np.int64)
    a = np.flatnonzero(partner >= 0)
    np.add.at(A, (a//SPAN, partner[a]//SPAN), 1)
    return A


def loop(partner, good, a):
    b, k = ahead(partner[a], good), 1
    while b != a:
        b, k = ahead(partner[b], good), k+1
    return k


def shape(A):
    return tuple(np.round(np.linalg.eigvalsh(A.astype(float)), 6))


def draw(rng, partner, k, walkers):
    """Random ports with a link, random hands."""
    return np.stack([rng.choice(np.flatnonzero(partner >= 0), (k, walkers)), rng.choice([-1, 1], (k, walkers))], 2)


def alone(A, partner, sign, good, far, rng):
    """Lone walkers: length L of the line, first tick with all corners (0 for none), all corners again at 2(L-1), fewest corners up to then,
    other spectrum at the first such tick, and the strict surface test there."""
    from check_071 import flat
    n, own, rows = len(A), shape(A), []
    for w in draw(rng, partner, LONE, 1):
        L = loop(partner, good, w[0, 0])
        count = solo(partner, sign, good, far, w, 2*(L-1))
        full, other, strict = np.flatnonzero(count == 4*n), 0, 0
        if len(full):
            P, S, W = partner.copy(), sign.copy(), w.copy()
            forward(P, S, good, W, int(full[0])+1, far)
            B = links(P)
            other, strict = int(shape(B) != own), int(flat(B))
        rows.append((L, int(full[0])+1 if len(full) else 0, int(count[-1] == 4*n), int(count.min()), other, strict))
    return np.array(rows, int)


def oriented(partner, sign):
    """True if the signs can all be made +1, which means that the sheet has two sides."""
    side, todo = {0: 1}, [0]
    while todo:
        v = todo.pop()
        for a in range(SPAN*v, SPAN*v+4):
            w, s = int(partner[a])//SPAN, side[v]*int(sign[a])
            if w not in side:
                side[w] = s
                todo.append(w)
            elif side[w] != s:
                return False
    return True


def late(partner, sign, good, far, rng):
    """Corners left after 100, 1,000 and 10,000 ticks of two walkers."""
    rows = []
    for w in draw(rng, partner, 20, 2):
        P, S, W, row, t = partner.copy(), sign.copy(), w.copy(), [], 0
        for stop in (100, 1000, 10000):
            forward(P, S, good, W, stop-t, far)
            t = stop
            row.append(corners(P, good))
        rows.append(row)
    return np.array(rows)


@nb.njit(cache=True)
def forward(partner, sign, good, walkers, ticks, far):
    for _ in range(ticks):
        tick(partner, sign, good, walkers, np.ones(len(walkers), np.bool_), far, 0)


def network(job):
    from emergence.compute import full_speed
    import run_exp072 as older
    full_speed()
    name, A, closed, seed = job
    path = OUT/"parts"/f"{name}.npz"
    if path.exists():
        return name
    a, b, c, d, e = (np.random.default_rng(s) for s in seed.spawn(5))
    twin = older.shuffled(A.astype(np.int8), a).astype(np.int64)
    A, out = A.astype(np.int64), dict(twin=twin.astype(np.int8))
    for key, B, rng in (("", A, b), ("twin_", twin, c)):
        partner, sign, good = ports(B)
        far, starts = distances(B), draw(rng, partner, PAIRS, 2)
        out.update({key+"good": good.sum(), key+"starts": starts, key+"free": meet(partner, sign, good, far, starts, TICKS, 0)})
        if closed and not key:
            out.update(two_sided=oriented(partner, sign), tied=meet(partner, sign, good, far, starts, TICKS, TETHER), alone=alone(A, partner, sign, good, far, d), late=late(partner, sign, good, far, e), shape=np.array(shape(A)))
    np.savez_compressed(path, **out)
    return name


def mutual(X):
    return (X[:, 0] >= 0) & (X[:, 1] >= 0)


def apart(X):
    return mutual(X) & (X[:, 2] >= GAP)


def judge(rows):
    """Every row is a dictionary with name, closed, dots and the arrays of one network."""
    sheets, open_ = [r for r in rows if r["closed"]], [r for r in rows if not r["closed"]]
    two = [r for r in sheets if r["two_sided"]]
    lone = np.concatenate([np.column_stack([r["alone"], np.full(len(r["alone"]), 4*r["dots"])]) for r in two])
    clear = (lone[:, 1] == lone[:, 0]-1) & (lone[:, 2] == 1) & (lone[:, 3] >= lone[:, 6]-12)
    X = np.concatenate([r["free"] for r in sheets])
    calm = X[apart(X)]
    later = np.maximum(calm[:, 0], calm[:, 1])
    quiet = np.all([(calm[:, i] < 0) | (calm[:, i] > later) for i in (5, 6)], 0)
    share = lambda group, key: [float(apart(r[key]).mean()) for r in group]
    left = lambda key: np.array([r[key][apart(r[key]), 4].mean()/(4*r["dots"]) if apart(r[key]).any() else np.nan for r in sheets])
    free, tied = left("free"), left("tied")
    changed = (X[:, 0] >= 0) | (X[:, 1] >= 0)
    any_ = lambda x: float(((x[:, 0] >= 0) | (x[:, 1] >= 0)).mean())
    out = dict(sheets=len(sheets), two_sided=len(two), shapes=len({tuple(np.round(r["shape"], 5)) for r in sheets}), lone=len(lone), lone_clear=float(clear.mean()), lone_other_shape=float(lone[:, 4].mean()), lone_strict=float(lone[:, 5].mean()),
               one_sided_flat=[int((r["alone"][:, 1] > 0).sum()) for r in sheets if not r["two_sided"]],
               apart=float(np.mean(share(sheets, "free"))), apart_least=sorted(share(sheets, "free"))[:5], sheets_one_percent=int(sum(x >= .01 for x in share(sheets, "free"))), mutual=float(np.mean([mutual(r["free"]).mean() for r in sheets])),
               mutual_of_changed=float(mutual(X)[changed].mean()), apart_pairs=len(calm), silent=float(quiet.mean()),
               jump=float(np.mean([(r["free"][:, 3] > TETHER).mean() for r in sheets])), jump_most=int(X[:, 3].max()), tied_jump_most=int(max(r["tied"][:, 3].max() for r in sheets)), tied_apart=float(np.mean(share(sheets, "tied"))),
               left=float(np.nanmean(free)), tied_left=float(np.nanmean(tied)), sheets_better=int((free > tied).sum()), late=[float(x) for x in np.mean([r["late"].mean(0)/(4*r["dots"]) for r in sheets], 0)],
               open=len(open_), open_apart=float(np.mean(share(open_, "free"))), open_mutual=float(np.mean([mutual(r["free"]).mean() for r in open_])), open_ring=float(np.mean([r["good"]/r["dots"] for r in open_])), twin_change=float(np.mean([any_(r["twin_free"]) for r in rows])), twin_ring=float(np.mean([r["twin_good"]/r["dots"] for r in rows])))
    out.update(H120a=out["lone_clear"] == 1 and out["lone_other_shape"] >= .9,
               H120b=out["apart"] >= .05 and out["sheets_one_percent"] >= 35 and out["mutual_of_changed"] >= .9 and out["silent"] >= .99,
               H120c=out["jump"] >= .25 and out["left"] >= .85 and out["sheets_better"] >= 35,
               H120d=.01 <= out["open_apart"] < out["apart"] and out["twin_change"] <= .001)
    return {k: bool(v) if isinstance(v, np.bool_) else v for k, v in out.items()}


def main():
    begin = time.perf_counter()
    if (OUT/"summary.json").exists():
        raise FileExistsError("EXP-080 has run")
    (OUT/"parts").mkdir(parents=True, exist_ok=True)
    runs = json.loads((ROOT/"results/EXP-075/summary.json").read_text(encoding="utf-8"))["runs"]
    listed = [(f"{arm}_{r['start']}", bool(r["closed"])) for arm in runs for r in runs[arm]]
    with np.load(ROOT/"results/EXP-075/runs.npz") as z:
        jobs = [(name, z["A_"+name], closed, seed) for (name, closed), seed in zip(listed, np.random.SeedSequence([80080, 359]).spawn(len(listed)))]
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 3) as pool:
        for i, name in enumerate(pool.map(network, jobs)):
            print(i+1, name, round(time.perf_counter()-begin), flush=True)
    rows, data = [], {}
    for name, A, closed, _ in jobs:
        with np.load(OUT/"parts"/f"{name}.npz") as z:
            part = {k: z[k] for k in z.files}
        rows.append(dict(name=name, closed=closed, dots=len(A), **part))
        data.update({f"{k}_{name}": v for k, v in part.items()})
    np.savez_compressed(OUT/"runs.npz", **data)
    report = dict(**judge(rows), networks=[dict(name=r["name"], closed=r["closed"], dots=r["dots"]) for r in rows], seconds=time.perf_counter()-begin)
    (OUT/"summary.json").write_text(json.dumps(report)+"\n", encoding="utf-8")
    for path in (OUT/"parts").iterdir():
        path.unlink()
    (OUT/"parts").rmdir()
    print(json.dumps({k: v for k, v in report.items() if k != "networks"}))


if __name__ == "__main__":
    main()
