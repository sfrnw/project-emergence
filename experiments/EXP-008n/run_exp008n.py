"""EXP-008n paired observation-length intervention, frozen at 25ab99f."""
import json
import runpy
import time
import traceback
from itertools import combinations
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[2]
m = runpy.run_path(str(ROOT / "experiments/EXP-008m/run_exp008m.py"))
OUT = ROOT / "results/EXP-008n"


def stream(s, slot):
    return int(np.random.SeedSequence([825, 64, s, slot]).generate_state(1)[0])


def disagreement(masks):
    if len(masks) < 2 or not all(a.any() for a in masks):
        raise ValueError("Require at least two nonempty masks")
    return float(np.mean([1 - (a & b).sum()/(a | b).sum() for a, b in combinations(masks, 2)]))


def checked(w, p):
    a = m["select"](w, p, "L")
    if (not np.isfinite(w).all() or not np.array_equal(w, w.T)
            or not np.array_equal(w > 0, p > 0) or w[p == 0].any()
            or w.sum(1).max() > .85+1e-12 or not a.any() or a.sum(1).max() > 6):
        raise ValueError("Invalid local state")
    return a


def sample(w, s, slot, length):
    return m["base"]["_weighted_glauber_numba"](w, 50, length, 2, stream(s, slot))


def mi(hist):
    return m["base"]["compute_pairwise_information_stats"](hist)["MI"]


def pair(s):
    with np.load(m["OUT"] / f"L_{s}.npz") as z:
        initial, p = z["W"][0], z["priority"]
        np.testing.assert_array_equal(checked(initial, p), z["selected"][0])
    k0 = m["curvature"](checked(initial, p))
    probe_mi = {"short": [], "long": []}
    constant = []
    for slot in range(41, 49):
        long = sample(initial, s, slot, 3500)
        short = sample(initial, s, slot, 350)
        np.testing.assert_array_equal(short, long[:350])
        probe_mi["short"].append(mi(short))
        probe_mi["long"].append(mi(long))
        constant.append(checked(m["update"](initial, p, np.full_like(initial, .01), k0), p))
    np.testing.assert_equal(disagreement(constant), 0.)
    for arm, length in (("short", 350), ("long", 3500)):
        probes = [checked(m["update"](initial, p, x, k0), p) for x in probe_mi[arm]]
        w = initial.copy()
        weights, masks = [], []
        for slot in range(41):
            a = checked(w, p)
            k = m["curvature"](a)
            if slot % 10 == 0:
                weights.append(w)
                masks.append(a)
            if slot == 40:
                break
            info = mi(sample(w, s, slot+1, length))
            w = m["update"](w, p, info, k)
            if slot == 0:
                first = w.copy()
                probe_mi[arm].append(info)
        np.savez_compressed(OUT / f"{arm}_{s}.npz", W=weights, selected=masks, priority=p,
                            K=k, K80=k0, MI=probe_mi[arm], probes=probes, W81=first)
        common = np.logical_and.reduce(masks)
        retained = float(common.sum()/a.sum())
        lcc = max(map(len, nx.connected_components(nx.from_numpy_array(common))))/64
        values = k[np.triu(a, 1)]
        flat, sd = float((abs(values) <= .15).mean()), float(values.std())
        yield dict(arm=arm, seed=s, disagreement=disagreement(probes), retained=retained,
                   lcc=lcc, flat=flat, sd=sd,
                   joint=lcc >= .9 and retained >= .5 and flat >= .45 and sd <= .35)


def summarize(df):
    short, long = [df[df.arm == name].set_index("seed").sort_index() for name in ("short","long")]
    if len(df) != 12 or any(list(d.index) != list(range(6)) or d.isna().any().any()
                            for d in (short, long)):
        raise ValueError("Incomplete pairing")
    a = ((short.disagreement > 0) & (long.disagreement <= .5*short.disagreement)
         & (long.retained-short.retained >= .15))
    out = dict(short_joint=int(short.joint.sum()), changes={})
    for key, hits in (("H049a", int(a.sum())), ("H049b", int(long.joint.sum()))):
        out[key+"_count"] = hits
        out[key+"_pass"] = hits >= 5
        out[key+"_ci"] = list(binomtest(hits, 6).proportion_ci())
    for name in ("disagreement", "retained", "lcc", "flat"):
        change = long[name]-short[name]
        out["changes"][name] = dict(mean=change.mean(), sd=change.std(), values=change.tolist())
    return out


def main():
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    rows = []
    try:
        if len({stream(s, slot) for s in range(6) for slot in range(1,49)}) != 288:
            raise ValueError("Seed collision")
        np.testing.assert_equal(disagreement(np.eye(2, dtype=bool)), 1.)
        np.testing.assert_equal(disagreement(np.ones((2,2), dtype=bool)), 0.)
        for s in range(6):
            for row in pair(s):
                rows.append(row)
                print(row, flush=True)
                if time.perf_counter()-start > 360:
                    raise TimeoutError("Primary budget exceeded")
        df = pd.DataFrame(rows)
        summary = summarize(df)
        summary.update(elapsed_seconds=time.perf_counter()-start,
                       provenance=m["base"]["collect_provenance"]())
        df.to_csv(OUT / "decisions.csv", index=False)
        (OUT / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
    except Exception:
        (OUT / "failure.txt").write_text(traceback.format_exc())
        pd.DataFrame(rows).to_csv(OUT / "incomplete.csv", index=False)
        raise


if __name__ == "__main__":
    main()
