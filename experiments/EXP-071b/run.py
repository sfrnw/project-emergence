"""EXP-071b. Sorted incoming ports, local collision tables, integer observations."""
from pathlib import Path
import json
import sys

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from emergence.provenance import collect_provenance

OUT = ROOT / "results/EXP-071b"
BASE = ROOT / "results/EXP-071"
B = 64
LAWS = ("intrinsic", "random", "free")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def tables(free):
    ans = []
    for mate in range(1, 4):
        other = [i for i in (1, 2, 3) if i != mate]
        op = {0: mate, mate: 0, other[0]: other[1], other[1]: other[0]}
        table = []
        for mask in range(16):
            b = [(mask >> i) & 1 for i in range(4)]
            if sum(b) == 2 and not free:
                out = [1-v for v in b] if b[0] == b[mate] else b
            else:
                out = [b[op[i]] for i in range(4)]
            table.append(out)
        require(len(set(map(tuple, table))) == 16, "local bijection")
        ans.append(table)
    return np.array(ans, dtype=np.uint8)


def trial(x, side, flip, parity, cross, pairing, free):
    n = len(pairing)
    table = tables(free)[pairing-1]
    sites = np.arange(n)

    def collision(v):
        code = v.reshape(-1, n, 4) @ np.array([1, 2, 4, 8], np.uint8)
        return table[sites, code].reshape(v.shape)

    z = x
    total = x.sum(1)
    for _ in range(64):
        z = collision(z)[:, cross]
        require(np.array_equal(z.sum(1), total), "forward count")
    z = np.tile(z, (6, 1))
    for k, masks in enumerate(((), (0,), (1,), (2,), (0, 1), (0, 2))):
        for i in masks:
            z[k*B+np.arange(B), flip[:, i]] ^= 1
    total = z.sum(1)
    for t in range(1, 65):
        z = collision(z[:, cross])
        require(np.array_equal(total, z.sum(1)), "reverse count")
        clean, a, b, c, ab, ac = z.reshape(6, B, -1)
        require(np.array_equal(clean ^ a ^ b, ab), "opposite XOR")
        for single, colour in ((a, 0), (b, 1), (c, 0)):
            require(not ((single ^ clean) & (parity ^ colour ^ (t % 2))).any(), "colour")
    require(np.array_equal(clean, x), "rewind")
    delta = (clean ^ a ^ c ^ ac).sum(1)
    require(not free or not delta.any(), "free XOR")
    contrast = (z.astype(np.int16).reshape(6, B, -1) * side).sum(2)
    require(contrast[0].all(), "zero contrast")
    return np.column_stack((contrast.T, delta)).astype(int)


def run(A, j):
    n = len(A)
    graph = nx.from_numpy_array(A)
    require(nx.is_bipartite(graph) and nx.is_connected(graph), "graph")
    D = nx.floyd_warshall_numpy(graph).astype(int)
    ports = np.array([np.flatnonzero(row) for row in A])
    two = A @ A
    straight = np.array([np.flatnonzero(two[p[0], p] == 1).item() for p in ports])
    require((straight > 0).all(), "no mate")
    cross = np.array([4*w+np.flatnonzero(ports[w] == u).item()
                      for u, row in enumerate(ports) for w in row])
    rng = np.random.default_rng([7102027, n, j])
    random = rng.integers(1, 4, n)
    centers = rng.integers(n, size=B)
    near = np.zeros((B, n), bool)
    for i, u in enumerate(centers):
        near[i, np.lexsort((rng.random(n), D[u]))[:n//2]] = True
    x = (rng.random((B, 4*n)) < np.repeat(np.where(near, .95, .05), 4, axis=1)).astype(np.uint8)
    shells = [[rng.choice(np.flatnonzero(D[u] == d)) for u in centers] for d in (1, 2)]
    flip = 4*np.column_stack((centers, *shells)) + rng.integers(4, size=(B, 3))
    side = np.repeat(2*near-1, 4, axis=1)
    parity = np.repeat(D[centers] % 2, 4, axis=1).astype(np.uint8)
    return {law: trial(x, side, flip, parity, cross, random if law == "random" else straight,
                       law == "free").tolist() for law in LAWS}


def score(raw, n):
    def stats(x):
        a = np.array(x)
        return dict(G=float(((a[:, 5]-a[:, 4])/a[:, 0]).mean()), I=float(a[:, 6].mean()/(4*n)))
    row = {law: stats(raw[law]) for law in LAWS}
    a, b = row["intrinsic"], row["random"]
    row["pass"] = min(a["G"], b["G"]) >= .30 and min(a["I"], b["I"]) >= .15 and abs(a["G"]-b["G"]) <= .05
    return row


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    graphs = np.load(BASE/"graphs.npz")
    summary = {}
    for item in json.loads((BASE/"summary.json").read_text())["census"]:
        if not item["used"]:
            continue
        n, j = item["n"], item["seed"]
        key = f"A_{n}_{j}"
        path = OUT/(key+".json")
        if not path.exists():
            raw = run(graphs[key].astype(int), j)
            tmp = path.with_suffix(".part")
            tmp.write_text(json.dumps(raw), encoding="ascii")
            tmp.rename(path)
        summary[key] = score(json.loads(path.read_text()), n)
    require(len(summary) == 40, "census")
    wins = sum(r["pass"] for r in summary.values())
    with (OUT/"summary.json").open("x", encoding="utf-8") as f:
        json.dump(dict(wins=wins, rows=summary, provenance=collect_provenance(
            {"seed": [7102027, "n", "j"], "protocol": "4dc0473"})), f, indent=2)
    print("Passing surfaces", wins)
