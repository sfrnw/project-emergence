"""Independent EXP-008m snapshot audit. Prints JSON and never changes primary files."""
import csv
import json
from pathlib import Path

import networkx as nx
import numpy as np
from scipy.optimize import root
from scipy.stats import beta

DATA = Path(__file__).resolve().parents[2] / "results" / "EXP-008m"
EPOCHS = (80, 90, 100, 110, 120)


def check(ok, label):
    if not ok:
        raise ValueError(label)


def compare(x, y, label, tol=1e-10):
    if not np.allclose(x, y, rtol=0, atol=tol):
        raise ValueError(f"{label}: {x} vs {y}")


def by_rank(w, priority, count=None):
    """Direct strict superior counts. No argsort or top-k."""
    i, j = np.nonzero(np.triu(priority, 1))
    a, b = w[i, j], priority[i, j]
    better = (a[:, None] > a) | ((a[:, None] == a) & (b[:, None] > b))
    if count is None:
        def rank(v):
            incident = (i[:, None] == v) | (j[:, None] == v)
            return (better & incident).sum(axis=0)
        keep = (rank(i) < 6) & (rank(j) < 6)
    else:
        keep = better.sum(axis=0) < count
    result = np.zeros_like(w, dtype=bool)
    result[i[keep], j[keep]] = True
    return result | result.T


def transport(c):
    """Joint log dual potentials, gauge b[-1] = 0. Solve by LM continuation."""
    m, n = c.shape
    z = np.zeros(m + n - 1)

    def equations(x):
        lp = x[:m, None] + np.r_[x[m:], 0.0] - c / eps
        rows = np.logaddexp.reduce(lp, axis=1)
        cols = np.logaddexp.reduce(lp, axis=0)
        residual = np.r_[rows + np.log(m), cols + np.log(n)]
        jac = np.eye(m + n, m + n - 1)
        jac[:m, m:] = np.exp(lp[:, :-1] - rows[:, None])
        jac[m:, :m] = np.exp(lp - cols).T
        return residual, jac

    for eps in (0.2, 0.1, 0.05):
        sol = root(equations, z, method="lm", jac=True,
                   options={"ftol": 1e-14, "xtol": 1e-14, "gtol": 1e-14})
        check(sol.success, sol.message)
        z = sol.x
        plan = np.exp(z[:m, None] + np.r_[z[m:], 0.0] - c / eps)
        err = max(abs(plan.sum(axis=1) - 1/m).max(),
                  abs(plan.sum(axis=0) - 1/n).max())
        check(err <= 1e-13, f"Transport margins {err}, epsilon={eps}, cost={c}")
        z *= 2
    return float(np.clip(1 - (plan * c).sum(), -1.5, 1)), float(err)


def curvature(selected, endpoints=None):
    g = nx.from_numpy_array(selected)
    lengths = dict(nx.all_pairs_shortest_path_length(g))
    k = np.zeros(selected.shape)
    worst = 0.
    for i, j in g.edges(endpoints):
        c = np.array([[lengths[x][y] for y in g[j]] for x in g[i]])
        k[i, j], err = transport(c)
        k[j, i] = k[i, j]
        worst = max(worst, err)
    return k, worst


def radius_check():
    """For edge ij the proposal sums need K on incident edges (depth 1).

    Their neighbor sets reach depth 2, two-hop shortcuts reach depth 3, and
    ranking those edges reads lists to depth 4. Histories are held fixed.
    Test an induced ball with actual missing vertices and boundary edges.
    """
    g = nx.circulant_graph(64, [1, 2, 3, 4, 5])
    rng = np.random.default_rng(42)
    a = nx.to_numpy_array(g, nodelist=range(64))
    i, j = np.nonzero(np.triu(a))
    p = np.zeros_like(a)
    p[i, j] = p[j, i] = rng.permutation(len(i)) + 1
    w = np.zeros_like(a)
    w[i, j] = w[j, i] = rng.uniform(.08, .09, len(i))
    mi = np.zeros_like(a)
    mi[i, j] = mi[j, i] = rng.uniform(.001, .01, len(i))
    ball = sorted(nx.multi_source_dijkstra_path_length(g, [0, 1], cutoff=4))
    check(len(ball) < 64 and ball[:2] == [0, 1], "Ineffective radius control")

    def evaluate(vertices):
        ix = np.ix_(vertices, vertices)
        chosen = by_rank(w[ix], p[ix])
        k, _ = curvature(chosen, [0, 1])
        d = (mi[ix] + 1e-6)**1.5 * np.exp(-1.6*k) * a[ix]
        q = 0.85 * d[0, 1] / d[:2].sum(axis=1)
        return 0.65*w[0, 1] + 0.35*min(*q, .2125)

    diff = abs(evaluate(range(64)) - evaluate(ball))
    check(diff <= 1e-10, "Radius-four discrepancy")
    return {"vertices": len(ball), "absolute_error": float(diff)}


def run():
    compare(transport(np.array([[1]]))[0], 0, "K2")
    compare(transport(np.array([[1, 1], [1, 0]]))[0],
            .5 / (1 + np.exp(-10)), "K3", 1e-8)
    radius = radius_check()
    with (DATA / "decisions.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    table = {(r["arm"], int(r["seed"])): r for r in rows}
    check(len(rows) == len(table) == 18, "Missing or duplicate decision")
    summary = json.loads((DATA / "summary.json").read_text(encoding="utf-8"))
    controls = summary["controls"]
    compare(controls["triangle"], .5 / (1 + np.exp(-10)), "K3 archive", 1e-8)
    check(controls["global_counts"] == [55, 11], "Global perturbation")
    check(len(controls["reversal_errors"]) == 8 and
          all(0 <= x <= 1e-10 for x in controls["reversal_errors"]), "Reversal")
    check(0 < summary["elapsed_seconds"] <= 480, "Primary time budget")
    check(sum(f.stat().st_size for f in DATA.rglob("*") if f.is_file()) < 15_000_000,
          "Primary storage budget")
    flat = {a: [] for a in "LGM"}
    joint = dict.fromkeys("LGM", 0)
    max_k = max_margin = 0.
    streams = [int(np.random.SeedSequence([824, 64, s, slot]).generate_state(1)[0])
               for s in range(6) for slot in range(122)]
    check(len(set(streams)) == len(streams), "Seed collision")
    for s in range(6):
        g = nx.random_regular_graph(10, 64, seed=streams[122*s])
        support = nx.to_numpy_array(g, nodelist=range(64), dtype=bool)
        i, j = np.nonzero(np.triu(support))
        rng = np.random.default_rng(streams[122*s+121])
        priority = np.zeros((64, 64), dtype=int)
        priority[i, j] = priority[j, i] = rng.permutation(len(i)) + 1
        initial = np.zeros_like(priority, dtype=float)
        initial[i, j] = initial[j, i] = rng.uniform(.08, .09, len(i))
        for arm in "LGM":
            label = f"{arm}_{s}"
            row = table[arm, s]
            with np.load(DATA / (label + ".npz")) as f:
                w, selected, p, counts, k = (f[key] for key in
                                              ("W", "selected", "priority", "counts", "K"))
            check(w.shape == selected.shape == (5, 64, 64) and
                  selected.dtype == bool and counts.shape == (121,) and
                  k.shape == (64, 64), label)
            check(np.array_equal(p, priority), label + " priorities")
            check(np.array_equal(w, w.transpose(0, 2, 1)) and
                  np.all(np.isfinite(w)) and np.all(w[:, ~support] == 0) and
                  np.all(w[:, support] > 0), label + " weights")
            if arm == "L":
                local_counts = counts
                check(np.all((counts > 0) & (counts <= 192)) and
                      counts[0] == by_rank(initial, p).sum() // 2, label + " counts")
            elif arm == "M":
                check(np.array_equal(counts, local_counts), label + " density")
            else:
                check(np.all(counts == 192), label + " global budget")
            for t, wt, chosen in zip(EPOCHS, w, selected):
                check(wt.sum(axis=1).max() <= .85 + .05*.65**t + 1e-12, label)
                expected = by_rank(wt, p, None if arm == "L" else counts[t])
                check(np.array_equal(chosen, expected) and chosen.sum() == 2*counts[t],
                      f"{label} selection t={t}")
            replay, err = curvature(selected[-1])
            compare(k, replay, label + " K", 1e-8)
            max_k = max(max_k, float(abs(k - replay).max()))
            max_margin = max(max_margin, err)
            persistent = selected.all(axis=0)
            components = nx.connected_components(nx.from_numpy_array(persistent))
            lcc = max(map(len, components)) / 64
            retained = persistent.sum() / selected[-1].sum()
            vals = replay[np.triu(selected[-1])]
            f = float((abs(vals) <= .15).mean())
            sd = float(vals.std())
            budgets = w[-1].sum(axis=1)
            for name, value in dict(lcc=lcc, retained=retained, flat=f, sd=sd,
                                    mean_budget=budgets.mean(), min_budget=budgets.min()).items():
                compare(float(row[name]), value, label + " " + name, 1e-8)
            passed = lcc >= .9 and retained >= .5 and f >= .45 and sd <= .35
            check(row["joint"].lower() in (str(int(passed)), str(passed).lower()), label)
            joint[arm] += int(passed)
            flat[arm].append(f)
    check(joint == summary["joint_counts"], "Joint counts")
    for arm, hits in joint.items():
        bounds = [beta.ppf(.025, hits, 7-hits) if hits else 0,
                  beta.ppf(.975, hits+1, 6-hits) if hits < 6 else 1]
        compare(bounds, summary["joint_ci"][arm], "CI " + arm)
    for arm in "GM":
        delta = np.subtract(flat["L"], flat[arm])
        paired = summary["paired"][arm]
        compare(delta, paired["values"], "Differences " + arm)
        compare([delta.mean(), delta.std(ddof=1)], [paired["mean"], paired["sd"]], arm)
    margin = int((np.subtract(flat["L"], flat["M"]) >= .05).sum())
    met = joint["L"] >= 5 and margin >= 5
    check(margin == summary["margin_count"] and met == summary["numerical_thresholds_met"],
          "Threshold decision")
    return dict(snapshots=90, final_graphs=18, max_k_error=max_k,
                max_margin_error=max_margin, radius_four=radius, joint_counts=joint,
                margin_count=margin, numerical_thresholds_met=met)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
