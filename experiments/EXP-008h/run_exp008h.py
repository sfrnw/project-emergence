"""Retained-mass filtration on the archived EXP-008g graphs."""

from pathlib import Path
import time
import json

import networkx as nx
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

from emergence.provenance import save_json, collect_provenance

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "results" / "EXP-008g"
OUT = ROOT / "results" / "EXP-008h"
FIXED = ("random_4reg_ctrl", "fixed_2d_torus_ref")
LEVELS = (50, 75, 90, 95, 99)


def validate(w):
    if (w.ndim != 2 or w.shape[0] != w.shape[1] or not np.isfinite(w).all()
            or np.min(w) < -1e-10 or np.max(abs(w - w.T)) > 1e-10
            or np.max(abs(w.diagonal())) > 1e-10):
        raise ValueError("Invalid weight matrix")
    w = np.maximum(0, (w + w.T) / 2)
    np.fill_diagonal(w, 0)
    return w


def components(n, u, v):
    graph = csr_matrix((np.ones(len(u)), (u, v)), shape=(n, n))
    count, labels = connected_components(graph, directed=False)
    sizes = np.bincount(labels)
    return {"lcc": sizes.max() / n, "components": int(count),
            "isolates": float(np.mean(sizes[labels] == 1)), "degree": 2 * len(u) / n}


def filtration(w):
    w = validate(w)
    n = len(w)
    u, v = np.triu_indices(n, 1)
    weights = w[u, v]
    keys = np.rint(weights * 1e12).astype(np.int64)
    order = np.argsort(-keys, kind="stable")
    order = order[weights[order] > 0]
    if not len(order):
        raise ValueError("No positive mass")
    ends = np.flatnonzero(np.r_[np.diff(keys[order]) != 0, True]) + 1
    mass = np.cumsum(weights[order])[ends - 1] / weights.sum()

    def prefix(idx):
        edges = order[:ends[idx]]
        return {**components(n, u[edges], v[edges]), "mass": float(mass[idx]),
                "cutoff": float(keys[edges[-1]] / 1e12)}

    ranks = {level: np.searchsorted(mass, level / 100 - 1e-12) for level in LEVELS}
    rows = {level: prefix(rank) for level, rank in ranks.items()}
    # LCC coverage increases monotonically over the full tie groups.
    lo, hi = 0, len(ends)
    while lo < hi:
        mid = (lo + hi) // 2
        if prefix(mid)["lcc"] >= .98:
            hi = mid
        else:
            lo = mid + 1
    first = prefix(lo) if lo < len(ends) else None
    mask = weights > .08 * w.sum(axis=1).mean()
    fixed = components(n, u[mask], v[mask])["lcc"]
    core = rows[90]
    residual = float(np.max(abs(w.sum(axis=1) - .85)))
    sparse_connected = bool(core["lcc"] >= .98 and core["degree"] <= 6)
    return rows, {
        "first_mass": first["mass"] if first else None,
        "first_degree": first["degree"] if first else None,
        "fixed_lcc": fixed, "row_error": residual,
        "structure_pass": sparse_connected,
        "joint_pass": bool(sparse_connected and residual <= .0085),
    }, order[:ends[ranks[90]]]


def controls():
    cliques = nx.disjoint_union_all([nx.complete_graph(5) for _ in range(5)])
    ring = cliques.copy()
    for i in range(5):
        ring.add_edge(i * 5, (i * 5 + 5) % 25, weight=.01)
    out = {}
    for key, graph in [("cliques", cliques), ("ring", ring), ("complete", nx.complete_graph(25))]:
        levels, diag, _ = filtration(nx.to_numpy_array(graph))
        out[key] = {**levels[90], **diag}
    assert out["cliques"]["first_mass"] is None
    assert out["ring"]["lcc"] == .2 and np.isclose(out["ring"]["first_mass"], 1.)
    assert out["complete"]["degree"] == 24 and not out["complete"]["structure_pass"]
    return out


def evaluate():
    start = time.perf_counter()
    OUT.mkdir(exist_ok=True, parents=True)
    diagnostics = controls()
    original = pd.read_csv(SOURCE / "exp008g_checkpoints.csv")
    learned = sorted(set(original["mode"]) - set(FIXED))
    results, sensitivity, nulls = [], [], []
    for trial in original.itertuples(index=False):
        mode, n, seed, epoch = trial.mode, trial.N, trial.seed, trial.epoch
        key = dict(mode=mode, N=n, seed=seed, epoch=epoch)
        with np.load(SOURCE / "weights" / f"{mode}_{n}_{seed}.npz") as z:
            w = z["fixed" if mode in FIXED else f"ep{epoch}"]
        levels, diag, top = filtration(w)
        if not np.isclose(diag["fixed_lcc"], trial.lcc_fraction_active):
            raise ValueError(f"Fixed-threshold mismatch {key}")
        sensitivity.extend({**key, "level": k, **row} for k, row in levels.items())
        row = {**key, **levels[90], **diag}
        if mode in FIXED:
            assert diag["joint_pass"]
        else:
            u, v = np.triu_indices(n, 1)
            draws = []
            for rep in range(10):
                rng = np.random.default_rng([809, learned.index(mode), n, seed, epoch, rep])
                # A permutation maps each original weight to its new upper-triangle slot.
                # Whole tie groups make selecting the permuted prefix exact.
                sites = rng.permutation(len(u))[top]
                lcc = components(n, u[sites], v[sites])["lcc"]
                draws.append(lcc)
                nulls.append({**key, "replicate": rep, "lcc": lcc})
            row["shuffle_lcc"] = np.mean(draws)
            row["paired_delta"] = row["lcc"] - row["shuffle_lcc"]
        results.append(row)
    data = pd.DataFrame(results)
    data.to_csv(OUT / "trials.csv", index=False)
    pd.DataFrame(sensitivity).to_csv(OUT / "sensitivity.csv", index=False)
    pd.DataFrame(nulls).to_csv(OUT / "shuffles.csv", index=False)
    summary = []
    for (mode, n), part in data.groupby(["mode", "N"]):
        late = part[part.epoch.isin([80, 120])]
        if set(zip(part.seed, part.epoch)) != {(s, e) for s in range(6) for e in [40, 80, 120]} or len(part) != 18:
            raise ValueError("Missing or repeated checkpoint")
        counts = late.groupby("seed")[["joint_pass", "structure_pass"]].all().sum()
        endpoint = part[part.epoch == 120]
        record = {"mode": mode, "N": n, "joint": int(counts.joint_pass),
                  "structure": int(counts.structure_pass)}
        for field in ("lcc", "mass", "degree", "first_mass", "first_degree", "paired_delta", "fixed_lcc", "row_error"):
            for fn in ("mean", "min", "max"):
                record[f"{field}_{fn}"] = endpoint[field].agg(fn)
        summary.append(record)
    agg = pd.DataFrame(summary)
    agg.to_csv(OUT / "summary_table.csv", index=False)
    assert len(agg) == 24 and len(learned) == 4
    passes = {m: bool((agg[(agg["mode"] == m) & (agg.N != 144)].joint >= 5).all()) for m in learned}
    save_json(OUT / "summary.json", {"experiment": "EXP-008h", "primary_pass": passes,
              "controls": diagnostics, "summary": json_records(agg)})
    save_json(OUT / "provenance.json", collect_provenance({"elapsed": time.perf_counter() - start}))
    print(agg[["mode", "N", "joint", "structure", "lcc_mean", "degree_mean", "first_mass_mean", "paired_delta_mean"]].round(4).to_string(index=False))


def json_records(frame):
    return json.loads(frame.to_json(orient="records", double_precision=15))


if __name__ == "__main__":
    evaluate()
