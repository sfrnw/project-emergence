"""EXP-070f reconstruction against protocol e456677.

The independent e comparator checks the full OA/OO trajectories. Recover
slot-zero history from next-round walker identities and final swap status.
Marking uses raw graph and spin arrays, independently of saved flags.
"""
from collections import Counter
import json

import numpy as np

if __package__:
    from . import check_070e as archive
else:
    import check_070e as archive


check = archive.check
DATA = archive.DATA.with_name("EXP-070f")
ARMS = ("OA", "OO")


def reconstruct(ids, swaps, graphs, spins, good):
    """Inputs span rounds 66 to 75, starting immediately before exchange."""
    check(len(ids) == len(good) == 10, "wrong window")
    marked = {int(ids[0, k]): (graphs[0, k].tobytes(), spins[0, k].tobytes())
              for k in np.flatnonzero(good[0])}
    eligible = bool(not good[0, 0] and marked)
    # The target link has one offer per round. Round 75 starts even.
    occupants = np.r_[ids[1:, 0], ids[-1, int(swaps[-1, 0])]]
    positions = ids == occupants[:, None]
    check((positions.sum(axis=1) == 1).all(), "missing or duplicate occupant")
    source = positions.argmax(axis=1)
    check(np.array_equal(source != 0, swaps[:, 0]), "walker entry")
    # Odd edges go first at round 66, so a walk from slot two is possible.
    expected = swaps[:, 0].astype(int) * (1 + ((np.arange(10) % 2 == 0) & swaps[:, 1]))
    check(np.array_equal(source, expected), "two-step origin")
    post = good[np.arange(10), source]
    is_marked = np.isin(occupants, list(marked))
    entries = is_marked & (source != 0)
    deliveries = entries & post
    identical = False
    for r in np.flatnonzero(deliveries):
        k = source[r]
        if (graphs[r, k].tobytes(), spins[r, k].tobytes()) == marked[int(occupants[r])]:
            identical = True
    first = int(np.argmax(post)) if post.any() else None
    return dict(eligible=eligible, marked=sorted(marked), occupants=occupants.tolist(),
                post=post.astype(int).tolist(), count=int(post.sum()),
                reached=bool(entries.any()), delivered=bool(deliveries.any()), identical=identical,
                marked_count=int((post & is_marked).sum()),
                first_round=None if first is None else first+66,
                first_id=None if first is None else int(occupants[first]))


def audit(data, n, j, arm):
    check(arm in ARMS, "unknown schedule")
    reference, counts = archive.audit(data, n, j, arm)
    graphs, spins = data["graphs"][65:], data["spins"][65:]
    a = np.unpackbits(graphs, axis=-1).reshape(10, -1, n, n)
    # Every edge must join opposite signs, so each neighbor field equals
    # minus the degree times the central spin. Check all sites.
    field = (a.astype(np.int32) @ spins[..., None])[..., 0]
    opposite = (field == -a.sum(axis=-1, dtype=np.int32)*spins).all(axis=-1)
    balanced = (spins == 1).sum(axis=-1) == n//2
    row = reconstruct(data["ids"][65:], data["swaps"][65:], graphs, spins, opposite & balanced)
    check(row["post"] == reference["post"], "qualification")
    if arm == "OO":
        check(not row["reached"] and row["occupants"] == [0]*10, "disabled exchanges")
    row.update(n=n, seed=j, arm=arm)
    return row, counts


def stats(pairs):
    out = {}
    for flag, key in [(True, "eligible"), (False, "ineligible")]:
        selected = [(a, b) for valid, a, b in pairs if valid is flag]
        size = len(selected)
        row = archive.base.stats([a-b for a, b in selected])
        if not flag:
            del row["p"], row["win_ci"]
        out[key] = dict(n_pairs=size, oa_mean=sum(a for a, _ in selected)/(10*size) if size else None,
                        oo_mean=sum(b for _, b in selected)/(10*size) if size else None, **row)
    return out


def gate(sizes):
    by_size = [sizes[str(n)]["eligible"] for n in archive.base.LADDERS]
    if any(row["n_pairs"] < 4 for row in by_size):
        return None
    return sizes["pooled"]["eligible"]["p"] <= .05 and all(
        row["wins"] > row["losses"] for row in by_size)


def controls():
    ids = np.tile(np.arange(3), (10, 1))
    ids[1:] = [2, 0, 1]
    swaps = np.zeros((10, 2), bool)
    swaps[0] = True
    good = np.zeros((10, 3), bool)
    good[0, 2] = True
    graphs = np.zeros((10, 3, 1), np.uint8)
    spins = np.ones((10, 3, 2), np.int8)
    def trace():
        return reconstruct(ids, swaps, graphs, spins, good)
    t = trace()
    check(t["eligible"] and t["first_id"] == 2 and t["first_round"] == 66
          and t["identical"] and t["marked_count"] == 1, "two-hop delivery")
    good[:] = False
    good[0, 1] = True
    swaps[-1, 0] = True
    ids[-1] = [2, 1, 0]
    swaps[-2, 1] = True
    t = trace()
    check(t["reached"] and not t["delivered"] and t["first_id"] is None, "lost status")
    good[2, 0] = good[-1, 1] = True
    t = trace()
    check(t["first_id"] == 2 and t["first_round"] == 68 and t["count"] == 2
          and t["marked_count"] == 1 and t["identical"], "unmarked first, marked last")
    for x in (graphs, spins):
        x[-1, 1, 0] ^= 1
        check(not trace()["identical"], "altered marked state")
        x[-1, 1, 0] ^= 1
    empty = stats([(False, 1, 0)])["eligible"]
    check(empty["oa_mean"] is None and empty["p"] == 1 and empty["win_ci"] == [0, 1], "empty")
    for n, x, y, answer in ((3, 3, 3, None), (4, 2, 2, False), (4, 2, 3, True), (6, 6, 0, False)):
        a, b = [[(True, 1, 0)]*w + [(True, 0, 0)]*(n-w) for w in (x, y)]
        check(gate({"36": stats(a), "48": stats(b), "pooled": stats(a+b)}) is answer, "gate")


def main():
    report = json.loads((DATA / "summary.json").read_text(encoding="utf-8"))
    rows = {(r["n"], r["seed"], r["arm"]): r for r in report["runs"]}
    check(len(rows) == len(report["runs"]) == len(list(DATA.glob("*.npz"))) == 64, "inventory")
    graphs, seeds = set(), set()
    for n in archive.base.LADDERS:
        for folder, indices, arm in [(archive.base.DATA, range(8), "alt"),
                                     (archive.prior.DATA, range(8, 20), "alt"),
                                     (archive.DATA, range(20, 32), "OA")]:
            for j in indices:
                with np.load(folder / f"{n}_{j}_{arm}.npz", allow_pickle=False) as earlier:
                    archive.prior.register(earlier, graphs, seeds)
    sizes, pooled, shared = {}, [], 0
    counters = {arm: Counter() for arm in ARMS}
    tracing = Counter()
    for n in archive.base.LADDERS:
        pairs = []
        for j in range(32, 48):
            raw, pair = {}, {}
            for arm in ARMS:
                file = DATA / f"{n}_{j}_{arm}.npz"
                try:
                    with np.load(file, allow_pickle=False) as z:
                        raw[arm] = dict(z)
                    row, counts = audit(raw[arm], n, j, arm)
                    archive.prior.compare(rows[n, j, arm], row)
                    counters[arm].update(counts)
                    pair[arm] = row
                except Exception as exc:
                    raise ValueError(file.name) from exc
            archive.prior.register(raw["OA"], graphs, seeds)
            archive.prefix(raw["OA"], raw["OO"])
            shared += archive.base.check_common_paths(raw["OA"], raw["OO"])
            a, b = pair["OA"], pair["OO"]
            check((a["eligible"], a["marked"]) == (b["eligible"], b["marked"]), "selection")
            pairs.append((a["eligible"], a["count"], b["count"]))
            if a["eligible"]:
                first = a["first_id"]
                tracing.update(starts=1, reached=int(a["reached"]), delivered=int(a["delivered"]),
                               identical=int(a["identical"]), marked=a["marked_count"],
                               unmarked=a["count"]-a["marked_count"], first_none=int(first is None),
                               first_marked=int(first in a["marked"]),
                               first_unmarked=int(first is not None and first not in a["marked"]))
        sizes[str(n)] = stats(pairs)
        pooled.extend(pairs)
    sizes["pooled"] = stats(pooled)
    for size, summary in sizes.items():
        for key, fields in summary.items():
            actual = report["sizes"][size][key]
            check(set(actual) == set(fields), "summary inventory", size, key)
            archive.prior.compare(actual, fields)
    result = gate(sizes)
    check(report["H108a"] is result, "gate disagreement")
    print(json.dumps(dict(H108a=result, sizes=sizes, counts_per_arm=counters, eligible_OA=tracing,
                          shared_snapshots=shared, distinct_starts_including_070cde=len(graphs),
                          distinct_slot_seeds=len(seeds)), indent=2))


if __name__ == "__main__":
    controls()
    main()
