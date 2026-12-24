"""Supplementary checks only. See reports/verification/objects/PROTOCOL.md."""

from __future__ import annotations

from collections import Counter
import json

import numpy as np
import pandas as pd

import run_exp007h as h

OUT = h.OUT_DIR / "independent_sources"


def stream(rule_index: int, run: int, purpose: int) -> np.random.Generator:
    seed = np.random.SeedSequence([717, 17, 1, rule_index, run, purpose])
    return np.random.default_rng(seed)


def verified_tracks(fg, rule):
    raw, verified = h.census_tracks(fg, rule)
    return len(raw), verified


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rules = {r["rule_id"]: r for r in h.build_benchmark_rules()}
    sources = set()
    census, scattering = [], []
    summary = {"analysis": "exploratory follow-up", "benchmarks": {}}
    for idx, rid in enumerate(("critters", "conway_life")):
        rule = rules[rid]
        families = Counter()
        exemplars = {}
        for run in range(30):
            initial = h.make_localized_droplet(64, 64, 20, .35, stream(idx, run, 0))
            sources.add(initial.tobytes())
            fg = h.to_foreground_traj(h.evolve_rule(initial, rule, 180), rule)
            count, tracks = verified_tracks(fg, rule)
            perm = stream(idx, run, 1).permutation(len(fg[40::2]))
            shuffled = np.zeros_like(fg)
            shuffled[40::2] = fg[40::2][perm]
            null_count, null_tracks = verified_tracks(shuffled, rule)
            census.append(dict(rule=rid, run=run, raw=count, verified=len(tracks),
                               shuffled_raw=null_count, shuffled_verified=len(null_tracks)))
            for tr in tracks:
                fid = tr["family_id"]
                families[fid] += 1
                exemplars.setdefault(fid, (run, tr))

        result = {"verified_family_counts": dict(families), "scattering": None}
        summary["benchmarks"][rid] = result
        if not families:
            continue
        top = min(families, key=lambda fid: (-families[fid], fid))
        run, template = exemplars[top]
        rows = h.run_two_body_scattering_for_rule(rule, template)
        scattering.extend(rows)
        off = [r for r in rows if r["arm_kind"] == "off_path"]
        contacts = [r for r in rows if r["arm_kind"] == "collision_sweep" and r["true_contact"]]
        result["scattering"] = {
            "source_run": run,
            "template": {k: v for k, v in template.items() if k != "mask"},
            "off_path_cases": len(off),
            "off_path_contacts": sum(r["true_contact"] for r in off),
            "contact_cases": len(contacts),
            "any_mobile": sum(r["any_mobile_soliton_survived"] for r in contacts),
            "same_family_pair": sum(r["two_body_elastic_pair_survival"] for r in contacts),
            "max_mass_error": max(r["max_mass_error"] for r in rows),
        }
    if len(sources) != 60:
        raise ValueError("Duplicate initial state in shuffled null calibration")
    df = pd.DataFrame(census)
    summary["unique_sources"] = len(sources)
    summary["shuffled_raw_positive_runs"] = int((df.shuffled_raw > 0).sum())
    df.to_csv(OUT / "census.csv", index=False)
    pd.DataFrame(scattering).to_csv(OUT / "scattering.csv", index=False)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(df.groupby("rule").sum(numeric_only=True))
    print(summary)


if __name__ == "__main__":
    main()
