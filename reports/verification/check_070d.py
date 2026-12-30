"""Independent EXP-070d checks for the protocol frozen in b03a5a7.

Use the earlier standalone comparator for the unchanged trajectory. Derive
window membership directly from packed graphs, spins and walker histories.
No runner imports. The four seed-eight kernel replays are a separate check.
"""

from collections import Counter
import json
import math
from pathlib import Path

import numpy as np

if __package__:
    from . import check_070c as archive
else:
    import check_070c as archive


check = archive.check
DATA = archive.DATA.with_name("EXP-070d")
ARMS = ("alt", "off")
KEYS = set("A0 S0 graphs spins M W F ids proposals accepted seeds uniforms swaps".split())


def window(previous, pre, post):
    """Begin with the observed status just after the round 65 exchanges."""
    check(len(pre) == len(post) == 10, "window length")
    series = np.array([previous, *np.column_stack((pre, post)).ravel()], dtype=int)
    check(np.isin(series, [0, 1]).all(), "binary observations")
    changes = np.diff(series)
    gains = np.flatnonzero(changes == 1)
    last = "none"
    if series[-1]:
        last = ("local" if gains[-1] % 2 == 0 else "swap") if gains.size else "carried"
    after = series[2::2]
    # Sentinel zeros bracket each streak, even one spanning the full window.
    breaks = np.flatnonzero(np.r_[0, after, 0] == 0)
    return dict(pre=series[1::2].tolist(), post=after.tolist(), count=int(after.sum()),
                longest=int(np.diff(breaks).max() - 1), suffix=int(10 - breaks[-2]),
                local_gains=int((changes[::2] == 1).sum()), local_losses=int((changes[::2] == -1).sum()),
                swap_gains=int((changes[1::2] == 1).sum()), swap_losses=int((changes[1::2] == -1).sum()),
                last=last)


def reconstruct(good, ids, final_swap):
    # The next pre-swap labels identify the incoming cold occupant, including
    # a two-hop arrival. Round 75 starts even, so its cold visitor can only
    # come from slot one. Labels and the final decision were audited separately.
    match = ids[:-1] == ids[1:, 0, None]
    check((match.sum(axis=1) == 1).all(), "cold history")
    sources = np.r_[np.argmax(match, axis=1), int(final_swap)]
    post = good[np.arange(75), sources]
    return window(post[64], good[65:, 0], post[65:])


def audit(data, n, j, arm):
    check(set(data) == KEYS, "array inventory")
    endpoint, counts = archive.audit(data, n, j, arm)
    a = np.unpackbits(data["graphs"], axis=-1).reshape(75, -1, n, n)
    spins = data["spins"]
    # A same-sign edge has nonzero spin sum at its endpoints.
    conflict = ((spins[..., None, :] + spins[..., :, None]) * a).any(axis=(-2, -1))
    good = (spins.sum(axis=-1) == 0) & ~conflict
    row = reconstruct(good, data["ids"], data["swaps"][-1, 0])
    check(row["post"][-1] == (endpoint["final_M"] == endpoint["final_F"] == 0), "round 75")
    if arm == "off":
        check(row["pre"] == row["post"] and not counts["swaps"], "disabled arm")
    row.update(n=n, seed=j, arm=arm)
    return row, counts


def stats(pairs):
    diffs = [a - b for a, b in pairs]
    scale = 10 * len(pairs)
    return dict(**archive.stats(diffs), alt_mean=sum(a for a, _ in pairs) / scale,
                off_mean=sum(b for _, b in pairs) / scale, difference=sum(diffs) / scale)


def gate(sizes):
    return sizes["pooled"]["p"] <= 0.05 and all(
        sizes[str(n)]["wins"] > sizes[str(n)]["losses"] for n in archive.LADDERS
    )


def compare(actual, expected):
    for key, value in expected.items():
        if key == "win_ci":
            check(len(actual[key]) == 2 and np.allclose(actual[key], value, atol=2e-12, rtol=0), key)
        elif isinstance(value, float):
            check(math.isclose(actual[key], value, abs_tol=1e-15, rel_tol=0), key, value, actual[key])
        else:
            check(type(actual[key]) is type(value) and actual[key] == value, key, value, actual[key])


def register(data, graphs, seeds):
    # Count one representative per start. Arms deliberately share their draws.
    graph = data["A0"].tobytes()
    check(graph not in graphs, "repeated initial graph")
    graphs.add(graph)
    draws = set(map(int, data["seeds"].ravel()))
    check(len(draws) == data["seeds"].size and seeds.isdisjoint(draws), "repeated slot seeds")
    seeds.update(draws)


def controls():
    full = [1] * 10
    check(window(1, full, full)["last"] == "carried", "carried")
    check(window(0, full, full)["last"] == "local", "first local gain")
    switched = window(1, [1] * 9 + [0], full)
    check(switched["last"] == "swap" and switched["local_losses"] == switched["swap_gains"] == 1
          and switched["suffix"] == switched["longest"] == 10, "intra-round interruption")
    cut = window(1, full, [1] * 6 + [0] + [1] * 3)
    check(cut["longest"] == 6 and cut["suffix"] == 3 and cut["swap_losses"] == 1
          and cut["last"] == "local", "streak restart")
    ids = np.tile(np.arange(3), (75, 1))
    ids[66:] = [2, 0, 1]
    good = np.zeros_like(ids, dtype=bool)
    good[64, 0] = good[65, 2] = good[-1, 1] = True
    row = reconstruct(good, ids, True)
    check(row["post"] == [1] + [0]*8 + [1] and row["local_losses"] == row["swap_gains"] == 2
          and row["last"] == "swap", "round 65 baseline and round 66 two-hop arrival")
    empty = reconstruct(good, ids, False)
    check(empty["suffix"] == 0 and empty["last"] == "none", "terminal failure")
    for a, b, verdict in ((2, 2, False), (2, 3, True), (5, 0, False), (0, 0, False)):
        x, y = [[(10, 9)] * w + [(3, 3)] * (12 - w) for w in (a, b)]
        check(gate({"36": stats(x), "48": stats(y), "pooled": stats(x + y)}) == verdict, "sign gate")


def main():
    summary = json.loads((DATA / "summary.json").read_text(encoding="utf-8"))
    rows = {(r["n"], r["seed"], r["arm"]): r for r in summary["runs"]}
    check(len(rows) == len(summary["runs"]) == len(list(DATA.glob("*.npz"))) == 48, "archive size")
    graphs, seeds = set(), set()
    for n in archive.LADDERS:
        for j in range(8):
            with np.load(archive.DATA / f"{n}_{j}_alt.npz", allow_pickle=False) as earlier:
                register(earlier, graphs, seeds)
    counters = {arm: Counter() for arm in ARMS}
    sizes, pooled, shared = {}, [], 0
    for n in archive.LADDERS:
        pairs = []
        for j in range(8, 20):
            pair, raw = [], {}
            for arm in ARMS:
                file = DATA / f"{n}_{j}_{arm}.npz"
                try:
                    with np.load(file, allow_pickle=False) as z:
                        raw[arm] = dict(z)
                    row, counts = audit(raw[arm], n, j, arm)
                    compare(rows[n, j, arm], row)
                    counters[arm].update(counts)
                    counters[arm].update(["last_" + row["last"]])
                    counters[arm].update({k: row[k] for k in (
                        "count", "longest", "suffix", "local_gains", "swap_gains", "local_losses", "swap_losses"
                    )})
                    counters[arm].update(pre=sum(row["pre"]), endpoint=row["post"][-1])
                    pair.append(row["count"])
                except Exception as exc:
                    raise ValueError(file.name) from exc
            register(raw["alt"], graphs, seeds)
            shared += archive.check_common_paths(raw["alt"], raw["off"])
            pairs.append(pair)
        sizes[str(n)] = stats(pairs)
        pooled.extend(pairs)
    sizes["pooled"] = stats(pooled)
    for key in sizes:
        compare(summary["sizes"][key], sizes[key])
    verdict = gate(sizes)
    check(summary["H106a"] is verdict, "H106a")
    print(json.dumps(dict(H106a=verdict, sizes=sizes, counts=counters, shared_snapshots=shared,
                          distinct_starts_including_070c=len(graphs), distinct_slot_seeds=len(seeds)), indent=2))


if __name__ == "__main__":
    controls()
    main()
