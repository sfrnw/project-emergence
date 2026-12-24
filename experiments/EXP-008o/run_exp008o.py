"""EXP-008o. Conditional fixed-information dynamics, design 2b27914."""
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
n = runpy.run_path(str(ROOT / "experiments/EXP-008n/run_exp008n.py"))
m = n["m"]
OUT = ROOT / "results/EXP-008o"


def constant_target(p, info, curvature):
    proposals = np.zeros_like(info)
    for i in range(len(p)):
        peers = np.flatnonzero(p[i])
        scores = [(info[i, j]+1e-6)**1.5*np.exp(-1.6*curvature[i, j]) for j in peers]
        proposals[i, peers] = np.asarray(scores)*(.85/sum(scores))
    return np.minimum(np.minimum(proposals, proposals.T), .2125)


def late_stats(w, a, p):
    scores = np.sort(np.where(p > 0, w, -np.inf), axis=2)
    gap = scores[:, :, -6]-scores[:, :, -7]
    clear = gap > 1e-10
    both = clear[:-1] & clear[1:]
    changed = a[1:] ^ a[:-1]
    distances = changed.sum((1,2))/(a[1:] | a[:-1]).sum((1,2))
    robust = (changed & both[:, :, None] & both[:, None, :]).any((1,2))
    return distances, robust, int((~clear[-1]).sum())


def experiment(seed, arm, z):
    p, info, w0 = z["priority"], z["MI"][8], z["W"][0]
    fixed = np.zeros_like(w0) if arm == "Z" else z["K80"]
    target = constant_target(p, info, fixed)
    w = w0.copy()
    weights, masks, curvatures = [], [], []
    cache = {}
    max_error = 0.
    for t in range(101):
        a = n["checked"](w, p)
        key = np.packbits(a).tobytes()
        if key not in cache:
            cache[key] = m["curvature"](a)
        k = cache[key]
        if t == 0:
            np.testing.assert_allclose(k, z["K80"], atol=1e-10, rtol=0)
        if t == 1 and arm != "Z":
            np.testing.assert_allclose(w, z["W81"], atol=1e-12, rtol=0)
        if arm != "D":
            pred = target+.65**t*(w0-target)
            max_error = max(max_error, float(abs(w-pred).max()))
            np.testing.assert_allclose(w, pred, atol=1e-12, rtol=0)
        weights.append(w)
        masks.append(a)
        curvatures.append(k)
        if t < 100:
            w = m["update"](w, p, info, k if arm == "D" else fixed)
    weights, masks = np.array(weights), np.array(masks)
    distances, robust, ties = late_stats(weights[60:], masks[60:], p)
    np.savez_compressed(OUT / f"{arm}_{seed}.npz", W=weights, selected=masks, K=curvatures,
                        distances=distances, robust=robust)
    if arm != "D" and robust.any():
        raise ValueError("Constant target shows robust changes")
    common = masks[60::10].all(0)
    value = k[np.triu(a, 1)]
    return dict(arm=arm, seed=seed, distinct=len({x.tobytes() for x in masks[60:]}),
                distance=distances.mean(), changed=int((distances > 0).sum()), robust=int(robust.sum()),
                retained=common.sum()/a.sum(),
                lcc=max(map(len, nx.connected_components(nx.from_numpy_array(common))))/64,
                flat=(abs(value) <= .15).mean(), sd=value.std(),
                drift=abs(weights[60:]-weights[60]).max(), ties=ties,
                closed_form_error=max_error if arm != "D" else None)


def summarize(df):
    frames = {arm: df[df.arm == arm].set_index("seed").sort_index() for arm in "DFZ"}
    if len(df) != 18 or any(list(f.index) != list(range(6)) for f in frames.values()):
        raise ValueError("Missing or repeated arm")
    d, f = frames["D"], frames["F"]
    delta = d.distance - f.distance
    count = int(((d.distance >= .05) & (delta >= .05) & (d.robust >= 5)).sum())
    changes = {}
    for key in ["distance", "retained"]:
        diff = d[key]-f[key]
        changes[key] = dict(mean=diff.mean(), sd=diff.std(), values=diff.tolist())
    return dict(H050b_count=count, H050b_pass=count >= 5,
                interval=list(binomtest(count, 6).proportion_ci()), changes=changes)


def main():
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    rows = []
    try:
        for seed in range(6):
            with np.load(n["OUT"] / f"long_{seed}.npz") as z:
                for arm in "DFZ":
                    row = experiment(seed, arm, z)
                    rows.append(row)
                    print(seed, arm, row["distance"], row["robust"], flush=True)
                    if time.perf_counter()-start > 240:
                        raise TimeoutError("Primary budget exceeded")
        df = pd.DataFrame(rows)
        summary = summarize(df)
        summary.update(elapsed_seconds=time.perf_counter()-start,
                       provenance=m["base"]["collect_provenance"]())
        df.to_csv(OUT / "decisions.csv", index=False)
        (OUT / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
    except Exception:
        (OUT / "failure.txt").write_text(traceback.format_exc())
        pd.DataFrame(rows).to_csv(OUT / "incomplete.csv", index=False)
        raise


if __name__ == "__main__":
    main()
