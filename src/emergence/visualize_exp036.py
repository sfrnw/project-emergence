"""Generate the 4-panel summary figure for EXP-036 (2-Hop Local Congestion + Exact LP Ricci-Flat Crystallization)."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SUMMARY_PATH = ROOT / "results" / "EXP-036" / "summary.json"
OUT_PNG = ROOT / "visualizations" / "figures" / "exp036_cn2_ricci_crystallization.png"


def main() -> None:
    with open(SUMMARY_PATH, encoding="utf-8") as f:
        s = json.load(f)

    arm_order = [
        ("cn2_af_ricci_sa_wolff", "cn<=2 + AF + Ricci\n(SA+Wolff, eta=4)", "#10b981"),
        ("no_cn2_af_ricci_sa_wolff", "No cn<=2 Ablation\n(SA+Wolff, eta=0)", "#f59e0b"),
        ("cn2_pure_ricci_sa", "No Spin Ablation\n(SA, J=0, eta=4)", "#0284c7"),
        ("cn2_af_ricci_pt_wolff", "cn<=2 + AF + Ricci\n(PT+Wolff, R=12)", "#059669"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(13.8, 9.6), dpi=160)
    fig.patch.set_facecolor("#ffffff")
    x = np.arange(len(arm_order))
    w = 0.34

    size_handles = [
        Patch(facecolor="#94a3b8", edgecolor="#1e293b", alpha=0.92, label="N = 36"),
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
        for n_str, offset, alpha, hatch in [("36", -w / 2, 0.92, ""), ("48", +w / 2, 0.65, "//")]:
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
        ax.set_xticklabels([lbl for _, lbl, _ in arm_order], fontsize=8.4)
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

    _plot_bars(
        axes[0, 0],
        "rms_kappa",
        "A. Exact LP Ollivier-Ricci Flatness (RMS |kappa_OR|)",
        "RMS Edge Curvature (0 = exact flat 2D manifold)",
        [(0.075, "H078a flatness ceiling (0.075)", "#059669")],
        ylim_top=0.22,
        loc="upper left",
    )

    _plot_bars(
        axes[0, 1],
        "frac_flat_edges",
        "B. Fraction of Exactly Flat Edges (|kappa_OR| = 0)",
        "Fraction of Edges With Exact kappa_OR = 0",
        [(0.85, "H078a flat-edge floor (0.85)", "#059669")],
        ylim_top=1.30,
        loc="upper right",
    )

    _plot_bars(
        axes[1, 0],
        "frac_edges_in_2sq",
        "C. Emergent Pure 2-Square Edges (Zero Square Counting!)",
        "Fraction of Edges in Exactly 2 Squares",
        [(0.85, "H078a 2-square floor (0.85)", "#059669")],
        ylim_top=1.30,
        loc="upper right",
    )

    _plot_bars(
        axes[1, 1],
        "d_s_loc_15",
        "D. Anti-Tube Late-Time Spectral Dimension d_s_loc(t=15)",
        "Instantaneous Lazy-Walk d_s_loc(t=15)",
        [
            (1.83, "2D flat torus C6xC8 ref (1.83)", "#0284c7"),
            (1.65, "H078b anti-tube floor at N=48 (1.65)", "#059669"),
            (0.99, "1D flat blowup C24[2K1] ref (0.99)", "#dc2626"),
        ],
        ylim_top=2.75,
        loc="upper right",
    )

    h = s["hypotheses"]
    p36 = s["arms"]["cn2_af_ricci_sa_wolff"]["36"]["perfect_flat_surface_count"]
    p48 = s["arms"]["cn2_af_ricci_sa_wolff"]["48"]["perfect_flat_surface_count"]
    fig.suptitle(
        f"EXP-036 Single-Rule 2-Hop Congestion + AF Spin + Exact LP Ricci-Flat Crystallization (N=36, 48)\n"
        f"Gates: {s['gates_passed']}/{s['gates_total']} | H078a={h['H078a']} | H078b={h['H078b']} | "
        f"Perfect Flat 2D Surfaces: {p36}/8 (N=36), {p48}/8 (N=48)",
        fontsize=11.6,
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
