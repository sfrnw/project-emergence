"""EXP-083. Protect the development comparisons and the shortcut counterexample."""
import csv
import json
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/EXP-083"
sys.path.insert(0,str(ROOT / "experiments/EXP-083"))
sys.path.insert(0,str(ROOT / "research/geometry/spectrum"))
from measure import measure, torus, diamond, switched, gaps
from local import turn
from analyze import auc, contrast, decline_coeff


def rows(table):
    with (OUT / (table+".csv")).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_grid_and_numeric_permutation():
    rng = np.random.default_rng(411)
    for a in (torus(8,8),diamond(2,2,2),switched(torus(8,8),4,False,rng)):
        perm = rng.permutation(len(a))
        shuffled = np.zeros_like(a)
        for u,v in np.argwhere(a):
            shuffled[perm[u],perm[v]]=1
        ref,got=measure(a),measure(shuffled)
        for key in ref:
            np.testing.assert_allclose(ref[key],got[key],rtol=0,atol=1e-10)
    assert measure(torus(8,8))["squares"]==1
    assert measure(torus(4,16))["squares"]==.5
    assert measure(diamond(2,2,2))["squares"]==0
    assert gaps(np.array([2.,2.,2.]))==("",1)
    assert auc(np.array([1.,2.]),np.array([2.]))==.25


def test_controls_and_length():
    rng = np.random.default_rng(790733)
    for w in (8,12,16):
        color=np.indices((w,w)).sum(axis=0).ravel()%2
        a=torus(w,w)
        changed=switched(a,4,True,rng)
        i,j=np.where(changed)
        assert np.all(color[i]!=color[j])
        for h in (1,2):
            k=4*w*w//64
            b=turn(w,h,k,rng)
            assert np.all(b==b.T) and np.all(b.sum(axis=0)==4)
            i,j=np.where(b>a)
            assert len(i)==4*k
            delta=np.abs(np.array(divmod(i,w))-np.array(divmod(j,w)))
            assert np.all(np.minimum(delta,w-delta).sum(axis=0)==h+1)


def test_paired_contrast_and_middle_covariance():
    a=np.arange(1,10,dtype=float)
    rng=np.random.default_rng(2)
    result=contrast([(a,2*a)],(1,),rng,paired=True)
    assert result["se"]<1e-14 and result["rejections"] is None
    sizes=np.array([64,144,256])
    c=decline_coeff(sizes)
    assert abs(np.dot(c,np.log(sizes)))<1e-13
    test=contrast([(a,),(a,),(a,)],c,rng,decline=True)
    np.testing.assert_allclose(test["se"],np.linalg.norm(c)*a.std()/a.mean()/6)


def test_empirical_limits():
    assert len(rows("features"))==1931 and len(rows("local"))==1159
    assert len(rows("auc"))==90
    slopes={(r["group"],int(r["start"]),int(r["end"])):float(r["slope"])
            for r in rows("slopes") if r["metric"]=="low8"}
    assert ("grown",144,256) not in slopes
    assert np.isclose(slopes["grown",64,144],.87802471606347)
    for r in rows("trends"):
        if r["middle"]=="144":
            g=r["group"]
            diff=slopes[g,64,144]-slopes[g,144,256]
            assert np.isclose(diff,float(r["effect"]))
    assert slopes["narrow",64,144]-slopes["narrow",144,256]>.32
    power={(r["metric"],r["second"]):int(r["rejections"]) for r in rows("power")}
    assert power["low8","parity2"]<8000 and power["low8","swap2"]<8000
    assert power["low8","swap4"]==10000 and power["distance","swap4"]==1200


def test_supplementary_results_stay_separate():
    q=json.loads((OUT/"quarter.json").read_bytes())
    assert q["descriptive"]["counts"]==[20,20,10]
    for group in q["inputs"].values():
        assert all("_0.25_" in key and record["error"]<1e-12 for key,record in group.items())
    corrected=json.loads((OUT/"rounding.json").read_bytes())
    for group,record in corrected.items():
        four=[float(x["low8"]) for x in rows("features") if x["group"]==group and x["n"]=="144"]
        assert len(four)==len(record["five"])==96
        assert np.isclose(np.mean(four+record["five"]),record["means"][1])
        a,b,c=np.log(record["means"])
        assert np.isclose((a-b)/np.log(144/64)-(b-c)/np.log(256/144),record["effect"])
    assert corrected["swap2"]["rejections"]<8000<corrected["parity2"]["rejections"]


def test_notebook_105_replays_two_grid_choices():
    from emergence import build_notebook as book

    path = book.SOURCES / "105.json"
    if not path.exists():
        path = book.SOURCES / "pending/105.json"
    note, = json.loads(path.read_bytes())
    assert note["n"] == 105 and "0.33" in note["lead"]
    assert "flat sheet of its own shape" in note["limit"]
    day, links, ref = book.sources(105)
    assert ref == "EXP-083"
    note.update(day=day, links=links, ref=ref)
    html = book.illustration(note,book.GH,{}, {})
    assert html.count("<figure") == 1
    assert html.count('type="radio"') == 2
    slopes = {(r["group"],int(r["start"]),int(r["end"])):float(r["slope"])
              for r in rows("slopes") if r["metric"]=="low8"}
    for group, height in [("square",16),("narrow",8)]:
        panel = html.split(f'mode-panel mode-{group}">',1)[1].split('</strong>',1)[0]
        assert f"{height} rows of {256//height} dots" in panel
        assert panel.count("<circle ") == 256
        a = slopes[group,64,144]
        b = slopes[group,144,256]
        assert f"{a:.3f}" in panel and f"{b:.3f}" in panel
        assert f"{abs(a-b):.2f}" in panel
