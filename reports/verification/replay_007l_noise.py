"""Post hoc execution of all five vacuum filters on each original IID history."""
from pathlib import Path
import runpy
import numpy as np

def replay():
    root = Path(__file__).resolve().parents[2]
    sim = runpy.run_path(str(root / "experiments/EXP-007l/run_exp007l.py"))
    rules = sim["sim7j"].build_five_rules()
    seeds = np.random.SeedSequence([723, 22]).spawn(2)[1].spawn(3)
    print("density,rep,rule_id,vac_tracks")
    for p, stream in zip((.05, .15), seeds[:2], strict=True):
        for rep, seed in enumerate(stream.spawn(30)):
            fg = (np.random.default_rng(seed).random((181, 64, 64)) < p).astype(np.uint8)
            for rule in rules:
                tracks = sim["detect_composite_solitons_v3"](
                    fg, rule, t_start=40, t_end=180, l_min=32)
                print(p, rep, rule["rule_id"], len(tracks), sep=",")

if __name__ == "__main__":
    replay()
