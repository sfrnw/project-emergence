"""Notebook 25–48. Recount selected numerical claims from saved arrays and tables.

Run from the repository root with src on PYTHONPATH. This does not regrow
graphs, prove theorems or independently repeat reviewer-only simulations.
"""
from emergence.compute import full_speed

if __name__ == "__main__":
    full_speed()

from collections import Counter
import csv
from itertools import combinations
import json
from pathlib import Path
import re
from statistics import mean, median

import networkx as nx
import numpy as np
from scipy.sparse.csgraph import shortest_path


def folder(tag):
    return Path("results") / ("EXP-" + tag)


def records(tag, filename="decisions.csv", **match):
    with (folder(tag) / filename).open(encoding="utf-8-sig", newline="") as src:
        return [r for r in csv.DictReader(src) if all(r[k] == str(v) for k, v in match.items())]


def data(path):
    return json.loads(path.read_text(encoding="utf8"))


def links():
    gains = []
    for arm in ("short", "long"):
        sample, retention, sizes = [], [], []
        for i in range(6):
            with np.load(folder("008n") / f"{arm}_{i}.npz") as z:
                P, W = z["probes"].astype(bool), z["selected"].astype(bool)
                sample.append(mean((a ^ b).sum()/(a | b).sum() for a, b in combinations(P, 2)))
                core = W.all(axis=0)
                retention.append(core.sum()/W[-1].sum())
                sizes.append(max(map(len, nx.connected_components(nx.from_numpy_array(core)))))
        gains.append(np.array(retention))
        print(25, arm, min(sample), max(sample), max(sizes))
    print(25, "mean change", (gains[1]-gains[0]).mean())
    masks, flat = {}, []
    for p in (folder("008o")).glob("*.npz"):
        with np.load(p) as z:
            tail = z["selected"][60:].astype(bool)
            assert np.all(tail == tail[0])
            masks[p.stem] = tail[-1]
            flat.append(np.mean(abs(z["K"][-1][tail[-1]]) <= .15))
    print(26, len(flat), max(flat), [int((masks[f"D_{i}"] ^ masks[f"F_{i}"]).sum()//2) for i in range(6)])
    rows = records("008p", "perturbations.csv")
    print(27, len(rows), Counter(r["seed"] for r in rows if int(r["mutual"])),
          min(float(r["guard_gap"]) for r in records("008p")))
    paths = data(folder("008q") / "paths.json")
    print(28, Counter(tuple(v) for k, v in paths.items() if int(k[1:]) < 4))
    for p in sorted(folder("008r").glob("arm*.json")):
        print(29, p.stem, Counter((r["tick"], r["graph"]) for r in data(p)[:4]))
    for tag, length in (("008s", "short"), ("008s", "long"), ("008t", "long")):
        group = records(tag, length=length, **({"fraction": .01} if tag == "008t" else {}))
        def successes(arm, link):
            return {int(r["seed"]) for r in group if r["arm"] == arm and r[link] == "True"
                    and r["old"] != r["new"]}
        print(30 if tag == "008s" else 31, length, sorted(successes("pulse", "new") & successes("sham", "old")))
    print(31, np.load(folder("008p")/"4.npz")["W"][[14, 41], 47])
    for arm in "SLE":
        retained, changes, faint = [], 0, 0
        for p in folder("008u").glob(arm+"_*.npz"):
            with np.load(p) as z:
                w, selected = z["W"][80:], z["selected"][80:]
                strong = w[::10] >= .2125/2
                retained.append(strong.all(axis=0).sum()/strong[-1].sum())
                change = selected[1:] != selected[:-1]
                changes += change.sum()
                faint += (change & (w[1:] < .01) & (w[:-1] < .01)).sum()
        print(32, arm, min(retained), max(retained), faint, changes,
              max(int(r["component"]) for r in records("008u", arm=arm)))
    rows = records("008v", arm="A")
    print(33, len(rows), min(int(r["component"]) for r in rows),
          min(float(r["R"]) for r in rows), mean(float(r["degree"]) for r in rows),
          mean(float(r["distance_ratio"]) for r in rows))


def shapes():
    for arm in ("U", "Uc", "B"):
        print(34, arm, Counter((r["n"], r["action"], r["types"] if arm == "B" else "")
                               for r in records("011", arm=arm) if int(r["n"]) <= 60))
    counts = []
    with np.load(folder("012")/"graphs.npz") as z:
        for key in z.files:
            if key.startswith("T_196_"):
                adj = np.zeros((196, 196), int)
                adj[np.arange(196)[:, None], z[key]] = 1
                dist = shortest_path(adj, unweighted=True)
                counts.extend(np.stack([(dist <= r).sum(1) for r in range(1, 5)], axis=1))
    a = np.array(counts)
    print(35, a.shape, a.mean(0), a[:, -1].min(), a[:, -1].max(), (a == [5, 13, 25, 41]).all(1).sum())
    print(36, Counter((r["pieces"], r["squares"]) for r in records("013", arm="S0", n=32)),
          Counter(r["cube"] for r in records("013", arm="Z")))
    for sweeps in (100, 1000, 8000):
        group = records("014", n=400, sweeps=sweeps)
        print(37, sweeps, [median(float(r[k]) for r in group) for k in ("within8", "exactly_two", "distance")])
    print(38, data(Path("reports/verification/zero_action_large_sizes.json"))["mean_1000_to_1198"])
    print(39, 1-1.5/np.pi**2, data(folder("016")/"summary.json")["H063a"]["ranges"]["16000-16038"],
          Counter(float(r["energy"]) == 0 for r in records("016")))
    print(40, Counter((r["n"], r["reached"]) for r in records("017", rule="two-square")))
    print(41, Counter((r["ratio"], float(r["best_flat"]) < float(r["best_other"]))
                      for r in records("018", "weights.csv") if float(r["ratio"]) > .25))


def probes():
    echoes = records("020c", "disk_echo_trials.csv")
    others = records("020c", "disk_thermalization_trials.csv")
    ratios = []
    for n, t in sorted({(r["L"], r["T"]) for r in echoes}):
        def disorder(rule):
            return mean(float(r["dS_echo"]) for r in echoes if (r["L"], r["T"], r["rule_id"]) == (n, t, rule))
        ratios.extend(disorder(k)/disorder("margolus_gas") for k in ("critters", "c4comp_1_1_0_3", "c4comp_1_0_0_3"))
    print(42, len(echoes), len(others), sum(int(r["err_fwd_bwd"]) for r in echoes),
          sum(int(r["err_bwd_fwd_2L"]) for r in others), min(ratios), max(ratios))
    magnets = records("022b", "part_b_criticality.csv", beta_name="beta_2d")
    waves = records("022b", "part_c_causal_ca.csv")
    chi = [mean(float(r["chi_conn"]) for r in magnets if r["group"] == g and r["n"] == "80")
           for g in ("surface", "rrg4")]
    distances = records("022b", "part_a_metric_recovery.csv", n=48, group="surface")
    print(43, Counter(r["group"] for r in magnets), chi, chi[0]/chi[1], Counter(r["group"] for r in waves),
          sum(int(r["total_rev_errors"])+int(r["total_lc_violations"]) for r in waves),
          mean(float(r["rho_s"]) for r in distances))


def wiring():
    for tag in ("024", "026", "028", "030", "032"):
        with np.load(folder(tag)/"final_graphs.npz") as z:
            groups = sorted({(r["arm"], int(r["n"])) for r in records(tag, "runs.csv")})
            for arm, n in groups:
                if not arm.startswith(("antiferro", "ccm_lamas", "af_ricci", "af_q1_deep", "pure")):
                    continue
                rows = records(tag, "runs.csv", arm=arm, n=n)
                graphs = [nx.from_numpy_array(z[f"A_{arm}_N{n}_s{r['seed']}"]) for r in rows]
                print(tag, arm, n, len(graphs), sum(map(nx.is_bipartite, graphs)), sum(map(nx.is_connected, graphs)),
                      mean(2*g.number_of_edges()/n for g in graphs))
                if tag == "026":
                    parts = [g.subgraph(c) for g in graphs for c in nx.connected_components(g)]
                    print(45, len(parts), sum(len(p) == 8 and nx.is_bipartite(p) and nx.is_k_regular(p, 4) for p in parts))
                if tag == "030":
                    print(47, min(map(nx.node_connectivity, graphs)), mean(float(r["dist_ratio_vs_rewired"]) for r in rows))
                if tag == "032":
                    print(48, [mean(float(r[k]) for r in rows) for k in ("frac_flat_edges", "rms_kappa", "squares_per_n")])
    t = np.arange(2, 17)
    print(46, -2*np.polyfit(np.log(t), np.log((1+31*(15/31)**t)/32), 1)[0])


def films():
    from emergence.film_data import film
    for i in (40, 42, 43, 44, 45, 46, 47, 48):
        page = Path(f"docs/notebook/{i:03}.html").read_text(encoding="utf8")
        names = re.findall('data-film="([^"]+)"', page)
        assert names
        for name in names:
            js = Path(f"docs/notebook/data/{name}.js").read_text(encoding="utf8")
            shown = json.loads(js.split("]=", 1)[1].strip().rstrip(";"))
            rebuilt = film(name)
            assert shown["labels"] == rebuilt["labels"]
            assert [p["f"] for p in shown["panels"]] == [p["f"] for p in rebuilt["panels"]]
            print(i, name, [len(p["f"]) for p in shown["panels"]])


if __name__ == "__main__":
    links()
    shapes()
    probes()
    wiring()
    films()
