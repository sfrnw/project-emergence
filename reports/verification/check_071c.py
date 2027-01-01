"""Independent directed-edge replay with eight words per edge and exact gate arithmetic."""
from fractions import Fraction as F
import json
from pathlib import Path

import numpy as np
from check_071 import check, distances, flat

DATA = Path(__file__).resolve().parents[2]/"results"
SOURCE = DATA/"EXP-071"
OUT = DATA/"EXP-071c"


def replay(A, j):
    N = A[::-1, ::-1]
    D = distances(N)
    edges = [tuple(e) for e in np.argwhere(N)]
    index = {e: k for k, e in enumerate(edges)}
    swap = [index[v, u] for u, v in edges]
    mate = []
    for u, v in edges:
        w, = [w for w in np.flatnonzero(N[u]) if w != v and (N[v] & N[w]).sum() == 1]
        mate.append(index[u, w])

    def meet(z):
        p, q, r, s = (z[i::4] for i in range(4))
        # The local law exchanges partners and complements precisely on two arrivals.
        two = ~(p ^ q ^ r ^ s) & ((p ^ q) | (p ^ r) | (p ^ s))
        return z[mate] ^ np.repeat(two, 4, axis=0)

    def packed(bits):
        return np.packbits(bits.T.copy(), axis=1, bitorder="little").view("<u8")

    def unpacked(z):
        return np.unpackbits(z.copy().view("u1"), axis=1, bitorder="little").T.astype(int)

    rng = np.random.Generator(np.random.PCG64([71032027, 48, j]))
    centers = 47-rng.integers(0, 48, size=512)
    keys = rng.uniform(size=(512, 48))[:, ::-1]
    noise = rng.uniform(size=(512, 192))[:, ::-1]
    changes = np.zeros_like(noise, dtype=bool)
    for t, (a, b, c) in enumerate(rng.integers(0, 4, size=(512, 3))):
        u = centers[t]
        v = np.flatnonzero(N[u])[3-b]
        changes[t, 4*u+3-a] = changes[t, 4*v+3-c] = True
    plus = D[centers] % 2 == 0
    for arm, quota in (("natural", None), ("balanced", 12), ("enriched", 16)):
        sign = np.full((512, 48), -1)
        for t, u in enumerate(centers):
            group = sorted(range(48), key=lambda v: (D[u, v], keys[t, v], -v))
            chosen = group[:24] if quota is None else (
                [v for v in group if plus[t, v]][:quota]+[v for v in group if not plus[t, v]][:24-quota])
            sign[t, chosen] = 1
        mask = np.repeat(sign, 4, axis=1)
        initial = noise < np.where(mask > 0, .95, .05)
        z = packed(initial)
        for _ in range(64):
            z = meet(z)[swap]
        z ^= packed(changes)
        turn = unpacked(z)
        for _ in range(64):
            z = meet(z[swap])
        y = unpacked(z)
        red = np.repeat(plus, 4, axis=1)
        check(np.array_equal((red*turn).sum(1), (red*y).sum(1)), "plus count")
        check(np.array_equal((~red*turn).sum(1), (~red*y).sum(1)), "minus count")
        yield arm, np.column_stack((((sign > 0) & plus).sum(1), (mask*initial).sum(1),
                                    (red*turn).sum(1), (~red*turn).sum(1), (mask*y).sum(1))).tolist()


def verify():
    graphs = np.load(SOURCE/"graphs.npz")
    summary = json.loads((OUT/"summary.json").read_text())
    seen, passed = set(), 0
    for j in range(24):
        key = f"A_48_{j}"
        A = graphs[key].astype(bool)
        if not flat(A):
            continue
        seen.add(key)
        raw = json.loads((OUT/(key+".json")).read_text())
        stats = summary["rows"][key]
        ok = True
        for arm, rows in replay(A, j):
            check(raw[arm] == rows, key, arm)
            # Directly weight all 96 slots per class by the occupancy probability.
            p = sum((F(kp, 96)*(8*h-96)+F(km, 96)*(96-8*h))/m
                    for h, m, kp, km, y in rows)/512
            r = sum(F(y, m) for h, m, kp, km, y in rows)/512
            check(abs(p-stats[arm]["forecast"]) < 1e-14 and abs(r-stats[arm]["return"]) < 1e-14, "means")
            margin = {"natural": F(1, 200), "balanced": 0, "enriched": F(1, 20)}[arm]
            ok &= abs(p-r) <= F(1, 100) and abs(p-r)+margin <= abs(r)
        check(ok == stats["passed"], key)
        passed += int(ok)
    check(seen == set(summary["rows"]) and passed == summary["wins"] and len(seen) == 22, "summary")
    print("Verified", len(seen), "batches and", passed, "passes")


if __name__ == "__main__":
    verify()
