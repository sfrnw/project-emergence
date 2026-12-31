"""Two independent endpoints, all opposite-sign pairs, and a displaced cut."""
from collections import Counter
import json
from pathlib import Path
import runpy

import networkx as nx

HERE = Path(__file__).parent
LEFT = runpy.run_path(str(HERE.parent/"lift/routes.py"))
RIGHT = runpy.run_path(str(HERE.parent/"lift/compare.py"))


def dual_pair(g, u, v, plus):
    g.add_edges_from([(0, u), (0, v)])
    # Keep a separate labeling in the second calculation.
    rev = nx.relabel_nodes(g, {i: len(g)-1-i for i in g})
    costs = [RIGHT["cost"](rev, {len(g)-1-i for i in positive})
             for positive in (plus | {0}, plus)]
    g.remove_edges_from([(0,u), (0,v)])
    return costs


def census(side):
    n = side*side
    grid = nx.grid_2d_graph(side, side, periodic=True)
    g = nx.relabel_nodes(grid, {p: p[0]*side+p[1] for p in grid})
    plus = {i for i in g if sum(divmod(i,side))%2}
    minus = set(g)-plus-{0}
    g.remove_edges_from(list(g.edges(0)))
    result = {}
    for kind, a, b in (("intact", None, None), ("cut", 1, side+1), ("shift", side+2, side+1)):
        if a is not None:
            g.remove_edge(a,b)
        histogram = Counter()
        controls = []
        retained = []
        for u in sorted(plus):
            for v in sorted(minus):
                # Full squared deviation, including the degree-two site.
                w = 56+8+2*sum((g.degree[i]+(i in (u,v))-4)**2 for i in range(1,n))
                histogram[w] += 1
                if w >= 76:
                    continue
                assert w == 72
                if kind == "shift":
                    controls.append((u,v))
                    continue
                adj = LEFT["create"](side, [divmod(u,side), divmod(v,side)], kind == "cut")
                first = [LEFT["price"](adj, side, sign) for sign in (True, False)]
                assert first == dual_pair(g, u, v, plus) and first[0] == first[1]
                retained.append([u, v, LEFT["energy"](first[0])])
        if a is not None:
            g.add_edge(a,b)
        assert histogram.total() == n//2*(n//2-1)
        if kind == "shift":
            assert len(controls) > 1
            result[kind] = [list(pair) for pair in controls]
        else:
            assert retained
            unit = min(row[-1] for row in retained)
            result[kind] = dict(histogram={str(i): count for i,count in sorted(histogram.items())},
                                minimum=unit, minimizers=[r[:2] for r in retained if r[2] == unit])
    return result


if __name__ == "__main__":
    data = {}
    for side in (6, 8, 10, 12):
        data[str(side)] = census(side)
        print(side, data[str(side)], flush=True)
    path = HERE/"checked.json"
    if path.exists():
        assert json.loads(path.read_text()) == data
    else:
        with path.open("x") as f:
            json.dump(data, f, indent=2)
            f.write("\n")
