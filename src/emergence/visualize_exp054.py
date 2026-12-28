"""Generate publication-grade 4-panel warm print-magazine (#FAF7F0) PNG for EXP-054:
  Panel A: Zero-target-degree dimensional staircase (<d> vs r = |J|/alpha across 1D r=3,
           odd-window r=5.75 g=0 vs g=60, 2D r=7, and 3D r=11).
  Panel B: Curvature-forced valence jump at r=5.75 (vertex potential prefers d=3, yet
           gamma=60 > 36 sharp boundary-strip threshold jumps degree-4 share from 0% to >60%).
  Panel C: Zero-target-degree 2D crystallization yields (N=36, 48) vs matched spinless
           edge-reward control (0/16).
  Panel D: Emergent structural & spectral separation across the 1D -> 2D -> 3D staircase
           (rms_kappa, d_s_loc_15, and octahedral K_{2,2,2} vertex-link emergence).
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
RES_DIR = ROOT / "results" / "EXP-054"
OUT_PNG = ROOT / "visualizations" / "figures" / "exp054_dimensional_staircase.png"


def main() -> None:
    df = pd.read_csv(RES_DIR / "runs.csv", keep_default_na=False)
    summary = json.loads((RES_DIR / "summary.json").read_text(encoding="utf-8"))
    ag = summary["aggregates"]

    fig, axes = plt.subplots(2, 2, figsize=(13.6, 9.4), dpi=150)
    fig.patch.set_facecolor("#FAF7F0")
    for ax in axes.flat:
        ax.set_facecolor("#FAF7F0")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    # Panel A: Theorem 19 theoretical even-degree staircase + empirical EXP-054 arms
    ax = axes[0, 0]
    r_grid = np.linspace(1.5, 12.2, 400)
    # Even-degree staircase: D=1 (d=2) on (1,5), D=2 (d=4) on (5,9), D=3 (d=6) on (9,13)
    d_stair = np.where(r_grid < 5.0, 2.0, np.where(r_grid < 9.0, 4.0, 6.0))
    ax.plot(r_grid, d_stair, "-", color="#1B4D89", lw=2.2, alpha=0.85, label="Theorem 19 flat staircase (d = 2D)")
    ax.plot(r_grid, (r_grid + 1.0) / 2.0, ":", color="#7A828E", lw=1.3, label="Vertex parabola center d*(r) = (r+1)/2")
    ax.axvspan(5.5, 6.0, color="#F3D9CE", alpha=0.55, label="Odd window r in (5.5, 6): prior says d=3")

    pts = [
        (3.0, ag["dim1_r3_N36"]["mean_deg"], "#0F766E", "o", "1D r=3 (N=36)"),
        (5.75, ag["odd_r575_g0_N36"]["mean_deg"], "#C83E2B", "X", "r=5.75 g=0 (prior d=3)"),
        (5.75, ag["odd_r575_g60_N36"]["mean_deg"], "#C98A1E", "D", "r=5.75 g=60 (Ricci jump)"),
        (7.0, ag["dim2_r7_N36"]["mean_deg"], "#1B4D89", "s", "2D r=7 (N=36, 48)"),
        (11.0, ag["dim3_r11_N38"]["mean_deg"], "#6B21A8", "^", "3D r=11 (N=38)"),
    ]
    for rx, dy, col, mk, lbl in pts:
        ax.scatter([rx], [dy], c=col, marker=mk, s=95, zorder=5, label=lbl)
    ax.annotate("", xy=(5.75, ag["odd_r575_g60_N36"]["mean_deg"] - 0.08),
                xytext=(5.75, ag["odd_r575_g0_N36"]["mean_deg"] + 0.08),
                arrowprops=dict(arrowstyle="->", color="#C83E2B", lw=1.8))
    ax.set_xlabel("Dimensionless Spin-to-Wedge Ratio r = |J| / alpha")
    ax.set_ylabel("Emergent Mean Degree <d>")
    ax.set_xlim(1.5, 12.2)
    ax.set_ylim(1.4, 6.8)
    ax.set_yticks([2, 3, 4, 5, 6])
    ax.set_title("A. Zero-Target-Degree Dimensional Staircase", fontweight="bold", loc="left")
    ax.grid(alpha=0.22)
    ax.legend(frameon=False, fontsize=7.4, loc="upper left", ncol=1)

    # Panel B: Paired curvature-forced 3 -> 4 valence jump at r = 5.75 (N = 36)
    ax = axes[0, 1]
    o0 = df[df["arm"] == "odd_r575_g0"].sort_values("seed")
    o60 = df[df["arm"] == "odd_r575_g60"].sort_values("seed")
    seeds = np.arange(len(o0))
    w = 0.36
    ax.bar(seeds - w / 2, o0["frac_d4"].astype(float) * 100.0, width=w, color="#C83E2B", alpha=0.85, label="gamma = 0 (curvature OFF)")
    ax.bar(seeds + w / 2, o60["frac_d4"].astype(float) * 100.0, width=w, color="#0F766E", alpha=0.90, label="gamma = 60 > 36 (Ricci flatness ON)")
    ax.axhline(50.0, color="#1B4D89", ls="--", lw=1.0, alpha=0.7)
    ax.set_xticks(seeds)
    ax.set_xticklabels([f"s{i}" for i in seeds], fontsize=8.4)
    ax.set_ylim(0, 108)
    ax.set_ylabel("Fraction of Degree-4 Vertices (%)")
    ax.set_xlabel("Paired Unconstrained ER Starts (N = 36, r = 5.75)")
    p_d4 = summary["paired_tests"]["odd_r575_d4_two_sided_p"]
    ax.set_title(f"B. Curvature-Forced Valence Jump d=3 -> d=4 (p={p_d4:.4f})", fontweight="bold", loc="left")
    ax.grid(axis="y", alpha=0.22)
    ax.legend(frameon=False, fontsize=8.0, loc="upper right")

    # Panel C: Zero-target-degree 2D crystallization vs matched spinless edge-reward control
    ax = axes[1, 0]
    cats = ["r=7 AF\n(N=36)", "Edge ctrl\n(N=36)", "r=7 AF\n(N=48)", "Edge ctrl\n(N=48)"]
    keys = ["dim2_r7_N36", "dim2_r7_edge_ctrl_N36", "dim2_r7_N48", "dim2_r7_edge_ctrl_N48"]
    cols = ["#1B4D89", "#B4AFA5", "#0F766E", "#B4AFA5"]
    x = np.arange(len(keys))
    rates = [100.0 * ag[k]["perfect_2d_count"] / ag[k]["n_seeds"] for k in keys]
    ax.bar(x, rates, width=0.56, color=cols)
    for i, k in enumerate(keys):
        cnt, tot = ag[k]["perfect_2d_count"], ag[k]["n_seeds"]
        ax.text(x[i], rates[i] + 2.5, f"{rates[i]:.0f}%\n({cnt}/{tot})", ha="center", va="bottom", fontsize=8.4, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(cats, fontsize=8.4)
    ax.set_ylim(0, 118)
    ax.set_ylabel("Exact Flat 2D Surfaces (%)")
    p_pool = summary["paired_tests"]["dim2_vs_ctrl_pooled_p"]
    ax.set_title(f"C. Zero-Target-4 2D Crystallization vs Spinless Control (p={p_pool:.2e})", fontweight="bold", loc="left")
    ax.grid(axis="y", alpha=0.22)

    # Panel D: Degree composition across the 1D -> (3->4) -> 2D -> 3D staircase
    ax = axes[1, 1]
    arm_keys = ["dim1_r3_N36", "odd_r575_g0_N36", "odd_r575_g60_N36", "dim2_r7_N36", "dim2_r7_N48", "dim3_r11_N38"]
    arm_lbls = ["1D r=3\nN=36", "r=5.75\ng=0", "r=5.75\ng=60", "2D r=7\nN=36", "2D r=7\nN=48", "3D r=11\nN=38"]
    x = np.arange(len(arm_keys))
    d2 = np.array([ag[k]["frac_d2_mean"] * 100.0 for k in arm_keys])
    d3 = np.array([ag[k]["frac_d3_mean"] * 100.0 for k in arm_keys])
    d4 = np.array([ag[k]["frac_d4_mean"] * 100.0 for k in arm_keys])
    d6 = np.array([ag[k]["frac_d6_mean"] * 100.0 for k in arm_keys])
    d_other = np.maximum(0.0, 100.0 - (d2 + d3 + d4 + d6))
    ax.bar(x, d2, width=0.58, color="#0F766E", label="deg = 2 (1D)")
    ax.bar(x, d3, bottom=d2, width=0.58, color="#C83E2B", label="deg = 3 (odd)")
    ax.bar(x, d4, bottom=d2 + d3, width=0.58, color="#1B4D89", label="deg = 4 (2D)")
    ax.bar(x, d6, bottom=d2 + d3 + d4, width=0.58, color="#6B21A8", label="deg = 6 (3D)")
    ax.bar(x, d_other, bottom=d2 + d3 + d4 + d6, width=0.58, color="#C98A1E", label="other (d=5,7)")
    ax.set_xticks(x)
    ax.set_xticklabels(arm_lbls, fontsize=8.0)
    ax.set_ylim(0, 114)
    ax.set_ylabel("Vertex Degree Composition (%)")
    ax.set_title("D. Emergent Vertex Valence Distribution Across Regimes", fontweight="bold", loc="left")
    ax.legend(frameon=False, fontsize=7.6, loc="upper center", ncol=5, bbox_to_anchor=(0.5, 1.01))

    g_str = " | ".join(f"{k.split('_')[0]}: {'PASS' if v['passed'] else 'FAIL'}" for k, v in summary["gates"].items())
    fig.suptitle(
        f"EXP-054: Zero-Target-Degree Dimensional Staircase (1D / 2D / 3D) & Curvature-Forced 3 -> 4 Jump ({g_str})",
        fontsize=11.4, fontweight="bold", y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=150)
    plt.close(fig)
    print(f"Wrote EXP-054 4-panel figure ({OUT_PNG.stat().st_size:,} bytes) -> {OUT_PNG}")


if __name__ == "__main__":
    main()
