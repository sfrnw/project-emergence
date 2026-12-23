"""Generate Session 16 figure for EXP-008l (H040a/H040b)."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "visualizations" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    df = pd.read_csv(ROOT / "results" / "EXP-008l" / "summary_table.csv")
    Ns = [36, 64, 100]
    styles = [
        ("ricci_quad_flat_sym", "Quad Flat Sym (-2.5κ²)", "#16a34a", "o-"),
        ("ricci_quad_flat_asym", "Quad Flat Asym (-3κ+²-0.8κ-²)", "#2563eb", "s-"),
        ("ricci_mono_mid", "Mono Mid (-1.15κ)", "#7c3aed", "^--"),
        ("birkhoff_box_cap_mi_ep120", "Baseline Box-MI", "#64748b", "d:"),
    ]

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.6), dpi=160)

    ax = axes[0]
    for mode, lbl, col, fmt in styles:
        sub = df[df["mode"] == mode].sort_values("N")
        ax.plot(sub["N"], sub["flat_edge_frac_120"], fmt, color=col, lw=2.2, label=lbl)
    ax.axhline(0.45, color="#dc2626", linestyle=":", lw=1.2, label="H040a flat gate (0.45)")
    ax.set_xticks(Ns)
    ax.set_ylim(-0.04, 1.05)
    ax.set_xlabel("System Size N")
    ax.set_ylabel("Flat Edge Fraction (|κ_OR| ≤ 0.15)")
    ax.set_title("A. True Flatness vs Bimodal Cancellation")
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=7.5)

    ax = axes[1]
    for mode, lbl, col, fmt in styles:
        sub = df[df["mode"] == mode].sort_values("N")
        ax.plot(sub["N"], sub["lcc_cap"], fmt, color=col, lw=2.2, label=lbl)
    ax.axhline(0.90, color="#dc2626", linestyle=":", lw=1.2, label="H040a gate (0.90)")
    ax.set_xticks(Ns)
    ax.set_ylim(-0.04, 1.08)
    ax.set_xlabel("System Size N")
    ax.set_ylabel("5-Epoch Persistent Intersection LCC")
    ax.set_title("B. Continuous 5-Checkpoint Connectivity")
    ax.grid(True, alpha=0.25)

    ax = axes[2]
    d100 = df[df["N"] == 100]
    for mode, lbl, col, fmt in styles:
        sub = d100[d100["mode"] == mode]
        if sub.empty:
            continue
        r = sub.iloc[0]
        ax.scatter(r["kap_std_120"], r["ce_gain_full"], s=130, color=col, edgecolor="black", label=lbl, zorder=4)
        ax.annotate(f"K5={r['n_embedded_k5_120']:.0f}, η={r['eta_area_debiased']:.2f}", (r["kap_std_120"], r["ce_gain_full"]), textcoords="offset points", xytext=(6, 4), fontsize=7.5)
    ax.axvline(0.35, color="#16a34a", linestyle="--", lw=1.1)
    ax.axhline(0.015, color="#dc2626", linestyle=":", lw=1.1)
    ax.set_xlabel("Edge Curvature Spread σ(κ_OR) at N=100")
    ax.set_ylabel("Held-Out Full CE Gain (bits)")
    ax.set_title("C. Bimodality vs Predictive Locality (N=100)")
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=7.2, loc="lower right")

    fig.suptitle("EXP-008l (H040a/H040b): Quadratic Flat-Curvature Ricci Potentials vs Monotonic Flow", fontsize=11.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp008l_quadratic_flat_ricci.png")
    plt.close(fig)
    print("Generated Session 16 figure successfully!")


if __name__ == "__main__":
    main()
