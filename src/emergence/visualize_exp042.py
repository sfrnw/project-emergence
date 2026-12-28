"""Render the 4-panel summary figure for EXP-042 (Two-Regime Phase 0 + Damped 3-Wave Crystallization)."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SUMMARY_PATH = ROOT / "results" / "EXP-042" / "summary.json"
OUT_PNG = ROOT / "visualizations" / "figures" / "exp042_phase0_cyclic_warm_n48.png"


def main() -> None:
    with open(SUMMARY_PATH, encoding="utf-8") as f:
        s = json.load(f)

    arm_order = [
        ("phase0_cyclic_eta05", "Single-Rule Phase-0 + Cyclic Warm\n(J=-3, g=16, eta=0.5, n=12)", "#10b981"),
        ("no_spin_phase0_null", "Zero-Spin Causal Control\n(J=0, g=16, eta=0.5, n=12)", "#3b82f6"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(13.2, 9.4), dpi=160)
    x = np.arange(len(arm_order))
    w = 0.34

    size_handles = [
        mpatches.Patch(facecolor="#94a3b8", edgecolor="#1e293b", alpha=0.92, label="N = 36 (n=12)"),
        mpatches.Patch(facecolor="#94a3b8", edgecolor="#1e293b", alpha=0.65, hatch="//", label="N = 48 (n=12)"),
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
                    fontsize=8.2,
                    color="#0f172a",
                    zorder=6,
                    bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.88, "pad": 0.8},
                )
        line_handles = []
        if ref_lines:
            for yv, lab, lcol in ref_lines:
                line_handles.append(ax.axhline(yv, color=lcol, linestyle="--", linewidth=1.15, alpha=0.85, label=lab))
        ax.set_xticks(x)
        ax.set_xticklabels([lbl for _, lbl, _ in arm_order], fontsize=9.0)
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
        ax.legend(handles=line_handles + size_handles, loc=loc, fontsize=7.8, frameon=True)

    # Panel A: Exact Flat 2D Manifold Crystallization (Perfect & Spin-Blind)
    ax0 = axes[0, 0]
    for n_str, offset, alpha, hatch in [("36", -w / 2, 0.92, ""), ("48", +w / 2, 0.65, "//")]:
        vals = [s["arms"][aid][n_str]["perfect_flat_surface_count"] / 12.0 for aid, _, _ in arm_order]
        cols = [col for _, _, col in arm_order]
        bars = ax0.bar(x + offset, vals, width=w, color=cols, alpha=alpha, edgecolor="#1e293b", linewidth=0.8, hatch=hatch)
        for b, aid in zip(bars, [a for a, _, _ in arm_order]):
            cnt = s["arms"][aid][n_str]["perfect_flat_surface_count"]
            sb = s["arms"][aid][n_str]["spin_blind_flat_surface_count"]
            tc = s["arms"][aid][n_str]["torus_count"]
            kc = s["arms"][aid][n_str]["klein_count"]
            lbl = f"{cnt}/12\n(T{tc},K{kc})" if cnt > 0 else f"0/12\n(sb:{sb})"
            ax0.text(
                b.get_x() + b.get_width() / 2,
                cnt / 12.0 + 0.03,
                lbl,
                ha="center",
                va="bottom",
                fontsize=8.0,
                color="#0f172a",
                zorder=6,
                bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.88, "pad": 0.8},
            )
    l1 = ax0.axhline(5.0 / 12.0, color="#059669", linestyle="--", linewidth=1.15, alpha=0.85, label="H081a N=36 floor (5/12)")
    l2 = ax0.axhline(3.0 / 12.0, color="#0284c7", linestyle=":", linewidth=1.15, alpha=0.85, label="H081a N=48 floor (3/12)")
    ax0.set_xticks(x)
    ax0.set_xticklabels([lbl for _, lbl, _ in arm_order], fontsize=9.0)
    ax0.set_title("A. Multi-Size Exact Closed Flat 2D Manifold Crystallization", fontsize=11, fontweight="bold", pad=8)
    ax0.set_ylabel("Fraction Perfect Flat T^2 / K^2 (H = -2|J|N)", fontsize=9.5)
    ax0.set_ylim(0, 1.32)
    ax0.grid(axis="y", alpha=0.25)
    ax0.spines["top"].set_visible(False)
    ax0.spines["right"].set_visible(False)
    ax0.legend(handles=[l1, l2] + size_handles, loc="upper right", fontsize=7.8, frameon=True)

    _plot_bars(
        axes[0, 1],
        "rms_kappa",
        "B. Exact Integer-LP Ollivier-Ricci Flatness (RMS |kappa_OR|)",
        "RMS Edge Curvature (0 = exact flat 2D manifold)",
        [
            (0.060, "H081a N=36 ceiling (0.060)", "#059669"),
            (0.080, "H081a N=48 ceiling (0.080)", "#0284c7"),
        ],
        ylim_top=0.17,
        loc="upper left",
    )

    _plot_bars(
        axes[1, 0],
        "frac_edges_in_2sq",
        "C. Emergent Pure 2-Square Edges (Zero Square Counting!)",
        "Fraction of Edges in Exactly 2 Squares",
        [
            (0.88, "H081a N=36 floor (0.88)", "#059669"),
            (0.84, "H081a N=48 floor (0.84)", "#0284c7"),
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
            (1.72, "H081b anti-tube floor at N=48 (1.72)", "#059669"),
            (0.99, "1D flat blowup C24[2K1] ref (0.99)", "#dc2626"),
        ],
        ylim_top=2.75,
        loc="upper right",
    )

    h = s["hypotheses"]
    p36 = s["arms"]["phase0_cyclic_eta05"]["36"]["perfect_flat_surface_count"]
    p48 = s["arms"]["phase0_cyclic_eta05"]["48"]["perfect_flat_surface_count"]
    fig.suptitle(
        f"EXP-042 Constant Single-Rule Phase-0 + Damped 3-Wave Crystallization (N=36, 48; n=12 seeds)\n"
        f"Gates: {s['gates_passed']}/{s['gates_total']} | H081a={h['H081a']} | H081b={h['H081b']} | H081c={h['H081c']} | "
        f"Perfect Surfaces: {p36}/12 (N=36), {p48}/12 (N=48)",
        fontsize=12.0,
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
