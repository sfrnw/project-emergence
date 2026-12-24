"""Generate Session 18 figure for EXP-007i (H042a / H042b)."""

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
    res_dir = ROOT / "results" / "EXP-007i"
    summary = json.loads((res_dir / "summary.json").read_text(encoding="utf-8"))
    scat = summary["phase2_scattering_summary"]
    held = summary["phase1_summary"]["held_out_confirmation"]

    fig, axes = plt.subplots(1, 3, figsize=(16.0, 5.0), dpi=160)

    # Panel A: Phase 1 Held-Out Spontaneous Composite Solitons (20 droplets vs 20 uniform) + 0/120 Nulls
    ax = axes[0]
    p1_rules = ["critters", "c4comp_3_0_0_1", "c4comp_1_1_0_3", "conway_life", "highlife"]
    p1_labels = ["Critters\n(0,0,0,2)", "c4comp\n(3,0,0,1)", "c4comp\n(1,1,0,3)", "Life\nB3/S23", "HighLife\nB36/S23", "Nulls\n(n=120)"]
    d_vals = [held[r]["droplet_mean_vac"] for r in p1_rules] + [0.0]
    u_vals = [held[r]["uniform_mean_vac"] for r in p1_rules] + [0.0]
    x = np.arange(len(p1_labels))
    w = 0.36
    b1 = ax.bar(x - w / 2, d_vals, width=w, color="#2563eb", edgecolor="#1e293b", lw=0.7, label="Droplet (n=20)")
    b2 = ax.bar(x + w / 2, u_vals, width=w, color="#94a3b8", edgecolor="#1e293b", lw=0.7, label="Uniform / Null")
    for bar, v in zip(b1, d_vals):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.05, f"{v:.2f}", ha="center", va="bottom", fontsize=7.5, fontweight="bold")
    for bar, v in zip(b2, u_vals):
        if v > 0 or bar is b2[-1]:
            ax.text(bar.get_x() + bar.get_width() / 2, v + 0.05, f"{v:.2f}", ha="center", va="bottom", fontsize=7.0, color="#475569")
    ax.set_xticks(x)
    ax.set_xticklabels(p1_labels, fontsize=7.5)
    ax.set_ylim(0, 2.85)
    ax.set_ylabel("Mean Vacuum-Verified Composite Solitons / Run")
    ax.set_title("A. 128 C4-Comp Screen (6/128 Hits) & 0/120 Nulls")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=7.5, loc="upper right")

    # Panel B: Centered Zero-Truncation Unique D4/C4+Exchange Scattering Channels
    ax = axes[1]
    rules_b = ["critters", "c4comp_1_1_0_3", "conway_life", "highlife"]
    labels_b = [
        f"Critters\n(n={scat['critters']['n_unique_d4_exchange_classes']})",
        f"c4comp 1_1_0_3\n(n={scat['c4comp_1_1_0_3']['n_unique_d4_exchange_classes']})",
        f"Life\n(n={scat['conway_life']['n_unique_d4_exchange_classes']})",
        f"HighLife\n(n={scat['highlife']['n_unique_d4_exchange_classes']})",
    ]
    ch_order = [
        ("exact_unperturbed_recovery", "#059669", "Exact Recovery"),
        ("exact_full_pair", "#2563eb", "Exact 2-to-2 Pair"),
        ("single_orbit_plus_oscillator", "#f59e0b", "1 Glider + Oscillator"),
        ("single_orbit_plus_debris_or_recoil", "#a855f7", "1 Glider + Recoil/Debris"),
        ("annihilation_or_trapping", "#64748b", "Annihilation / Trapping"),
    ]
    xb = np.arange(len(rules_b))
    bottom = np.zeros(len(rules_b))
    for ch_key, col, ch_lbl in ch_order:
        fracs = np.array([
            scat[r]["unique_channel_counts"].get(ch_key, 0) / float(scat[r]["n_unique_d4_exchange_classes"])
            for r in rules_b
        ])
        ax.bar(xb, fracs, bottom=bottom, color=col, edgecolor="#1e293b", lw=0.7, label=ch_lbl)
        bottom += fracs
    for i, r in enumerate(rules_b):
        p_rate = 100.0 * scat[r]["unique_pair_rate"]
        a_rate = 100.0 * scat[r]["unique_any_rate"]
        ax.text(i, 1.02, f"any {a_rate:.1f}%\npair {p_rate:.1f}%", ha="center", va="bottom", fontsize=7.5, fontweight="bold")
    ax.set_xticks(xb)
    ax.set_xticklabels(labels_b, fontsize=7.8)
    ax.set_ylim(0, 1.22)
    ax.set_ylabel("Fraction of Unique Symmetry Collision Classes")
    ax.set_title("B. Centered Zero-Truncation Scattering (Full-Orbit)")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=7.0, loc="lower right", framealpha=0.92)

    # Panel C: Gate B0+ Multi-Rule Bystander Immunity & Per-Assignment vs Unique Rates
    ax = axes[2]
    b0 = summary["phase2_bystander_gate_b0_plus"]["by_rule"]
    c_labels = ["Life\nBystanders\n(n=23)", "HighLife\nBystanders\n(n=23)", "Critters\nBystanders\n(n=12)", "Critters\nUnique\nPair", "c4comp\nUnique\nPair", "Life/HL\nUnique\nPair"]
    c_vals = [
        b0["conway_life"]["exact_unperturbed"] / b0["conway_life"]["n"],
        b0["highlife"]["exact_unperturbed"] / b0["highlife"]["n"],
        b0["critters"]["exact_unperturbed"] / b0["critters"]["n"],
        scat["critters"]["unique_pair_rate"],
        scat["c4comp_1_1_0_3"]["unique_pair_rate"],
        scat["conway_life"]["unique_pair_rate"],
    ]
    c_cols = ["#16a34a", "#16a34a", "#16a34a", "#2563eb", "#dc2626", "#64748b"]
    xc = np.arange(len(c_labels))
    bars_c = ax.bar(xc, c_vals, color=c_cols, edgecolor="#1e293b", lw=0.7)
    for bar, v in zip(bars_c, c_vals):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.03, f"{100*v:.1f}%", ha="center", va="bottom", fontsize=7.5, fontweight="bold")
    ax.set_xticks(xc)
    ax.set_xticklabels(c_labels, fontsize=7.3)
    ax.set_ylim(0, 1.18)
    ax.set_ylabel("Rate / Fraction")
    ax.set_title("C. Gate B0+ (58/58) & Reversibility Counterexample")
    ax.grid(axis="y", alpha=0.25)

    fig.suptitle(
        "EXP-007i: 2 Novel Chiral C4-Comp Classes; Critters (5/9 Pairs) vs Reversible Counterexample c4comp_1_1_0_3 (0/6 Pairs) & Life/HighLife (0/45)",
        fontsize=10.2,
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp007i_complete_scattering_census.png")
    plt.close(fig)
    print("Generated Session 18 figure successfully!")


if __name__ == "__main__":
    main()
