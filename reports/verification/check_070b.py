"""Independent EXP-070b archive audit against specification 246cc91.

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


DATA = Path(__file__).resolve().parents[2] / "results" / "EXP-070b"
# Fixed integer thousandths for the log-ratio comparison.
LADDERS = {
    36: (1000, 650, 420, 270, 175, 115, 72),
    48: (1000, 700, 480, 330, 220, 148, 98, 66),
}
ARMS = ("on", "off")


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
    rng = np.random.default_rng([70071, 151, 1, n, j])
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
    return a, m, energy, (m == 0) & (w <= 8) & (f == 0)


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
    graphs, m, energy, good = metrics(data, n, j)
    main, deep, picks = {36: (95, 220, 48), 48: (100, 300, 64)}[n]
    limits = np.array([main] * 65 + [deep] * 10)[:, None]
    prop, acc = data["proposals"], data["accepted"]
    check(((0 <= acc) & (acc <= prop) & (prop <= limits)).all(), "local counts")
    rng = np.random.default_rng([70071, 151, 2, n, j])
    labels = list(range(slots))
    visits = [[] for _ in labels]
    visits[0].append(0)
    previous = np.broadcast_to(data["A0"], graphs[0].shape)
    delivered = False
    for r in range(75):
        check(np.array_equal(data["ids"][r], labels), "walker", r)
        # One accepted move toggles one edge or rewires two edges.
        changed = (graphs[r] != previous).sum(axis=(-1, -2)) // 2
        degree_change = abs(graphs[r].sum(-1, dtype=int) - previous.sum(-1, dtype=int)).sum(-1)
        check((changed + 3 * (degree_change // 2) <= 4 * acc[r].astype(int)).all(), "edge edits", r)
        seeds = rng.integers(1, 2**62, size=slots, dtype=np.uint64)
        check(np.array_equal(seeds, data["seeds"][r]), "slot seeds", r)
        src = list(range(slots))
        for parity in (r % 2, 1 - r % 2):
            for k in range(parity, slots - 1, 2):
                u = rng.random()
                check(u == data["uniforms"][r, k], "uniform", r, k)
                diff = int(energy[r, src[k]]) - int(energy[r, src[k + 1]])
                ratio = diff * (ladder[k] - ladder[k + 1]) / (650 if r < 70 else 550)
                swap = arm == "on" and (u == 0 or math.log(u) < ratio)
                check(swap == data["swaps"][r, k], "swap", r, k)
                if swap:
                    src[k:k+2] = reversed(src[k:k+2])
            for endpoint in (0, slots - 1):
                history = visits[labels[src[endpoint]]]
                if not history or endpoint != history[-1]:
                    history.append(endpoint)
        # The zero link is attempted once. An arriving state was supplied
        # this very round, since swaps preserve its qualification.
        delivered |= src[0] != 0 and bool(good[r, src[0]])
        labels = [labels[i] for i in src]
        previous = graphs[r, src]
    trips = sum(max(0, history.count(0) - 1) for history in visits)
    row = dict(n=n, seed=j, arm=arm, final_M=int(m[-1, src[0]]),
               supply=bool(good[:, 1:].any()), delivery=delivered, trips=trips)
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


def decisions(pairs):
    signs = [int(a["final_M"] == 0) - int(b["final_M"] == 0) for a, b in pairs]
    w, l = signs.count(1), signs.count(-1)
    values = dict(wins=w, losses=l, ties=signs.count(0), p=tail(w, w + l), win_ci=interval(w, w + l))
    for key in ("supply", "delivery"):
        values[key] = sum(a[key] for a, _ in pairs)
        values[key + "_ci"] = interval(values[key], len(pairs))
    return values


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
    check(len(rows) == len(summary["runs"]) == len(list(DATA.glob("*.npz"))) == 32, "archive size")
    all_pairs, sizes, counters = [], {}, {arm: {} for arm in ARMS}
    for n in LADDERS:
        pairs = []
        for j in range(8):
            pair = []
            for arm in ARMS:
                file = DATA / f"{n}_{j}_{arm}.npz"
                try:
                    with np.load(file, allow_pickle=False) as archive:
                        data = dict(archive)
                    row, counts = audit(data, n, j, arm)
                    compare(rows[n, j, arm], row)
                    for key, value in counts.items():
                        counters[arm][key] = counters[arm].get(key, 0) + value
                    if arm == "on":
                        enabled = data
                    else:
                        check(not (row["delivery"] or row["trips"]), "disabled exchange")
                        # Slots agree until the first swap touching that slot.
                        touched = np.cumsum(enabled["swaps"], axis=0)
                        same = np.ones_like(data["ids"], dtype=bool)
                        same[1:, 1:] &= touched[:-1] == 0
                        same[1:, :-1] &= touched[:-1] == 0
                        for key in ("graphs", "spins", "proposals", "accepted"):
                            check(np.array_equal(enabled[key][same], data[key][same]), "unaffected slot", key)
                    pair.append(row)
                except Exception as exc:
                    raise ValueError(file.name) from exc
            pairs.append(pair)
        all_pairs.extend(pairs)
        sizes[str(n)] = decisions(pairs)
    sizes["pooled"] = decisions(all_pairs)
    for key, values in sizes.items():
        compare(summary["sizes"][key], values)
    gates = dict(H104a=sizes["pooled"]["p"] <= 0.05, H104b=True)
    for n in LADDERS:
        s = sizes[str(n)]
        gates["H104a"] &= s["wins"] > s["losses"]
        gates["H104b"] &= s["supply"] >= 6 and s["delivery"] >= 4
    compare(summary, gates)
    print(json.dumps(dict(gates=gates, sizes=sizes, counts=counters), indent=2))


if __name__ == "__main__":
    main()
