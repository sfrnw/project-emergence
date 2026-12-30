"""Finite challenges for the two counts in SHARP.md. No fixed graph is changed."""
from pathlib import Path
from itertools import permutations, combinations
import csv
import json

import mpmath as mp
import networkx as nx
import numpy as np
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def cubes(k):
    rng = np.random.default_rng([28, 12, 2026, k])
    labels = rng.permutation(72*k).reshape(9, k, 8)
    labels.sort(axis=2)
    g = nx.Graph()
    blocks = set()
    for block in labels.reshape(-1, 8):
        blocks.add(frozenset(block))
        for pos, v in enumerate(block):
            for bit in (1, 2, 4):
                g.add_edge(v, block[pos ^ bit])
    # Choose random orders for the nine groups and join consecutive lists.
    tours = np.array([rng.permutation(k) for _ in range(9)])
    for i in range(9):
        for j, (out, inc) in enumerate(zip((0, 3, 5, 6), (1, 2, 4, 7)), start=1):
            targets = rng.permutation(k)
            if j == 1:
                targets = tours[(i+1) % 9]
                if i == 8:
                    targets = np.roll(targets, -1)
            for x, y in zip(tours[i], targets):
                g.add_edge(labels[i, x, out], labels[(i+j) % 9, y, inc])
    return g, blocks


def verify_cubes(g, blocks):
    assert nx.is_connected(g) and nx.is_bipartite(g)
    assert all(v == 4 for _, v in g.degree)
    assert max(len(set(g[u]) & set(g[v])) for u, v in combinations(g, 2)) <= 2
    dist = dict(nx.all_pairs_shortest_path_length(g))
    interior = nx.Graph()
    cost = 0
    for u, v in g.edges:
        # Match all eight tokens, including the common mass, independently.
        left, right = [u]*4+list(g[u]), [v]*4+list(g[v])
        matrix = np.array([[dist[x][y] for y in right] for x in left])
        units = int(matrix[linear_sum_assignment(matrix)].sum())
        count = sum(g.has_edge(x, y) for x in g[u] if x != v for y in g[v] if y != u)
        assert (count, units) in {(2, 8), (0, 12)}
        if count:
            interior.add_edge(u, v)
        cost += (units-8)**2
    assert {frozenset(c) for c in nx.connected_components(interior)} == blocks
    assert cost == 8*len(g)
    return dict(n=len(g), blocks=len(blocks), checked_edges=g.number_of_edges(),
                internal_edges=interior.number_of_edges(), curvature_energy=cost//4)


def frames(g):
    """Enumerate all local link orders and derive the next frame by corner agreement."""
    assert nx.is_connected(g) and all(len(g[x]) == 4 for x in g)
    if any(len(set(g[u]) & set(g[v])) > 2 for u, v in combinations(g, 2)):
        raise ValueError("common-neighbor excess")
    at = {}
    for u in g:
        # A link with a chord can still have eight cyclic traversals.
        if any(sum(len(set(g[x]) & set(g[y])) == 2 for y in g[u] if y != x) != 2
               for x in g[u]):
            raise ValueError("invalid link")
        at[u] = []
        for p in permutations(g[u]):
            if all(len(set(g[x]) & set(g[y])) == 2 for x, y in zip(p, p[1:]+p[:1])):
                at[u].append((u, *p))
        if len(at[u]) != 8:
            raise ValueError("invalid link")
    steps = {}
    for u, options in at.items():
        for f in options:
            p = f[1:]
            dest = []
            for i, v in enumerate(p):
                choices = [q for q in at[v] if q[1+(i+2)%4] == u and all(
                    g.has_edge(p[j], q[1+j]) for j in ((i-1)%4, (i+1)%4))]
                assert len(choices) == 1
                dest.append(choices[0])
            steps[f] = dest
    for f, (x, y, w, z) in steps.items():
        assert steps[x][1] == steps[y][0]
        assert steps[w][0] == steps[z][1] == f
    return steps


def encode(steps, f):
    row = []
    x = f
    while x not in row:
        row.append(x)
        x = steps[x][0]
    assert x == f
    ordered = list(row)
    while True:
        row = [steps[q][1] for q in row]
        if row[0] in ordered:
            break
        ordered.extend(row)
    a = len(row)
    h = len(ordered)//a
    c = ordered.index(row[0])
    assert c < a and len(set(ordered)) == len(ordered)
    info = {}
    for i in range(4):
        for sign in (1, -1):
            root = (f[0], *(f[1+(i+sign*j)%4] for j in range(4)))
            if root in ordered:
                info[i, sign] = ordered.index(root)
    return (a, h, c, info), ordered


def decode(code):
    """Use only the integers of the frame code, without original labels or edges."""
    a, h, c, info = code
    def index(x, y):
        wrap, row = divmod(y, h)
        return a*row+(x+c*wrap) % a

    fibres = nx.utils.UnionFind(range(a*h))
    for p in range(a*h):
        x, y = p % a, p//a
        for (i, sign), t in info.items():
            axes = [x, y, -x, -y]
            fibres.union(p, index(t % a + axes[i], t//a + axes[(i+sign)%4]))
    graph = nx.Graph()
    for p in range(a*h):
        for u, v in ((1, 0), (0, 1)):
            graph.add_edge(fibres[p], fibres[index(p % a+u, p//a+v)])
    return graph, [fibres[p] for p in range(a*h)]


def verify_sheet(g):
    steps = frames(g)
    remaining = set(steps)
    sizes = []
    while remaining:
        code, ordered = encode(steps, min(remaining))
        restored, keys = decode(code)
        mapping = dict(zip(keys, [f[0] for f in ordered]))
        assert len(mapping) == len(set(mapping.values())) == len(g)
        assert all(mapping[k] == f[0] for k, f in zip(keys, ordered))
        assert nx.utils.graphs_equal(nx.relabel_nodes(restored, mapping), g)
        sizes.append(len(ordered))
        remaining.difference_update(ordered)
    return sorted(sizes)


def log_bound(b, beta):
    with mp.workdps(80):
        k = 2**b
        n = 72*k
        return float(mp.log(2)+mp.loggamma(9)/8+2*beta+(
            3*mp.log(8*n)+8*mp.log(1+8*n)+mp.log(k)-27*mp.loggamma(k+1))/n)


def main():
    rng = np.random.default_rng(180033)
    def relabel(g):
        return dict(zip(g, map(int, rng.permutation(len(g)))))
    checks = []
    for k in (1, 2, 3):
        g, blocks = cubes(k)
        stats = verify_cubes(g, blocks)
        perm = relabel(g)
        assert verify_cubes(nx.relabel_nodes(g, perm),
                            {frozenset(perm[x] for x in block) for block in blocks}) == stats
        try:
            frames(g)
        except ValueError as exc:
            assert str(exc) == "invalid link"
        else:
            raise AssertionError("cube mistaken for sheet")
        checks.append(stats)
    samples = {"torus": nx.convert_node_labels_to_integers(nx.grid_2d_graph(6, 8, periodic=True))}
    for name in ("EXP-036", "EXP-038"):
        base = ROOT / "results" / name
        with (base/"runs.csv").open(newline="", encoding="utf-8") as file, np.load(base/"final_graphs.npz") as data:
            for row in csv.DictReader(file):
                if row["perfect_flat_surface"].lower() in ("true", "1"):
                    key = "A_{arm}_N{n}_s{seed}".format(**row)
                    samples[name+"/"+key] = nx.from_numpy_array(data[key].astype(int))
    assert len(samples) == 5
    sheets = {}
    for name, g in samples.items():
        g = nx.Graph(list(g.edges))
        sizes = verify_sheet(g)
        perm = relabel(g)
        rebuilt = nx.Graph(sorted((perm[x], perm[y]) for x, y in g.edges))
        assert sizes == verify_sheet(rebuilt)
        sheets[name] = sizes
    bounds = {str(b): [log_bound(b, beta) for beta in (0, 1, 25)]
              for b in (0, 4, 10, 20, 50, 100, 200, 500)}
    output = dict(cubes=checks, frame_orbits=sheets, log_per_vertex_beta_0_1_25=bounds)
    path = HERE/"sharp_checks.json"
    if path.exists():
        if json.loads(path.read_text(encoding="utf-8")) != output:
            raise RuntimeError("Archived checks differ")
    else:
        with path.open("x", encoding="utf-8") as target:
            json.dump(output, target, indent=2)
            target.write("\n")
    print(output)


if __name__ == "__main__":
    main()
