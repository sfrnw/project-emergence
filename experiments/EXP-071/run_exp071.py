"""Reversible motion on freshly grown surfaces. The adjacency matrix is the only input to the dynamics."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import time

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"experiments/EXP-048"))
OUT = ROOT/"results/EXP-071"
SIZES = {36: 12, 48: 24, 64: 48}
STARTS, TICKS, TURN = 64, 96, 64
RULES = ("main", "line", "free")
MATE = (1, 0, 3, 2)


def meeting(rule):
    """Local table on 16 port patterns. Ports 0,1 and 2,3 are straight partners."""
    table = np.zeros(16, int)
    for s in range(16):
        b = [s >> i & 1 for i in range(4)]
        out = [b[MATE[i]] for i in range(4)]
        if sum(b) == 2 and b[0] == b[1] and rule in ("main", "line"):
            out = [1-v for v in b]
        if sum(b) == 2 and b[0] != b[1] and rule == "main":
            out = b
        table[s] = sum(v << i for i, v in enumerate(out))
    if len(set(table)) != 16:
        raise ValueError("The meeting rule must be a bijection")
    return table


class Motion:
    def __init__(self, A):
        A = np.asarray(A, int)
        two = A @ A
        self.n = len(A)
        near = []
        for v in range(self.n):
            around = np.flatnonzero(A[v])
            if len(around) != 4:
                raise ValueError("degree")
            mates = [[w for w in around if w != u and two[u, w] == 1] for u in around]
            if any(len(m) != 1 for m in mates):
                raise ValueError("straight partner")
            a = around[0]
            b = mates[0][0]
            c, d = [w for w in around if w not in (a, b)]
            near.append((a, b, c, d))
        self.near = np.array(near)
        port = {(v, w): i for v, row in enumerate(near) for i, w in enumerate(row)}
        self.cross = np.array([4*w+port[w, v] for v, row in enumerate(near) for w in row])

    def tick(self, x, table):
        s = x.reshape(len(x), -1, 4) @ np.array([1, 2, 4, 8])
        out = (table[s][..., None] >> np.arange(4)) & 1
        y = np.empty_like(x)
        y[:, self.cross] = out.reshape(len(x), -1)
        return y

    def back(self, y, table):
        s = y[:, self.cross].reshape(len(y), -1, 4) @ np.array([1, 2, 4, 8])
        return ((np.argsort(table)[s][..., None] >> np.arange(4)) & 1).reshape(len(y), -1)


def prepare(D, motion, rng):
    n = len(D)
    dot = rng.integers(n, size=STARTS)
    side = np.zeros((STARTS, n), bool)
    for r in range(STARTS):
        side[r, np.lexsort((rng.random(n), D[dot[r]]))[:n//2]] = True
    x = (rng.random((STARTS, n, 4)) < np.where(side, .95, .05)[..., None]).astype(int).reshape(STARTS, -1)
    first = 4*dot+rng.integers(4, size=STARTS)
    second = 4*motion.near[dot, rng.integers(4, size=STARTS)]+rng.integers(4, size=STARTS)
    return dot, side, x, first, second


def split(x, side):
    fill = x.reshape(len(x), -1, 4).mean(2)
    half = side.shape[1]//2
    return ((fill*side).sum(1)-(fill*~side).sum(1))/half


def study(A, rng):
    D = np.asarray(nx.floyd_warshall_numpy(nx.from_numpy_array(np.asarray(A, int)))).astype(int)
    motion, n = Motion(A), len(A)
    dot, side, x0, first, second = prepare(D, motion, rng)
    perm = rng.permutation(n)
    row = dict(m0=float(split(x0, side).mean()))
    rows = np.arange(STARTS)
    curves = {}
    for rule in RULES:
        table = meeting(rule)
        x, m, kept, held = x0, [split(x0, side)], None, 0
        for t in range(1, TICKS+1):
            x = motion.tick(x, table)
            m.append(split(x, side))
            held += int((x.sum(1) != x0.sum(1)).sum())
            if t == TURN:
                kept = x
        m = np.array(m)
        one, two = kept.copy(), kept.copy()
        one[rows, first] ^= 1
        two[rows, first] ^= 1
        two[rows, second] ^= 1
        plain, cone, mixed = kept, 0, 0
        gap = D[dot]
        for t in range(1, TURN+1):
            plain, one, two = (motion.back(v, table) for v in (plain, one, two))
            changed = (plain != one).reshape(STARTS, n, 4).any(2)
            cone += int((changed & (gap > t)).sum())
            mixed += int((changed & ((gap+t) % 2 == 1)).sum())
        start = split(x0, side)
        if (start == 0).any():
            raise ArithmeticError("Undefined initial contrast ratio")
        row[rule] = dict(
            peak=float(np.abs(m[33:]).max(0).mean()), drift=float(np.abs(m[33:].mean(1)).max()),
            one=float((split(one, side)/start).mean()), two=float((split(two, side)/start).mean()),
            legacy_one=float(split(one, side).mean()/start.mean()), legacy_two=float(split(two, side).mean()/start.mean()),
            changed_one=float((one != x0).mean()), changed_two=float((two != x0).mean()),
            rewind=int((plain != x0).sum()), number=held, cone=cone, classes=mixed)
        curves[rule] = m.mean(1)
    table = meeting("main")
    x, m = x0, []
    for t in range(TICKS):
        x = motion.back(x, table)
        m.append(split(x, side))
    m = np.array(m)
    row["inverse"] = dict(peak=float(np.abs(m[32:]).max(0).mean()), drift=float(np.abs(m[32:].mean(1)).max()))
    curves["inverse"] = np.r_[split(x0, side).mean(), m.mean(1)]
    # Rebuild everything from the relabeled matrix and compare port by port through the named links.
    B = np.zeros_like(np.asarray(A, int))
    B[np.ix_(perm, perm)] = np.asarray(A, int)
    other = Motion(B)
    place = {(v, w): 4*v+i for v, line in enumerate(other.near) for i, w in enumerate(line)}
    to = np.array([place[perm[v], perm[w]] for v, line in enumerate(motion.near) for w in line])
    x, y = x0[:8], np.zeros_like(x0[:8])
    y[:, to] = x
    bad = 0
    for t in range(24):
        x, y = motion.tick(x, table), other.tick(y, table)
        bad += int((y[:, to] != x).sum())
    row["relabel"] = bad
    return row, curves


def summarize(rows):
    sizes = {}
    for n in SIZES:
        group = [r for r in rows if r["n"] == n]
        if not group:
            continue
        mean = lambda rule, key: float(np.mean([r[rule][key] for r in group]))
        sizes[str(n)] = dict(
            surfaces=len(group), **{f"{rule}_{key}": mean(rule, key) for rule in RULES for key in ("peak", "one", "two")},
            inverse_peak=mean("inverse", "peak"), worst_drift=max(r["main"]["drift"] for r in group),
            worst_inverse_drift=max(r["inverse"]["drift"] for r in group),
            errors=sum(r[rule][k] for r in group for rule in RULES for k in ("rewind", "number", "cone", "classes"))+sum(r["relabel"] for r in group),
            ordered=all(r["free"]["one"] > r["main"]["one"] > r["main"]["two"] for r in group))
    enough = all(sizes.get(str(n), {}).get("surfaces", 0) >= k for n, k in ((36, 5), (48, 10), (64, 5)))
    if not enough:
        return dict(sizes=sizes, H111a=None, H111b=None, H111c=None)
    v = sizes.values()
    return dict(sizes=sizes, H111a=all(s["errors"] == 0 for s in v),
                H111b=all(s["main_peak"] <= .30 and s["inverse_peak"] <= .30 and s["worst_drift"] <= .18 and s["worst_inverse_drift"] <= .18
                          and abs(s["main_peak"]-s["inverse_peak"]) <= .05 and s["free_peak"] > .80 for s in v),
                H111c=all(.42 <= s["main_one"] <= .58 and -.10 <= s["main_two"] <= .12 and s["free_one"] >= .97 and s["ordered"] for s in v))


def grow(job):
    import run_exp048 as rule
    n, j, start, seed = job
    rng = np.random.default_rng(start)
    A0 = rule.make_initial_connected_er(n, rng)
    S0 = rng.choice(np.array([-1, 1], dtype=np.int8), size=(rule.Q_SPINS, n))
    arm = next(a for a in rule.ARMS if a[0] == "local_zsw_b8w_eta20")
    _, A, S, _ = rule._run_single_job((*arm, n, j, A0, S0, seed, False))
    return n, j, A.astype(np.int8), np.asarray(S, np.int8), bool(rule.classify_flat_surface_strict(A)[0])


def main():
    begin = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    grown, walks = np.random.SeedSequence([71071, 311]).spawn(2)
    jobs = [(n, j) for n, k in SIZES.items() for j in range(k)]
    plan = [(n, j, a, int(b.generate_state(1, np.uint64)[0])) for (n, j), a, b in
            zip(jobs, grown.spawn(len(jobs)), grown.spawn(len(jobs)))]
    with ProcessPoolExecutor(8) as pool:
        graphs = list(pool.map(grow, plan))
    saved, rows, curves, census = {}, [], {}, []
    for (n, j, A, S, flat), seq in zip(graphs, walks.spawn(len(jobs))):
        name = f"{n}_{j}"
        saved["A_"+name], saved["S_"+name] = A, S
        reason = "" if flat else "not a closed flat surface"
        if flat:
            try:
                Motion(A)
            except ValueError as error:
                if str(error) != "straight partner":
                    raise
                reason = str(error)
            else:
                row, lines = study(A, np.random.default_rng(seq))
                rows.append(dict(n=n, seed=j, bipartite=nx.is_bipartite(nx.from_numpy_array(A)), **row))
                curves.update({f"{name}_{k}": v for k, v in lines.items()})
        census.append(dict(n=n, seed=j, used=not reason, reason=reason))
    legacy = [{**r, **{law: dict(r[law], one=r[law]["legacy_one"], two=r[law]["legacy_two"])
                        for law in RULES}} for r in rows]
    report = dict(census=census, runs=rows, **summarize(rows), legacy=summarize(legacy),
                  seconds=time.perf_counter()-begin)
    np.savez_compressed(OUT/"graphs.npz", **saved)
    np.savez_compressed(OUT/"curves.npz", **curves)
    (OUT/"summary.json").write_text(json.dumps(report, indent=1)+"\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("sizes", "H111a", "H111b", "H111c", "seconds")}, indent=1))


if __name__ == "__main__":
    main()
