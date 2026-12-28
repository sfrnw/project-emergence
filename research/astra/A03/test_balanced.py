"""Independent truth tables, alternating components and explicit damaged states."""
import csv
import math
from collections import Counter
from itertools import product

import networkx as nx
import numpy as np
import pytest

from balanced import HERE, SIZES, cases, draw, echo, encode, ports, quotient, susceptible


def test_local_derivative_and_fixed_mass():
    for s in (1, 2, 3):
        pair = np.arange(4)^s

        def scatter(state):
            occupied = set(np.flatnonzero(state))
            routed = {pair[i] for i in occupied}
            if len(occupied) == 2 and routed == occupied:
                return set(range(4)) - routed
            return routed
        for state in product((0, 1), repeat=4):
            x = np.array(state, dtype=np.int8)
            for i in range(4):
                z = x.copy()
                z[i] ^= 1
                diff = scatter(z) ^ scatter(x)
                assert diff == (set(range(4))-{pair[i]} if susceptible(x, i, pair)
                                else {pair[i]})
        for size in (4, 8, 12):
            counts = Counter()
            for state in product((0, 1), repeat=size):
                x = np.array(state, dtype=np.int8)
                counts[sum(state)] += len(scatter(x[:4]) ^ scatter(x[:4] ^ [1, 0, 0, 0])) == 3
            for m in range(size+1):
                assert counts[m]*size*(size-1) == math.comb(size, m)*m*(size-m)


def direct(x, rev, pair, T, flips):
    # Simulate the original plus one full state per toggle.
    def local(z):
        out = z[:, pair].reshape(len(z), -1, 4)
        src = z.reshape(out.shape)
        mask = (out.sum(axis=2) == 2) & (src == out).all(axis=2)
        out[mask] ^= 1
        return out.reshape(z.shape)
    clean = x[None, :]
    for _ in range(T):
        clean = local(clean)[:, rev]
    all_states = np.repeat(clean, len(flips)+1, axis=0)
    all_states[1+np.arange(len(flips)), flips] ^= 1
    frames = []
    for _ in range(T+1):
        diff = all_states[1:] ^ all_states[:1]
        frames.append(diff.reshape(len(flips), -1, 4).sum(axis=2))
        all_states = local(all_states[:, rev])
    return np.array(frames)


def components(p, pair):
    g = nx.Graph()
    i = np.arange(len(pair))
    assert np.array_equal(pair[pair], i) and np.all(pair != i)
    assert np.array_equal(pair//4, i//4)
    g.add_edges_from(zip(i, p.rev))
    g.add_edges_from(zip(i, pair))
    return sorted(len(c)//2 for c in nx.connected_components(g))


@pytest.mark.parametrize("n", SIZES)
def test_direct_damage(n):
    deck, idx = next((d, i) for d, i in cases() if d.n == n)
    p = ports(quotient(deck))
    maps, starts, sample, meta = draw(p, idx, 0)
    flips = np.arange(4*n) if n in (36, 48) else sample
    T = math.ceil(2*math.sqrt(n))
    for arm, pair in zip("IBU", maps):
        a = meta["short"] if arm == "U" else n
        assert components(p, pair) == [a, 2*n-a]
        for x in starts:
            count = direct(x, p.rev, pair, T, flips).sum(axis=2)
            first, final = echo(x, p.rev, pair, T, sample, p.dist)
            assert np.array_equal(first[flips], np.argmax(count > 1, axis=0))
            assert np.array_equal(final, count[-1, sample] if len(flips) > 8 else count[-1])


def test_archive():
    selected = cases()
    with (HERE/"replicates.csv").open() as f:
        rows = csv.DictReader(f)
        for deck, idx in selected:
            p = ports(quotient(deck))
            for rep in range(48):
                r = next(rows)
                maps, starts, flips, meta = draw(p, idx, rep)
                assert all(r[k] == str(v) for k, v in meta.items())
                assert (r["deck"], int(r["idx"]), int(r["rep"])) == (deck.key, idx, rep)
                assert int(r["aut"]) == deck.aut
                assert len(set(flips)) == 8
                for arm, pair in zip("IBU", maps):
                    assert r[arm] == encode(pair)
                    assert float(r[arm+"_match"]) == np.mean(pair == p.pair)
                    for tag in "DS":
                        k = tag+arm
                        bits = list(map(int, r[k+"_sample"].split()))
                        times = list(map(int, r[k+"_times"].split()))
                        assert len(bits) == len(times) == 8
                        assert float(r[k+"_d"]) == np.mean(bits)
                        assert all(b % 2 == 1 and (t or b == 1) for b, t in zip(bits, times))
                        assert 0 <= int(r[k+"_one"]) <= int(r[k+"_hits"]) <= 4*deck.n
        assert next(rows, None) is None
