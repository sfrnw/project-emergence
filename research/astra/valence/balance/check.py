"""Direct spin/wedge costs and independent degree histograms for two core deletions."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path

import networkx as nx
import numpy as np


def check():
    grid = nx.grid_2d_graph(6,6,periodic=True)
    core = nx.relabel_nodes(grid, {(i,j): 6*i+j for i,j in grid})
    core.remove_node(0)
    plus = [i for i in core if sum(divmod(i,6))%2]
    neg = [i for i in core if i not in plus]
    left = Counter()
    right = Counter()
    # Test every pair, even if a core were disconnected.
    choices = np.array([(p,q) for p in plus for q in neg])
    posts = np.zeros((len(choices),36),dtype=np.int32)
    posts[np.arange(len(choices))[:,None], choices] = 1
    posts[:,0] = 2
    for first, second in combinations(list(core.edges), 2):
        g = core.copy()
        g.remove_edges_from([first,second])
        assert nx.is_connected(g)
        deg = np.array([0]+[g.degree[i] for i in range(1,36)])
        # Every core link joins unlike spins. At either endpoint the two
        # site links have opposite products and cancel.
        degrees = posts + deg
        energy = 32*36-28*g.size()+2*(degrees*(degrees-1)).sum(axis=1)
        left.update(map(int, energy))
        # Count only degree classes, using their multiplicity on each side.
        base = 8+56+2*sum((g.degree[i]-4)**2 for i in g)
        for d, n in Counter(g.degree[i] for i in plus).items():
            for e, m in Counter(g.degree[i] for i in neg).items():
                right[base+4*(d+e-7)] += n*m
    assert left == right and sum(left.values()) == 697068
    examples = []
    for deleted, inserted in [([(1,7)], []), ([], [(5,2),(6,4),(30,12)])]:
        g = core.copy()
        for edge in deleted:
            g.remove_edge(*edge)
        for edge in inserted:
            assert not g.has_edge(*edge)
            g.add_edge(*edge)
        delta = g.size()-core.size()
        g.add_edges_from([(0,1),(0,7)])
        assert nx.is_connected(g)
        ws = []
        for pos in (set(plus),set(plus)|{0}):
            spin = sum(1 if (i in pos)==(j in pos) else -1 for i,j in g.edges)
            ws.append(32*36+28*spin+2*sum(d*(d-1) for _,d in g.degree))
        assert ws == [72,72]
        assert sum(g.degree[i] == 5 for i in neg) == delta+1
        examples.append(dict(delta=delta, deleted=deleted, inserted=inserted, W=ws))
    return dict(counts={str(i): int(n) for i,n in sorted(left.items())}, examples=examples)


if __name__ == "__main__":
    result = check()
    print(result)
    out = Path(__file__).with_name("checked.json")
    if out.exists():
        assert json.loads(out.read_text()) == json.loads(json.dumps(result))
    else:
        with out.open("x") as f:
            json.dump(result, f, indent=2)
            f.write("\n")
