"""Render the 4-panel summary figure for EXP-040 (Constant Single-Rule Cyclic Warm Annealing)."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SUMMARY_PATH = ROOT / "results" / "EXP-040" / "summary.json"
OUT_PNG = ROOT / "visualizations" / "figures" / "exp040_cyclic_warm_crystallization.png"


def main() -> None:
    with open(SUMMARY_PATH, encoding="utf-8") as f:
        s = json.load(f)

    arm_order = [
        ("cyclic_warm_eta05", "Cyclic Warm eta=0.5\n(J=-3, g=16, 80/20)", "#10b981"),
        ("cyclic_warm_eta10", "Cyclic Warm eta=1.0\n(J=-3, g=16, 80/20)", "#f59e0b"),
        ("no_spin_cyclic_null", "No Spin Ablation\n(J=0, eta=0.5, 80/20)", "#3b82f6"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(13.6, 9.6), dpi=160)
    x = np.arange(len(arm_order))
    w = 0.34

    size_handles = [
        mpatches.Patch(facecolor="#94a3b8", edgecolor="#1e293b", alpha=0.92, label="N = 36"),
        mpatches.Patch(facecolor="#94a3b8", edgecolor="#1e293b", alpha=0.65, hatch="//", label="N = 48"),
    ]

    def _plot_bars(
        ax,
        metric: str,
        title: str,
        ylabel: str,
        ref_lines: list[tuple[float, str, str]] | None = None,
        ylim_top: float | None = None,
        loc: str = "upper right",
    ) -> None:
        for n_str, offset, alpha, hatch in [("36", -w / 2, 0.92, ""), ("48", +w / 2, 0.65, "//")]:
            means, yerr_lo, yerr_hi, cols = [], [], [], []
            for aid, _, col in arm_order:
                c = s["arms"][aid][n_str][metric]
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
                    fontsize=7.8,
                    color="#0f172a",
                    zorder=6,
                    bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.88, "pad": 0.8},
                )
        line_handles = []
        if ref_lines:
            for yv, lab, lcol in ref_lines:
                line_handles.append(ax.axhline(yv, color=lcol, linestyle="--", linewidth=1.15, alpha=0.85, label=lab))
        ax.set_xticks(x)
        ax.set_xticklabels([lbl for _, lbl, _ in arm_order], fontsize=8.8)
        ax.set_title(title, fontsize=11, fontweight="bold", pad=8)
        ax.set_ylabel(ylabel, fontsize=9.5)
        ax.grid(axis="y", alpha=0.25)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        if ylim_top is not None:
            ax.set_ylim(0, ylim_top)
        else:
            _, ymax = ax.get_ylim()
            ax.set_ylim(0, ymax * 1.32)
        ax.legend(handles=line_handles + size_handles, loc=loc, fontsize=7.6, frameon=True)

    # Panel A: Crystallization Rate (Perfect Flat 2D Manifolds / 8)
    ax0 = axes[0, 0]
    for n_str, offset, alpha, hatch in [("36", -w / 2, 0.92, ""), ("48", +w / 2, 0.65, "//")]:
        vals = [s["arms"][aid][n_str]["perfect_flat_surface_count"] / 8.0 for aid, _, _ in arm_order]
        cols = [col for _, _, col in arm_order]
        bars = ax0.bar(x + offset, vals, width=w, color=cols, alpha=alpha, edgecolor="#1e293b", linewidth=0.8, hatch=hatch)
        for b, aid in zip(bars, [a for a, _, _ in arm_order]):
            cnt = s["arms"][aid][n_str]["perfect_flat_surface_count"]
            tc = s["arms"][aid][n_str]["torus_count"]
            kc = s["arms"][aid][n_str]["klein_count"]
            lbl = f"{cnt}/8\n(T{tc},K{kc})" if cnt > 0 else "0/8"
            ax0.text(
                b.get_x() + b.get_width() / 2,
                cnt / 8.0 + 0.03,
                lbl,
                ha="center",
                va="bottom",
                fontsize=7.6,
                color="#0f172a",
                zorder=6,
                bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.88, "pad": 0.8},
            )
    l1 = ax0.axhline(0.50, color="#059669", linestyle="--", linewidth=1.15, alpha=0.85, label="H080a N=36 floor (4/8)")
    l2 = ax0.axhline(0.25, color="#0284c7", linestyle=":", linewidth=1.15, alpha=0.85, label="H080a N=48 floor (2/8)")
    ax0.set_xticks(x)
    ax0.set_xticklabels([lbl for _, lbl, _ in arm_order], fontsize=8.8)
    ax0.set_title("A. Exact Defect-Free Flat 2D Manifold Crystallization", fontsize=11, fontweight="bold", pad=8)
    ax0.set_ylabel("Fraction Perfect Flat T^2 / K^2 (H = -2|J|N)", fontsize=9.5)
    ax0.set_ylim(0, 1.35)
    ax0.grid(axis="y", alpha=0.25)
    ax0.spines["top"].set_visible(False)
    ax0.spines["right"].set_visible(False)
    ax0.legend(handles=[l1, l2] + size_handles, loc="upper right", fontsize=7.6, frameon=True)

    _plot_bars(
        axes[0, 1],
        "rms_kappa",
        "B. Exact LP Ollivier-Ricci Flatness (RMS |kappa_OR|)",
        "RMS Edge Curvature (0 = exact flat 2D manifold)",
        [
            (0.055, "H080a N=36 ceiling (0.055)", "#059669"),
            (0.075, "H080a N=48 ceiling (0.075)", "#0284c7"),
        ],
        ylim_top=0.18,
        loc="upper left",
    )

    _plot_bars(
        axes[1, 0],
        "frac_edges_in_2sq",
        "C. Emergent Pure 2-Square Edges (Zero Square Counting!)",
        "Fraction of Edges in Exactly 2 Squares",
        [
            (0.90, "H080a N=36 floor (0.90)", "#059669"),
            (0.85, "H080a N=48 floor (0.85)", "#0284c7"),
        ],
        ylim_top=1.35,
        loc="upper right",
    )

    _plot_bars(
        axes[1, 1],
        "d_s_loc_15",
        "D. Anti-Tube Late-Time Spectral Dimension d_s_loc(t=15)",
        "Instantaneous Lazy-Walk d_s_loc(t=15)",
        [
            (1.83, "2D flat torus C6xC8 ref (1.83)", "#0284c7"),
            (1.72, "H080b anti-tube floor at N=48 (1.72)", "#059669"),
            (0.99, "1D flat blowup C24[2K1] ref (0.99)", "#dc2626"),
        ],
        ylim_top=2.75,
        loc="upper right",
    )

    h = s["hypotheses"]
    p36 = s["arms"]["cyclic_warm_eta05"]["36"]["perfect_flat_surface_count"]
    p48 = s["arms"]["cyclic_warm_eta05"]["48"]["perfect_flat_surface_count"]
    fig.suptitle(
        f"EXP-040 Constant Single-Rule Damped 3-Wave Cyclic Warm Annealing (N=36, 48)\n"
        f"Gates: {s['gates_passed']}/{s['gates_total']} | H080a={h['H080a']} | H080b={h['H080b']} | "
        f"Primary Perfect Flat Surfaces: {p36}/8 (N=36), {p48}/8 (N=48)",
        fontsize=12.5,
        fontweight="bold",
        y=0.98,
    )
    plt.tight_layout(rect=[0, 0.01, 1, 0.93])
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=160)
    plt.close(fig)
    print(f"Saved figure -> {OUT_PNG}")


if __name__ == "__main__":
    main()
