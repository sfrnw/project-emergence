"""Generate the 4-panel summary figure for EXP-026 (High-q Paramagnetic Spin-Graph Co-Evolution)."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SUMMARY_PATH = ROOT / "results" / "EXP-026" / "summary.json"
OUT_PNG = ROOT / "visualizations" / "figures" / "exp026_highq_paramagnetic.png"


def main() -> None:
    with open(SUMMARY_PATH, encoding="utf-8") as f:
        s = json.load(f)

    arm_order = [
        ("ferro_q384", "Ferro q=384\n(J=+0.25, k=0)", "#ef4444"),
        ("antiferro_q384", "Antiferro q=384\n(J=-0.25, k=0)", "#f59e0b"),
        ("antiferro_q384_cn2", "AF q=384 + cn<=2\n(J=-0.25, k=6)", "#10b981"),
        ("null_q0_cn2", "Null q=0 + cn<=2\n(J=0, k=6)", "#64748b"),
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
        return line_handles + size_handles

    # Panel A: Triangles/N (Proposition 1 K5 collapse vs AF elimination)
    ax = axes[0, 0]
    ha = _plot_bars(
        ax,
        "triangles_per_n",
        "A. Proposition 1: Ferro K5 Cliques vs AF Triangle Elimination",
        "Triangles / N (mean, 95% CI)",
        [
            (2.00, "Exact K5 ceiling (2.00)", "#991b1b"),
            (1.20, "H073a ferro floor (1.20)", "#dc2626"),
        ],
        ylim_top=2.55,
    )
    ax.legend(handles=ha, loc="upper right", fontsize=7.8, frameon=True)

    # Panel B: Squares/N (Proposition 2 K4,4 vs Theorem 3 (0,2)-graph 1.50 vs 2D torus 1.00)
    ax = axes[0, 1]
    hb = _plot_bars(
        ax,
        "squares_per_n",
        "B. Proposition 2 (K4,4) vs Theorem 3 ((0,2)-Graphs, 1.50)",
        "Simple 4-Cycles / N (mean, 95% CI)",
        [
            (4.50, "Exact K4,4 ceiling (4.50)", "#b45309"),
            (1.50, "Theorem 3 (0,2)-graph ceiling (1.50)", "#059669"),
            (1.00, "2D flat torus ref (1.00)", "#0284c7"),
        ],
        ylim_top=5.35,
    )
    ax.legend(handles=hb, loc="upper right", fontsize=7.6, frameon=True)

    # Panel C: Connectivity / Fragmentation (LCC fraction)
    ax = axes[1, 0]
    hc = _plot_bars(
        ax,
        "lcc_frac",
        "C. Dynamical Fragmentation (LCC Fraction |LCC| / N)",
        "LCC Fraction |LCC| / N",
        [
            (0.65, "H073c N=48 island ceiling (0.65)", "#059669"),
            (0.45, "H073a/b collapse ceiling (0.45)", "#dc2626"),
            (0.333, "Exact Q4 at N=48 (16/48 = 0.33)", "#0f766e"),
        ],
        ylim_top=1.32,
    )
    ax.legend(handles=hc, loc="upper left", fontsize=7.6, frameon=True)

    # Panel D: (0, 2)-Graph Order Parameter P(cn = 2 | cn > 0)
    ax = axes[1, 1]
    hd = _plot_bars(
        ax,
        "frac_cn_in_02",
        "D. (0, 2)-Graph Signature: P(cn = 2 | cn > 0)",
        "Fraction of Distance-2 Pairs With Exact cn = 2",
        [
            (1.00, "Exact (0,2)-graph Q4 / Heawood comp (1.00)", "#059669"),
            (0.667, "2D flat square torus ref (0.667)", "#0284c7"),
        ],
        ylim_top=1.34,
    )
    ax.legend(handles=hd, loc="upper left", fontsize=7.6, frameon=True)

    h = s["hypotheses"]
    fig.suptitle(
        f"EXP-026 High-q (q=384) Paramagnetic Co-Evolving Spin-Graph Hamiltonians (Exact Block-Gibbs Sampler)\n"
        f"Gates: {s['gates_passed']}/{s['gates_total']} | "
        f"H073a={h['H073a']} | H073b={h['H073b']} | H073c={h['H073c']}",
        fontsize=12.4,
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
