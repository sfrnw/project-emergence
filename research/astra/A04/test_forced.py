"""Independent occupied-set evolution and label rebuild on the frozen A04 panel."""
import csv
import math

import networkx as nx
import numpy as np
import pytest

from forced import (HERE, REPS, SIZES, cases, draw, encode, growth, intervene, ports,
                    prepare, quotient)
from test_a02 import step


def test_predecessor_all_local_states():
    for s in (1, 2, 3):
        pair = np.arange(4)^s
        for j in range(4):
            for mask in range(16):
                bg = np.array([(mask >> k) & 1 for k in range(4)], dtype=np.int8)
                for forced in (True, False):
                    a, b = intervene(bg, pair, j, forced)
                    assert a[j] == b[j] == bg[j] and sum(a != b) == 3
                    if forced:
                        assert a.sum() == bg[j]+1 and b.sum() == bg[j]+2
                        assert a[pair[j]] == 1
                        from test_a02 import collide
                        u, v = [collide(set(np.flatnonzero(z)), pair, True) for z in (a, b)]
                        assert u ^ v == {pair[j]}
                    else:
                        assert np.array_equal(a, bg)


def trajectory(a, b, p, pair, H):
    u, v = (set(np.flatnonzero(y)) for y in (a, b))
    frames = []
    for t in range(H+1):
        frames.append(np.bincount([i//4 for i in u ^ v], minlength=len(p.active)).tolist())
        if t < H:
            u, v = step(u, p, pair, True), step(v, p, pair, True)
    return frames


def rows():
    with (HERE/"replicates.csv").open() as f:
        return list(csv.DictReader(f))


@pytest.mark.parametrize("n", SIZES)
def test_independent_arms(n):
    d, idx = next((d, idx) for d, idx in cases() if d.n == n)
    r = next(r for r in rows() if r["deck"] == d.key)
    p = ports(quotient(d))
    H = math.ceil(2*math.sqrt(n))
    maps, x, s, js, meta = draw(p, idx, 0)
    j = js[0]
    for tag, bg in zip("IBS", prepare(x, s, p.rev, maps, H)):
        if tag in "IB":
            bits = set(np.flatnonzero(x))
            for _ in range(H):
                bits = step(bits, p, maps["IB".index(tag)])
            assert set(np.flatnonzero(bg)) == bits
        for mode in "FX":
            a, b = intervene(bg, p.pair, j, mode == "F")
            for arm, pair in zip("IB", maps):
                ds = list(map(sum, trajectory(a, b, p, pair, H)))
                key = mode+tag+arm
                assert ds[-1] == int(r[key].split()[0])
                assert (1 in ds) == bool(int(r[key+"_ever"][0]))
                assert growth(a, b, p.rev, pair, H, j, p.dist[j//4], mode == "F", False) == (3, 0)


def test_archive_and_rejections():
    data = iter(rows())
    for d, idx in cases():
        p = ports(quotient(d))
        support = set()
        for rep in range(REPS):
            r = next(data)
            assert (r["deck"], int(r["idx"]), int(r["rep"]), int(r["aut"])) == (d.key, idx, rep, d.aut)
            maps, x, s, js, meta = draw(p, idx, rep)
            assert all(str(v) == r[k] for k, v in meta.items())
            assert np.all(maps[0][js] == maps[1][js])
            support.add(encode(maps[1]))
            for prep in "IBS":
                for arm in "IB":
                    for mode in "FX":
                        key = mode+prep+arm
                        md = [1]*4 if mode == "F" else list(map(int, r[prep+"_delta"].split()))
                        for m, h, ever in zip(md, map(int, r[key].split()), r[key+"_ever"], strict=True):
                            assert abs(m) in (1, 3) and h >= abs(m) and h % 2 == 1
                            assert (h != 1 or ever == "1") and (abs(m) != 3 or ever == "0")
        assert len(support) > 1
    assert next(data, None) is None


def test_permutation_rebuild():
    d, idx = cases()[0]
    g = quotient(d)
    p = ports(g)
    maps, x, s, js, meta = draw(p, idx, 0)
    perm = np.random.default_rng(998).permutation(d.n)
    h = nx.Graph()
    h.add_nodes_from(range(d.n))
    h.add_edges_from(sorted(tuple(sorted((perm[u], perm[v]))) for u, v in g.edges()))
    q = ports(h)
    loc = {a: i for i, a in enumerate(q.arc)}
    lift = np.array([loc[perm[u], perm[v]] for u, v in p.arc])
    assert np.array_equal(q.pair[lift], lift[p.pair])
    y = np.empty_like(x)
    y[lift] = x
    for m in maps:
        other = np.empty_like(m)
        other[lift] = lift[m]
        for j in js:
            for forced in (True, False):
                a, b = intervene(x, p.pair, j, forced)
                c, e = intervene(y, q.pair, lift[j], forced)
                assert np.array_equal(c[lift], a) and np.array_equal(e[lift], b)
                assert growth(a, b, p.rev, m, 12, j, p.dist[j//4], forced) == growth(
                    c, e, q.rev, other, 12, lift[j], q.dist[lift[j]//4], forced)
