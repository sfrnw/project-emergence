"""Generate the 4-panel summary figure for EXP-028 (Coherence-Curvature Model Stress-Test vs Exact Ricci Flatness)."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SUMMARY_PATH = ROOT / "results" / "EXP-028" / "summary.json"
OUT_PNG = ROOT / "visualizations" / "figures" / "exp028_ccm_vs_ricci_flat.png"


def main() -> None:
    with open(SUMMARY_PATH, encoding="utf-8") as f:
        s = json.load(f)

    arm_order = [
        ("ccm_lamas_no_hastings", "CCM Lamas\n(no Hastings)", "#f59e0b"),
        ("ccm_lamas_exact_mh", "CCM Exact MH\n(+ Hastings)", "#ef4444"),
        ("ccm_lamas_zero_curv", "CCM Zero-Curv\n(gamma=0)", "#64748b"),
        ("ricci_flat_exact_mh", "Ricci-Flat MH\n(sum kappa^2)", "#10b981"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(13.8, 9.6), dpi=160)
    fig.patch.set_facecolor("#ffffff")
    x = np.arange(len(arm_order))
    w = 0.34

    size_handles = [
        Patch(facecolor="#94a3b8", edgecolor="#1e293b", alpha=0.92, label="N = 32"),
        Patch(facecolor="#94a3b8", edgecolor="#1e293b", alpha=0.65, hatch="//", label="N = 48"),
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
        for n_str, offset, alpha, hatch in [("32", -w / 2, 0.92, ""), ("48", +w / 2, 0.65, "//")]:
            means, yerr_lo, yerr_hi, cols = [], [], [], []
            for arm_id, _, col in arm_order:
                c = s["arms"][arm_id][n_str][metric]
                m = c["mean"]
                means.append(m)
                yerr_lo.append(max(0.0, m - c["ci_lo"]))
                yerr_hi.append(max(0.0, c["ci_hi"] - m))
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
            scale_y = ylim_top if ylim_top else max(1.0, max(abs(v) for v in means))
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

    # Panel A: Mean degree (Hastings dense-clique collapse!)
    _plot_bars(
        axes[0, 0],
        "mean_deg",
        "A. Hastings Restoration Exposes CCM Dense-Clique Collapse",
        "Mean Vertex Degree <d>",
        [
            (18.0, "H074a N=48 dense floor (18.0)", "#dc2626"),
            (4.0, "Sparse degree-4 ref (4.0)", "#059669"),
        ],
        ylim_top=None,
        loc="upper right",
    )

    # Panel B: RMS Ollivier-Ricci Curvature
    _plot_bars(
        axes[0, 1],
        "rms_kappa",
        "B. Exact LP Ollivier-Ricci Flatness (RMS |kappa_OR|)",
        "RMS Edge Curvature (0 = exact Ricci-flat)",
        [(0.12, "H074c flatness ceiling (0.12)", "#059669")],
        ylim_top=0.68,
        loc="upper right",
    )

    # Panel C: Emergent Spatial Distance Ratio vs Degree-Matched Rewires
    _plot_bars(
        axes[1, 0],
        "dist_ratio_vs_rewired",
        "C. Emergent Spatial Extension vs Degree-Matched Rewires",
        "Mean Distance / Connected Rewired Distance",
        [
            (1.15, "H074c spatial extension floor (1.15)", "#059669"),
            (1.00, "Random expander baseline (1.00)", "#475569"),
        ],
        ylim_top=None,
        loc="upper left",
    )

    # Panel D: Exact Lazy-Walk Spectral Dimension d_s
    _plot_bars(
        axes[1, 1],
        "d_s",
        "D. Exact Matrix-Power Spectral Dimension d_s (t in [2, 16])",
        "Spectral Dimension d_s",
        [
            (2.00, "2D Euclidean sheet ref (2.00)", "#0284c7"),
            (1.50, "H074c non-1D floor at N=48 (1.50)", "#059669"),
        ],
        ylim_top=None,
        loc="upper right",
    )

    h = s["hypotheses"]
    fig.suptitle(
        f"EXP-028 Stress-Testing Coherence-Curvature Model (arXiv:2511.13423v3) vs Exact LP Ollivier-Ricci Flatness\n"
        f"Gates: {s['gates_passed']}/{s['gates_total']} | "
        f"H074a={h['H074a']} | H074b={h['H074b']} | H074c={h['H074c']}",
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
