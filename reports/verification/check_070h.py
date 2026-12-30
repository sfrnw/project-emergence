"""EXP-070h independent archive check under the frozen protocol.

No experiment imports. Graph metrics, draws and archive layout come from the
independent c and e comparators. Exchange decisions and walker histories are
recomputed here by position tracking, for both offer orders.
"""
from collections import Counter
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import beta

if __package__:
    from . import check_070e as archive
else:
    import check_070e as archive

base, check, same = archive.base, archive.check, archive.same
DATA = archive.DATA.with_name("EXP-070h")
ARMS = ("FIX", "ALT")


def sweep(arm, ladder, r, energy, u, enabled):
    """Return the slot reached by each starting slot after both half sweeps, with decisions."""
    k = len(ladder)
    at = list(range(k))          # at[source] = current slot
    who = list(range(k))         # who[slot] = source
    taken = [False]*(k-1)
    stops = []
    odd_first = arm == "FIX" or r % 2 == 1
    for half in range(2):
        begin = 1 if odd_first == (half == 0) else 0
        for left in range(begin, k-1, 2):
            a, b = who[left], who[left+1]
            gain = (int(energy[a])-int(energy[b]))*(ladder[left]-ladder[left+1])
            temperature = 650 if r < 70 else 550
            if enabled and (u[left] == 0 or math.log(u[left])*temperature < gain):
                taken[left] = True
                who[left], who[left+1] = b, a
                at[a], at[b] = left+1, left
        stops.append(at.copy())
    return stops, taken


def audit(data, n, j, arm):
    archive.layout(data, n)
    ladder, k = base.LADDERS[n], len(base.LADDERS[n])
    graphs, m, f, energy = base.metrics(data, n, j)
    good = (m == 0) & (f == 0)
    rng = np.random.default_rng([70072, 153, 2, n, j])
    main, deep, _ = {36: (95, 220, 48), 48: (100, 300, 64)}[n]
    labels = np.arange(k)
    previous = np.broadcast_to(data["A0"], graphs[0].shape)
    first, closest, post = [None]*k, 5, []
    place = None
    counts = Counter()
    for r in range(75):
        check(np.array_equal(labels, data["ids"][r]), "labels", r)
        seeds = rng.integers(1, 2**62, size=k, dtype=np.uint64)
        u = rng.random(k-1)
        check(same(seeds, data["seeds"][r]) and same(u, data["uniforms"][r]), "random stream", r)
        valid, accepted = data["proposals"][r], data["accepted"][r].astype(int)
        check(((0 <= accepted) & (accepted <= valid) & (valid <= (main if r < 65 else deep))).all(), "local counts", r)
        changed = (graphs[r] != previous).sum(axis=(-2, -1))//2
        shift = abs(graphs[r].sum(-1, dtype=int)-previous.sum(-1, dtype=int)).sum(-1)//2
        check((changed+3*shift <= 4*accepted).all(), "edge edits", r)
        stops, taken = sweep(arm, ladder, r, energy[r], u, r >= 65)
        check(np.array_equal(data["swaps"][r], taken), "swap decisions", r)
        final = np.argsort(stops[-1])
        if r == 65:
            place = list(range(k))
        if r >= 65:
            for stop in stops:
                now = [stop[p] for p in place]
                for s in range(1, k):
                    if now[s] == 0 and first[s] is None:
                        first[s] = r+1
                closest = min(closest, now[5])
            place = now
            post.append(int(good[r, final[0]]))
            counts["late_swaps"] += sum(taken)
        previous, labels = graphs[r, final], labels[final]
        counts.update(snapshots=k, offers=k-1)
    return dict(n=n, seed=j, arm=arm, first=first, visited=int(first[5] is not None),
                closest=closest, post=post, count=sum(post)), counts


def stats(pairs):
    wins = sum(a > b for a, b in pairs)
    losses = sum(a < b for a, b in pairs)
    d = wins+losses
    p = sum(math.comb(d, i) for i in range(wins, d+1))/2**d
    ci = [beta.ppf(.025, wins, losses+1) if wins else 0, beta.ppf(.975, wins+1, losses) if losses else 1] if d else [0, 1]
    return dict(wins=wins, losses=losses, ties=len(pairs)-d, p=p, win_ci=ci, n_pairs=len(pairs),
                fix_visits=sum(a for a, _ in pairs), alt_visits=sum(b for _, b in pairs))


def controls():
    ladder = base.LADDERS[36]
    k = len(ladder)
    flat, sure = [0]*k, [.5]*(k-1)
    walk = {arm: 5 for arm in ARMS}
    seen = {arm: [] for arm in ARMS}
    for r in range(65, 75):
        for arm in ARMS:
            stops, _ = sweep(arm, ladder, r, flat, sure, True)
            seen[arm] += [s[walk[arm]] for s in stops]
            walk[arm] = stops[-1][walk[arm]]
    check(0 in seen["FIX"] and 0 not in seen["ALT"], "exact control at unit acceptance")
    for r in (65, 66, 70):
        energy = list(range(k))
        u = [.2]*(k-1)
        stops, taken = sweep("ALT", ladder, r, energy, u, True)
        old, choices = base.trace("alt", ladder, r, energy, u)
        check(taken == choices and list(np.argsort(stops[-1])) == old[-1], "agreement with earlier comparator")
    check(stats([(1, 0)]*5)["p"] == 1/32 and stats([])["win_ci"] == [0, 1], "tail")


def main():
    report = json.loads((DATA/"summary.json").read_text(encoding="utf-8"))
    rows = {(r["n"], r["seed"], r["arm"]): r for r in report["runs"]}
    check(len(rows) == len(report["runs"]) == len(list(DATA.glob("*.npz"))) == 64, "inventory")
    graphs, seeds = set(), set()
    for folder, indices, arm in [("EXP-070c", range(8), "alt"), ("EXP-070d", range(8, 20), "alt"),
                                 ("EXP-070e", range(20, 32), "OA"), ("EXP-070f", range(32, 48), "OA")]:
        for n in base.LADDERS:
            for j in indices:
                with np.load(DATA.with_name(folder)/f"{n}_{j}_{arm}.npz", allow_pickle=False) as z:
                    archive.prior.register(z, graphs, seeds)
    pairs, totals = {}, {arm: Counter() for arm in ARMS}
    for n in base.LADDERS:
        for j in range(48, 64):
            raw = {}
            for arm in ARMS:
                with np.load(DATA/f"{n}_{j}_{arm}.npz", allow_pickle=False) as z:
                    raw[arm] = dict(z)
                row, counts = audit(raw[arm], n, j, arm)
                check(row == rows[n, j, arm], "row", n, j, arm)
                totals[arm].update(counts)
            archive.prior.register(raw["FIX"], graphs, seeds)
            for key in raw["FIX"]:
                stop = None if key in ("A0", "S0", "seeds", "uniforms") else 66 if key == "swaps" else 67
                check(same(raw["FIX"][key][:stop], raw["ALT"][key][:stop]), "shared prefix", key)
            pairs[n, j] = rows[n, j, "FIX"]["visited"], rows[n, j, "ALT"]["visited"]
    sizes = {}
    for size in ("36", "48", "pooled"):
        sizes[size] = stats([v for (n, _), v in pairs.items() if size in (str(n), "pooled")])
        for key, value in sizes[size].items():
            check(np.allclose(report["sizes"][size][key], value, rtol=0, atol=1e-10), "summary", size, key)
    verdict = sizes["pooled"]["p"] <= .05 and all(sizes[s]["wins"] > sizes[s]["losses"] for s in ("36", "48"))
    check(report["H110a"] is verdict, "gate")
    print(json.dumps(dict(H110a=verdict, sizes=sizes, counts=totals, distinct_starts=len(graphs),
                          distinct_slot_seeds=len(seeds)), indent=2))


if __name__ == "__main__":
    controls()
    main()
