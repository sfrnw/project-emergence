"""Generate Session 23 figure for EXP-007l (H047a / H047b)."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "visualizations" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    res_dir = ROOT / "results" / "EXP-007l"
    summary = json.loads((res_dir / "summary.json").read_text(encoding="utf-8"))
    scat = summary["phase2_scattering"]

    fig, axes = plt.subplots(1, 3, figsize=(16.4, 5.1), dpi=160)
    order = ["critters", "c4comp_1_0_0_3", "c4comp_1_1_0_3", "conway_life", "highlife"]
    labels = [
        f"Critters\n(Closed 1c)\nn={scat['critters']['n_unique_classes']}",
        f"c4comp 1_0_0_3\n(Open 1c, r2d=0)\nn={scat['c4comp_1_0_0_3']['n_unique_classes']}",
        f"c4comp 1_1_0_3\n(Open 1c, r2d=1)\nn={scat['c4comp_1_1_0_3']['n_unique_classes']}",
        f"Conway Life\n(Dissipative)\nn={scat['conway_life']['n_unique_classes']}",
        f"HighLife\n(Dissipative)\nn={scat['highlife']['n_unique_classes']}",
    ]
    x = np.arange(len(order))

    # Panel A: Exact 2-to-2 Elastic Pair Survival vs Free 1-Cell Photon Emission
    ax = axes[0]
    w = 0.36
    pair_r = [100.0 * scat[r]["unique_pair_rate"] for r in order]
    phot_r = [100.0 * scat[r]["unique_photon_rate"] for r in order]
    b1 = ax.bar(x - w / 2, pair_r, width=w, color="#2563eb", edgecolor="#1e293b", lw=0.7, label="Exact 2-to-2 Elastic Pair (%)")
    b2 = ax.bar(x + w / 2, phot_r, width=w, color="#f97316", edgecolor="#1e293b", lw=0.7, label="Free 1-Cell Photon Emission (%)")
    for b, v in zip(b1, pair_r):
        ax.text(b.get_x() + b.get_width() / 2, v + 2.0, f"{v:.0f}%", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#1d4ed8")
    for b, v in zip(b2, phot_r):
        ax.text(b.get_x() + b.get_width() / 2, v + 2.0, f"{v:.0f}%", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#c2410c")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=7.1)
    ax.set_ylim(0, 118)
    ax.set_ylabel("Percentage of Unique Symmetry Classes")
    ax.set_title("A. Kinematic 1-Cell Radiation-Channel Trade-Off")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=7.2, loc="upper right")

    # Panel B: Complete Physical Scattering Taxonomy (192x192 Collision-Relative)
    ax = axes[1]
    ch_spec = [
        ("exact_unperturbed_recovery", "#059669", "Exact Recovery"),
        ("exact_full_pair", "#2563eb", "Exact 2-to-2 Pair"),
        ("single_orbit_plus_oscillator", "#eab308", "1 Glider + Oscillator"),
        ("single_orbit_plus_1cell_photons", "#f97316", "1 Bar + 1-Cell Photons"),
        ("dissociation_into_1cell_photons", "#dc2626", "Full Dissoc. -> 1-Cell Photons"),
        ("single_orbit_plus_recoil_or_debris", "#a855f7", "1 Glider + Recoil"),
        ("annihilation_or_trapping", "#64748b", "Annihilation / Trapping"),
    ]
    bottom = np.zeros(len(order))
    for key, col, lbl in ch_spec:
        vals = np.array([
            scat[r]["unique_channel_counts"].get(key, 0) / float(scat[r]["n_unique_classes"])
            for r in order
        ])
        if vals.sum() > 0:
            ax.bar(x, vals, bottom=bottom, color=col, edgecolor="#1e293b", lw=0.6, label=lbl)
            bottom += vals
    tot_dis = sum(int(scat[r]["classifier_disagreements"]) for r in order)
    tot_intra = sum(int(scat[r]["intra_class_disagreements"]) for r in order)
    dis_lbl = "Disagreement" if tot_dis == 1 else "Disagreements"
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=7.1)
    ax.set_ylim(0, 1.18)
    ax.set_ylabel("Fraction of Unique Symmetry Collision Classes")
    ax.set_title(f"B. 192x192 Collision-Relative Taxonomy ({tot_dis} {dis_lbl}, {tot_intra} Intra-D4)")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=6.5, loc="upper right", framealpha=0.92)

    # Panel C: All Verification Gates (Dynamic from summary.json)
    ax = axes[2]
    n_zero_dis = sum(1 for r in order if int(scat[r]["classifier_disagreements"]) == 0 and int(scat[r]["intra_class_disagreements"]) == 0)
    null_ok_rate = 1.0 - summary["phase1_nulls"]["raw_fp_of_120"] / 120.0
    b0_by = summary["phase1_bystanders"]["by_rule"]
    b0_rate = sum(v["exact_unperturbed"] for v in b0_by.values()) / float(sum(v["n"] for v in b0_by.values()))
    open_phot = 0.5 * (scat["c4comp_1_0_0_3"]["unique_photon_rate"] + scat["c4comp_1_1_0_3"]["unique_photon_rate"])
    c_labels = [
        "Null Immunity\n(120/120)",
        "Exact-Size\nBystanders\n(58/58)",
        f"0-Disagree &\nD4-Inv\n({n_zero_dis}/5 Rules)",
        "Critters\nAny Soliton",
        "Open-1c\nPhotons",
        "Life/HL\nExact Pairs",
    ]
    c_vals = [null_ok_rate, b0_rate, n_zero_dis / 5.0, scat["critters"]["unique_any_rate"], open_phot, scat["conway_life"]["unique_pair_rate"]]
    c_cols = ["#16a34a", "#16a34a", "#16a34a" if n_zero_dis == 5 else "#eab308", "#2563eb", "#f97316", "#64748b"]
    xc = np.arange(len(c_labels))
    bars = ax.bar(xc, c_vals, color=c_cols, edgecolor="#1e293b", lw=0.7)
    for b, v in zip(bars, c_vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.03, f"{100*v:.0f}%", ha="center", va="bottom", fontsize=8.0, fontweight="bold")
    ax.set_xticks(xc)
    ax.set_xticklabels(c_labels, fontsize=7.1)
    ax.set_ylim(0, 1.18)
    ax.set_ylabel("Rate / Fraction")
    ax.set_title("C. Verification Gates & Kinematic Contrast")
    ax.grid(axis="y", alpha=0.25)

    fig.suptitle(
        f"EXP-007l (H047a={'PASS' if summary['gates']['H047a_pass'] else 'FAIL'}, H047b={'PASS' if summary['gates']['H047b_pass'] else 'FAIL'}): Precursor-Guarded Collision-Relative 192x192 Radiation Law",
        fontsize=10.2,
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp007l_certified_radiation_law.png")
    plt.close(fig)
    print("Generated Session 23 figure successfully!")


if __name__ == "__main__":
    main()
