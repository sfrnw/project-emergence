"""EXP-008s conditional pairing, missing cases and disjoint joint hits."""
from pathlib import Path
import runpy

import numpy as np
import pandas as pd
import pytest

m = runpy.run_path(str(Path(__file__).resolve().parents[1]/"experiments/EXP-008s/run_exp008s.py"))


def test_reject_incomplete_history():
    df = pd.read_csv(m["OUT"]/"decisions.csv")
    with pytest.raises(ValueError):
        m["summarize"](df.iloc[1:])


def test_disjoint_hits_with_equal_rates():
    df = pd.read_csv(m["OUT"]/"decisions.csv")
    joint = df.pivot(index=["length","seed"],columns="arm",values="own").all(axis=1)
    assert joint.sum()==2
    assert len(set(joint[joint].index.get_level_values("seed")))==2
    summary = m["summarize"](df)
    assert summary["change_mean"]==0 and summary["change_sd"]>0
    assert not summary["H054b_pass"]


def test_edge_pattern_is_exclusive():
    df = pd.read_csv(m["OUT"]/"decisions.csv")
    assert not df.whole.any()
    with np.load(m["OUT"]/"data.npz") as z:
        a = z["selected"]
        assert a.shape==(32,2,2,64,64)
        old,new = a[...,14,47],a[...,41,47]
        expected = np.where(np.arange(2)[None,:,None]==0,new & ~old,old & ~new)
        np.testing.assert_array_equal(expected.ravel(),df.own.to_numpy())
