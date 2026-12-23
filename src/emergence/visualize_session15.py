"""Generate Session 15 figure for EXP-008k (H039a/H039b)."""

from __future__ import annotations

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
    df = pd.read_csv(ROOT / "results" / "EXP-008k" / "summary_table.csv")
    Ns = [36, 64, 100]
    styles = [
        ("ricci_flow_mi_mild", "Ricci Flow (γ=0.8)", "#16a34a", "o-"),
        ("ricci_flow_mi_strong", "Ricci Flow (γ=1.6)", "#2563eb", "s-"),
        ("const_fiedler_mi", "Const Fiedler (global)", "#7c3aed", "^--"),
        ("birkhoff_box_cap_mi_ep120", "Baseline Box-MI", "#64748b", "d:"),
    ]

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.6), dpi=160)

    # Panel A: 5-Epoch Persistent Intersection LCC (G_cap)
    ax = axes[0]
    for mode, lbl, col, fmt in styles:
        sub = df[df["mode"] == mode].sort_values("N")
        ax.plot(sub["N"], sub["lcc_cap"], fmt, color=col, lw=2.2, label=lbl)
    ax.axhline(0.90, color="#dc2626", linestyle=":", lw=1.2, label="H039a gate (0.90)")
    ax.set_xticks(Ns)
    ax.set_ylim(-0.04, 1.08)
    ax.set_xlabel("System Size N")
    ax.set_ylabel("5-Epoch Persistent Intersection LCC")
    ax.set_title("A. Continuous 5-Checkpoint Connectivity")
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=7.8)

    # Panel B: Clustering & Curvature Flattening (ep=120)
    ax = axes[1]
    for mode, lbl, col, fmt in styles:
        sub = df[df["mode"] == mode].sort_values("N")
        ax.plot(sub["N"], sub["avg_clustering_120"], fmt, color=col, lw=2.2, label=lbl)
    ax.axhline(0.45, color="#dc2626", linestyle=":", lw=1.2, label="H039a ceiling (0.45)")
    ax.set_xticks(Ns)
    ax.set_ylim(-0.04, 1.02)
    ax.set_xlabel("System Size N")
    ax.set_ylabel("Active Clustering Coefficient (ep=120)")
    ax.set_title("B. K5-Clique Suppression via Local Ricci Flow")
    ax.grid(True, alpha=0.25)

    # Panel C: Held-Out CE Gain vs Wishart-Debiased Area Compression at N=100
    ax = axes[2]
    d100 = df[df["N"] == 100]
    for mode, lbl, col, fmt in styles:
        sub = d100[d100["mode"] == mode]
        if sub.empty:
            continue
        r = sub.iloc[0]
        ax.scatter(r["eta_area_debiased"], r["ce_gain_full"], s=130, color=col, edgecolor="black", label=lbl, zorder=4)
        ax.annotate(f"κ={r['mean_ricci_kappa_120']:+.2f}, d={r['lcc_diameter_120']:.1f}", (r["eta_area_debiased"], r["ce_gain_full"]), textcoords="offset points", xytext=(6, 4), fontsize=7.5)
    ax.axvline(0.40, color="#16a34a", linestyle="--", lw=1.1)
    ax.axhline(0.015, color="#dc2626", linestyle=":", lw=1.1)
    ax.set_xlabel("Wishart-Debiased Area Ratio η(N/2) at N=100")
    ax.set_ylabel("Held-Out Full CE Gain (bits)")
    ax.set_title("C. Geometry vs Predictive Locality (N=100)")
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=7.5, loc="lower left")

    fig.suptitle("EXP-008k (H039a/H039b): Strictly Local Entropic-OT Ollivier–Ricci Curvature Flow Plasticity", fontsize=11.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp008k_ricci_flow_plasticity.png")
    plt.close(fig)
    print("Generated Session 15 figure successfully!")


if __name__ == "__main__":
    main()
