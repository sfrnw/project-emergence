"""Generate Session 17 figure for EXP-007h (H041a/H041b)."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "visualizations" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    res_dir = ROOT / "reports" / "verification" / "objects" / "corrected"
    summary = json.loads((res_dir / "summary.json").read_text(encoding="utf-8"))
    orbits = pd.read_csv(res_dir / "full_orbits.csv")
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.7), dpi=160)
    ax = axes[0]
    rules = ["critters", "conway_life"]
    means = summary["phase2_confirmation"]
    labels = ["Critters\ndroplet", "Critters\nuniform", "Life\ndroplet", "Life\nuniform"]
    vals = [means[r][kind + "_mean_vac"] for r in rules for kind in ("droplet", "uniform")]
    bars = ax.bar(labels, vals, color=["#2563eb", "#93c5fd", "#16a34a", "#86efac"])
    ax.bar_label(bars, fmt="%.2f", padding=4)
    ax.set_ylim(0, max(vals) * 1.22 + 0.05)
    ax.set_ylabel("Mean verified tracks per run")
    ax.set_title("A. Held-out histories (20 per condition)")
    ax.grid(axis="y", alpha=0.25)

    # Panel B: Gate B0 Bystander Immunity Calibration (Conway Life)
    ax = axes[1]
    b0 = summary["phase3_gate_b0_calibration"]["arm_summary"]
    arms = ["session11_bystander", "sham", "off_path", "single", "internal", "block"]
    arm_labels = ["23 Inert\nBystanders", "Sham", "Off-Path", "Single", "Internal\nDamage", "2x2 Block\nImpact"]
    contact_rate = [b0[a]["true_contacts"] / b0[a]["n"] for a in arms]
    recov_rate = [b0[a]["exact_unperturbed"] / b0[a]["n"] for a in arms]
    x = np.arange(len(arms))
    w = 0.36
    ax.bar(x - w / 2, contact_rate, width=w, color="#dc2626", label="True Contact Rate", edgecolor="#1e293b", lw=0.7)
    ax.bar(x + w / 2, recov_rate, width=w, color="#16a34a", label="Exact Unperturbed Recovery", edgecolor="#1e293b", lw=0.7)
    ax.set_xticks(x)
    ax.set_xticklabels(arm_labels, fontsize=7.5)
    ax.set_ylim(0, 1.18)
    ax.set_ylabel("Fraction of Placements")
    calibration = b0[arms[0]]
    ax.set_title(f"B. Life bystanders ({calibration['true_contacts']}/{calibration['n']} contacts)")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=7.5, loc="upper right")

    ax = axes[2]
    col = orbits[orbits["true_contact"] == 1]
    groups = [col[col.rule_id == rule] for rule in rules]
    x = np.arange(2)
    for dx, field, label, color in [
        (-.18, "any_full_orbit", "At least one orbit", "#2563eb"),
        (.18, "exact_full_pair", "Full pair", "#0f766e"),
    ]:
        bars = ax.bar(x + dx, [g[field].mean() for g in groups], width=.36, color=color, label=label)
        ax.bar_label(bars, labels=[f"{g[field].sum()}/{len(g)}" for g in groups], padding=4)
    ax.set_xticks(x, ["Critters", "Life"])
    ax.set_ylim(0, 1.24)
    ax.set_ylabel("Fraction of contact cases")
    ax.set_title("C. Exact outgoing orbits at ticks 56–96")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=8, loc="upper right")
    screen = summary["phase1_summary"]
    fig.suptitle(
        f"EXP-007h   |   Post hoc detector correction   ·   "
        f"{screen['c4_rules_with_composite_solitons']}/{screen['c4_rules_screened']} C4 rules with detections"
        "   ·   Deterministic collision cases",
        fontsize=12, fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp007h_c4_soliton_scattering.png")
    plt.close(fig)
    print("Generated Session 17 figure successfully!")


if __name__ == "__main__":
    main()
