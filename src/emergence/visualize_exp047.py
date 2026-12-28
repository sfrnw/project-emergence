"""Generate the 4-panel editorial print figure for EXP-047 (unified probes on EXP-046 single-rule crystals)."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "results" / "EXP-047"
OUT = ROOT / "visualizations" / "figures" / "exp047_single_rule_unified_probes.png"


def main() -> None:
    summary = json.loads((DATA / "summary.json").read_text(encoding="utf-8"))
    curves = pd.read_csv(DATA / "part_c_damage_curves.csv")

    plt.rcParams.update(
        {
            "figure.facecolor": "#FAF7F0",
            "axes.facecolor": "#FAF7F0",
            "axes.edgecolor": "#B8B0A0",
            "axes.labelcolor": "#1C1A17",
            "text.color": "#1C1A17",
            "xtick.color": "#3E3A34",
            "ytick.color": "#3E3A34",
            "font.family": "serif",
        }
    )

    fig, axes = plt.subplots(2, 2, figsize=(11.8, 8.4), dpi=160)
    fig.suptitle(
        "EXP-047: Blind AF Metric Recovery, 2D Critical Crossover & Causal Cones on EXP-046 Single-Rule Flat Crystals",
        fontsize=12.5,
        fontweight="bold",
        y=0.98,
    )

    grp_meta = [
        ("exp046_crystal", "EXP-046 Crystals (single rule)", "#1B4D89", "o"),
        ("exp046_defect", "EXP-046 Defects", "#C98A1E", "s"),
        ("matched_bip_rrg4", "Matched Bipartite RRG-4", "#C83E2B", "^"),
        ("exp046_null_j0", "EXP-046 Null (J=0)", "#6E685C", "D"),
    ]

    # Panel A: Blind AF Mean Geodesic Distance Recovery (H084a)
    ax = axes[0, 0]
    sa = summary["part_a_metric"]
    x_base = np.array([0.0, 1.0])
    offsets = [-0.21, -0.07, 0.07, 0.21]
    for (g, lab, col, mk), off in zip(grp_meta, offsets):
        means = [sa[f"{g}_{n}"]["mean_dist_hat_mean"] for n in (36, 48)]
        yerr_lo = [means[i] - sa[f"{g}_{n}"]["mean_dist_hat_ci95"][0] for i, n in enumerate((36, 48))]
        yerr_hi = [sa[f"{g}_{n}"]["mean_dist_hat_ci95"][1] - means[i] for i, n in enumerate((36, 48))]
        ax.errorbar(x_base + off, means, yerr=[yerr_lo, yerr_hi], fmt=mk + "-", color=col, capsize=3, lw=1.6, label=lab)
    ax.set_xticks(x_base)
    ax.set_xticklabels(["N = 36", "N = 48"])
    ax.set_ylabel(r"Blindly inferred $\bar{d}(\hat{G})$ (95% CI)")
    ax.set_title("A. Blind AF Spin-Correlation Metric Recovery (H084a)")
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(frameon=False, fontsize=7.8, loc="upper left")

    # Panel B: Double Critical Crossover — Binder U4 at beta_2d vs beta_rrg4 (H084b)
    ax = axes[0, 1]
    sb = summary["part_b_criticality"]
    for (g, lab, col, mk), off in zip(grp_meta, [-0.18, -0.06, 0.06, 0.18]):
        u_2d = [sb[f"{g}_beta_2d_{n}"]["U4_mean"] for n in (36, 48)]
        u_be = [sb[f"{g}_beta_rrg4_{n}"]["U4_mean"] for n in (36, 48)]
        ax.plot(x_base + off, u_2d, mk + "-", color=col, lw=1.9, label=f"{lab}")
        ax.plot(x_base + off, u_be, mk + "--", color=col, lw=1.3, alpha=0.8)
    ax.set_xticks(x_base)
    ax.set_xticklabels(["N = 36", "N = 48"])
    ax.set_ylim(0.28, 0.66)
    ax.set_ylabel(r"Binder $U_4$ (solid: $\beta_c^{2D}$, dashed: $\beta_c^{\mathrm{Bethe}}$)")
    ax.set_title("B. Double Critical Crossover & Null Dumbbell U4 Collapse")
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(frameon=False, fontsize=7.4, loc="center left", bbox_to_anchor=(0.01, 0.45))

    # Panel C: Connected Susceptibility chi_conn at beta_c^2D (H084b)
    ax = axes[1, 0]
    for (g, lab, col, mk), off in zip(grp_meta, offsets):
        means = [sb[f"{g}_beta_2d_{n}"]["chi_conn_mean"] for n in (36, 48)]
        yerr_lo = [means[i] - sb[f"{g}_beta_2d_{n}"]["chi_conn_ci95"][0] for i, n in enumerate((36, 48))]
        yerr_hi = [sb[f"{g}_beta_2d_{n}"]["chi_conn_ci95"][1] - means[i] for i, n in enumerate((36, 48))]
        ax.errorbar(x_base + off, means, yerr=[yerr_lo, yerr_hi], fmt=mk + "-", color=col, capsize=3, lw=1.8, label=lab)
    ax.set_xticks(x_base)
    ax.set_xticklabels(["N = 36", "N = 48"])
    ax.set_ylabel(r"Connected susceptibility $\chi_{\mathrm{conn}}(\beta_c^{2D})$ (95% CI)")
    ax.set_title(r"C. 2D Critical Susceptibility Growth ($\chi_{\mathrm{conn}}$)")
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(frameon=False, fontsize=7.8, loc="upper left")

    # Panel D: Bijective Bipartite CA Damage Spreading Curves at N = 48 (H084c)
    ax = axes[1, 1]
    for g, lab, col, mk in grp_meta[:3]:
        sub = curves[(curves["group"] == g) & (curves["n"] == 48)].sort_values("t")
        ax.plot(sub["t"], sub["dmg_frac"], mk + "-", color=col, lw=2, markersize=4, label=f"{lab} (N=48)")
    ax.axhline(0.25, color="#1C1A17", ls=":", lw=1.1, label="25% arrival threshold ($t_{25}$)")
    ax.set_xlabel("Reversible CA steps t")
    ax.set_ylabel("Mean 1-bit damage fraction")
    ax.set_title("D. Reversible Causal Wave Spreading at N = 48 (H084c)")
    ax.grid(True, alpha=0.25)
    ax.legend(frameon=False, fontsize=8, loc="lower right")

    fig.tight_layout(rect=[0, 0, 1, 0.95])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=160)
    plt.close(fig)
    print(f"Saved {OUT} ({OUT.stat().st_size} B)")


if __name__ == "__main__":
    main()
