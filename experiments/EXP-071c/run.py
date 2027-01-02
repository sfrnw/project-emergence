"""Paired forecasts on the fixed 48-site EXP-071 census."""
from pathlib import Path
import json
import runpy
import sys

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"src"))
from emergence.provenance import collect_provenance

base = runpy.run_path(str(ROOT/"experiments/EXP-071b/run.py"))
require = base["require"]
SOURCE = ROOT/"results/EXP-071"
OUT = ROOT/"results/EXP-071c"
B = 512
ARMS = {"natural": None, "balanced": 12, "enriched": 16}


def score(batch):
    result = {}
    for arm in ARMS:
        h, m, kp, km, y = np.array(batch[arm]).T
        p = ((h-12)*(kp-km)/(12*m)).mean()
        r = (y/m).mean()
        result[arm] = {"forecast": float(p), "return": float(r)}
    ok = True
    for arm, margin in zip(ARMS, (.005, 0, .050)):
        p, r = result[arm].values()
        err = abs(p-r)
        ok &= err <= .010 and abs(r)-err >= margin
    return dict(result, passed=ok)


def run(A, j):
    G = nx.from_numpy_array(A)
    require(len(G) == 48 and nx.is_connected(G) and nx.is_bipartite(G), "surface")
    D = nx.floyd_warshall_numpy(G).astype(int)
    ports = np.stack([np.flatnonzero(row) for row in A])
    two = A @ A
    mate = np.array([np.flatnonzero(two[p[0], p] == 1).item() for p in ports])
    cross = np.array([4*w+np.flatnonzero(ports[w] == u).item()
                      for u, row in enumerate(ports) for w in row])
    forward = base["tables"](False)[mate-1]
    weights = np.array([1, 2, 4, 8], np.uint8)
    codes = forward @ weights
    backward = ((np.argsort(codes, axis=1)[:, :, None] & weights) > 0).astype(np.uint8)

    rng = np.random.default_rng([71032027, 48, j])
    centers = rng.integers(48, size=B)
    tie = rng.random((B, 48))
    keys = rng.random((B, 192))
    i, neighbor, k = rng.integers(4, size=(B, 3)).T
    first = 4*centers+i
    second = 4*ports[centers, neighbor]+k
    dist = D[centers]
    plus = dist % 2 == 0
    plus_ports = plus.repeat(4, axis=1)
    ids = np.arange(B)
    colors = np.repeat(D[0] % 2, 4)
    require((colors[first] != colors[second]).all(), "adjacent colors")

    def evolve(x, reverse):
        count = np.stack([x[:, colors == c].sum(1) for c in (0, 1)])
        table = backward if reverse else forward
        for t in range(64):
            v = x[:, cross] if reverse else x
            mask = v.reshape(len(x), 48, 4) @ weights
            y = table[np.arange(48), mask].reshape(len(x), 192)
            x = y if reverse else y[:, cross]
            for c in (0, 1):
                require(np.array_equal(x[:, colors == c].sum(1), count[(t+1+c) % 2]), "exchange")
        return x

    data = {}
    for name, quota in ARMS.items():
        near = np.zeros_like(plus)
        if quota is None:
            order = np.lexsort((tie, dist))[:, :24]
            near[ids[:, None], order] = True
        else:
            for mask, take in ((plus, quota), (~plus, 24-quota)):
                order = np.lexsort((tie, dist, ~mask))[:, :take]
                near[ids[:, None], order] = True
        h = (near & plus).sum(1, dtype=int)
        require(quota is None or (h == quota).all(), "quota")
        x = (keys < np.repeat(np.where(near, .95, .05), 4, axis=1)).astype(np.uint8)
        side = 2*near.repeat(4, axis=1)-1
        m = (x*side).sum(1)
        require(m.all(), "zero M")
        z = evolve(x, False)
        changed = z.copy()
        changed[ids, first] ^= 1
        changed[ids, second] ^= 1
        kp = (changed*plus_ports).sum(1, dtype=int)
        km = (changed*~plus_ports).sum(1, dtype=int)
        clean, y = np.split(evolve(np.vstack((z, changed)), True), 2)
        require(np.array_equal(clean, x), "clean rewind")
        data[name] = np.column_stack((h, m, kp, km, (y*side).sum(1))).tolist()
    return data


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    graphs = np.load(SOURCE/"graphs.npz")
    rows = {}
    for item in json.loads((SOURCE/"summary.json").read_text())["census"]:
        if item["n"] != 48 or not item["used"]:
            continue
        j = item["seed"]
        key = f"A_48_{j}"
        path = OUT/(key+".json")
        if not path.exists():
            batch = run(graphs[key].astype(int), j)
            tmp = path.with_suffix(".part")
            tmp.write_text(json.dumps(batch), encoding="ascii")
            tmp.rename(path)
        rows[key] = score(json.loads(path.read_text()))
        print(key, rows[key]["passed"], flush=True)
    require(len(rows) == 22, "coverage")
    wins = sum(r["passed"] for r in rows.values())
    with (OUT/"summary.json").open("x", encoding="utf-8") as f:
        json.dump(dict(wins=wins, rows=rows, provenance=collect_provenance(
            {"seed": [71032027, 48, "j"], "protocol": "3dad03a"})), f, indent=2)
    print("Passing batches", wins)
