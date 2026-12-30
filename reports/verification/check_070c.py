"""Independent EXP-070c archive audit against specification dadf6ef.

Run with Python and NumPy. No experiment imports. Local trajectories are sampled
at round boundaries. The counters can be bounded there, not reproduced from
snapshots alone. Seed-zero dynamical replays are a separate check.
"""

import itertools
import json
import math
import random
from pathlib import Path

import numpy as np


DATA = Path(__file__).resolve().parents[2] / "results" / "EXP-070c"
# Fixed integer thousandths for the log-ratio comparison.
LADDERS = {
    36: (1000, 650, 420, 270, 175, 115, 72),
    48: (1000, 700, 480, 330, 220, 148, 98, 66),
}
ARMS = ("alt", "fix", "off")


def check(ok, *where):
    if not ok:
        raise ValueError(where)


def connected(a):
    """Simultaneous reachability from vertex zero in one or more graphs."""
    seen = np.zeros(a.shape[:-1], np.uint8)
    seen[..., 0] = 1
    for _ in range(a.shape[-1] - 1):
        more = seen | ((seen[..., None, :] @ a)[..., 0, :] != 0)
        if np.array_equal(more, seen):
            break
        seen = more
    return bool(seen.all())


def start(n, j):
    # Rebuild the undirected ER edge trials without networkx.
    rng = np.random.default_rng([70072, 153, 1, n, j])
    while True:
        coin = random.Random(int(rng.integers(1, 2**31 - 1))).random
        a = np.zeros((n, n), dtype=np.uint8)
        for u, v in itertools.combinations(range(n), 2):
            a[u, v] = a[v, u] = coin() < 4.5 / (n - 1)
        if connected(a):
            return a, 2 * rng.integers(2, size=n) - 1


def metrics(data, n, j):
    a0, s0 = start(n, j)
    check(np.array_equal(a0, data["A0"]) and np.array_equal(s0, data["S0"]), "initial pair")
    a = np.unpackbits(data["graphs"], axis=-1).reshape(75, len(LADDERS[n]), n, n)
    check(not a.diagonal(axis1=-2, axis2=-1).any(), "self loop")
    check(np.array_equal(a, a.swapaxes(-2, -1)) and connected(a), "asymmetry or disconnection")
    s = data["spins"].astype(np.int64)
    check(np.isin(s, [-1, 1]).all(), "spin")
    d = a.sum(axis=-1, dtype=np.int64)
    m = 2 * (s > 0).sum(axis=-1) - n
    w = 2 * ((d - 4) ** 2).sum(axis=-1)
    f = (a & (s[..., None] == s[..., None, :])).sum(axis=(-2, -1), dtype=np.int64) // 2
    for name, rebuilt in zip(("M", "W", "F"), (m, w, f)):
        check(np.array_equal(data[name], rebuilt), name)
    # Compute H directly from upper-triangle spin products and wedge counts.
    u, v = np.triu_indices(n, k=1)
    energy = 28 * (a[..., u, v] * s[..., u] * s[..., v]).sum(axis=-1)
    energy += 2 * (d * (d - 1)).sum(axis=-1)
    check(np.array_equal(energy + 32 * n, w + 56 * f), "energy identity")
    return a, m, f, energy


def qualify(m, f):
    return (m == 0) & (f == 0)


def trace(order, ladder, r, energies, uniforms):
    """Report source indices after each half round and the applied decisions."""
    src = list(range(len(ladder)))
    first = 0 if order == "fix" else r % 2
    decisions = [False] * len(uniforms)
    boundaries = []
    for parity in (first, 1 - first):
        for k in range(parity, len(ladder) - 1, 2):
            diff = int(energies[src[k]]) - int(energies[src[k + 1]])
            ratio = diff * (ladder[k] - ladder[k + 1]) / (650 if r < 70 else 550)
            u = uniforms[k]
            take = u == 0 or math.log(u) < ratio
            if order != "off" and take:
                decisions[k] = True
                src[k:k+2] = reversed(src[k:k+2])
        boundaries.append(src.copy())
    return boundaries, decisions


def cold_events(src, good):
    # There is only one attempt at the cold link each round.
    arrived = src[0] != 0 and bool(good[src[0]])
    return int(arrived), int(arrived and not good[0])


def trips_from_history(history):
    # Consecutive visits to the same endpoint count only once.
    endpoints = [slot for slot, _ in itertools.groupby(history)]
    return max(0, endpoints.count(0) - 1)


def audit(data, n, j, arm):
    ladder = LADDERS[n]
    slots = len(ladder)
    grid = (75, slots)
    for name in ("M", "W", "F", "ids", "proposals", "accepted", "seeds"):
        check(data[name].shape == grid and data[name].dtype.kind in "iu", name)
    check(data["graphs"].shape == grid + (n * n // 8,) and data["graphs"].dtype == np.uint8, "graphs")
    check(data["spins"].shape == grid + (n,) and data["spins"].dtype == np.int8, "spins")
    for name in ("uniforms", "swaps"):
        check(data[name].shape == (75, slots - 1), name)
    check(np.isin(data["swaps"], [0, 1]).all(), "binary swaps")
    graphs, m, f, energy = metrics(data, n, j)
    good = qualify(m, f)
    main, deep, picks = {36: (95, 220, 48), 48: (100, 300, 64)}[n]
    limits = np.array([main] * 65 + [deep] * 10)[:, None]
    prop, acc = data["proposals"], data["accepted"]
    check(((0 <= acc) & (acc <= prop) & (prop <= limits)).all(), "local counts")
    rng = np.random.default_rng([70072, 153, 2, n, j])
    labels = list(range(slots))
    visits = [[] for _ in labels]
    visits[0].append(0)
    previous = np.broadcast_to(data["A0"], graphs[0].shape)
    arrivals = repairs = 0
    for r in range(75):
        check(np.array_equal(data["ids"][r], labels), "walker", r)
        # One accepted move toggles one edge or rewires two edges.
        changed = (graphs[r] != previous).sum(axis=(-1, -2)) // 2
        degree_change = abs(graphs[r].sum(-1, dtype=int) - previous.sum(-1, dtype=int)).sum(-1)
        check((changed + 3 * (degree_change // 2) <= 4 * acc[r].astype(int)).all(), "edge edits", r)
        seeds = rng.integers(1, 2**62, size=slots, dtype=np.uint64)
        check(np.array_equal(seeds, data["seeds"][r]), "slot seeds", r)
        uniforms = rng.random(slots - 1)
        check(np.array_equal(uniforms, data["uniforms"][r]), "edge uniforms", r)
        boundaries, decisions = trace(arm, ladder, r, energy[r], uniforms)
        check(np.array_equal(decisions, data["swaps"][r]), "swap", r)
        for src in boundaries:
            for endpoint in (0, slots - 1):
                visits[labels[src[endpoint]]].append(endpoint)
        entry, repair = cold_events(src, good[r])
        arrivals += entry
        repairs += repair
        labels = [labels[i] for i in src]
        previous = graphs[r, src]
    trips = sum(map(trips_from_history, visits))
    row = dict(n=n, seed=j, arm=arm, final_M=int(m[-1, src[0]]), final_F=int(f[-1, src[0]]),
               trips=trips, arrivals=arrivals, repairs=repairs)
    attempts = int(limits.sum()) * slots
    counts = dict(snapshots=75 * slots, exchanges=75 * (slots - 1), graph_attempts=attempts,
                  spin_picks=attempts * picks, valid=int(prop.sum()), accepted=int(acc.sum()),
                  swaps=int(data["swaps"].sum()))
    return row, counts


def tail(w, count, p=0.5):
    return sum(math.comb(count, k) * p**k * (1 - p)**(count - k) for k in range(w, count + 1))


def interval(hits, count):
    """Clopper-Pearson by direct inversion, including the empty sample."""
    def lower(h):
        if not h:
            return 0.0
        lo, hi = 0.0, 1.0
        while hi - lo > 1e-15:
            mid = (lo + hi) / 2
            if tail(h, count, mid) < 0.025:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    return [lower(hits), 1 - lower(count - hits)]


def stats(differences):
    w = sum(x > 0 for x in differences)
    losses = sum(x < 0 for x in differences)
    return dict(wins=w, losses=losses, ties=differences.count(0), p=tail(w, w + losses),
                win_ci=interval(w, w + losses))


def decisions(groups):
    def success(run):
        return int(qualify(run["final_M"], run["final_F"]))

    return dict(H105a=stats([g["fix"]["trips"] - g["alt"]["trips"] for g in groups]),
                H105b=stats([success(g["alt"]) - success(g["off"]) for g in groups]))


def gates(sizes):
    return {h: sizes["pooled"][h]["p"] <= 0.025 and
            all(sizes[str(n)][h]["wins"] > sizes[str(n)][h]["losses"] for n in LADDERS)
            for h in ("H105a", "H105b")}


def check_common_paths(a, b):
    # Walker states must agree if their entire histories of assigned slots agree.
    positions = np.argsort(a["ids"], axis=1)
    same_walker = np.logical_and.accumulate(positions == np.argsort(b["ids"], axis=1), axis=0)
    same_slot = np.take_along_axis(same_walker, a["ids"], axis=1)
    for key in ("graphs", "spins", "proposals", "accepted"):
        check(np.array_equal(a[key][same_slot], b[key][same_slot]), "common paths", key)
    return int(same_slot.sum())


def controls():
    for ladder in LADDERS.values():
        k = len(ladder)
        for arm in ARMS:
            labels = list(range(k))
            visits = [[0]] + [[] for _ in range(k - 1)]
            for r in range(k):
                boundaries, swaps = trace(arm, ladder, r, [0] * k, [0.5] * (k - 1))
                check(sum(swaps) == (0 if arm == "off" else k - 1), "neutral edges")
                for src in boundaries:
                    visits[labels[src[0]]].append(0)
                    visits[labels[src[-1]]].append(k - 1)
                labels = [labels[i] for i in src]
                if arm == "alt" and r % 2 == 1:
                    check(labels == list(range(k)), "alternating cancellation")
            check(sum(map(trips_from_history, visits)) == int(arm == "fix"), "all-accept trips")
        # A zero log ratio on all but the first edge, where the proposed increase is prohibitive.
        boundaries, swaps = trace("fix", ladder, 0, [0] + [100] * (k - 1), [0.5] * (k - 1))
        check(not swaps[0] and all(swaps[1:]) and boundaries[-1][0] == 0, "failed exchange")
    check(trips_from_history([7, 0, 0, 7, 0, 7, 7, 0]) == 2, "trip boundaries")
    good = qualify(np.array([2, 0, 0, -2]), np.array([0, 0, 3, 1]))
    check(good.tolist() == [False, True, False, False], "endpoint truth cases")
    check(cold_events([1, 0], good) == (1, 1), "repair")
    check(cold_events([1, 0], [True, True]) == (1, 0), "repeated success")
    check(cold_events([0, 1], [True, True]) == (0, 0), "no exchange")
    check(stats([0] * 16)["p"] == 1 and interval(0, 0) == [0, 1], "all ties")
    for w in (5, 6):
        cases = {"36": {"H105a": stats([1] * 3), "H105b": stats([0] * 3)},
                 "48": {"H105a": stats([1] * (w - 3)), "H105b": stats([1] * w)},
                 "pooled": {"H105a": stats([1] * w), "H105b": stats([1] * w + [0] * 3)}}
        check(gates(cases) == {"H105a": w == 6, "H105b": False}, "sign threshold and both sizes")


def compare(actual, expected):
    for k, v in expected.items():
        if k == "p":
            check(math.isclose(v, actual[k], abs_tol=1e-15, rel_tol=0), k, actual[k], v)
        elif isinstance(v, list):
            check(len(actual[k]) == 2 and np.allclose(v, actual[k], atol=2e-12, rtol=0), k, actual[k], v)
        else:
            check(type(actual[k]) is type(v) and actual[k] == v, k, actual[k], v)


def main():
    summary = json.loads((DATA / "summary.json").read_text(encoding="utf-8"))
    rows = {(r["n"], r["seed"], r["arm"]): r for r in summary["runs"]}
    check(len(rows) == len(summary["runs"]) == len(list(DATA.glob("*.npz"))) == 48, "archive size")
    all_groups, sizes, counters = [], {}, {arm: {} for arm in ARMS}
    common = {}
    for n in LADDERS:
        groups = []
        for j in range(8):
            group, raw = {}, {}
            for arm in ARMS:
                file = DATA / f"{n}_{j}_{arm}.npz"
                try:
                    with np.load(file, allow_pickle=False) as archive:
                        raw[arm] = dict(archive)
                    row, counts = audit(raw[arm], n, j, arm)
                    compare(rows[n, j, arm], row)
                    if arm == "off":
                        check(row["trips"] == row["arrivals"] == row["repairs"] == 0, "disabled")
                    counts.update(trips=row["trips"], arrivals=row["arrivals"], repairs=row["repairs"],
                                  runs_with_repair=int(row["repairs"] > 0),
                                  balanced=int(row["final_M"] == 0),
                                  joint=int(qualify(row["final_M"], row["final_F"])))
                    for key, value in counts.items():
                        counters[arm][key] = counters[arm].get(key, 0) + value
                    group[arm] = row
                except Exception as exc:
                    raise ValueError(file.name) from exc
            for a, b in itertools.combinations(ARMS, 2):
                key = a + "-" + b
                common[key] = common.get(key, 0) + check_common_paths(raw[a], raw[b])
            groups.append(group)
        all_groups.extend(groups)
        sizes[str(n)] = decisions(groups)
    sizes["pooled"] = decisions(all_groups)
    for key, values in sizes.items():
        for h in values:
            compare(summary["sizes"][key][h], values[h])
    verdict = gates(sizes)
    compare(summary, verdict)
    print(json.dumps(dict(gates=verdict, sizes=sizes, counts=counters, shared_snapshots=common), indent=2))


if __name__ == "__main__":
    controls()
    main()
