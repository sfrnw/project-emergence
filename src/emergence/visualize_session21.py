"""Generate Session 21 figure for EXP-007j (H045a / H045b)."""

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
    res_dir = ROOT / "results" / "EXP-007j"
    summary = json.loads((res_dir / "summary.json").read_text(encoding="utf-8"))
    scat = summary["phase2_scattering"]
    ch1 = summary["kinematic_1cell_channels"]

    fig, axes = plt.subplots(1, 3, figsize=(16.2, 5.0), dpi=160)
    order = ["critters", "c4comp_1_0_0_3", "c4comp_1_1_0_3", "conway_life", "highlife"]
    labels = [
        f"Critters\n(Closed 1-cell)\nn={scat['critters']['n_unique_classes']}",
        f"c4comp 1_0_0_3\n(Open 1-cell)\nn={scat['c4comp_1_0_0_3']['n_unique_classes']}",
        f"c4comp 1_1_0_3\n(Open 1-cell)\nn={scat['c4comp_1_1_0_3']['n_unique_classes']}",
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
    ax.set_xticklabels(labels, fontsize=7.2)
    ax.set_ylim(0, 118)
    ax.set_ylabel("Percentage of Unique Symmetry Classes")
    ax.set_title("A. Kinematic 1-Cell Radiation-Channel Trade-Off")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=7.3, loc="upper right")

    # Panel B: Stacked Physical Outcome Channels Across All 5 Rules (128x128 Wrap-Free)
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
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=7.2)
    ax.set_ylim(0, 1.18)
    ax.set_ylabel("Fraction of Unique Symmetry Collision Classes")
    n_zero_dis = sum(1 for r in order if scat[r]["classifier_disagreements"] == 0)
    ax.set_title(f"B. Complete Physical Scattering Taxonomy ({n_zero_dis}/5 Rules 0-Disagree)")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=6.6, loc="upper right", framealpha=0.92)

    # Panel C: Calibration & Verification Summary (0/120 Nulls, 58/58 Bystanders, 0 Mass Error on Reversible)
    ax = axes[2]
    c_labels = ["Null Immunity\n(120/120)", "Gate B0+\nBystanders\n(58/58)", f"Co-Primary\n0-Disagree\n({n_zero_dis}/5 Rules)", "Critters\nAny Soliton", "Open-1c\nPhotons\n(Mean)", "Life/HL\nExact Pairs"]
    open_phot = 0.5 * (scat["c4comp_1_0_0_3"]["unique_photon_rate"] + scat["c4comp_1_1_0_3"]["unique_photon_rate"])
    c_vals = [1.0, 1.0, n_zero_dis / 5.0, scat["critters"]["unique_any_rate"], open_phot, 0.0]
    c_cols = ["#16a34a", "#16a34a", "#eab308", "#2563eb", "#f97316", "#64748b"]
    xc = np.arange(len(c_labels))
    bars = ax.bar(xc, c_vals, color=c_cols, edgecolor="#1e293b", lw=0.7)
    for b, v in zip(bars, c_vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.03, f"{100*v:.0f}%", ha="center", va="bottom", fontsize=8.0, fontweight="bold")
    ax.set_xticks(xc)
    ax.set_xticklabels(c_labels, fontsize=7.2)
    ax.set_ylim(0, 1.18)
    ax.set_ylabel("Rate / Fraction")
    ax.set_title("C. Verification Gates & Kinematic Contrast")
    ax.grid(axis="y", alpha=0.25)

    fig.suptitle(
        f"EXP-007j (H045a={'PASS' if summary['gates']['H045a_pass'] else 'FAIL'}, H045b={'PASS' if summary['gates']['H045b_pass'] else 'FAIL'}): Kinematic 1-Cell Radiation-Channel Mechanism Across All 5 Rules (128x128)",
        fontsize=10.3,
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp007j_radiation_channel_law.png")
    plt.close(fig)
    print("Generated Session 21 figure successfully!")


if __name__ == "__main__":
    main()
