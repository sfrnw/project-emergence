"""Audit selection, couplings, alternating components and raw bit counts."""
import math
from collections import defaultdict

import networkx as nx
import numpy as np
import pytest

from followup import draw_follow
from run import SIZES, panel, parse, ports, quotient
from test_a02 import read, step


def test_stratum_and_coverage():
    groups = defaultdict(list)
    for r in read("followup_replicates.csv"):
        key = (int(r["n"]), r["deck"], int(r["idx"]))
        groups[key].append(int(r["rep"]))
        assert int(r["two_C"]) == int(r["intrinsic_C"]) == 2
        for tag in "DS":
            for arm in ("intrinsic", "random", "two"):
                damage = int(r[tag+"_"+arm])
                assert damage % 2 == 1 and 1 <= damage <= 2*int(r["particles"])+1
    expected = set()
    for n in SIZES:
        keys = sorted(r["deck"] for r in panel() if int(r["n"]) == n)
        for i, key in enumerate(keys):
            # Two circuits requires either two direction families of size one
            # or a diagonal glide with gcd two. Count via the primary table.
            expected.add((n, key, i))
    selected = {r["deck"] for r in read("by_class.csv") if float(r["C"]) == 2}
    assert set(groups) == {k for k in expected if k[1] in selected}
    assert len(groups) == 109
    assert all(v == list(range(48)) for v in groups.values())


@pytest.mark.parametrize("n", SIZES)
def test_independent_echo_and_routes(n):
    rows = [r for r in read("followup_replicates.csv") if int(r["n"]) == n]
    for r in (rows[0], rows[-1]):
        p = ports(quotient(parse(r["deck"])))
        null, two, source, x, y, flip = draw_follow(p, int(r["idx"]), int(r["rep"]))
        assert (source, x.sum(), flip) == tuple(int(r[k]) for k in ("source", "particles", "flip"))
        assert x.sum() == y.sum()
        i = np.arange(len(two))
        for name, pair in [("intrinsic", p.pair), ("random", null), ("two", two)]:
            assert (pair//4 == i//4).all() and (pair != i).all() and (pair[pair] == i).all()
            incidence = nx.Graph()
            incidence.add_edges_from(zip(i, pair))
            incidence.add_edges_from(zip(i, p.rev))
            assert nx.number_connected_components(incidence) == int(r[name+"_C"])
            assert (pair == p.pair).mean() == float(r[name+"_same"])
            for tag, start in [("D", x), ("S", y)]:
                initial = set(np.flatnonzero(start))
                bits = initial.copy()
                T = math.ceil(2*math.sqrt(n))
                for _ in range(T):
                    bits = step(bits, p, pair)
                bits ^= {flip}
                for _ in range(T):
                    bits = step(bits, p, pair, True)
                assert len(initial ^ bits) == int(r[tag+"_"+name])
