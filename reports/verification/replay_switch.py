"""Replay the six experiments feeding the selected switch without editing archives."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CHECKS = {
    "m": {"snapshots": 90, "final_graphs": 18, "margin_count": 0},
    "n": {"probe_masks": 96, "first_updates": 12, "H049a_count": 0, "H049b_count": 0},
    "o": {"rank_checks": 1818, "update_checks": 1800, "H050b_count": 0},
    "p": {"perturbations": 3840, "H051a_certified": True, "H051b_count": 1},
    "q": {"graphs": 2, "D_retained": 4, "open_cases": []},
    "r": {"paths": 48, "exact_terminal_gaps": 96, "H053b": "observed",
          "minimal": {"010": "minimal", "100": "minimal"}},
}


def validate(letter, result):
    for key, expected in CHECKS[letter].items():
        value = result[key]
        if type(value) is not type(expected) or value != expected:
            raise ValueError(f"008{letter} {key} mismatch: {value!r} vs {expected!r}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--structure-only", action="store_true",
                        help="Check links and file presence only. Skip numerical verification.")
    args = parser.parse_args()
    graph = json.loads((ROOT / "knowledge/knowledge_graph.json").read_text(encoding="utf-8"))
    links = {(e["source"], e["target"]) for e in graph["edges"] if e["type"] == "Depends on"}
    previous = None
    for letter in CHECKS:
        name = "EXP-008" + letter
        if previous and ("exp:"+name, "exp:"+previous) not in links:
            raise ValueError(f"Missing dependency {name} -> {previous}")
        previous = name
        verifier = HERE / f"check_008{letter}.py"
        for path in (verifier, ROOT/"experiments"/name/"SPECIFICATION.md", ROOT/"results"/name/"summary.json"):
            if not path.is_file():
                raise FileNotFoundError(path)
    print("Dependency links and required files present. No numerical results verified yet.", flush=True)
    if args.structure_only:
        return
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONOPTIMIZE="0")
    for letter in CHECKS:
        output = subprocess.check_output([sys.executable, str(HERE/f"check_008{letter}.py")],
                                         cwd=ROOT, env=env, text=True)
        validate(letter, json.loads(output))
        print(f"EXP-008{letter} fresh replay passed", flush=True)


if __name__ == "__main__":
    main()
