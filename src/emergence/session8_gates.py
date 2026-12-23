"""Recompute the Session 8 decision record from individual trials."""

from pathlib import Path
import json

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

ROOT = Path(__file__).resolve().parents[2] / "results"
PRIMARY = (36, 64, 100)
PRIORS = ("adaptive_fiedler_mi", "const_fiedler_mi", "kirchhoff_reff_mi")


def spectral_gates(trials):
    """Report each finite-size failure separately. Size 144 is held out."""
    required = ["lcc_fraction_active", "weighted_spectral_gap", "frac_nodes_in_k5",
                "avg_clustering_active", "oos_ce_gain_bits", "lcc_diameter_active"]
    data = trials[trials.N.isin(PRIMARY)]
    for mode in (*PRIORS, "random_4reg_ctrl", "fixed_2d_torus_ref", "birkhoff_box_cap_mi_ep120"):
        part = data[data["mode"] == mode]
        if (len(part) != 18 or set(zip(part.N, part.seed)) != {(n, i) for n in PRIMARY for i in range(6)}
                or not np.isfinite(part[required]).all().all() or not (part.n_epochs == 120).all()):
            raise ValueError(f"Incomplete primary trial grid for {mode}")
    grouped = data.groupby(["mode", "N"])[required]
    means = grouped.mean()
    slopes = {name: float(np.polyfit(np.log(PRIMARY), np.log(frame.lcc_diameter_active), 1)[0])
              for name, frame in means.groupby(level=0)}
    gates = {}
    for mode in PRIORS:
        x = means.loc[mode]
        criteria = {
            "connected": x.lcc_fraction_active >= 0.98,
            "gap": x.weighted_spectral_gap >= 0.005,
            "cliques": x.frac_nodes_in_k5 < 0.25,
            "clustering": x.avg_clustering_active < 0.55,
            "prediction": x.oos_ce_gain_bits >= 0.015,
        }
        misses = {key: values.index[~values].tolist() for key, values in criteria.items()}
        scaling = slopes[mode] >= 0.40 and slopes[mode] > slopes["random_4reg_ctrl"]
        gates[mode] = {"missed_sizes": misses, "scaling_pass": scaling,
                       "joint_pass": bool(scaling and not any(misses.values()))}
    return {"primary_sizes": PRIMARY, "diameter_slopes": slopes, "modes": gates,
            "passes": any(row["joint_pass"] for row in gates.values()),
            "seed_ranges": grouped.agg(["min", "max"]).to_dict(orient="tight")}


def object_gates(df):
    controls = ("iid_white_noise_null", "random_bs_null", "margolus_gas")
    if len(df) != 180 or df.duplicated(["rule", "regime", "seed"]).any():
        raise ValueError("Incomplete object trial grid")
    groups = df.groupby(["regime", "rule"]).n_active_coherent
    comparisons = {}
    for regime in ("uniform_soup_d12", "vacuum_droplet"):
        targets = ["conway_life", "highlife"]
        if regime == "vacuum_droplet":
            targets.append("margolus_critters")
        for target in targets:
            for null in controls:
                x, y = (groups.get_group((regime, rule)) for rule in (target, null))
                p = mannwhitneyu(x, y, alternative="greater").pvalue
                comparisons[f"{regime}/{target}/{null}"] = float(p)
    noise = df[df.rule == controls[0]]
    return {"noise_candidates": int(noise.n_active_coherent.sum()),
            "noise_zero": bool((noise.n_active_coherent == 0).all()),
            "random_bs_pass": bool((groups.mean().xs(controls[1], level=1) < .25).all()),
            "comparison_p": comparisons, "contrasts_pass": max(comparisons.values()) < .0001,
            "interaction": "missing unbiased contact test"}


def evaluate():
    return {
        "H031": spectral_gates(pd.read_csv(ROOT / "EXP-008g/exp008g_trials.csv")),
        "H032": {version: object_gates(pd.read_csv(ROOT / "EXP-007f" / folder / "exp007f_trials.csv"))
                 for version, folder in (("initial24", ""), ("replay28", "census28"))},
    }


if __name__ == "__main__":
    (ROOT / "session8_gates.json").write_text(json.dumps(evaluate(), indent=2, allow_nan=False) + "\n",
                                               encoding="utf-8")
