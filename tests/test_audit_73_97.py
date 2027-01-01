"""Audit the published stories against counts in their original records."""
import csv
from fractions import Fraction
import json
from pathlib import Path
import re
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"reports/verification"))


def read(path):
    return json.loads((ROOT/path).read_bytes())


def runs(key):
    return read(f"results/EXP-{key}/summary.json")["runs"]


def page(n):
    return (ROOT/f"docs/notebook/{n:03}.html").read_text(encoding="utf-8")


def test_contact_and_retention():
    for k, point, wins in [("062d", "ctrl_pt_B8_2p", 8), ("062e", "ctrl_pt_B16_2p", 18)]:
        with (ROOT/f"results/EXP-{k}/runs.csv").open() as src:
            rows = {(r["arm"],r["n"],r["seed_idx"]):r for r in csv.DictReader(src)}
        assert sum(float(r["mean_d12"]) < float(rows[point,n,i]["mean_d12"])
                   for (a,n,i),r in rows.items() if a == "coupled_2p") == wins
    with (ROOT/"results/EXP-066b/runs.csv").open() as src:
        selected = [r for r in csv.DictReader(src) if r["arm"] == "af_plaq_local"]
    assert len(selected) == 16 and all(float(r["rms_kappa"])>0 for r in selected)
    for n in ("48","64"):
        v = np.mean([float(r["edge_retention"]) for r in selected if r["n"]==n])
        assert f"{100*v:.1f}% at {n} dots" in (ROOT/"README.md").read_text(encoding="utf-8")
    assert "final links" in page(70)


def test_exchange_counts():
    for key, arms, expected in [
        ("b", ("on","off"), [7,7]), ("c", ("alt","off"), [11,2]),
        ("d", ("alt","off"), [123,35]), ("e", ("AA","AO","OA","OO"), None),
        ("f", ("OA","OO"), [103,5]), ("h", ("FIX","ALT"), [4,4]),
        ("j", ("OLD","NEW"), [20,33])]:
        rows = [r for r in runs("070"+key) if r.get("eligible", True)]
        def score(r):
            if key in "bc":
                return r["final_M"] == 0 and not r.get("final_F", 0)
            if key in "hj":
                return r["visited"]
            return sum(r["post"])
        x = [sum(score(r) for r in rows if r["arm"]==arm) for arm in arms]
        if expected is None:
            assert (x[0]-x[1],x[2]-x[3]) == (2,79)
        else:
            assert x == expected
    d = read("reports/verification/070h_links/summary.json")["sizes"]
    a,b = [np.sum([r for i,r in d[n]["starts"].items() if int(i)>=52],0) for n in ("36","48")]
    assert (a[1],a[3],b[6]) == (56,75,20)
    g = read("results/EXP-070g/summary.json")["rows"]
    assert sorted(f"{float(Fraction(r['cdf'][-1])):.2%}" for r in g
                  if (r["k"],r["p"],r["start"]) == (7,"4/5",5)) == ["1.98%","71.21%"]


def test_rewind_is_a_mean_not_an_individual_guarantee():
    import parity_071
    result = parity_071.verify()
    text = page(83)
    assert "half" not in re.search(r"<title>(.*?)</title>",text).group(1).lower()
    assert f"{sum(result['below_half'].values()):,} trials less than half" in text
    assert f"{np.mean([r['main']['one'] for r in runs('071')]):.1%} of the original contrast on average" in text
    assert "19 out of 62" in text and result["minimum"] == 19/62
    assert "going forward" in text


def test_size_and_first_hit_corrections():
    t = np.array(read("results/EXP-072/summary.json")["estimate"])[:,:,0]
    assert np.max(abs(t[0]-1)) < .03 and np.round(100*(1-t[1])).tolist() == [15,21,13]
    data = read("results/EXP-073/summary.json")
    lengths = [np.mean([r["distance"] for r in data["networks"] if r["n"]==n]) for n in (64,144)]
    assert np.isclose(np.log(lengths[1]/lengths[0])/np.log(144/64), data["distance_slope"])
    assert "four swaps per 64 dots" in page(85)
    assert [sum(r["closed"] for r in runs("074")[a]) for a in ("short","long","large_long")] == [1,17,0]
    hits = read("reports/verification/equal_steps_075.json")["wave_first_closure"]
    assert [x["step"] for x in hits if x] == [14228000]
    assert "14.23 million" in page(89)
    assert [sum(bool(r["closed"]) for r in runs("075")[a]) for a in ("moving","fixed","large")] == [23,15,1]
    closed = [t for r in read("results/EXP-076/summary.json")["networks"] if r["closed"] for t in r["life"]]
    assert len(closed) == 15776 and min(closed)==200
    lost = read("reports/verification/lost_076.json")
    assert f"{lost['thrown back']:,} out of {lost['lost']:,}" in page(95)
    assert [sum(bool(r["closed"]) for r in runs("077")[a]) for a in ("64","100")] == [240,193]
    actual = read("results/EXP-079/summary.json")["result"]["64"]["counts"]
    assert "49 times against 24.5" in page(97) and max(actual) == 49


def test_valence_records():
    root = Path("research/astra/valence")
    assert len(read(root/"curvature/checked.json")["N64"]["nonzero"]) == 19
    shell = read(root/"shell/bounds.json").values()
    assert sum(r["cases"] for r in shell)==140485 and min(r["minimum"]["cost"] for r in shell)==486
    square = read(root/"squares/checked.json")
    assert (square["total"],sum(r["count"] for r in square["groups"])) == (816,168)
    path = read(root/"paired/route.json")
    peak = max(r[-1] for r in path)
    assert len(path)==11 and peak == 107480
    assert [i for i,r in enumerate(path) if r[1]] == [2,3,4,5,6]
    routes = read(root/"lift/side8.json")["routes"]
    assert len(routes)==56 and max(map(len,routes.values()))==9
    rows = [r for i in range(8) for r in read(root/f"oneadd/part{i}.json")]
    assert len(rows)==37007 and min(103680+r[-2]+2880*r[-1] for r in rows)==108930
    assert "388 possible cuts" in page(94) and "293,864" in page(96)
