"""Generate publication-grade 4-panel PNG figure for EXP-048:
  Panel A: Exact flat 2D manifold crystallization rates at N=48 & N=64 (primary vs -3|E| control)
           with Clopper-Pearson 95% CIs and A01 compact / intermediate / thin breakdown.
  Panel B: Exact Ollivier-Ricci flatness (frac_flat_edges) & rms_kappa distribution across all 48 runs.
  Panel C: Size-growing 2D geometry (mean_dist, dist_ratio vs bipartite rewired, MILP min-bisection lb).
  Panel D: N=64 anti-tube spectral dimension d_s_loc_15 vs Reeb 1-width with exact reference curves.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES_DIR = ROOT / "results" / "EXP-048"
OUT_PNG = ROOT / "visualizations" / "figures" / "exp048_n64_burgers_scaling.png"


def main() -> None:
    df = pd.read_csv(RES_DIR / "runs.csv", keep_default_na=False)
    summary = json.loads((RES_DIR / "summary.json").read_text(encoding="utf-8"))
    ag = summary["aggregates"]

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.5), dpi=150)
    fig.patch.set_facecolor("#FAF7F0")
    for ax in axes.flat:
        ax.set_facecolor("#FAF7F0")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    # Panel A: Crystallization rates + shape breakdown
    ax = axes[0, 0]
    labels = ["N=48\nAF-Spin\n(Primary)", "N=48\n-3|E| Ctrl\n(J=0)", "N=64\nAF-Spin\n(Primary)", "N=64\n-3|E| Ctrl\n(J=0)"]
    keys = ["local_zsw_b8w_eta20_N48", "edge_reward_j0_ctrl_N48", "local_zsw_b8w_eta20_N64", "edge_reward_j0_ctrl_N64"]
    x = np.arange(4)
    comp = [ag[k]["compact_crystal_count"] / 12.0 * 100.0 for k in keys]
    inter = [ag[k]["intermediate_crystal_count"] / 12.0 * 100.0 for k in keys]
    thin = [ag[k]["thin_crystal_count"] / 12.0 * 100.0 for k in keys]
    rates = [ag[k]["perfect_flat_surface_rate"] * 100.0 for k in keys]
    ci_lo = [rates[i] - ag[k]["perfect_ci95"][0] * 100.0 for i, k in enumerate(keys)]
    ci_hi = [ag[k]["perfect_ci95"][1] * 100.0 - rates[i] for i, k in enumerate(keys)]

    ax.bar(x, comp, width=0.55, color="#1B4D89", label="Compact (L >= sqrt(N))")
    ax.bar(x, inter, bottom=comp, width=0.55, color="#3B82F6", label="Intermediate")
    ax.bar(x, thin, bottom=np.array(comp) + np.array(inter), width=0.55, color="#C98A1E", label="Thin (L <= 0.75 sqrt(N))")
    ax.errorbar(x, rates, yerr=[ci_lo, ci_hi], fmt="none", ecolor="#1E293B", capsize=5, lw=1.4)
    for i, k in enumerate(keys):
        cnt = ag[k]["perfect_flat_surface_count"]
        ax.text(x[i], min(96, ag[k]["perfect_ci95"][1] * 100.0 + 3.0), f"{cnt}/12\n({rates[i]:.1f}%)",
                ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#1E293B")
    ax.axhline(41.7, color="#1B4D89", ls="--", lw=0.9, alpha=0.5)
    ax.axhline(25.0, color="#C83E2B", ls=":", lw=1.0, alpha=0.6)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylim(0, 108)
    ax.set_ylabel("Exact Flat 2D Manifolds (%)")
    ax.set_title("A. Single-Rule Crystallization vs Matched -3|E| Control", fontweight="bold", loc="left")
    ax.legend(frameon=False, fontsize=8, loc="upper right")

    # Panel B: Flatness vs RMS kappa scatter
    ax = axes[0, 1]
    styles = [
        ("local_zsw_b8w_eta20", 48, "#1B4D89", "o", "Primary N=48"),
        ("local_zsw_b8w_eta20", 64, "#0F766E", "D", "Primary N=64"),
        ("edge_reward_j0_ctrl", 48, "#C83E2B", "x", "-3|E| Ctrl N=48"),
        ("edge_reward_j0_ctrl", 64, "#C98A1E", "^", "-3|E| Ctrl N=64"),
    ]
    for arm, n, col, mk, lbl in styles:
        sub = df[(df["arm"] == arm) & (df["n"].astype(int) == n)]
        ax.scatter(sub["rms_kappa"].astype(float), sub["frac_flat_edges"].astype(float) * 100.0,
                   c=col, marker=mk, s=48, alpha=0.85, label=lbl, zorder=3)
    ax.set_xlabel("RMS Ollivier-Ricci Curvature (rms_kappa)")
    ax.set_ylabel("Exact Ricci-Flat Edges (%)")
    ax.set_title("B. Exact Curvature Flatness: AF Spins vs -3|E| Control", fontweight="bold", loc="left")
    ax.grid(alpha=0.22)
    ax.legend(frameon=False, fontsize=8, loc="lower left")

    # Panel C: 2D Spatial Extension & MILP Min-Bisection Growth (N=48 -> N=64)
    ax = axes[1, 0]
    p48_df = df[(df["arm"] == "local_zsw_b8w_eta20") & (df["n"].astype(int) == 48)]
    p64_df = df[(df["arm"] == "local_zsw_b8w_eta20") & (df["n"].astype(int) == 64)]
    c64_df = df[(df["arm"] == "edge_reward_j0_ctrl") & (df["n"].astype(int) == 64)]
    ax.scatter(p48_df["mean_dist"].astype(float), p48_df["bal_cut_dual_lb"].astype(float),
               c="#1B4D89", marker="o", s=55, alpha=0.85, label="Primary N=48 (MILP lb >= 8)")
    ax.scatter(p64_df["mean_dist"].astype(float), p64_df["bal_cut_dual_lb"].astype(float),
               c="#0F766E", marker="D", s=55, alpha=0.85, label="Primary N=64 (MILP lb >= 10)")
    ax.scatter(c64_df["mean_dist"].astype(float), c64_df["bal_cut_dual_lb"].astype(float),
               c="#C98A1E", marker="^", s=45, alpha=0.65, label="-3|E| Ctrl N=64")
    ax.axhline(10, color="#0F766E", ls="--", lw=1.0, alpha=0.7, label="N=64 MILP cut gate (>= 10)")
    ax.set_xlabel("Mean Shortest-Path Distance <d>")
    ax.set_ylabel("Certified HiGHS MILP Min-Bisection LB")
    ax.set_title("C. Size-Growing Spatial Extension & Non-Pinched Cuts", fontweight="bold", loc="left")
    ax.grid(alpha=0.22)
    ax.legend(frameon=False, fontsize=8, loc="upper right")

    # Panel D: N=64 Anti-Tube Spectral Dim vs Reeb 1-Width
    ax = axes[1, 1]
    ax.scatter(p64_df["reeb_1width"].astype(float), p64_df["d_s_loc_15"].astype(float),
               c="#0F766E", marker="D", s=60, alpha=0.85, label="Primary N=64 runs (n=12)")
    ax.scatter(c64_df["reeb_1width"].astype(float), c64_df["d_s_loc_15"].astype(float),
               c="#C98A1E", marker="^", s=45, alpha=0.65, label="-3|E| Ctrl N=64 (n=12)")
    refs = [
        (8.0, 1.993, "C8xC8 Torus (L=8)", "#1B4D89"),
        (8.0, 1.901, "diag-8-8-0 Klein (L=8)", "#2563EB"),
        (8.0, 1.604, "torus-64-5-1 Thin (L=6)", "#D97706"),
        (4.0, 0.988, "C32[2K1] 1D Tube", "#C83E2B"),
    ]
    for rx, ry, rlbl, rcol in refs:
        ax.scatter([rx], [ry], c=rcol, marker="*", s=160, zorder=5)
        ax.annotate(rlbl, (rx, ry), xytext=(rx - 0.15 if rx > 6 else rx + 0.15, ry - 0.06),
                    ha="right" if rx > 6 else "left", fontsize=7.8, color=rcol, fontweight="bold")
    ax.axhline(1.78, color="#0F766E", ls="--", lw=0.9, alpha=0.6)
    ax.axvline(6.50, color="#0F766E", ls="--", lw=0.9, alpha=0.6)
    ax.set_xlabel("Discrete Urysohn / Reeb 1-Width (rw)")
    ax.set_ylabel("Late-Time Spectral Dimension d_s_loc(t=15)")
    ax.set_title("D. N=64 Intrinsic 2D Geometry vs 1D Tube & Thin Refs", fontweight="bold", loc="left")
    ax.set_xlim(3.2, 8.8)
    ax.set_ylim(0.85, 2.15)
    ax.grid(alpha=0.22)
    ax.legend(frameon=False, fontsize=8, loc="lower right")

    g_str = " | ".join(
        f"{k.split('_')[0]}: {'PASS' if v['passed'] else 'FAIL'}" for k, v in summary["gates"].items()
    )
    fig.suptitle(
        f"EXP-048: Single-Rule Burgers-8w Scaling to N=64 vs Matched -3|E| Edge-Reward Control ({g_str})",
        fontsize=12, fontweight="bold", y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=150)
    plt.close(fig)
    print(f"Wrote EXP-048 4-panel figure ({OUT_PNG.stat().st_size:,} bytes) -> {OUT_PNG}")


if __name__ == "__main__":
    main()
