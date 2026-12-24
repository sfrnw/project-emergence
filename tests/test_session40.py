"""EXP-017 recognition, small crystallization and decisions. Written before primary data."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"experiments/EXP-017"))
import run_exp017 as r
import exact_shapes as e


def test_names_of_perfect_graphs():
    assert r.name(e.build("torus", 8, 8, 0)) == ("torus", 8)
    assert r.name(e.build("diagonal", 8, 8)) == ("klein", 8)
    assert r.name(e.build("torus", 4, 16, 0)) == ("chain", 0)


def test_small_graph_reaches_a_surface_and_path_is_monotone():
    row, path = r.crystallize(("two-square", 36, 1, 400_000))
    energy = [x[1] for x in path]
    assert energy == sorted(energy, reverse=True) and all(r.t.f.tables(x[2].astype(np.int64))[0].max() <= 2 for x in path)
    if row["reached"]:
        assert energy[-1] == 0 and row["family"] in ("torus", "klein") and r.name(path[-1][2].astype(np.int64)) == (row["family"], row["width"])


def table():
    rows = []
    for rule, n, count, limit in r.ARMS:
        for k in range(count):
            hit = {80: 0, 64: 10, 48: 18, 36: 22}[n] > k
            fam = "torus" if hit else "none"
            if rule == "curvature":
                fam = ("chain" if k < 5 else "torus") if hit else "none"
            rows.append(dict(rule=rule, n=n, seed=6000+k, reached=hit, sweeps={36: 1000, 48: 1000, 64: 2_000_000, 80: limit}[n] if hit else limit,
                             lowest=0., last=0., family=fam, width=8 if k < 7 else 6, block=4))
    return pd.DataFrame(rows)


def test_decisions():
    df = table()
    d = r.decide(df)
    assert all(v["passed"] for v in d.values()) and d["H064c"]["ratio"] is None
    df.loc[(df.n == 36) & (df.seed == 6000), "family"] = "chain"
    df.loc[(df.n == 64) & (df.seed == 6000), "reached"] = False
    df.loc[(df.n == 64) & (df.seed == 6001), "width"] = 6
    df.loc[(df.rule == "curvature") & (df.seed == 6000), "family"] = "torus"
    df.loc[(df.rule == "two-square") & (df.n == 48) & (df.seed < 6010), "sweeps"] = 2_900_000
    df.loc[(df.rule == "two-square") & (df.n == 48) & (df.seed > 6012), "reached"] = False
    df.loc[(df.n == 64) & (df.seed < 6020), ["reached", "sweeps"]] = [True, 5000]
    df.loc[(df.n == 64), "width"] = 6
    d = r.decide(df)
    assert not any(d[h]["passed"] for h in ("H064a", "H064c", "H064d", "H064e"))
    with pytest.raises(ValueError):
        r.decide(df.iloc[1:])
