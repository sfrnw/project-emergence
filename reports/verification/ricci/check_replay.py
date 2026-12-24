"""Cross-check paired replays without rewriting the experiment archives."""
import json
from pathlib import Path
import runpy

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def main():
    m = runpy.run_path(str(ROOT / "experiments/EXP-008l/run_exp008l.py"))
    for name in ("EXP-008k", "EXP-008l"):
        folders = (ROOT / "results" / name, HERE / name)
        tables = [pd.read_csv(p / "decisions.csv").set_index(["mode", "N", "seed"]).sort_index()
                  for p in folders]
        assert tables[0].index.equals(tables[1].index)
        assert tables[0].index.is_unique and len(tables[0]) == 72
        errors = [[], []]
        controls = 0
        for arm, n, seed in tables[0].index:
            filename = f"{arm}_{n}_{seed}.npz"
            with np.load(folders[0]/"weights"/filename) as old, np.load(folders[1]/"weights"/filename) as new:
                assert set(old.files) == set(new.files) == {f"ep{i}" for i in range(80, 121, 10)}
                if "ricci" not in arm:
                    for key in old.files:
                        np.testing.assert_array_equal(old[key], new[key])
                    controls += 1
                    continue
                for index, archive in enumerate((old, new)):
                    w = archive["ep120"]
                    matrices = [m["ollivier_ricci_matrix"](m["extract_top_3n"](x)[0])[0]
                                for x in (w, w[::-1, ::-1])]
                    errors[index].append(np.abs(matrices[0] - matrices[1][::-1, ::-1]).max())
        gate, = [c for c in tables[0] if c.startswith("pass_")]
        for table, folder in zip(tables, folders):
            summary = json.loads((folder/"summary.json").read_text(encoding="utf-8"))
            base = ((table.max_row_error <= .0085) & (table.lcc_cap >= .90)
                    & (table.retained_edge_frac >= .50) & (table.avg_clustering_120 <= .45)
                    & (table.ce_gain_full >= .015))
            if name.endswith("k"):
                base &= table.n_isolated_exact_k5_120 == 0
            else:
                base &= ((table.flat_edge_frac_120 >= .45) & (table.kap_std_120 <= .35)
                         & (table.n_embedded_k5_120 <= 2))
            np.testing.assert_array_equal(base, table[gate])
            for arm, group in table.groupby(level="mode"):
                per_size = group.groupby(level="N")[gate].sum().astype(int).tolist()
                key = "per_n_" + gate[5:] + "_passes"
                assert per_size == [summary["gates_by_mode"][arm][key][str(n)] for n in (36, 64, 100)]
                print(folder.parent.name, arm, per_size)
        print(name, "equal control runs", controls, "Ricci runs", len(errors[0]),
              "reversal max on archive and replay", [max(e) for e in errors])
        assert max(map(max, errors)) < 1e-10


if __name__ == "__main__":
    main()
