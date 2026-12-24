"""Verify EXP-008o directly from inputs and outputs, without importing a runner."""
import csv
import json
from pathlib import Path

import numpy as np
from scipy.sparse.csgraph import connected_components
from scipy.stats import beta

from check_008m import check, compare, curvature

ROOT = Path(__file__).resolve().parents[2] / "results"
DATA = ROOT / "EXP-008o"


def ranks(weights, priorities):
    """Count strictly superior incident candidates, including priority tie breaks."""
    i, j = np.nonzero(priorities)
    w = weights[:, i, j].reshape(101, 64, 10)
    p = priorities[i, j].reshape(64, 10)
    higher = w[..., None, :] > w[..., :, None]
    same = w[..., None, :] == w[..., :, None]
    ranks = (higher | (same & (p[:, None, :] > p[:, :, None]))).sum(axis=-1)
    check(np.all((ranks < 6).sum(axis=-1) == 6), "Invalid endpoint ranks")
    endpoint = np.zeros_like(weights, dtype=bool)
    endpoint[:, i, j] = (ranks < 6).reshape(101, -1)
    gap = (w * ((ranks == 5).astype(int) - (ranks == 6))).sum(axis=-1)
    return endpoint, endpoint & endpoint.transpose(0, 2, 1), gap


def target(mi, k, priorities):
    """Compute each undirected target once using the larger endpoint denominator."""
    i, j = np.nonzero(np.triu(priorities, 1))
    drive = np.exp(1.5*np.log(mi[i, j] + 1e-6) - 1.6*k[i, j])
    total = np.bincount(np.r_[i, j], np.tile(drive, 2), minlength=64)
    bound = .85*drive / np.maximum(total[i], total[j])
    out = np.zeros_like(mi)
    out[i, j] = out[j, i] = np.minimum(.2125, bound)
    return out


def late_metrics(w, endpoint, selected, gaps, final):
    masks = [set(np.flatnonzero(np.triu(x, 1))) for x in selected[60:]]
    check(all(masks), "Empty late graph")
    distances, robust, strong_rerank = [], [], []
    for t, (a, b) in enumerate(zip(masks, masks[1:]), 60):
        diff = a ^ b
        distances.append(len(diff)/len(a | b))
        large = np.minimum(gaps[t], gaps[t+1]) > 1e-10
        robust.append(any(large[e//64] and large[e % 64] for e in diff))
        # A non-mutual change to an endpoint list also challenges static ranking.
        if np.any(large & (endpoint[t] != endpoint[t+1]).any(axis=1)):
            strong_rerank.append(t)
    common = set.intersection(*masks[::10])
    adjacent = np.zeros((64, 64), bool)
    adjacent.flat[list(common)] = True
    labels = connected_components(adjacent, directed=False)[1]
    vals = final.flat[list(masks[-1])]
    scores = dict(distinct=len(set(map(frozenset, masks))), distance=float(np.mean(distances)),
                  changed=int(np.count_nonzero(distances)), robust=int(sum(robust)),
                  retained=len(common)/len(masks[-1]), lcc=np.bincount(labels).max()/64,
                  flat=float(np.mean(abs(vals) <= .15)), sd=float(vals.std()),
                  drift=float(abs(w[60:]-w[60]).max()), ties=int(np.sum(gaps[-1] <= 1e-10)))
    return scores, distances, robust, strong_rerank


def run():
    with (DATA / "decisions.csv").open(encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    table = {(r["arm"], int(r["seed"])): r for r in rows}
    check(len(rows) == len(table) == 18, "Missing or duplicate run")
    summary = json.loads((DATA / "summary.json").read_text(encoding="utf-8"))
    check(0 < summary["elapsed_seconds"] <= 240, "Primary runtime")
    check(sum(f.stat().st_size for f in DATA.rglob("*") if f.is_file()) < 65_000_000,
          "Storage budget")
    scores, transitions = {}, {}
    max_curvature = max_margin = max_update = max_static = max_first = 0.
    for seed in range(6):
        with np.load(ROOT / "EXP-008n" / f"long_{seed}.npz") as inp:
            w0, p, k0, mi, w1 = inp["W"][0], inp["priority"], inp["K80"], inp["MI"][8], inp["W81"]
        for arm in "DFZ":
            label = f"{arm}_{seed}"
            row = table[arm, seed]
            with np.load(DATA / (label + ".npz")) as f:
                w, a, k, distances, robust = (f[name] for name in
                                              ("W", "selected", "K", "distances", "robust"))
            check(w.shape == a.shape == k.shape == (101, 64, 64) and a.dtype == bool
                  and distances.shape == robust.shape == (40,), label + " shapes")
            check(np.array_equal(w[0], w0) and np.array_equal(w, w.transpose(0, 2, 1))
                  and np.all(w[:, p > 0] > 0) and np.all(w[:, p == 0] == 0)
                  and w.sum(axis=2).max() <= .85 + 1e-12, label + " weights")
            endpoint, selected, gaps = ranks(w, p)
            check(np.array_equal(a, selected) and np.all(a.sum(axis=(1, 2)) > 0)
                  and a.sum(axis=2).max() <= 6, label + " mutual ranks")
            check(np.all(k[~selected] == 0) and np.array_equal(k, k.transpose(0, 2, 1))
                  and k.min() >= -1.5 and k.max() <= 1, label + " K support")
            compare(k[0], k0, label + " K80", 1e-10)
            for t in ((0, 60, 100) if arm == "D" else (100,)):
                independent, err = curvature(selected[t])
                compare(independent, k[t], f"{label} K {t}", 1e-10 if t == 0 else 1e-8)
                max_curvature = max(max_curvature, float(abs(independent-k[t]).max()))
                max_margin = max(max_margin, err)
            if arm != "Z":
                compare(w[1], w1, label + " W81", 1e-12)
                max_first = max(max_first, float(abs(w[1]-w1).max()))
            if arm == "D":
                b = np.array([target(mi, current, p) for current in k[:-1]])
            else:
                b = target(mi, k0 if arm == "F" else np.zeros_like(k0), p)
                closed = b + .65**np.arange(101)[:, None, None] * (w0-b)
                compare(w, closed, label + " closed form", 1e-12)
                check(0 <= float(row["closed_form_error"]) <= 1e-12, label + " control")
                max_static = max(max_static, float(abs(w-closed).max()))
            expected = .65*w[:-1] + .35*b
            compare(w[1:], expected, label + " update", 1e-12)
            max_update = max(max_update, float(abs(w[1:]-expected).max()))
            values, d, r, rerank = late_metrics(w, endpoint, selected, gaps, independent)
            compare(distances, d, label + " distances", 1e-12)
            check(np.array_equal(robust, r), label + " robust")
            if arm != "D":
                check(not rerank and not any(r), label + " strong ranking changes")
            for metric, score in values.items():
                compare(score, float(row[metric]), label + " " + metric, 1e-8)
            scores[arm, seed] = values
            transitions[label] = dict(changed=values["changed"], robust=values["robust"],
                                      strong_endpoint_changes=len(rerank))
    paired = {}
    for key in ("distance", "retained"):
        delta = [scores["D", s][key] - scores["F", s][key] for s in range(6)]
        paired[key] = dict(values=delta, mean=float(np.mean(delta)), sd=float(np.std(delta, ddof=1)))
        for field, value in paired[key].items():
            compare(summary["changes"][key][field], value, key + " " + field)
    hits = sum(scores["D", s]["distance"] >= .05 and paired["distance"]["values"][s] >= .05
               and scores["D", s]["robust"] >= 5 for s in range(6))
    interval = [float(beta.ppf(.025, hits, 7-hits)) if hits else 0,
                float(beta.ppf(.975, hits+1, 6-hits)) if hits < 6 else 1]
    check(summary["H050b_count"] == hits and summary["H050b_pass"] == (hits >= 5), "H050b")
    compare(summary["interval"], interval, "Exact interval")
    return dict(H050b_count=hits, exact_interval=interval, paired=paired,
                transitions=transitions, rank_checks=1818, update_checks=1800,
                transport_states=30, max_k_error=max_curvature, max_margin_error=max_margin,
                max_step_error=max_update, max_closed_form_error=max_static, max_w81_error=max_first)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
