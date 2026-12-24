"""EXP-008t replay from raw histories. MI by KL, additive mixing, explicit integer-free ranks."""
import csv
import json

import numpy as np
from scipy.stats import beta

from check_008n import by_rank, mutual_information, step, validate_weights
from check_008q import ROOT, check, compare

DATA = ROOT / "EXP-008t"
GRID = [0, 1e-6, 3e-6, 1e-5, 3e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, .1, .3, .5, .75, 1]


def truth(text):
    check(text in ("True", "False"), text)
    return text == "True"


def cut_gap(w, p):
    """Smallest directed gap between a kept and a dropped neighbor, over explicit pairs."""
    best = np.inf
    for u in range(64):
        v = np.flatnonzero(p[u])
        kept = sorted(v, key=lambda j: (w[u, j], p[u, j]))[-6:]
        rest = [j for j in v if j not in kept]
        best = min(best, min(w[u, i]-w[u, j] for i in kept for j in rest))
    return float(best)


def first_loss_and_returns(ok):
    loss, back = None, []
    for t in range(1, 16):
        if ok[t-1] and not ok[t] and loss is None:
            loss = GRID[t]
        if ok[t] and not ok[t-1]:
            back.append(GRID[t])
    return dict(first_loss=loss, returns=back)


def run():
    with np.load(ROOT/"EXP-008s/data.npz") as f:
        w1, p, hist, mi, end, end_mask = [f[s] for s in ("W1", "priority", "histories", "MI", "W2", "selected")]
    with np.load(ROOT/"EXP-008q/graphs.npz") as f:
        graphs, k = f["selected"], f["K"]
    with np.load(ROOT/"EXP-008n/long_4.npz") as f:
        frozen = f["MI"][8]
    with np.load(DATA/"data.npz") as f:
        selected, focal, whole, grid = [f[s] for s in ("selected", "focal", "whole", "grid")]
    check(grid.tolist() == [float(x) for x in GRID], "grid")
    check(selected.shape == (32, 2, 2, 16, 64, 64) and focal.shape == whole.shape == (32, 2, 16), "shape")
    check(sum(f.stat().st_size for f in DATA.rglob("*") if f.is_file()) < 32_000_000, "storage")
    rows = list(csv.DictReader((DATA/"decisions.csv").open()))
    table = {(int(r["seed"]), r["arm"], r["length"], float(r["fraction"])): r for r in rows}
    check(len(rows) == len(table) == 2048, "coverage")
    summary = json.loads((DATA/"summary.json").read_text())
    check(0 < summary["elapsed_seconds"] <= 180, "time")
    own = np.zeros((2, 32, 2, 16), bool)
    full = np.zeros_like(own)
    mi_err = w_err = 0.
    min_gap, changed, both_forms = np.inf, [], 0
    for s in range(32):
        for a, arm in enumerate(("pulse", "sham")):
            for l, length in enumerate(("short", "long")):
                fresh = mutual_information(hist[s, a, :(350, 3500)[l]])
                compare(fresh, mi[s, a, l], (s, arm, length), 1e-10)
                mi_err = max(mi_err, float(abs(fresh-mi[s, a, l]).max()))
                for t, x in enumerate(GRID):
                    label = s, arm, length, float(x)
                    row = table[label]
                    w2 = step(w1[a], frozen + x*(fresh-frozen), k[1-a])
                    validate_weights(w2, p)
                    # Second evaluation from archived binary MI resolves rounding, never overrides silently.
                    alt = step(w1[a], (1-x)*frozen + x*mi[s, a, l], k[1-a])
                    w_err = max(w_err, float(abs(w2-alt).max()))
                    compare(w2, alt, label, 1e-10)
                    mask, mask_alt = by_rank(w2, p), by_rank(alt, p)
                    if not np.array_equal(mask, mask_alt):
                        changed.append(label)
                    both_forms += 1
                    np.testing.assert_array_equal(mask_alt, selected[s, a, l, t])
                    if x == 0:
                        np.testing.assert_array_equal(mask, graphs[1-a])
                    if x == 1:
                        np.testing.assert_array_equal(mask, end_mask[s, a, l])
                        compare(w2, end[s, a, l], label, 1e-10)
                    gap = cut_gap(alt, p)
                    min_gap = min(min_gap, gap)
                    check(abs(gap-float(row["gap"])) <= 1e-12, (label, "gap"))
                    old, new = bool(mask_alt[14, 47]), bool(mask_alt[41, 47])
                    diff = int(np.triu(mask_alt != graphs[1-a]).sum())
                    own[a, s, l, t] = (new and not old) if arm == "pulse" else (old and not new)
                    full[a, s, l, t] = diff == 0
                    for key, val in dict(old=old, new=new, both=old and new, neither=not old and not new,
                                         whole=diff == 0).items():
                        check(truth(row[key]) == val, (label, key))
                    check(int(row["difference"]) == diff, (label, "difference"))
    f2, w2 = own.all(axis=0), full.all(axis=0)
    np.testing.assert_array_equal(f2, focal)
    np.testing.assert_array_equal(w2, whole)
    np.testing.assert_array_equal(f2.sum(axis=0), summary["focal"])
    np.testing.assert_array_equal(w2.sum(axis=0), summary["whole"])
    check(len(summary["events"]) == 64, "events")
    recoveries = dict(focal=0, whole=0)
    for r in summary["events"]:
        l = ("short", "long").index(r["length"])
        for name, data in (("focal", f2), ("whole", w2)):
            mine = first_loss_and_returns(data[r["seed"], l])
            check(mine == r[name], (r["seed"], r["length"], name))
            recoveries[name] += bool(mine["returns"])
    at = GRID.index(1e-2)
    n = int(f2[:, 1, at].sum())
    ci = [float(beta.ppf(.025, n, 33-n)) if n else 0., float(beta.ppf(.975, n+1, 32-n)) if n < 32 else 1.]
    compare(ci, summary["ci"], "ci", 1e-9)
    d = f2[:, 0, at].astype(float)-f2[:, 1, at]
    compare([d.mean(), d.std(ddof=1)], [summary["difference_mean"], summary["difference_sd"]], "paired", 1e-12)
    check(n == summary["long_primary"] and (n <= 8) == summary["H055b_numerical"], "decision")
    return dict(conditions=both_forms, max_mi_error=mi_err, max_weight_error=w_err, minimum_gap=min_gap,
                rank_changes=[list(x) for x in changed], recoveries=recoveries,
                focal=f2.sum(axis=0).tolist(), whole=w2.sum(axis=0).tolist(),
                long_primary=n, ci=ci, H055a=not changed, H055b=bool(n <= 8))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
