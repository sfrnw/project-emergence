"""Generate the 4-panel summary figure for EXP-024 (Single-Rule Co-Evolving Spin-Graph Hamiltonians)."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SUMMARY_PATH = ROOT / "results" / "EXP-024" / "summary.json"
OUT_PNG = ROOT / "visualizations" / "figures" / "exp024_coevolving_spin_graph.png"


def main() -> None:
    with open(SUMMARY_PATH, encoding="utf-8") as f:
        s = json.load(f)

    arm_order = [
        ("ferro_soft_deg", "Ferro\n(J=+0.6, k=0)", "#ef4444"),
        ("antiferro_soft_deg", "Antiferro\n(J=-0.6, k=0)", "#f59e0b"),
        ("antiferro_cn2_soft_deg", "Antiferro+cn<=2\n(J=-0.6, k=1.5)", "#10b981"),
        ("null_topo_only", "Null Topo\n(J=0, k=0)", "#64748b"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(13.8, 9.6), dpi=160)
    fig.patch.set_facecolor("#ffffff")
    x = np.arange(len(arm_order))
    w = 0.34

    size_handles = [
        Patch(facecolor="#94a3b8", edgecolor="#1e293b", alpha=0.92, label="N = 40"),
        Patch(facecolor="#94a3b8", edgecolor="#1e293b", alpha=0.65, hatch="//", label="N = 64"),
    ]

    def _plot_bars(
        ax,
        metric: str,
        title: str,
        ylabel: str,
        ref_lines: list[tuple[float, str, str]] | None = None,
        ylim_top: float | None = None,
    ):
        all_tops = []
        for idx_n, (n_str, offset, alpha, hatch) in enumerate([("40", -w / 2, 0.92, ""), ("64", +w / 2, 0.65, "//")]):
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
            for b, m, eh in zip(bars, means, yerr_hi):
                top_y = m + eh
                all_tops.append(top_y)
                ax.text(
                    b.get_x() + b.get_width() / 2,
                    top_y + 0.025 * (ylim_top if ylim_top else max(1.0, max(means))),
                    f"{m:.2f}",
                    ha="center",
                    va="bottom",
                    fontsize=7.6,
                    color="#0f172a",
                )
        line_handles = []
        if ref_lines:
            for yv, lab, lcol in ref_lines:
                h_line = ax.axhline(yv, color=lcol, linestyle="--", linewidth=1.15, alpha=0.85, label=lab)
                line_handles.append(h_line)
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
            ax.set_ylim(0, ymax * 1.25)
        return line_handles + size_handles

    # Panel A: Triangles per vertex + bipartite counts
    ax = axes[0, 0]
    handles_a = _plot_bars(
        ax,
        "triangles_per_n",
        "A. Spontaneous Triangle Suppression & Bipartition",
        "Triangles / N (mean, 95% CI)",
        [(0.80, "H072a ferro floor (0.80)", "#dc2626")],
        ylim_top=1.12,
    )
    bip_txt = (
        "Strictly bipartite (N=40 / N=64):\n"
        f"Ferro: {s['arms']['ferro_soft_deg']['40']['bipartite_count']}/12, {s['arms']['ferro_soft_deg']['64']['bipartite_count']}/12  |  "
        f"Antiferro: {s['arms']['antiferro_soft_deg']['40']['bipartite_count']}/12, {s['arms']['antiferro_soft_deg']['64']['bipartite_count']}/12\n"
        f"Antiferro+cn<=2: {s['arms']['antiferro_cn2_soft_deg']['40']['bipartite_count']}/12, {s['arms']['antiferro_cn2_soft_deg']['64']['bipartite_count']}/12  |  "
        f"Null: {s['arms']['null_topo_only']['40']['bipartite_count']}/12, {s['arms']['null_topo_only']['64']['bipartite_count']}/12"
    )
    ax.text(
        0.02,
        0.65,
        bip_txt,
        transform=ax.transAxes,
        va="top",
        ha="left",
        fontsize=7.6,
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "#f8fafc", "edgecolor": "#cbd5e1"},
    )
    ax.legend(handles=handles_a, loc="upper right", fontsize=8, frameon=True, ncol=1)

    # Panel B: Squares per vertex (biclique condensation vs suppression)
    ax = axes[0, 1]
    handles_b = _plot_bars(
        ax,
        "squares_per_n",
        "B. 4-Cycle (Square) Condensation vs cn<=2 Regulation",
        "Simple 4-Cycles / N (mean, 95% CI)",
        [
            (2.00, "H072b biclique floor (2.00)", "#d97706"),
            (1.00, "2D flat torus ref (1.00)", "#059669"),
        ],
        ylim_top=2.55,
    )
    ax.legend(handles=handles_b, loc="upper right", fontsize=8, frameon=True)

    # Panel C: Connectivity (LCC fraction)
    ax = axes[1, 0]
    handles_c = _plot_bars(
        ax,
        "lcc_frac",
        "C. Global Connectivity (Largest Connected Component)",
        "LCC Fraction |LCC| / N",
        [
            (0.90, "H072c connected floor (0.90)", "#059669"),
            (0.45, "H072a ferro collapse ceiling (0.45)", "#dc2626"),
        ],
        ylim_top=1.22,
    )
    ax.legend(handles=handles_c, loc="lower right", fontsize=8, frameon=True)

    # Panel D: Emergent Spatial Distance Ratio vs Degree-Matched Rewires
    ax = axes[1, 1]
    handles_d = _plot_bars(
        ax,
        "dist_ratio_vs_rewired",
        "D. Emergent Spatial Extension vs Degree-Matched Rewires",
        "Mean LCC Distance / Rewired LCC Distance",
        [
            (1.15, "H072c spatial extension floor (1.15)", "#059669"),
            (1.00, "Random expander baseline (1.00)", "#475569"),
        ],
        ylim_top=1.52,
    )
    ax.legend(handles=handles_d, loc="upper right", fontsize=8, frameon=True, ncol=2)

    h = s["hypotheses"]
    fig.suptitle(
        f"EXP-024 Single-Rule Co-Evolving Spin-Graph Hamiltonians (Zero Hard Degree, Bipartition, or Square Rules)\n"
        f"Gates: {s['gates_passed']}/{s['gates_total']} | "
        f"H072a={h['H072a']} | H072b={h['H072b']} | H072c={h['H072c']}",
        fontsize=12.5,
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
