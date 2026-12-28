"""A05 full curves on the observed surfaces. The graph is never changed."""
import numpy as np
from numba import njit

from archive import HERE, panel, save
from forced import encode, evolve, intervene, tick

DURATIONS = (6, 12, 18)
T = 24
REPS = 256


def draw(p, seed, rep):
    n = len(p.active)
    rng = np.random.default_rng([20261228, 105, n, seed, rep])
    j = int(rng.integers(4*n))
    r = (np.arange(4*n).reshape(n, 4) ^ rng.integers(1, 4, (n, 1))).ravel()
    v = j//4
    r[4*v:4*v+4] = p.pair[4*v:4*v+4]
    source = int(rng.integers(n))
    mask = p.dist[source, p.owner] <= 1
    disk = np.zeros(4*n, dtype=np.int8)
    disk[mask] = rng.random(mask.sum()) < .75
    return j, (p.pair, r), (disk, rng.permutation(disk)), source


@njit(cache=False)
def trace(x, a, b, j, rev, pair, h, dist, matched, scatter=True):
    """Output [damage, total overlap in W over both copies, overlap outside]."""
    u, v = a.copy(), b.copy()
    mu, mv = u.sum(), v.sum()
    if mv != mu+1 or np.sum(u != v) != 3:
        raise ValueError("Invalid split")
    if scatter:
        before = tick(u, rev, pair, False, True) != tick(v, rev, pair, False, True)
        if before.sum() != 1 or not before[rev[pair[j]]]:
            raise ValueError("Invalid predecessor")
    out = np.zeros((T+1, 3), dtype=np.uint8)
    for t in range(T+1):
        if t:
            u = tick(u, rev, pair, True, scatter)
            v = tick(v, rev, pair, True, scatter)
        if u.sum() != mu or v.sum() != mv:
            raise ValueError("Mass drift")
        d = 0
        active = 0
        other = 0
        for i in range(len(x)):
            q = dist[i//4]
            if u[i] != v[i]:
                if q > t or (q+t) % 2:
                    raise ValueError("Damage outside parity cone")
                d += 1
            if q <= h and (q+h) % 2 == 0:
                active += x[i]*(u[i]+v[i])
            else:
                other += x[i]*(u[i]+v[i])
                if matched and t == h and (x[i] != u[i] or x[i] != v[i]):
                    raise ValueError("Protected port altered")
        if d % 2 != 1 or (not scatter and d != 3) or max(d, active, other) > 255:
            raise ValueError("Invalid counts")
        out[t, 0], out[t, 1], out[t, 2] = d, active, other
    if (not np.array_equal(evolve(u, rev, pair, T, False, scatter), a) or
            not np.array_equal(evolve(v, rev, pair, T, False, scatter), b)):
        raise ValueError("Reversal failed")
    return out


def block(p, seed, rep):
    j, maps, starts, source = draw(p, seed, rep)
    dist = p.dist[j//4].astype(np.int64)
    if starts[0].sum() != starts[1].sum():
        raise ValueError("Bad permutation")
    meta = dict(n=len(p.active), seed=seed, rep=rep, j=j, source=source,
                mass=int(starts[0].sum()), routes=encode(maps[1]))
    curves = np.empty((2, 3, 2, 2, T+1, 3), dtype=np.uint8)
    for s, x in enumerate(starts):
        for k, h in enumerate(DURATIONS):
            w = ((dist <= h) & (dist % 2 == h % 2))[p.owner]
            key = "DS"[s]+str(h)
            meta[key+"_exposed"] = int(x[w].sum())
            for prep, pair in enumerate(maps):
                bg = evolve(x, p.rev, pair, h, False)
                if not np.array_equal(evolve(bg, p.rev, pair, h, True), x):
                    raise ValueError("Clean recovery failed")
                a, b = intervene(bg, pair, j, True)
                meta[key+"IR"[prep]] = int(np.array_equal(a, bg) or np.array_equal(b, bg))
                for grow, route in enumerate(maps):
                    curves[s,k,prep,grow] = trace(x, a, b, j, p.rev, route, h, dist, prep == grow)
    return meta, curves


def main():
    rows, data = [], []
    for r, g, p in panel():
        chunk = []
        for rep in range(REPS):
            meta, out = block(p, r["seed"], rep)
            rows.append(meta)
            chunk.append(out)
        data.append(chunk)
        print(r["n"], r["seed"], flush=True)
    data = np.array(data)
    path = HERE/"curves.npz"
    if path.exists():
        with np.load(path, allow_pickle=False) as archive:
            if not np.array_equal(data, archive["curves"]):
                raise ValueError("Would replace curves")
    else:
        np.savez_compressed(path, curves=data)
    save("blocks.csv", rows)


if __name__ == "__main__":
    main()
