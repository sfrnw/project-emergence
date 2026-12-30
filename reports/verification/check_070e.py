"""EXP-070e independent archive checker under specification 9879060.

No trajectory or experiment imports. Use the independent c and d comparators
for the unchanged draws, graph metrics and exact binomial inversion. Check
the split at the first differing offer, not just at the last shared round.
The unarchived mutable caches and latent generator state require the separate
unbranched and predecessor replays specified in the protocol.
"""

from collections import Counter
import itertools
import json
from pathlib import Path

import numpy as np

if __package__:
    from . import check_070c as base, check_070d as prior
else:
    import check_070c as base
    import check_070d as prior


check = base.check
DATA = Path(__file__).resolve().parents[2] / "results/EXP-070e"
ARMS = ("AA", "AO", "OA", "OO")
TESTS = ("H107a", "H107b")


def layout(data, n):
    k = len(base.LADDERS[n])
    schema = {"A0": ((n, n), "int8"), "S0": ((n,), "int8"),
              "graphs": ((75, k, n*n//8), "uint8"), "spins": ((75, k, n), "int8"),
              "uniforms": ((75, k-1), "float64"), "swaps": ((75, k-1), "bool"),
              "seeds": ((75, k), "uint64")}
    for name in ("M", "W", "F", "ids", "proposals", "accepted"):
        schema[name] = ((75, k), "int32")
    check(set(data) == set(schema), "archive inventory")
    for name, (shape, dtype) in schema.items():
        check(data[name].shape == shape and data[name].dtype == np.dtype(dtype), "layout", name)


def mode(arm, r):
    # Zero-based r = 65 is the first late exchange, odd edges first.
    return "alt" if arm[int(r >= 65)] == "A" else "off"


def same(a, b):
    return a.dtype == b.dtype and a.shape == b.shape and a.tobytes() == b.tobytes()


def prefix(a, b):
    for name in a:
        if name in ("A0", "S0", "seeds", "uniforms"):
            check(same(a[name], b[name]), "common draws", name)
        else:
            stop = 65 if name == "swaps" else 66
            check(same(a[name][:stop], b[name][:stop]), "shared prefix", name)


def audit(data, n, j, arm):
    check(arm in ARMS, "unknown schedule")
    layout(data, n)
    ladder = base.LADDERS[n]
    slots = len(ladder)
    graphs, m, f, energy = base.metrics(data, n, j)
    good = (m == 0) & (f == 0)
    rng = np.random.default_rng([70072, 153, 2, n, j])
    labels = np.arange(slots)
    previous = np.broadcast_to(data["A0"], graphs[0].shape)
    main, deep, picks = {36: (95, 220, 48), 48: (100, 300, 64)}[n]
    counts = Counter()
    post = []
    for r in range(75):
        enabled = mode(arm, r)
        attempts = main if r < 65 else deep
        check(np.array_equal(labels, data["ids"][r]), "pre-swap labels", r)
        seeds = rng.integers(1, 2**62, size=slots, dtype=np.uint64)
        u = rng.random(slots - 1)
        check(same(seeds, data["seeds"][r]) and same(u, data["uniforms"][r]), "random stream", r)
        valid, accepted = data["proposals"][r], data["accepted"][r].astype(int)
        check(((0 <= accepted) & (accepted <= valid) & (valid <= attempts)).all(), "local counts", r)
        changed = (graphs[r] != previous).sum(axis=(-2, -1)) // 2
        degree_change = abs(graphs[r].sum(axis=-1, dtype=int) - previous.sum(axis=-1, dtype=int))
        check((changed + 3 * (degree_change.sum(-1) // 2) <= 4 * accepted).all(), "edge edits", r)
        boundaries, decisions = base.trace(enabled, ladder, r, energy[r], u)
        check(np.array_equal(data["swaps"][r], decisions), "swap decisions", r)
        src = boundaries[-1]
        previous = graphs[r, src]
        labels = labels[src]
        if r >= 65:
            post.append(int(good[r, src[0]]))
        counts.update(snapshots=slots, offers=slots-1, enabled_offers=(slots-1)*int(enabled == "alt"),
                      graph_attempts=attempts*slots, spin_picks=attempts*slots*picks,
                      valid=int(valid.sum()), accepted=int(accepted.sum()),
                      early_swaps=sum(decisions) if r < 65 else 0,
                      late_swaps=sum(decisions) if r >= 65 else 0)
    # Reconstruct separately from next-round occupant identity and the final first-edge decision.
    by_label = prior.reconstruct(good, data["ids"], data["swaps"][-1, 0])
    check(post == by_label["post"], "cold occupancy")
    return dict(n=n, seed=j, arm=arm, post=post, count=sum(post)), counts


def stats(groups):
    # Adjacent comparisons along one axis of the factorial design.
    scale = 10*len(groups)
    means = {arm: sum(g[arm] for g in groups)/scale for arm in ARMS}
    early = [(g["AA"]-g["OA"]) + (g["AO"]-g["OO"]) for g in groups]
    late_a = [g["AA"]-g["AO"] for g in groups]
    late_o = [g["OA"]-g["OO"] for g in groups]
    late = [a + o for a, o in zip(late_a, late_o)]
    return dict(means=means,
                H107a=dict(**base.stats(early), difference=sum(early)/(2*scale)),
                H107b=dict(**base.stats(late), difference=sum(late)/(2*scale)),
                late_given_A=sum(late_a)/scale, late_given_O=sum(late_o)/scale,
                interaction=(sum(late_a)-sum(late_o))/scale)


def gates(sizes):
    return {h: sizes["pooled"][h]["p"] <= .025 and all(
        sizes[str(n)][h]["wins"] > sizes[str(n)][h]["losses"] for n in base.LADDERS)
        for h in TESTS}


def controls():
    check([mode(arm, 64) + "/" + mode(arm, 65) for arm in ARMS] ==
          ["alt/alt", "alt/off", "off/alt", "off/off"], "switch")
    ladder = base.LADDERS[36]
    vals = [0]*len(ladder)
    u = [.5]*(len(ladder)-1)
    for arm, expected in zip(ARMS, [(1, 2), (1, 0), (0, 2), (0, 0)]):
        observed = tuple(base.trace(mode(arm, r), ladder, r, vals, u)[0][-1][0] for r in (64, 65))
        check(observed == expected, "parity at split", arm)
    left = {"spins": np.zeros(75), "swaps": np.zeros(75)}
    right = {key: value.copy() for key, value in left.items()}
    right["swaps"][65] = 1
    prefix(left, right)
    for key, r in (("spins", 65), ("swaps", 64)):
        right[key][r] = 1
        try:
            prefix(left, right)
        except ValueError:
            pass
        else:
            raise AssertionError("corrupt prefix accepted")
        right[key][r] = 0
    cross = stats([dict(AA=7, AO=3, OA=2, OO=4)])
    check(cross["H107a"]["difference"] == .2 and cross["H107b"]["difference"] == .1
          and cross["interaction"] == .6, "factorial signs")
    tie = dict.fromkeys(ARMS, 0)
    hit = dict(AA=10, AO=0, OA=0, OO=0)
    for a, b, verdict in ((3, 2, False), (3, 3, True), (6, 0, False), (0, 0, False)):
        x, y = [[hit]*w + [tie]*(12-w) for w in (a, b)]
        g = gates({"36": stats(x), "48": stats(y), "pooled": stats(x+y)})
        check(all(g[h] == verdict for h in TESTS), "paired gate", a, b)


def main():
    report = json.loads((DATA / "summary.json").read_text(encoding="utf-8"))
    rows = {(v["n"], v["seed"], v["arm"]): v for v in report["runs"]}
    check(len(rows) == len(report["runs"]) == len(list(DATA.glob("*.npz"))) == 96, "run inventory")
    graphs, seeds = set(), set()
    for n in base.LADDERS:
        for j in range(20):
            earlier = base.DATA if j < 8 else prior.DATA
            with np.load(earlier / f"{n}_{j}_alt.npz", allow_pickle=False) as z:
                prior.register(z, graphs, seeds)
    sizes, pooled, shared = {}, [], Counter()
    counters = {arm: Counter() for arm in ARMS}
    for n in base.LADDERS:
        groups = []
        for j in range(20, 32):
            raw, group = {}, {}
            for arm in ARMS:
                file = DATA / f"{n}_{j}_{arm}.npz"
                try:
                    with np.load(file, allow_pickle=False) as z:
                        raw[arm] = dict(z)
                    row, counts = audit(raw[arm], n, j, arm)
                    prior.compare(rows[n, j, arm], row)
                    counters[arm].update(counts)
                    group[arm] = row["count"]
                except Exception as exc:
                    raise ValueError(file.name) from exc
            prior.register(raw["AA"], graphs, seeds)
            for x, y in itertools.combinations(ARMS, 2):
                if x[0] == y[0]:
                    prefix(raw[x], raw[y])
                shared[x+"-"+y] += base.check_common_paths(raw[x], raw[y])
            groups.append(group)
        sizes[str(n)] = stats(groups)
        pooled.extend(groups)
    sizes["pooled"] = stats(pooled)
    for size, summary in sizes.items():
        for key, fields in summary.items():
            actual = report["sizes"][size]
            if isinstance(fields, dict):
                prior.compare(actual[key], fields)
            else:
                prior.compare(actual, {key: fields})
    decisions = gates(sizes)
    prior.compare(report, decisions)
    print(json.dumps(dict(gates=decisions, sizes=sizes, counts_per_archived_arm=counters,
                          shared_snapshots=shared, distinct_starts_including_070cd=len(graphs),
                          distinct_slot_seeds=len(seeds)), indent=2))


if __name__ == "__main__":
    controls()
    main()
