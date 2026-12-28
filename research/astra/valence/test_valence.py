"""Regression checks for the four local statements and archived calculations."""
import json
from pathlib import Path
import networkx as nx
import pytest

import check
import cooling
import extension
import verify_sharp as sharp

HERE = Path(__file__).resolve().parent


def test_census_and_finite_checks():
    rows = check.run()
    assert rows == json.loads((HERE/"checks.json").read_text(encoding="utf-8"))
    assert [sum(r["connected"] for r in rows["census"] if r["n"] == n)
            for n in range(2, 7)] == [1, 4, 38, 728, 26704]


def test_diagonal_in_link_must_fail_even_if_cyclic_orders_exist():
    g = nx.convert_node_labels_to_integers(nx.grid_2d_graph(4, 6, periodic=True))
    with pytest.raises(ValueError, match="invalid link"):
        sharp.verify_sheet(g)
    with pytest.raises(ValueError, match="common-neighbor excess"):
        sharp.verify_sheet(nx.complete_bipartite_graph(4, 4))


def test_cube_and_quotient_challenges():
    sharp.main()


def test_residues():
    rows = extension.run()
    assert {row["n"] % 72 for row in rows} == set(range(72))
    assert sum(row["flow_edges"] for row in rows) == 924


def test_cooling_controls_and_archives():
    rows = cooling.run()
    assert len(rows) == 119
    assert {r["graph"] for r in rows[7:] if not r["failures"]} == {
        "EXP-036/no_cn2_af_ricci_sa_wolff_N36_s1",
        "EXP-036/no_cn2_af_ricci_sa_wolff_N36_s4",
        "EXP-038/pure_3term_eta00_N36_s0",
        "EXP-038/pure_3term_eta00_N36_s3",
    }
    assert all((r["gap"] == "0") == (r["failures"] == 0) for r in rows)
