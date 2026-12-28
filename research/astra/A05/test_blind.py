"""Independent forward enumeration of the marginalized prior on K4,4."""
import csv

import networkx as nx
import numpy as np

from archive import HERE, panel, ports
from blind import COLUMNS, NREP, credit, decode, fresh
from timed import evolve, intervene


def test_small_forward_enumeration():
    p = ports(nx.complete_bipartite_graph(4, 4))
    rng = np.random.default_rng(411)
    maps = [(np.arange(32).reshape(8, 4)^rng.integers(1, 4, (8, 1))).ravel() for _ in range(2)]
    maps[1][:4] = maps[0][:4]
    j = 0
    # Active side is 0..3. Sum the full 16-bit state prior by source before projecting.
    words = np.arange(65536)
    x = np.zeros((len(words), 32), np.int8)
    x[:,:16] = (words[:,None] >> np.arange(16)) & 1
    weights = np.zeros(len(x), np.int64)
    for source in range(8):
        mask = (p.dist[source, p.owner[:16]] <= 1)
        valid = (x[:,:16][:,~mask].sum(axis=1) == 0)
        weights[valid] += 3**x[valid].sum(axis=1) * 4**(16-int(mask.sum()))
    assert weights.sum() == 8*4**16
    keep = [0]+list(range(4, 16))
    sample = np.zeros((32,), np.int8)
    outputs = np.empty((8192, 3, 2), np.int64)
    for arm, pair in enumerate(maps):
        y = x.copy()
        for t in range(1, 19):
            u = y.reshape(-1, 8, 4)
            v = y[:,pair].reshape(-1, 8, 4)
            heads = (u.sum(axis=2) == 2) & (v == u).all(axis=2)
            v[heads] ^= 1
            y = v.reshape(-1, 32)[:,p.rev]
            if t % 6 == 0:
                code = y[:,keep] @ (1 << np.arange(13))
                outputs[:,t//6-1,arm] = np.bincount(code, weights=weights, minlength=8192)
    for code in range(8192):
        sample[keep] = (code >> np.arange(13)) & 1
        assert np.array_equal(decode(sample, p, j, maps), outputs[code])


def test_hidden_inputs_and_relabelling():
    r, g, p = panel()[-1]
    j, maps, starts = fresh(p, r["seed"], 7)
    a, _ = intervene(evolve(starts[0], p.rev, maps[0], 12, False), p.pair, j, True)
    original = decode(a, p, j, maps)
    hidden = p.dist[j//4, p.owner] % 2 == 1
    hidden |= (p.owner == j//4) & (np.arange(len(a)) != j)
    a[hidden] ^= 1
    assert np.array_equal(decode(a, p, j, maps), original)
    perm = np.random.default_rng(329).permutation(len(g))
    h = nx.Graph()
    h.add_nodes_from(range(len(g)))
    h.add_edges_from(sorted(tuple(sorted((perm[u], perm[v]))) for u,v in g.edges()))
    q = ports(h)
    loc = {a: i for i,a in enumerate(q.arc)}
    lift = np.array([loc[perm[u],perm[v]] for u,v in p.arc])
    other = np.empty_like(p.pair)
    other[lift] = lift[maps[1]]
    b = np.empty_like(a)
    b[lift] = a
    assert np.array_equal(q.pair[lift], lift[p.pair])
    assert np.array_equal(decode(b, q, lift[j], (q.pair, other)), original)


def test_likelihood_rows():
    count = 0
    with (HERE/"blind_rows.csv").open() as f:
        for r in csv.DictReader(f):
            count += 1
            scores = np.array([int(r[k]) for k in COLUMNS]).reshape(3, 2)
            i = int(r["h"])//6-1
            j = "IR".index(r["prep"])
            if r["start"] == "D":
                assert scores[i,j] > 0
            assert credit(scores.sum(1), i) == float(r["time_vote"])
            assert credit(scores.sum(0), j) == float(r["map_vote"])
    assert count == 15*NREP*12
