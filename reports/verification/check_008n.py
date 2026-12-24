"""Audit EXP-008n with independent random-stream, MI, selection and update replay."""
import csv
import json
from itertools import combinations
from pathlib import Path

import numpy as np
from numba import njit
from scipy.sparse.csgraph import connected_components
from scipy.special import xlogy
from scipy.stats import beta

from check_008m import by_rank, check, compare, curvature

DATA = Path(__file__).resolve().parents[2] / "results" / "EXP-008n"


@njit
def sweeps(spins, sites, logits, neighbors, weights):
    states = np.empty((len(sites), 64), np.uint8)
    for t in range(len(sites)):
        for u in range(64):
            i = sites[t, u]
            h = 0.
            for j in neighbors[i]:
                h += weights[i, j] * spins[j]
            spins[i] = 1 if 2*h > logits[t, u] else -1
        states[t] = spins > 0
    return states


def reconstruct(w, seed):
    """Unpack the sampler's MT19937 words, then compare log odds at each site."""
    rng = np.random.RandomState(seed)
    spins = np.where(rng.random_sample(64) < .5, 1, -1)
    raw = rng.randint(2**32, size=(7050, 64, 3), dtype=np.uint32)
    sites = raw[:, :, 0] & 63
    uniforms = ((raw[:, :, 1] >> 5) * 2.**26 + (raw[:, :, 2] >> 6)) * 2.**-53
    with np.errstate(divide="ignore"):
        logits = np.log(uniforms) - np.log1p(-uniforms)
    neighbors = np.nonzero(w)[1].reshape(64, 10)
    return sweeps(spins, sites, logits, neighbors, w)[50::2]


def mutual_information(states):
    """KL of a binary joint distribution against its product of marginals."""
    x = states.astype(float)
    p = x.mean(axis=0)
    q = x.T @ x / len(x)
    out = np.zeros_like(q)
    for joint, a, b in ((q, p, p), (p[:, None]-q, p, 1-p),
                        (p-q, 1-p, p), (1-p-p[:, None]+q, 1-p, 1-p)):
        joint = np.maximum(0, joint)
        out += xlogy(joint, joint) - xlogy(joint, np.outer(a, b))
    return out / np.log(2)


def step(w, mi, k):
    i, j = np.nonzero(np.triu(w))
    drive = (mi[i, j] + 1e-6)**1.5 * np.exp(-1.6*k[i, j])
    total = np.bincount(np.r_[i, j], np.tile(drive, 2), minlength=64)
    bound = .85 * drive / np.maximum(total[i], total[j])
    out = .65*w
    out[i, j] += .35 * np.minimum(bound, .2125)
    out[j, i] = out[i, j]
    return out


def edge_sets(masks):
    sets = [set(np.flatnonzero(np.triu(a, 1))) for a in masks]
    check(all(sets), "Empty mask")
    return sets


def disagreement(masks):
    return float(np.mean([len(a ^ b)/len(a | b)
                          for a, b in combinations(edge_sets(masks), 2)]))


def validate_weights(w, p):
    check(np.array_equal(w, w.T) and np.all(w[p == 0] == 0)
          and np.all(w[p > 0] > 0) and w.sum(axis=1).max() <= .85 + 1e-12,
          "Invalid weights")


def run():
    with (DATA / "decisions.csv").open(encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    table = {(r["arm"], int(r["seed"])): r for r in rows}
    check(len(rows) == len(table) == 12, "Invalid run keys")
    summary = json.loads((DATA / "summary.json").read_text(encoding="utf-8"))
    check(0 < summary["elapsed_seconds"] <= 360, "Time budget")
    check(sum(f.stat().st_size for f in DATA.rglob("*") if f.is_file()) < 20_000_000,
          "Storage budget")
    seeds = {(s, slot): int(np.random.SeedSequence([825, 64, s, slot]).generate_state(1)[0])
             for s in range(6) for slot in range(1, 49)}
    check(len(set(seeds.values())) == 288, "Seed collision")
    a, b = np.eye(4, k=1), np.eye(4, k=2)
    check(disagreement([a, a]) == 0 and disagreement([a, b]) == 1, "Jaccard controls")
    max_k = max_margin = max_mi = max_w = 0.
    metrics = {}
    hits = {"short": 0, "long": 0}
    for s in range(6):
        with np.load(DATA.parent / "EXP-008m" / f"L_{s}.npz") as source:
            w, p = source["W"][0], source["priority"]
        k0, error = curvature(by_rank(w, p))
        max_margin = max(max_margin, error)
        static = [by_rank(step(w, np.full_like(w, .01), k0), p) for _ in range(8)]
        check(disagreement(static) == 0, "Constant-MI control")
        # At W80 a single 3500-sample sequence must explain both MI arrays.
        draws = [reconstruct(w, seeds[s, slot]) for slot in (*range(41, 49), 1)]
        for arm, length in (("short", 350), ("long", 3500)):
            label = f"{arm}_{s}"
            row = table[arm, s]
            with np.load(DATA / (label + ".npz")) as f:
                weights, masks, probes, mi, w81, k80, k = (
                    f[key] for key in ("W", "selected", "probes", "MI", "W81", "K80", "K"))
                check(np.array_equal(f["priority"], p) and np.array_equal(weights[0], w),
                      label + " start")
            check(weights.shape == masks.shape == (5, 64, 64) and
                  probes.shape == (8, 64, 64) and mi.shape == (9, 64, 64)
                  and masks.dtype == probes.dtype == bool, label + " shape")
            for x, mask in zip(weights, masks):
                validate_weights(x, p)
                check(np.array_equal(by_rank(x, p), mask), label + " snapshot ranks")
            validate_weights(w81, p)
            final, error = curvature(masks[-1])
            max_margin = max(max_margin, error)
            for old, new in ((k80, k0), (k, final)):
                compare(old, new, label + " K", 1e-8)
                max_k = max(max_k, float(abs(old-new).max()))
            for index, states in enumerate(draws):
                replay = mutual_information(states[:length])
                diff = abs(replay-mi[index])[p > 0].max()
                check(diff <= 1e-12, f"{label} MI {index}: {diff}")
                max_mi = max(max_mi, float(diff))
                proposal = step(w, replay, k0)
                validate_weights(proposal, p)
                if index < 8:
                    check(np.array_equal(by_rank(proposal, p), probes[index]), label + " probe")
                else:
                    compare(w81, proposal, label + " W81")
                    max_w = max(max_w, float(abs(w81-proposal).max()))
            edge_history = edge_sets(masks)
            common = set.intersection(*edge_history)
            adjacency = np.zeros((64, 64), bool)
            adjacency.flat[list(common)] = True
            labels = connected_components(adjacency, directed=False)[1]
            retained = len(common) / len(edge_history[-1])
            lcc = np.bincount(labels).max() / 64
            vals = final.flat[list(edge_history[-1])]
            flat, sd = np.mean(abs(vals) <= .15), vals.std()
            score = dict(disagreement=disagreement(probes), retained=retained,
                         lcc=lcc, flat=flat, sd=sd)
            for name, value in score.items():
                compare(float(row[name]), value, label + " " + name, 1e-8)
            metrics[arm, s] = score
            passed = bool(lcc >= .9 and retained >= .5 and flat >= .45 and sd <= .35)
            check(row["joint"].lower() in (str(int(passed)), str(passed).lower()), label)
            hits[arm] += int(passed)
    successes = []
    for s in range(6):
        x, y = metrics["short", s], metrics["long", s]
        successes.append(x["disagreement"] > 0 and y["disagreement"] <= x["disagreement"]/2
                         and y["retained"]-x["retained"] >= .15)
    counts = dict(H049a_count=sum(successes), H049b_count=hits["long"])
    check(summary["short_joint"] == hits["short"], "Short reference")
    intervals = {}
    for name, n in counts.items():
        check(summary[name] == n, name)
        intervals[name] = [float(beta.ppf(.025, n, 7-n)) if n else 0,
                           float(beta.ppf(.975, n+1, 6-n)) if n < 6 else 1]
        compare(intervals[name], summary[name.replace("_count", "_ci")], name)
        check(summary[name.replace("_count", "_pass")] == (n >= 5), name)
    changes = {}
    for name in ("disagreement", "retained", "lcc", "flat"):
        delta = [float(metrics["long", s][name]-metrics["short", s][name]) for s in range(6)]
        changes[name] = dict(values=delta, mean=float(np.mean(delta)), sd=float(np.std(delta, ddof=1)))
        for key, value in changes[name].items():
            compare(value, summary["changes"][name][key], name + " " + key)
    return dict(**counts, short_joint=hits["short"], exact_intervals=intervals,
                paired_changes=changes, snapshots=60, probe_masks=96, first_updates=12,
                max_mi_error=max_mi, max_w81_error=max_w, max_k_error=max_k,
                max_marginal_error=max_margin)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
