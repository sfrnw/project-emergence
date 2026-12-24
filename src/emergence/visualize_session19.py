"""Generate Session 19 figure for EXP-001f (H043a / H043b)."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "visualizations" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    res_dir = ROOT / "results" / "EXP-001f"
    df_sum = pd.read_csv(res_dir / "summary_table.csv")

    fig, axes = plt.subplots(1, 3, figsize=(16.2, 5.0), dpi=160)
    ests = ["bartlett_lag1_legacy", "flattop_pw_precision_bonf", "circular_shift_precision_fwer"]
    est_labels = ["Lag-1 Bartlett\n(Legacy)", "Politis-White\nFlat-Top HAC", "Circular-Shift\nWestfall-Young"]
    colors = ["#dc2626", "#2563eb", "#16a34a"]

    # Panel A: Global Null FWER across 4 Null Regimes
    ax = axes[0]
    nulls = ["null_iid", "null_ar1_phi70", "null_ar2_osc", "null_noisy_hmm"]
    n_labels = ["iid\n(n=30)", "AR(1) 0.70\n(n=30)", "AR(2) Osc\n(n=30)", "Noisy HMM\n(n=30)"]
    x = np.arange(len(nulls))
    w = 0.26
    for idx, (e, lbl, col) in enumerate(zip(ests, est_labels, colors)):
        vals = [float(df_sum[(df_sum["estimator"] == e) & (df_sum["regime"] == r)]["fwer"].iloc[0]) for r in nulls]
        bars = ax.bar(x + (idx - 1) * w, vals, width=w, color=col, edgecolor="#1e293b", lw=0.7, label=lbl.replace("\n", " "))
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.02, f"{v:.2f}", ha="center", va="bottom", fontsize=7.0, fontweight="bold")
    ax.axhline(0.05, color="#0f172a", ls="--", lw=1.0, label="Nominal alpha=0.05")
    ax.axhline(4.0 / 30.0, color="#64748b", ls=":", lw=1.0, label="Pre-reg gate (0.133)")
    ax.set_xticks(x)
    ax.set_xticklabels(n_labels, fontsize=8.0)
    ax.set_ylim(0, 1.18)
    ax.set_ylabel("Empirical Global-Null FWER")
    ax.set_title("A. Multi-Lag Null FWER Calibration (120 Null Runs)")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=7.0, loc="upper left")

    # Panel B: Disconnected & Connected Edge F1
    ax = axes[1]
    graphs = ["disjoint_2x_grid4x4", "disjoint_4x_grid4x4", "connected_ising_2d", "connected_ising_tree", "connected_ising_regular4", "connected_gauss_hmm_2d"]
    g_labels = ["2x 4x4\nDisjoint", "4x 4x4\nDisjoint", "Ising\n2D Grid", "Ising\nTree", "Ising\n4-Reg", "Sticky HMM\n2D Gauss"]
    x2 = np.arange(len(graphs))
    for idx, (e, lbl, col) in enumerate(zip(ests, est_labels, colors)):
        vals = [float(df_sum[(df_sum["estimator"] == e) & (df_sum["regime"] == r)]["mean_edge_f1"].iloc[0]) for r in graphs]
        ax.bar(x2 + (idx - 1) * w, vals, width=w, color=col, edgecolor="#1e293b", lw=0.7, label=lbl.replace("\n", " "))
    ax.axhline(0.85, color="#64748b", ls=":", lw=1.0, label="HMM F1 gate (0.85)")
    ax.set_xticks(x2)
    ax.set_xticklabels(g_labels, fontsize=7.5)
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("Mean Edge F1 Score")
    ax.set_title("B. Structural Recovery Across 6 Graph Regimes")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=7.0, loc="lower left")

    # Panel C: Mean False Edges on Noisy HMM Null vs Sticky HMM 2D Recall
    ax = axes[2]
    hmm_fp = [float(df_sum[(df_sum["estimator"] == e) & (df_sum["regime"] == "null_noisy_hmm")]["mean_fp"].iloc[0]) for e in ests]
    ghmm_rec = [float(df_sum[(df_sum["estimator"] == e) & (df_sum["regime"] == "connected_gauss_hmm_2d")]["mean_recall"].iloc[0]) for e in ests]
    ghmm_f1 = [float(df_sum[(df_sum["estimator"] == e) & (df_sum["regime"] == "connected_gauss_hmm_2d")]["mean_edge_f1"].iloc[0]) for e in ests]
    x3 = np.arange(len(ests))
    ax2 = ax.twinx()
    b_fp = ax.bar(x3 - 0.18, hmm_fp, width=0.34, color="#ef4444", alpha=0.85, edgecolor="#1e293b", lw=0.7, label="Noisy-HMM Null Mean FPs")
    b_f1 = ax2.bar(x3 + 0.18, ghmm_f1, width=0.34, color="#2563eb", alpha=0.85, edgecolor="#1e293b", lw=0.7, label="Sticky-HMM 2D Edge F1")
    for b, v in zip(b_fp, hmm_fp):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.0, f"{v:.2f}", ha="center", va="bottom", fontsize=8.0, fontweight="bold", color="#b91c1c")
    for b, v, r_v in zip(b_f1, ghmm_f1, ghmm_rec):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.03, f"F1={v:.2f}\nR={r_v:.2f}", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color="#1d4ed8")
    ax.set_xticks(x3)
    ax.set_xticklabels(est_labels, fontsize=8.0)
    ax.set_ylabel("Mean False Edges on Noisy-HMM Null", color="#b91c1c")
    ax2.set_ylabel("Sticky-HMM 2D Coupling F1 / Recall", color="#1d4ed8")
    ax.set_ylim(0, max(hmm_fp) * 1.22 + 2.0)
    ax2.set_ylim(0, 1.22)
    ax.set_title("C. Null False-Edge Elimination vs Coupled Recall")
    ax.grid(axis="y", alpha=0.2)

    fig.suptitle(
        "EXP-001f: Multi-Lag Autocorrelation-Robust FWER Calibration (Politis-White Flat-Top HAC & Circular-Shift Westfall-Young)",
        fontsize=10.8,
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp001f_multilag_fwer.png")
    plt.close(fig)
    print("Generated Session 19 figure successfully!")


if __name__ == "__main__":
    main()
