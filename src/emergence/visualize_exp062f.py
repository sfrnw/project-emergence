"""Warm-paper editorial 3-panel figure for EXP-062f & Theorem 29 (Connected Q4-Handle
Obstruction and 2x2 Crossed Separation of alpha_+ and t).

Author: Aleksandr Safronov, in collaboration with AI.
Follows Project Emergence print-magazine light-paper aesthetic (#FAF7F0, zero dark neon).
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
RESULTS_DIR = ROOT / "results" / "EXP-062f"
OUT_PNG = ROOT / "assets" / "exp062f-crossed-gravity-separation.png"

PAPER = "#FAF7F0"
PANEL = "#F3EEE1"
INK = "#1C1A17"
SOFT = "#554E43"
RULE = "#CFC7B4"
BLUE = "#1F56A5"
RED = "#D8402B"
OCHRE = "#C98A1E"
TEAL = "#2A7B6F"


def build_figure(results_dir: Path = RESULTS_DIR, out_png: Path = OUT_PNG) -> Path:
    df = pd.read_csv(results_dir / "runs.csv")
    summary = json.loads((results_dir / "summary.json").read_text(encoding="utf-8"))

    plt.rcParams.update({
        "font.family": "serif",
        "axes.edgecolor": RULE,
        "axes.linewidth": 0.9,
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": SOFT,
        "ytick.color": SOFT,
    })

    fig = plt.figure(figsize=(13.5, 5.4), dpi=200, facecolor=PAPER)
    gs = fig.add_gridspec(1, 3, left=0.06, right=0.97, top=0.78, bottom=0.16, wspace=0.28)

    # Top editorial banner
    fig.lines.append(matplotlib.lines.Line2D([0.04, 0.96], [0.955, 0.955], transform=fig.transFigure, color=RED, lw=2.2))
    fig.text(0.04, 0.915, "PROJECT EMERGENCE  /  CURVATURE & MATTER", fontsize=9.5, fontweight="bold", color=RED, family="sans-serif")
    fig.text(0.96, 0.915, "N = 36, 48  ·  126 RUNS  ·  16-REPLICA H-REMD  ·  LEAN 4", fontsize=9.0, color=SOFT, ha="right", family="monospace")
    fig.text(0.04, 0.855, "Two separate levers: averaging binds pairs; stiffness stops Q4 handles", fontsize=16.5, fontweight="bold", color=INK)

    # ---- Panel 1: 2x2 Crossed Design in (sum_kappa_pos, mean_d12) plane ----
    ax1 = fig.add_subplot(gs[0, 0], facecolor=PAPER)
    cell_meta = [
        ("cell_a0_t0",      "α+=0, t=0",   SOFT,  "o"),
        ("cell_a0_t23",     "α+=0, t=2/3", RED,   "s"),
        ("cell_a3_t0",      "α+=3, t=0",   OCHRE, "^"),
        ("cell_a3_t23",     "α+=3, t=2/3", BLUE,  "D"),
        ("interior_a3_t12", "α+=3, t=1/2", TEAL,  "P"),
    ]
    # Shaded target zone: d12 <= 1.80 and sum_kappa_pos <= 3.50 (in axes y-fraction of ylim=(0.85, 5.75))
    ax1.axvspan(-0.3, 3.5, ymin=0.0, ymax=(1.8 - 0.85) / (5.75 - 0.85), color="#E9EFF6", alpha=0.85, zorder=0)
    ax1.axvline(5.5, color=RED, ls="--", lw=1.1, alpha=0.75)
    ax1.text(5.40, 5.45, "C_conn\nP = 5.5", fontsize=7.8, color=RED, ha="right", va="top", family="monospace")
    ax1.axvline(3.5, color=BLUE, ls=":", lw=1.0, alpha=0.7)
    ax1.axhline(1.8, color=BLUE, ls=":", lw=1.0, alpha=0.7)

    for arm, lbl, col, mk in cell_meta:
        sub = df[df["arm"] == arm]
        x = sub["sum_kappa_pos"].values
        y = sub["mean_d12"].values
        ax1.scatter(x, y, s=22, color=col, alpha=0.38, edgecolors="none", zorder=2)
        ax1.scatter([np.mean(x)], [np.mean(y)], s=78, color=col, marker=mk, edgecolors=INK, linewidths=0.8, label=lbl, zorder=4)

    ax1.set_xlim(-0.3, 6.8)
    ax1.set_ylim(0.85, 5.75)
    ax1.set_xlabel(r"Positive-curvature total  $\sum_e \max(0, \kappa_e)$", fontsize=9.5)
    ax1.set_ylabel(r"Mean pair distance  $\langle d_{12} \rangle$", fontsize=9.5)
    ax1.set_title("A. 2×2 separation (18 paired seeds)", fontsize=10.5, fontweight="bold", loc="left", pad=8)
    ax1.legend(frameon=True, facecolor=PAPER, edgecolor=RULE, fontsize=7.5, loc="upper left")
    ax1.grid(color=RULE, lw=0.5, alpha=0.5)

    # ---- Panel 2: Pair Contact Probability P(d12 = 1) across arms & sizes ----
    ax2 = fig.add_subplot(gs[0, 1], facecolor=PAPER)
    arms_p2 = ["cell_a3_t23", "interior_a3_t12", "cell_a0_t23", "cell_a3_t0", "cell_a0_t0", "null_B0_2p", "frozen_flat_2p"]
    labels_p2 = ["α=3, t=2/3", "α=3, t=1/2", "α=0, t=2/3", "α=3, t=0", "α=0, t=0", "Null B=0", "Frozen flat"]
    y_pos = np.arange(len(arms_p2))
    h = 0.35
    v36 = [summary["arm_summary"][a]["36"]["mean_P1"] for a in arms_p2]
    v48 = [summary["arm_summary"][a]["48"]["mean_P1"] for a in arms_p2]
    ax2.barh(y_pos - h / 2, v36, height=h, color=BLUE, alpha=0.90, label="N = 36 (10 seeds)")
    ax2.barh(y_pos + h / 2, v48, height=h, color=OCHRE, alpha=0.90, label="N = 48 (8 seeds)")
    for i, (a36, a48) in enumerate(zip(v36, v48)):
        ax2.text(a36 + 0.015, i - h / 2, f"{a36:.2f}", va="center", fontsize=7.5, color=INK, family="monospace")
        ax2.text(a48 + 0.015, i + h / 2, f"{a48:.2f}", va="center", fontsize=7.5, color=SOFT, family="monospace")
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels_p2, fontsize=8.5)
    ax2.invert_yaxis()
    ax2.set_xlim(0.0, 1.15)
    ax2.set_xlabel(r"Pair contact fraction  $P(d_{12} = 1)$", fontsize=9.5)
    ax2.set_title("B. Contact rate vs. matched controls", fontsize=10.5, fontweight="bold", loc="left", pad=8)
    ax2.legend(frameon=True, facecolor=PAPER, edgecolor=RULE, fontsize=7.5, loc="lower right")
    ax2.grid(axis="x", color=RULE, lw=0.5, alpha=0.5)

    # ---- Panel 3: Theorem 29 Connected vs Disconnected Stabilization Windows ----
    ax3 = fig.add_subplot(gs[0, 2], facecolor=PAPER)
    bt = np.linspace(0.0, 15.0, 300)
    gamma, alpha = 5.0, 3.0
    # Energy gaps relative to dimer D at B = 16:
    # E(A) - E(D) = (Bt - gamma)/4
    # E(C_conn) - E(D) = gamma + 3*alpha - 1.5*Bt
    # E(C_disconn) - E(D) = 0.75*gamma + 5.5*alpha - 1.5*Bt
    gap_A = 0.25 * (bt - gamma)
    gap_Cc = gamma + 3.0 * alpha - 1.5 * bt
    gap_Cd = 0.75 * gamma + 5.5 * alpha - 1.5 * bt

    ax3.axvspan(5.0, 28.0 / 3.0, color="#E9EFF6", alpha=0.90, label="Connected window (5, 28/3)")
    ax3.axvspan(28.0 / 3.0, 13.5, color="#F9ECE9", alpha=0.80, label="Disconn. only (28/3, 13.5)")
    ax3.axhline(0.0, color=INK, lw=1.0)
    ax3.plot(bt, gap_A, color=BLUE, lw=2.0, label="E(A) − E(D)")
    ax3.plot(bt, gap_Cc, color=RED, lw=2.0, label="E(C_conn) − E(D)")
    ax3.plot(bt, gap_Cd, color=SOFT, lw=1.5, ls="--", label="E(C_disconn) − E(D)")
    ax3.scatter([8.0], [0.75], color=TEAL, s=55, zorder=5)
    ax3.annotate("t=1/2 (Bt=8)", xy=(8.0, 0.75), xytext=(2.6, 3.4), fontsize=7.8, color=TEAL,
                 arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.0), family="monospace")
    ax3.scatter([32.0 / 3.0], [-2.0], color=RED, s=55, zorder=5)
    ax3.annotate("t=2/3 (Bt=32/3)", xy=(32.0 / 3.0, -2.0), xytext=(5.5, -5.8), fontsize=7.8, color=RED,
                 arrowprops=dict(arrowstyle="->", color=RED, lw=1.0), family="monospace")

    ax3.set_xlim(2.0, 14.8)
    ax3.set_ylim(-8.0, 12.0)
    ax3.set_xlabel(r"Averaging product  $B \cdot t$   ($\gamma = 5,\; \alpha_+ = 3$)", fontsize=9.5)
    ax3.set_ylabel(r"Energy margin over dimer  $E - E(D)$", fontsize=9.5)
    ax3.set_title("C. Exact connected Q4-handle window", fontsize=10.5, fontweight="bold", loc="left", pad=8)
    ax3.legend(frameon=True, facecolor=PAPER, edgecolor=RULE, fontsize=7.0, loc="upper right")
    ax3.grid(color=RULE, lw=0.5, alpha=0.5)

    # Bottom honest caveat footer
    fig.text(
        0.04, 0.035,
        "Honest scope: finite-time H-REMD comparison at N = 36, 48 (0/90 points clipped); non-bipartite graphs and kinetic barriers are tracked explicitly; no unified space-time-matter rule is claimed.",
        fontsize=8.5, style="italic", color=SOFT,
    )

    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=200, facecolor=PAPER)
    plt.close(fig)
    print(f"Saved figure: {out_png} ({out_png.stat().st_size} bytes)")
    return out_png


if __name__ == "__main__":
    build_figure()
