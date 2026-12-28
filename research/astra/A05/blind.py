"""Exact half-graph likelihood for a single edited observation."""
import numpy as np
from numba import njit

from archive import panel, save
from timed import DURATIONS, tick, evolve, intervene

NREP = 128
COLUMNS = [str(h)+m for h in DURATIONS for m in "IR"]


def fresh(p, seed, rep):
    n = len(p.active)
    rng = np.random.default_rng([20261228, 1051, n, seed, rep])
    j = int(rng.integers(4*n))
    r = (np.arange(4*n).reshape(n, 4) ^ rng.integers(1, 4, (n, 1))).ravel()
    v = j//4
    r[4*v:4*v+4] = p.pair[4*v:4*v+4]
    source = int(rng.integers(n))
    mask = p.dist[source, p.owner] <= 1
    disk = np.zeros(4*n, dtype=np.int8)
    disk[mask] = rng.random(mask.sum()) < .75
    return j, (p.pair, r), (disk, rng.permutation(disk))


@njit(cache=False)
def likelihood(obs, j, rev, routes, side, neighbors):
    """Integer numerators over N*4^16. No true labels, latent mass or other observations."""
    x = np.zeros(len(obs), np.int8)
    holes = np.empty(3, np.int64)
    k = 0
    for i in range(len(x)):
        if i//4 == j//4 and i != j:
            holes[k] = i
            k += 1
        elif side[i//4]:
            x[i] = obs[i]
    out = np.zeros((3, 2), np.int64)
    count = np.empty(len(side), np.int64)
    for code in range(8):
        for bit in range(3):
            x[holes[bit]] = (code >> bit) & 1
        m = x.sum()
        if m > 16:
            continue
        base = 3**m
        for arm in range(2):
            y = x
            for t in range(1, 19):
                y = tick(y, rev, routes[arm], True, True)
                if t % 6:
                    continue
                for v in range(len(side)):
                    count[v] = y[4*v]+y[4*v+1]+y[4*v+2]+y[4*v+3]
                for v in range(len(side)):
                    if side[v]:
                        if count[v] == m:
                            out[t//6-1, arm] += base*4**12
                    else:
                        total = 0
                        for w in neighbors[v]:
                            total += count[w]
                        if total == m:
                            out[t//6-1, arm] += base
    return out


def decode(obs, p, j, maps):
    side = p.dist[j//4] % 2 == 0
    return likelihood(obs, j, p.rev, np.array(maps), side, p.owner[p.rev].reshape(-1, 4))


def credit(scores, index):
    good = scores == scores.max()
    return float(good[index])/int(good.sum())


def measure(p, seed, rep):
    j, maps, starts = fresh(p, seed, rep)
    points = np.zeros((2, 2))
    rows = []
    for s, x in enumerate(starts):
        for k, h in enumerate(DURATIONS):
            for m, route in enumerate(maps):
                bg = evolve(x, p.rev, route, h, False)
                ref, _ = intervene(bg, route, j, True)
                scores = decode(ref, p, j, maps)
                if s == 0 and not scores[k, m]:
                    raise ValueError("Impossible true observation")
                votes = [credit(scores.sum(axis=1), k), credit(scores.sum(axis=0), m)]
                points[s] += np.array(votes)/6
                rows.append(dict(n=len(p.active), seed=seed, rep=rep, start="DS"[s], h=h,
                                 prep="IR"[m], j=j, **dict(zip(COLUMNS, scores.ravel())),
                                 time_vote=votes[0], map_vote=votes[1]))
    return points, rows


def main():
    data = panel()
    rows, totals = [], []
    for n in (36, 48):
        points = []
        for r, _, p in data:
            if r["n"] != n:
                continue
            group = []
            for rep in range(NREP):
                votes, block = measure(p, r["seed"], rep)
                group.append(votes)
                rows.extend(block)
            points.append(group)
        points = np.array(points)
        rng = np.random.default_rng([1051, 2026, n])
        samples = np.zeros((2000, 2, 2))
        for g in points:
            ids = rng.integers(NREP, size=(2000, NREP))
            samples += g[ids].mean(axis=1)/len(points)
        for s in range(2):
            for i, target in enumerate(("time", "map")):
                estimate = points[:,:,s,i].mean()
                lo, hi = np.percentile(samples[:,s,i], [2.5, 97.5])
                totals.append(dict(n=n, start="DS"[s], target=target, estimate=estimate,
                                   lo=lo, hi=hi, gate=estimate > 2/3 if not s else "outside",
                                   crossing=lo <= 2/3 <= hi if not s else "outside"))
    save("blind_rows.csv", rows)
    save("blind_summary.csv", totals)


if __name__ == "__main__":
    main()
