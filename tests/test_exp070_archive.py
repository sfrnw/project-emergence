"""Independent paired comparisons and counterexamples for the exchange paper."""
import csv
import json
import math
from pathlib import Path

import networkx as nx

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "results" / "EXP-070"


def test_paper_xii_direction_reversal():
    def energy(g):
        # Both bipartite classes have constant, opposite spins.
        return 4 * sum(math.comb(d, 2) for _, d in g.degree) - 28 * g.number_of_edges()

    assert energy(nx.complete_bipartite_graph(4, 4)) == -256
    assert energy(nx.complete_bipartite_graph(3, 5)) == -240
    assert energy(nx.cycle_graph(8)) == -192


def test_archived_paired_sign_tests():
    with (ARCHIVE / "runs.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    gates = json.loads((ARCHIVE / "summary.json").read_text(encoding="utf-8"))["gates"]
    by_key = {(r["arm"], int(r["n"]), int(r["seed"])): r for r in rows}
    assert len(by_key) == len(rows) == 46

    def sign(arm, sizes, measure):
        contrasts = [
            measure(by_key["lambda_hremd_local_2d", n, seed]) - measure(by_key[arm, n, seed])
            for n, count in sizes for seed in range(count)
        ]
        wins = sum(d > 0 for d in contrasts)
        losses = sum(d < 0 for d in contrasts)
        count = wins + losses
        p = sum(math.comb(count, k) for k in range(wins, count + 1)) / 2**count
        return wins, losses, p

    for name, measure in [
        ("m0", lambda r: int(r["abs_magnetization"] == "0")),
        ("d4", lambda r: round(float(r["frac_d4"]) * int(r["n"]))),
    ]:
        b = gates["H099b"]
        assert sign("single_replica_local_ref", [(36, 10), (48, 6)], measure) == (
            b[name + "_wins"], b[name + "_losses"], b[name + "_sign_p"]
        )
    for name, measure in [
        ("bip", lambda r: int(r["bipartite"] == "True")),
        ("rms", lambda r: -float(r["rms_kappa"])),
    ]:
        c = gates["H099c"]
        wins, losses, p = sign("lambda_hremd_spinless_ctrl", [(36, 6), (48, 4)], measure)
        assert wins == c[f"paired10_{name}_wins"] and p == c[f"paired10_{name}_p"]
        if name == "rms":
            assert losses == c["paired10_rms_losses"]
