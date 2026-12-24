"""EXP-008m. Frozen design 149a71a. Run with single-thread BLAS."""
import json
import runpy
import time
import traceback
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[2]
base = runpy.run_path(str(ROOT / "experiments/EXP-008k/run_exp008k.py"))
OUT = ROOT / "results/EXP-008m"
N = 64


def stream(seed, slot):
    return int(np.random.SeedSequence([824, N, seed, slot]).generate_state(1)[0])


def initialize(seed):
    graph = nx.random_regular_graph(10, N, seed=stream(seed, 0))
    i, j = np.triu_indices(N, 1)
    keep = nx.to_numpy_array(graph, nodelist=range(N))[i, j] > 0
    i, j = i[keep], j[keep]
    rng = np.random.default_rng(stream(seed, 121))
    p = np.zeros((N, N), dtype=int)
    w = np.zeros_like(p, dtype=float)
    p[i, j] = rng.permutation(len(i)) + 1
    w[i, j] = rng.uniform(.08, .09, len(i))
    return w + w.T, p + p.T


def select(w, p, arm, count=None):
    a = np.zeros_like(p, dtype=bool)
    if arm == "L":
        for u in range(len(w)):
            v = np.flatnonzero(p[u])
            order = np.lexsort((-p[u, v], -w[u, v]))
            a[u, v[order[:6]]] = True
        return a & a.T
    i, j = np.nonzero(np.triu(p, 1))
    k = 3 * len(w) if arm == "G" else count
    if arm not in ("G", "M") or k is None or not 0 < k <= len(i):
        raise ValueError("Invalid global selection")
    idx = np.lexsort((-p[i, j], -w[i, j]))[:k]
    a[i[idx], j[idx]] = True
    return a | a.T


def curvature(a):
    return base["ollivier_ricci_matrix"](nx.from_numpy_array(a))[0]


def update(w, p, mi, k):
    drive = (mi + 1e-6)**1.5 * np.exp(-1.6*k) * (p > 0)
    proposals = .85 * drive / drive.sum(axis=1, keepdims=True)
    return .65*w + .35*np.minimum(.2125, np.minimum(proposals, proposals.T))


def reversal(w, p, mi):
    a = select(w, p, "L")
    rev = np.s_[::-1, ::-1]
    b = select(w[rev], p[rev], "L")
    np.testing.assert_array_equal(a, b[rev])
    x = update(w, p, mi, curvature(a))
    y = update(w[rev], p[rev], mi[rev], curvature(b))
    np.testing.assert_allclose(x, y[rev], atol=1e-10, rtol=0)
    return float(abs(x-y[rev]).max())


def controls():
    np.testing.assert_allclose(curvature(nx.to_numpy_array(nx.complete_graph(2))), 0, atol=1e-10)
    tri = curvature(nx.to_numpy_array(nx.complete_graph(3)))[0, 1]
    np.testing.assert_allclose(tri, .5/(1+np.exp(-10)), atol=1e-8, rtol=0)
    p = np.zeros((22, 22), dtype=int)
    i, j = np.triu_indices(22, 1)
    same = i//11 == j//11
    p[i[same], j[same]] = np.arange(1, 111)
    p += p.T
    vals, counts, errors = [], [], []
    for weight in (.04, .12):
        w = .08*(p > 0)
        w[11:, 11:] = weight*(p[11:, 11:] > 0)
        mi = np.full_like(w, .01)
        errors.append(reversal(w, p, mi))
        counts.append(int(select(w, p, "G")[:11].sum()//2))
        a = select(w, p, "L")
        vals.append((a[:11], update(w, p, mi, curvature(a))[:11]))
    np.testing.assert_array_equal(counts, [55, 11])
    np.testing.assert_array_equal(vals[0][0], vals[1][0])
    np.testing.assert_allclose(vals[0][1], vals[1][1], atol=1e-10, rtol=0)
    return dict(triangle=tri, global_counts=counts, reversal_errors=errors)


def train(seed, arm, matched=None):
    w, p = initialize(seed)
    counts, weights, masks = [], [], []
    for t in range(121):
        target = matched[t] if arm == "M" else None
        a = select(w, p, arm, target)
        count = int(a.sum()//2)
        counts.append(count)
        if (not np.isfinite(w).all() or np.any(w < 0) or not np.array_equal(w, w.T)
                or w[p == 0].any() or np.diag(w).any()
                or w.sum(1).max() > .85+.05*.65**t+1e-12
                or (arm == "L" and a.sum(1).max() > 6)
                or (arm == "G" and count != 3*N)
                or (arm == "M" and count != target) or not count):
            raise ValueError((seed, arm, t, count))
        k = curvature(a)
        if t in base["CHECKPOINTS"]:
            weights.append(w)
            masks.append(a)
        if t == 120:
            break
        hist = base["_weighted_glauber_numba"](w, 50, 350, 2, stream(seed, t+1))
        mi = base["compute_pairwise_information_stats"](hist)["MI"]
        if t == 0 and arm == "L":
            reverse_error = reversal(w, p, mi)
        w = update(w, p, mi, k)
    np.savez_compressed(OUT / f"{arm}_{seed}.npz", W=weights, selected=masks,
                        priority=p, counts=counts, K=k)
    common = np.logical_and.reduce(masks)
    lcc = max(map(len, nx.connected_components(nx.from_numpy_array(common))))/N
    retained = float(common.sum()/a.sum())
    values = k[np.triu(a, 1)]
    flat, sd = float((abs(values) <= .15).mean()), float(values.std())
    row = dict(arm=arm, seed=seed, lcc=lcc, retained=retained, flat=flat, sd=sd,
               mean_budget=w.sum(1).mean(), min_budget=w.sum(1).min(),
               joint=lcc >= .9 and retained >= .5 and flat >= .45 and sd <= .35)
    return row, counts, reverse_error if arm == "L" else None


def summarize(rows):
    df = pd.DataFrame(rows)
    flat = df.pivot(index="seed", columns="arm", values="flat")
    if flat.shape != (6, 3) or flat.isna().any().any():
        raise ValueError("Incomplete pairing")
    joint = df.groupby("arm").joint.sum().astype(int).to_dict()
    ci = {a: list(binomtest(n, 6).proportion_ci()) for a, n in joint.items()}
    paired = {}
    for a in "MG":
        d = flat.L - flat[a]
        paired[a] = dict(mean=d.mean(), sd=d.std(), values=d.tolist())
    margin = int((flat.L-flat.M >= .05).sum())
    return dict(joint_counts=joint, joint_ci=ci, paired=paired, margin_count=margin,
                numerical_thresholds_met=joint["L"] >= 5 and margin >= 5)


def main():
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    rows = []
    try:
        if len({stream(s, t) for s in range(6) for t in range(122)}) != 732:
            raise ValueError("Seed collision")
        checks = controls()
        for seed in range(6):
            path = None
            for arm in "LGM":
                row, counts, err = train(seed, arm, path)
                if arm == "L":
                    path = counts
                    checks["reversal_errors"].append(err)
                rows.append(row)
                print(row, flush=True)
                if time.perf_counter()-start > 480:
                    raise TimeoutError("Primary budget exceeded")
        summary = summarize(rows)
        pd.DataFrame(rows).to_csv(OUT / "decisions.csv", index=False)
        summary.update(controls=checks, elapsed_seconds=time.perf_counter()-start,
                       provenance=base["collect_provenance"]())
        (OUT / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
    except Exception:
        (OUT / "failure.txt").write_text(traceback.format_exc())
        pd.DataFrame(rows).to_csv(OUT / "incomplete.csv", index=False)
        raise


if __name__ == "__main__":
    main()
