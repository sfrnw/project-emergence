"""Generate the 4-panel summary figure for EXP-030 (Single-Rule AF Spins + Exact LP Ollivier-Ricci Flatness)."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SUMMARY_PATH = ROOT / "results" / "EXP-030" / "summary.json"
OUT_PNG = ROOT / "visualizations" / "figures" / "exp030_af_ricci_flat.png"


def main() -> None:
    with open(SUMMARY_PATH, encoding="utf-8") as f:
        s = json.load(f)

    arm_order = [
        ("af_ricci_flat", "AF + Ricci-Flat\n(J=-0.6, g=24)", "#10b981"),
        ("pure_ricci_flat", "Pure Ricci-Flat\n(J=0, g=24)", "#0284c7"),
        ("af_only_null", "AF Only Null\n(J=-0.6, g=0)", "#f59e0b"),
        ("deg4_null", "Soft-Deg4 Null\n(J=0, g=0)", "#64748b"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(13.8, 9.6), dpi=160)
    fig.patch.set_facecolor("#ffffff")
    x = np.arange(len(arm_order))
    w = 0.34

    size_handles = [
        Patch(facecolor="#94a3b8", edgecolor="#1e293b", alpha=0.92, label="N = 48"),
        Patch(facecolor="#94a3b8", edgecolor="#1e293b", alpha=0.65, hatch="//", label="N = 64"),
    ]

    def _plot_bars(
        ax,
        metric: str,
        title: str,
        ylabel: str,
        ref_lines: list[tuple[float, str, str]] | None = None,
        ylim_top: float | None = None,
        loc: str = "upper right",
    ):
        for n_str, offset, alpha, hatch in [("48", -w / 2, 0.92, ""), ("64", +w / 2, 0.65, "//")]:
            means, yerr_lo, yerr_hi, cols = [], [], [], []
            for arm_id, _, col in arm_order:
                c = s["arms"][arm_id][n_str][metric]
                m = c["mean"] if c["mean"] is not None else 0.0
                lo = c["ci_lo"] if c["ci_lo"] is not None else m
                hi = c["ci_hi"] if c["ci_hi"] is not None else m
                means.append(m)
                yerr_lo.append(max(0.0, m - lo))
                yerr_hi.append(max(0.0, hi - m))
                cols.append(col)
            bars = ax.bar(
                x + offset,
                means,
                width=w,
                color=cols,
                alpha=alpha,
                edgecolor="#1e293b",
                linewidth=0.8,
                hatch=hatch,
                yerr=[yerr_lo, yerr_hi],
                capsize=3,
                error_kw={"elinewidth": 1.1, "ecolor": "#0f172a"},
            )
            scale_y = ylim_top if ylim_top else max(1.0, max(means))
            for b, m, eh in zip(bars, means, yerr_hi):
                ax.text(
                    b.get_x() + b.get_width() / 2,
                    m + eh + 0.02 * scale_y,
                    f"{m:.2f}",
                    ha="center",
                    va="bottom",
                    fontsize=7.6,
                    color="#0f172a",
                )
        line_handles = []
        if ref_lines:
            for yv, lab, lcol in ref_lines:
                line_handles.append(ax.axhline(yv, color=lcol, linestyle="--", linewidth=1.15, alpha=0.85, label=lab))
        ax.set_xticks(x)
        ax.set_xticklabels([lbl for _, lbl, _ in arm_order], fontsize=8.5)
        ax.set_title(title, fontsize=11, fontweight="bold", pad=8)
        ax.set_ylabel(ylabel, fontsize=9.5)
        ax.grid(axis="y", alpha=0.25)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        if ylim_top is not None:
            ax.set_ylim(0, ylim_top)
        else:
            _, ymax = ax.get_ylim()
            ax.set_ylim(0, ymax * 1.28)
        ax.legend(handles=line_handles + size_handles, loc=loc, fontsize=7.6, frameon=True)

    # Panel A: RMS Ollivier-Ricci Curvature
    _plot_bars(
        axes[0, 0],
        "rms_kappa",
        "A. Exact LP Ollivier-Ricci Flatness (RMS |kappa_OR|)",
        "RMS Edge Curvature (0 = exact Ricci-flat)",
        [(0.090, "H075a flatness ceiling (0.090)", "#059669")],
        ylim_top=0.58,
        loc="upper left",
    )

    # Panel B: Fraction of Exact Flat Edges (|kappa| < 1e-9)
    _plot_bars(
        axes[0, 1],
        "frac_flat_edges",
        "B. Fraction of Exactly Flat Edges (|kappa_OR| = 0)",
        "Fraction of Edges With Exact kappa_OR = 0",
        [(0.55, "H075a flat-edge floor (0.55)", "#059669")],
        ylim_top=1.18,
        loc="upper right",
    )

    # Panel C: Non-Pinched (3-Connected) Spatial Distance Ratio vs Rewires
    _plot_bars(
        axes[1, 0],
        "dist_ratio_3c",
        "C. Non-Pinched (3-Connected) Spatial Extension vs Rewires",
        "Mean Distance / Connected Rewired Distance (kappa_v >= 3)",
        [
            (1.20, "H075b 3-connected floor (1.20)", "#059669"),
            (1.00, "Random expander baseline (1.00)", "#475569"),
        ],
        ylim_top=None,
        loc="upper right",
    )

    # Panel D: Non-Saturated Local Spectral Dimension d_s_loc(t=6)
    _plot_bars(
        axes[1, 1],
        "d_s_loc_6",
        "D. Non-Saturated Local Spectral Dimension d_s_loc(t=6)",
        "Instantaneous Lazy-Walk d_s_loc(t=6)",
        [
            (2.00, "2D Euclidean sheet ref (2.00)", "#0284c7"),
            (1.40, "H075b non-1D floor at N=64 (1.40)", "#059669"),
        ],
        ylim_top=None,
        loc="upper right",
    )

    h = s["hypotheses"]
    fig.suptitle(
        f"EXP-030 Single-Rule Co-Evolving Antiferromagnetic Spins + Exact LP Ollivier-Ricci Flatness (N=48, 64)\n"
        f"Gates: {s['gates_passed']}/{s['gates_total']} | H075a={h['H075a']} | H075b={h['H075b']}",
        fontsize=12.2,
        fontweight="bold",
        y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=160)
    plt.close(fig)
    print(f"Saved figure -> {OUT_PNG}")


if __name__ == "__main__":
    main()
