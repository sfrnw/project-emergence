"""Generate Session 14 figure for EXP-010 (H038a/H038b)."""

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
    df = pd.read_csv(ROOT / "results" / "EXP-010" / "trials.csv")
    cuts = pd.read_csv(ROOT / "results" / "EXP-010" / "cut_curves.csv")

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.6), dpi=160)

    # Panel A: Cut-MI Scaling Curves (Fiedler sweep cuts vs subset size k)
    ax = axes[0]
    styles = [
        ("ring_1d", "1D Ring (d=1)", "#16a34a", "o-"),
        ("tree_binary", "Binary Tree (p-adic)", "#0284c7", "^-"),
        ("torus_2d", "2D Torus (d=2)", "#2563eb", "s-"),
        ("expander_4reg", "4-Reg Expander (d=∞)", "#dc2626", "D-"),
    ]
    c_agg = cuts.groupby(["geometry", "k"]).mean(numeric_only=True).reset_index()
    for geom, lbl, col, fmt in styles:
        sub = c_agg[c_agg["geometry"] == geom].sort_values("k")
        g_val = float(df[df["geometry"] == geom]["gamma_cut"].mean())
        ax.plot(sub["k"], sub["mi_fiedler_bits"], fmt, color=col, lw=2.2, label=f"{lbl} (γ={g_val:.2f})")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks([4, 8, 16, 32])
    ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax.set_xlabel("Subset Size k (Fiedler Sweep Cut)")
    ax.set_ylabel("Multivariate Cut-MI I_Gauss(A_k : B_k) [bits]")
    ax.set_title("A. Coordinate-Free Area-Law Cut Scaling")
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=7.8, loc="lower right")

    # Panel B: Area-Law Compression Ratio eta(32) = I_Fiedler / I_Rand
    ax = axes[1]
    order_g = ["ring_1d", "tree_binary", "torus_2d", "expander_4reg"]
    labels_g = ["1D Ring", "Binary\nTree", "2D Torus", "4-Reg\nExpander"]
    colors_g = ["#16a34a", "#0284c7", "#2563eb", "#dc2626"]
    means_eta = [float(df[df["geometry"] == g]["eta_area_32"].mean()) for g in order_g]
    stds_eta = [float(df[df["geometry"] == g]["eta_area_32"].std()) for g in order_g]
    x = np.arange(len(order_g))
    ax.bar(x, means_eta, yerr=stds_eta, capsize=4, color=colors_g, alpha=0.9)
    ax.set_xticks(x)
    ax.set_xticklabels(labels_g, fontsize=8.5)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Half-Cut Area Ratio η(32) = I_Fiedler / I_Rand")
    ax.set_title("B. Boundary Compression (Area vs Volume Law)")
    ax.grid(True, axis="y", alpha=0.25)

    # Panel C: 3-Body O-Information (Redundancy vs Synergy) & Inverse Half-Perimeter Correlation
    ax = axes[2]
    all_g = ["ring_1d", "torus_2d", "tree_binary", "expander_4reg", "xor_synergy_null", "iid_white_noise_null"]
    all_lbl = ["1D", "2D", "Tree", "Exp", "XOR\n(Planted)", "IID\nNull"]
    om_vals = [
        float(df[df["geometry"] == g]["planted_omega3_mean"].mean())
        if g in ("xor_synergy_null", "iid_white_noise_null")
        else float(df[df["geometry"] == g]["mean_omega3_local"].mean())
        for g in all_g
    ]
    cols_om = ["#16a34a", "#2563eb", "#0284c7", "#dc2626", "#7c3aed", "#94a3b8"]
    x2 = np.arange(len(all_g))
    ax.bar(x2, om_vals, color=cols_om)
    ax.axhline(0.0, color="black", lw=0.9)
    ax.set_xticks(x2)
    ax.set_xticklabels(all_lbl, fontsize=8.5)
    ax.set_ylabel("Mean 3-Body O-Information Ω₃ (bits)")
    ax.set_title("C. Redundancy (>0) vs Synergy (<0)")
    ax.grid(True, axis="y", alpha=0.25)

    fig.suptitle("EXP-010 (H038a/H038b): Inverse Cauchy–Crofton Half-Perimeter, O-Information & Cut-MI Area Law (N=64)", fontsize=11.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp010_crofton_oinfo_arealaw.png")
    plt.close(fig)
    print("Generated Session 14 figure successfully!")


if __name__ == "__main__":
    main()
