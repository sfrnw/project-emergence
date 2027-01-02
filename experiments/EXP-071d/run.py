"""Conditional variance test. A row is h, K+, K-, and recovered near count."""
from collections import defaultdict
import json
from pathlib import Path
import runpy
import sys

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"src"))
from emergence.provenance import collect_provenance

base = runpy.run_path(str(ROOT/"experiments/EXP-071b/run.py"))
require = base["require"]
SOURCE, OUT = ROOT/"results/EXP-071", ROOT/"results/EXP-071d"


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
    inverse = ((np.argsort(forward @ weights, axis=1)[:, :, None] & weights) > 0).astype(np.uint8)

    rng = np.random.default_rng([71042027, 48, j])
    centers = rng.integers(48, size=512)
    dist = D[centers]
    plus = dist % 2 == 0
    near = np.zeros_like(plus)
    ids = np.arange(512)
    near[ids[:, None], np.lexsort((rng.random(dist.shape), dist))[:, :24]] = True
    mark = near.repeat(4, axis=1)
    x = (rng.random((512, 192)) < np.where(mark, .95, .05)).astype(np.uint8)
    require(((x*(2*mark-1)).sum(1) != 0).all(), "zero M")
    i, neighbor, k = rng.integers(4, size=(512, 3)).T
    color = np.repeat(D[0] % 2, 4)

    def evolve(z, reverse):
        count = np.stack([z[:, color == c].sum(1) for c in (0, 1)])
        table = inverse if reverse else forward
        for t in range(64):
            v = z[:, cross] if reverse else z
            y = table[np.arange(48), v.reshape(len(z), 48, 4) @ weights].reshape(len(z), 192)
            z = y if reverse else y[:, cross]
            for c in (0, 1):
                require(np.array_equal(z[:, color == c].sum(1), count[(t+1+c) % 2]), "exchange")
        return z

    z = evolve(x, False)
    changed = z.copy()
    changed[ids, 4*centers+i] ^= 1
    changed[ids, 4*ports[centers, neighbor]+k] ^= 1
    clean, back = np.split(evolve(np.vstack((z, changed)), True), 2)
    require(np.array_equal(clean, x), "rewind")
    slots = plus.repeat(4, axis=1)
    return np.column_stack(((near & plus).sum(1), (changed*slots).sum(1),
                            (changed*~slots).sum(1), (back*mark).sum(1))).astype(int).tolist()


def rank_p(t, ref):
    a = 1+int(np.count_nonzero(ref >= t))
    b = 1+int(np.count_nonzero(ref <= t))
    return min(1., 2*min(a, b)/(1+len(ref)))


def analyze(batches):
    groups = defaultdict(list)
    for j, rows in batches.items():
        for h, k, l, x in rows:
            groups[j, h, k, l].append(x)
    kept = []
    violations = []
    for (j, h, k, l), xs in sorted(groups.items()):
        p = h/24
        v = p*(1-p)*(k*(96-k)+l*(96-l))/95
        if not v:
            if any(x != p*k+(1-p)*l for x in xs):
                violations.append([j, h, k, l])
        elif len(xs) > 1:
            kept.append((j, h, k, l, xs, v))
    if violations:
        return dict(reject=True, impossible=violations)
    require(len(kept), "no repeated strata")
    j, h, k, l, values, v = zip(*kept)
    n = np.array(list(map(len, values)))
    starts = np.cumsum(n)-n
    df = int(sum(n-1))
    mark, red, blue = [np.repeat(a, n) for a in (4*np.array(h), k, l)]

    def ss(x):
        return np.add.reduceat(x*x, starts)-np.add.reduceat(x, starts)**2/n

    observed = ss(np.concatenate(values))
    contribution = observed/v
    t = float(contribution.sum()/df)
    total = np.add(k, l)
    rival = float((observed/(total*(192-total)/(4*191))).sum()/df)
    draw = {}
    for key in sorted(batches):
        mask = np.array(j) == key
        d = int((n[mask]-1).sum())
        draw[key] = dict(df=d, ratio=float(contribution[mask].sum()/d) if d else None)
    rng = np.random.default_rng(71042028)
    ref = []
    for _ in range(1999):
        x = rng.hypergeometric(mark, 96-mark, red)+rng.hypergeometric(96-mark, mark, blue)
        ref.append(float((ss(x)/v).sum()/df))
    p = rank_p(t, np.asarray(ref))
    return dict(df=df, below_plan=df < 7500, ratio=t, unrestricted=rival, p=p, reject=p <= .05,
                interval=np.quantile(ref, [.025, .975]).tolist(), draws=draw, reference=ref)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    graphs = np.load(SOURCE/"graphs.npz")
    batches = {}
    for item in json.loads((SOURCE/"summary.json").read_text())["census"]:
        if item["n"] != 48 or not item["used"]:
            continue
        j = item["seed"]
        key = f"A_48_{j}"
        path = OUT/(key+".json")
        if not path.exists():
            tmp = path.with_suffix(".part")
            tmp.write_text(json.dumps(run(graphs[key].astype(int), j)), encoding="ascii")
            tmp.rename(path)
        batches[j] = json.loads(path.read_text())
        print(j, end=" ", flush=True)
    require(len(batches) == 22, "coverage")
    result = analyze(batches)
    print(str(result)[:320])
    result["provenance"] = collect_provenance({"seed": [71042027, 48, "j"], "reference_seed": 71042028,
                                               "protocol": "1d44a3e"})
    with (OUT/"summary.json").open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
