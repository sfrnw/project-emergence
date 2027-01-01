"""EXP-071b: reverse the vertex order. Pack 64 starts into each directed edge."""
from pathlib import Path
import json
from fractions import Fraction as Q

import numpy as np
from check_071 import check, distances, flat

DATA = Path(__file__).resolve().parents[2]/"results"
SOURCE = DATA/"EXP-071"
OUT = DATA/"EXP-071b"


def replay(A, j):
    n = len(A)
    # Construct the directed links afresh, with numeric order reversed at both ends.
    edges = [tuple(e) for e in np.argwhere(A[::-1, ::-1])]
    index = {e: k for k, e in enumerate(edges)}
    swap = [index[v, u] for u, v in edges]
    D = distances(A)
    rng = np.random.Generator(np.random.PCG64([7102027, n, j]))
    random = rng.integers(1, 4, size=n)
    centers = rng.integers(0, n, 64)
    keys = rng.uniform(size=(64, n))
    side = np.full((64, n), -1)
    for i, u in enumerate(centers):
        group = sorted(range(n), key=lambda v: (D[u, v], keys[i, v]))
        side[i, group[:n//2]] = 1
    x = rng.uniform(size=(64, n, 4)) < np.where(side > 0, .95, .05)[:, :, None]
    sites = [[u] for u in centers]
    for distance in (1, 2):
        for row in sites:
            choices = [v for v in range(n) if D[row[0], v] == distance]
            row.append(choices[rng.integers(len(choices))])
    pos = 4*n-1-(4*np.asarray(sites)+rng.integers(0, 4, size=(64, 3)))
    masks = np.zeros((3, 4*n), dtype='<u8')
    for i, row in enumerate(pos):
        for k, slot in enumerate(row):
            masks[k, slot] |= np.uint64(1 << i)
    a, b, c = masks
    start = np.packbits(x.reshape(64, -1)[:, ::-1].T.copy(), axis=1, bitorder="little").view("<u8").ravel()

    for law in ("intrinsic", "random", "free"):
        mate = []
        for u, v in edges:
            if law == "random":
                # In each local group of four the matching is XOR by the partner of slot zero.
                mate.append(index[u, v] ^ int(random[n-1-u]))
            else:
                N = A[::-1, ::-1]
                w, = [w for w in np.flatnonzero(N[u]) if w != v and (N[v] & N[w]).sum() == 1]
                mate.append(index[u, w])

        def meet(state):
            y = state[:, mate]
            if law != "free":
                p, q, r, s = (state[:, i::4] for i in range(4))
                # Exactly two = even parity with at least two distinct inputs.
                two = ~(p ^ q ^ r ^ s) & ((p ^ q) | (p ^ r) | (p ^ s))
                y.reshape(len(y), n, 4)[:] ^= two[:, :, None]
            return y

        z = start[None, :]
        for _ in range(64):
            z = meet(z)[:, swap]
        z = z ^ np.array([a ^ a, a, b, c, a ^ b, a ^ c])
        for tick in range(64):
            z = meet(z[:, swap])
            check(not (z[0] ^ z[1] ^ z[2] ^ z[4]).any(), "opposite")
        check(np.array_equal(z[0], start), "clean")
        bits = np.unpackbits(z.copy().view("u1").reshape(6, -1, 8), axis=2, bitorder="little")
        m = (bits[:, ::-1, :].reshape(6, n, 4, 64).sum(2, dtype=int)*side.T).sum(1)
        err = (bits[0] ^ bits[1] ^ bits[3] ^ bits[5]).sum(0, dtype=int)
        yield law, np.vstack((m, err)).T.tolist()


def verify():
    graphs = np.load(SOURCE/"graphs.npz")
    summary = json.loads((OUT/"summary.json").read_text())
    seen, passed = set(), 0
    for key in graphs.files:
        if not key.startswith("A_"):
            continue
        A = graphs[key].astype(bool)
        if not flat(A):
            continue
        n, j = map(int, key.split("_")[1:])
        seen.add(key)
        raw = json.loads((OUT/(key+".json")).read_text())
        stats = summary["rows"][key]
        gaps, interactions = [], []
        for law, rows in replay(A, j):
            check(raw[law] == rows, key, law)
            g = sum(Q(x[5]-x[4], x[0]) for x in rows)/64
            i = Q(sum(x[-1] for x in rows), 256*n)
            check(abs(g-stats[law]["G"]) < 1e-14 and abs(i-stats[law]["I"]) < 1e-14, "means")
            if law == "free":
                check(i == 0, "linear")
            else:
                gaps.append(g)
                interactions.append(i)
        ok = min(gaps) >= Q(3, 10) and min(interactions) >= Q(3, 20) and abs(gaps[1]-gaps[0]) <= Q(1, 20)
        check(ok == stats["pass"], key)
        passed += int(ok)
    check(seen == set(summary["rows"]) and passed == summary["wins"] and len(seen) == 40, "summary")
    print("Verified", len(seen), "batches and", passed, "passes")


if __name__ == "__main__":
    verify()
