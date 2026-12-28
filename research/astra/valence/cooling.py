"""Count defects directly and check the deterministic bounds on archived states."""
from fractions import Fraction as F
from itertools import combinations
from math import lcm
import csv
from pathlib import Path
import networkx as nx
import numpy as np
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent


def neighborhood(g, vertices, radius):
    reached = set(vertices)
    for _ in range(radius):
        reached |= {v for u in reached for v in g[u]}
    return reached


def audit(name, g, spins):
    n = len(g)
    assert nx.is_connected(g) and set(spins) == set(g) and set(spins.values()) <= {-1, 1}
    d = dict(g.degree())
    Q = sum((x-4)**2 for x in d.values())
    I = sum(spins[u] == spins[v] for u, v in g.edges)
    bad = {v for v in g if d[v] != 4}
    C = 0
    for u, v in combinations(g, 2):
        excess = max(0, len(set(g[u]) & set(g[v]))-2)
        if excess:
            bad.update((u, v))
            C += excess**2
    dist = dict(nx.all_pairs_shortest_path_length(g))
    K = F()
    core = bad.copy()
    for u, v in g.edges:
        if spins[u] == spins[v]:
            bad.update((u, v))
            core.update((u, v))
        # Count all simple 4-cycles, allowing chords.
        squares = sum(x != v and y != u and x != y and g.has_edge(x, y)
                      for x in g[u] for y in g[v])
        if squares != 2:
            bad.update((u, v))
        size = lcm(d[u], d[v])
        src = [u]*size+list(g[u])*(size//d[u])
        dst = [v]*size+list(g[v])*(size//d[v])
        costs = np.array([[dist[x][y] for y in dst] for x in src])
        kappa = 1-F(int(costs[linear_sum_assignment(costs)].sum()), 2*size)
        if d[u] == d[v] == 4 and abs(kappa) >= F(1, 4):
            core.update((u, v))
        K += kappa**2
    gap = 3*sum(spins[u]*spins[v] for u, v in g.edges) + F(15, 2)*Q + 16*K + F(C, 2) + 6*n
    assert gap >= 6*Q+6*I+F(C, 2)+16*K
    assert bad <= neighborhood(g, core, 2)
    assert len(core) <= 4*gap
    assert sum(d[v] for v in core) <= F(97, 6)*gap
    assert g.number_of_edges() <= 2*n+gap/12
    sizes = [len(neighborhood(g, bad, r)) for r in range(3)]
    for r, count in enumerate(sizes):
        assert count <= (4+F(97, 12)*(3**(r+2)-1))*gap
    return dict(graph=name, n=n, Q=Q, I=I, C=C, K=str(K), gap=str(gap),
                failures=sizes[0], radius1=sizes[1], radius2=sizes[2])


def fixtures():
    grid = nx.grid_2d_graph(6, 48, periodic=True)
    colors = {v: (-1)**sum(v) for v in grid}
    yield "thin_grid", grid, colors
    toggled = colors.copy()
    toggled[0, 0] *= -1
    yield "spin_flip", grid, toggled
    damaged = grid.copy()
    damaged.remove_edge((0, 0), (0, 1))
    yield "deleted_edge", damaged, colors
    for name, g in (("star", nx.star_graph(31)), ("excess", nx.complete_bipartite_graph(4, 4)),
                    ("extra_square", nx.grid_2d_graph(4, 6, periodic=True)),
                    ("girth_six", nx.Graph([(i, 13+(i+j)%13)
                                            for i in range(13) for j in (0, 1, 3, 9)]))):
        yield name, g, {v: (-1)**c for v, c in nx.bipartite.color(g).items()}


def run():
    rows = [audit(*x) for x in fixtures()]
    assert rows[0]["gap"] == "0" and rows[0]["failures"] == 0
    assert rows[1]["gap"] == "24" and rows[1]["failures"] == 5
    assert all(r["failures"] > 0 for r in rows[1:])
    assert rows[-1]["K"] == "13" and rows[-1]["C"] == 0
    for suite, expected in (("EXP-036", 64), ("EXP-038", 48)):
        directory = HERE.parents[2]/"results"/suite
        with np.load(directory/"final_graphs.npz") as data:
            keys = sorted(k[2:] for k in data if k.startswith("A_"))
            assert len(keys) == expected
            for key in keys:
                A = data["A_"+key]
                s = data["S_"+key].reshape(-1)
                assert np.array_equal(A, A.T) and not A.diagonal().any()
                assert np.isin(A, (0, 1)).all() and len(s) == len(A)
                rows.append(audit(suite+"/"+key, nx.from_numpy_array(A),
                                  dict(enumerate(map(int, s)))))
    return rows


if __name__ == "__main__":
    rows = run()
    path = HERE/"defects.csv"
    if path.exists():
        with path.open(newline="", encoding="utf-8") as file:
            if list(csv.DictReader(file)) != [{k: str(v) for k, v in r.items()} for r in rows]:
                raise RuntimeError("Archived checks differ")
    else:
        with path.open("x", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    print(len(rows)-7, "archived states checked")
    for row in rows[:7]:
        print(row)
    for suite in ("EXP-036", "EXP-038"):
        subset = [r for r in rows if r["graph"].startswith(suite)]
        print(suite, "zero defects", sum(r["failures"] == 0 for r in subset),
              "zero energy gap", sum(r["gap"] == "0" for r in subset))
