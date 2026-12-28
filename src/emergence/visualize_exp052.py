"""Generate publication-grade 4-panel warm print-magazine PNG for EXP-052:
  Panel A: Theorem 18 exact T->0 Boltzmann equilibrium P_eq(connected | H=-6N) across N=18..120
           showing crossover below 50% at N=96 vs finite-T PT fused connectivity (100% at N=48,64).
  Panel B: Macro-fusion vs first-order two-universe hysteresis: cold-replica connectivity across
           pt_from_er, pt_from_two_lobe_er, and pt_from_two_tori (N=48, 64).
  Panel C: Parallel-tempering hot-to-cold round trips & swap rates exposing crystal-fluid
           first-order latent-heat barrier in pt_from_two_tori vs healthy mixing in disordered starts.
  Panel D: Geometry of fused PT sheets (exact Reeb 1-width vs d_s_loc_15) vs 1D tube reference.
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
RES_DIR = ROOT / "results" / "EXP-052"
OUT_PNG = ROOT / "visualizations" / "figures" / "exp052_free_topology_pt_fission.png"


def main() -> None:
    df = pd.read_csv(RES_DIR / "runs.csv", keep_default_na=False)
    egf = pd.read_csv(RES_DIR / "theorem18_egf_table.csv")
    summary = json.loads((RES_DIR / "summary.json").read_text(encoding="utf-8"))
    ag = summary["aggregates"]

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.5), dpi=150)
    fig.patch.set_facecolor("#FAF7F0")
    for ax in axes.flat:
        ax.set_facecolor("#FAF7F0")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    # Panel A: Theorem 18 exact P_eq(connected) curve N=18..120 + PT finite-T points
    ax = axes[0, 0]
    ax.plot(egf["n"], egf["p_eq_conn"] * 100.0, "-o", color="#1B4D89", lw=2.0, ms=3.5, label="Exact T->0 P_eq(connected) (Theorem 18)")
    ax.axhline(50.0, color="#C83E2B", ls="--", lw=1.0, alpha=0.75, label="50% connected / disconnected crossover")
    ax.scatter([48, 64], [ag["pt_from_two_lobe_er_N48"]["cold_conn_frac_mean"] * 100.0, ag["pt_from_two_lobe_er_N64"]["cold_conn_frac_mean"] * 100.0],
               c="#0F766E", marker="D", s=75, zorder=5, label="PT T=0.28 from G_{N/2} U G_{N/2}")
    ax.scatter([48, 64], [ag["pt_from_two_tori_N48"]["cold_conn_frac_mean"] * 100.0, ag["pt_from_two_tori_N64"]["cold_conn_frac_mean"] * 100.0],
               c="#C83E2B", marker="X", s=85, zorder=5, label="PT T=0.28 from T_{N/2} U T_{N/2}")
    ax.annotate("N=96: 36.1%\n(majority split)", xy=(96, 36.08), xytext=(96, 63),
                ha="center", arrowprops=dict(arrowstyle="->", color="#C83E2B", lw=1.1),
                fontsize=8.2, color="#C83E2B", fontweight="bold")
    ax.set_xlabel("System Size N (even, N = 18..120)")
    ax.set_ylabel("Single-Component Share (%)")
    ax.set_xlim(14, 125)
    ax.set_ylim(-6, 110)
    ax.set_title("A. Theorem 18 Equilibrium Fission vs Finite-T PT", fontweight="bold", loc="left")
    ax.grid(alpha=0.22)
    ax.legend(frameon=False, fontsize=7.6, loc="lower left", bbox_to_anchor=(0.0, 0.13))

    # Panel B: Cold-replica connectivity across 3 start arms
    ax = axes[0, 1]
    arm_labels = ["ER start\n(N=48)", "Two-lobe ER\n(N=48)", "Two exact tori\n(N=48)", "ER start\n(N=64)", "Two-lobe ER\n(N=64)", "Two exact tori\n(N=64)"]
    keys = ["pt_from_er_N48", "pt_from_two_lobe_er_N48", "pt_from_two_tori_N48", "pt_from_er_N64", "pt_from_two_lobe_er_N64", "pt_from_two_tori_N64"]
    cols = ["#1B4D89", "#0F766E", "#C83E2B", "#1B4D89", "#0F766E", "#C83E2B"]
    x = np.arange(len(keys))
    vals = [ag[k]["cold_conn_frac_mean"] * 100.0 for k in keys]
    ax.bar(x, vals, width=0.58, color=cols)
    for i, k in enumerate(keys):
        sc = ag[k]["final_single_comp_count"]
        ax.text(x[i], vals[i] + 2.5, f"{vals[i]:.0f}%\n({sc}/6)", ha="center", va="bottom", fontsize=8.0, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(arm_labels, fontsize=7.8)
    ax.set_ylim(0, 118)
    ax.set_ylabel("Cold-Replica Single-Component (%)")
    ax.set_title("B. Macro-Fusion (Disordered) vs Two-Tori Hysteresis", fontweight="bold", loc="left")

    # Panel C: Round trips vs energy gap (first-order barrier)
    ax = axes[1, 0]
    styles = [
        ("pt_from_er", 48, "#1B4D89", "o", "ER N=48"),
        ("pt_from_two_lobe_er", 48, "#0F766E", "D", "Two-lobe ER N=48"),
        ("pt_from_two_tori", 48, "#C83E2B", "X", "Two tori N=48"),
        ("pt_from_er", 64, "#5B8AC5", "s", "ER N=64"),
        ("pt_from_two_lobe_er", 64, "#14B8A6", "^", "Two-lobe ER N=64"),
        ("pt_from_two_tori", 64, "#C98A1E", "P", "Two tori N=64"),
    ]
    for arm, n, col, mk, lbl in styles:
        sub = df[(df["arm"] == arm) & (df["n"].astype(int) == n)]
        ax.scatter(sub["cold_mean_gap"].astype(float), sub["round_trips"].astype(float), c=col, marker=mk, s=58, alpha=0.88, label=lbl)
    ax.set_xlabel("Cold-Replica Mean Energy Gap H + 6N (T = 0.28)")
    ax.set_ylabel("Complete Hot-to-Cold PT Round Trips")
    ax.set_title("C. First-Order Crystal-Fluid Latent-Heat Barrier", fontweight="bold", loc="left")
    ax.grid(alpha=0.22)
    ax.legend(frameon=False, fontsize=7.8, loc="upper right", ncol=2)

    # Panel D: Fused sheet 2D geometry (Reeb 1-width vs d_s_loc_15)
    ax = axes[1, 1]
    for arm, n, col, mk, lbl in [
        ("pt_from_er", 48, "#1B4D89", "o", "ER N=48"),
        ("pt_from_two_lobe_er", 48, "#0F766E", "D", "Two-lobe ER N=48"),
        ("pt_from_er", 64, "#5B8AC5", "s", "ER N=64"),
        ("pt_from_two_lobe_er", 64, "#C98A1E", "^", "Two-lobe ER N=64"),
    ]:
        sub = df[(df["arm"] == arm) & (df["n"].astype(int) == n)]
        ax.scatter(sub["reeb_1width"].astype(float), sub["d_s_loc_15"].astype(float), c=col, marker=mk, s=56, alpha=0.88, label=lbl)
    ax.scatter([8.0], [1.993], c="#1B4D89", marker="*", s=150, zorder=5)
    ax.annotate("C8xC8 Torus", (8.0, 1.993), xytext=(7.8, 2.02), ha="right", fontsize=8.0, color="#1B4D89", fontweight="bold")
    ax.scatter([4.0], [0.988], c="#C83E2B", marker="*", s=150, zorder=5)
    ax.annotate("C32[2K1] 1D Tube", (4.0, 0.988), xytext=(4.2, 0.96), ha="left", fontsize=8.0, color="#C83E2B", fontweight="bold")
    ax.set_xlim(3.5, 8.6)
    ax.set_ylim(0.85, 2.15)
    ax.set_xlabel("Exact Reeb 1-Width (rw)")
    ax.set_ylabel("Late-Time Spectral Dimension d_s_loc(t=15)")
    ax.set_title("D. Fused PT Sheets Are 2D Bulk, Not 1D Tubes", fontweight="bold", loc="left")
    ax.grid(alpha=0.22)
    ax.legend(frameon=False, fontsize=7.8, loc="lower right")

    g_str = " | ".join(f"{k.split('_')[0]}: {'PASS' if v['passed'] else 'FAIL'}" for k, v in summary["gates"].items())
    fig.suptitle(
        f"EXP-052: Unconstrained-Topology PT Macro-Fusion, Two-Tori Hysteresis & Theorem 18 Equilibrium Fission ({g_str})",
        fontsize=11.4, fontweight="bold", y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=150)
    plt.close(fig)
    print(f"Wrote EXP-052 4-panel figure ({OUT_PNG.stat().st_size:,} bytes) -> {OUT_PNG}")


if __name__ == "__main__":
    main()
