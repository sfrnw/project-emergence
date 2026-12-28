"""Independent graph coloring and check conserved charges on actual states."""
import csv
import math

import networkx as nx
import numpy as np

from currents import HERE, axes, charges, classify, rebuild
from forced import cases, intervene, ports, quotient, tick


def test_bounds_archive():
    with (HERE/"currents.csv").open() as f:
        assert list(csv.DictReader(f)) == [{k: str(v) for k, v in r.items()} for r in classify()]


def test_coloring_and_dynamics():
    with (HERE/"replicates.csv").open() as f:
        first = {r["deck"]: r for r in csv.DictReader(f) if r["rep"] == "0"}
    for d, _ in cases():
        p = ports(quotient(d))
        row = first[d.key]
        maps, bgs = rebuild(row, p)
        j = int(row["probes"].split()[0])
        for pair in maps:
            labels = axes(p.rev, pair)
            g = nx.Graph()
            g.add_edges_from(enumerate(p.rev))
            g.add_edges_from(enumerate(pair))
            coloring = nx.bipartite.color(g)
            components = list(nx.connected_components(g))
            assert len(components) == 2
            for c in components:
                assert len({labels[i]*(-1)**coloring[i] for i in c}) == 1
            for bg in bgs:
                for force in (True, False):
                    a, b = intervene(bg, pair, j, force)
                    for back in (False, True):
                        x, y = a.copy(), b.copy()
                        ca, cb = charges(a, labels), charges(b, labels)
                        bound = sum(abs(i-k) for i, k in zip(ca, cb))
                        for _ in range(math.ceil(2*math.sqrt(d.n))):
                            x = tick(x, p.rev, pair, back, True)
                            y = tick(y, p.rev, pair, back, True)
                            assert charges(x, labels) == ca and charges(y, labels) == cb
                            assert np.count_nonzero(x != y) >= bound
