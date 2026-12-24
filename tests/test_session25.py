"""EXP-008n paired endpoints, dependence controls and archived starting states."""
from pathlib import Path
import runpy

import numpy as np
import pandas as pd
import pytest

m = runpy.run_path(str(Path(__file__).resolve().parents[1] / "experiments/EXP-008n/run_exp008n.py"))


def test_disagreement_is_jaccard_distance():
    a = np.array([[True, True, False], [True, False, True]])
    assert m["disagreement"](a) == pytest.approx(2/3)
    with pytest.raises(ValueError):
        m["disagreement"]([a[0], np.zeros(3, bool)])


def test_paired_gates_are_joint_and_nonvacuous():
    df = pd.read_csv(m["OUT"] / "decisions.csv")
    df.loc[df.arm == "short", "disagreement"] = .5
    df.loc[df.arm == "long", ["disagreement", "retained"]] = [.25, .6]
    assert m["summarize"](df)["H049a_pass"]
    df.loc[df.seed < 2, "disagreement"] = 0.
    assert not m["summarize"](df)["H049a_pass"]
    with pytest.raises(ValueError):
        m["summarize"](df.iloc[1:])


def test_archived_initial_states_are_identical():
    for s in range(6):
        with np.load(m["m"]["OUT"]/f"L_{s}.npz") as baseline:
            for arm in ("short", "long"):
                with np.load(m["OUT"]/f"{arm}_{s}.npz") as z:
                    for key in ("W", "selected"):
                        np.testing.assert_array_equal(z[key][0], baseline[key][0])
                    np.testing.assert_array_equal(z["priority"], baseline["priority"])
                    assert z["probes"].shape == (8, 64, 64)
