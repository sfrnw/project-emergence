"""Warm-paper editorial 3-panel figure for EXP-066d (Synaptic Inertia & Flat-Sheet Memory).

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
RESULTS_DIR = ROOT / "results" / "EXP-066d"
OUT_PNG = ROOT / "assets" / "exp066d-synaptic-inertia-locality.png"

PAPER = "#FAF7F0"
INK = "#1C1A17"
SOFT = "#554E43"
RULE = "#CFC7B4"
BLUE = "#1F56A5"
RED = "#D8402B"
OCHRE = "#C98A1E"
TEAL = "#2A7B6F"
SLATE = "#6D6A63"


def build_figure(results_dir: Path = RESULTS_DIR, out_png: Path = OUT_PNG) -> Path:
    df = pd.read_csv(results_dir / "runs.csv")
    summary = json.loads((results_dir / "summary.json").read_text(encoding="utf-8"))
    aggs = summary["aggregates"]

    plt.rcParams.update({
        "font.family": "serif",
        "axes.edgecolor": RULE,
        "axes.linewidth": 0.9,
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": SOFT,
        "ytick.color": SOFT,
    })

    fig = plt.figure(figsize=(14.4, 5.5), dpi=200, facecolor=PAPER)
    gs = fig.add_gridspec(1, 3, left=0.05, right=0.98, top=0.77, bottom=0.16, wspace=0.38)

    fig.lines.append(matplotlib.lines.Line2D([0.04, 0.96], [0.955, 0.955], transform=fig.transFigure, color=RED, lw=2.2))
    fig.text(0.04, 0.915, "PROJECT EMERGENCE  /  SELF-WIRING LOCALITY", fontsize=9.5, fontweight="bold", color=RED, family="sans-serif")
    fig.text(0.96, 0.915, "N = 48, 64  ·  120 STRICTLY-LOCAL RUNS  ·  LEAN 4 CEILING μ* = 12.5", fontsize=8.6, color=SOFT, ha="right", family="monospace")

    c_int = summary["paired_tests"]["closures"]["mem_int_total"]
    c_over = summary["paired_tests"]["closures"]["mem_over_total"]
    fig.text(
        0.04, 0.855,
        f"Initial-coupling inertia closes {c_int}/24 flat 2D sheets with memory intact, then collapses ({c_over}/24) above μ* = 12.5",
        fontsize=13.8, fontweight="bold", color=INK,
    )

    # ---- Panel A: Three-regime phase diagram vs Lean 4 ceiling mu* = 12.5 ----
    ax1 = fig.add_subplot(gs[0, 0], facecolor=PAPER)
    mus = [0.0, 6.5, 22.0]
    arm_keys = ["mem0", "mem_int", "mem_over"]
    ax1.axvspan(12.5, 25.5, color="#F3E2DA", alpha=0.60, zorder=0)
    ax1.axvline(12.5, color=RED, ls="--", lw=1.4, label=r"Lean 4 ceiling $\mu^* = 12.5$")

    cl48 = [100.0 * aggs[f"{a}_N48"]["closed_count"] / 12.0 for a in arm_keys]
    cl64 = [100.0 * aggs[f"{a}_N64"]["closed_count"] / 12.0 for a in arm_keys]
    ax1.plot(mus, cl48, "-o", color=BLUE, lw=2.2, ms=6.5, label="N = 48 closure (%)")
    ax1.plot(mus, cl64, "-s", color=TEAL, lw=2.2, ms=6.0, label="N = 64 closure (%)")
    for m, y48, y64 in zip(mus, cl48, cl64):
        c48_i = int(round(y48 * 12 / 100))
        c64_i = int(round(y64 * 12 / 100))
        if c48_i == 0 and c64_i == 0:
            ax1.text(m, -8.5, "0/12 (both)", ha="center", fontsize=7.5, color=RED, family="monospace")
        else:
            ax1.text(m, y48 + 4.2, f"{c48_i}/12", ha="center", fontsize=7.6, color=BLUE, family="monospace")
            ax1.text(m, y64 + 4.2, f"{c64_i}/12", ha="center", fontsize=7.6, color=TEAL, family="monospace")

    ax1_r = ax1.twinx()
    rk_mean = [0.5 * (aggs[f"{a}_N48"]["rms_kappa_mean"] + aggs[f"{a}_N64"]["rms_kappa_mean"]) for a in arm_keys]
    ax1_r.plot(mus, rk_mean, ":^", color=OCHRE, lw=1.7, ms=5.8, label=r"Mean $\mathrm{RMS}(\kappa)$")
    ax1_r.set_ylabel(r"Mean $\mathrm{RMS}(\kappa)$", fontsize=8.8, color=OCHRE, labelpad=4)
    ax1_r.tick_params(axis="y", colors=OCHRE, labelsize=8.0)
    ax1_r.set_ylim(-0.015, max(0.145, max(rk_mean) * 1.32))
    ax1_r.spines["top"].set_visible(False)

    ax1.text(19.0, 118.0, "Over-pinned\n(LS downhill)", ha="center", fontsize=7.6, color=RED, style="italic")
    ax1.set_xlim(-2.2, 25.8)
    ax1.set_xticks(mus)
    ax1.set_xticklabels(["0.0\n(mem0)", "6.5\n(mem_int)", "22.0\n(mem_over)"], fontsize=8.2)
    ax1.set_ylim(-14, 134)
    ax1.set_yticks([0, 20, 40, 60, 80, 100])
    ax1.set_xlabel(r"Synaptic inertia strength $\mu$", fontsize=9.2)
    ax1.set_ylabel("Exact flat 2D closure rate (%)", fontsize=9.2)
    ax1.set_title("A. Sharp Lean 4 ceiling vs. closure", fontsize=10.3, fontweight="bold", loc="left", pad=8)
    ax1.grid(axis="y", color=RULE, lw=0.5, alpha=0.5)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax1_r.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, frameon=True, facecolor=PAPER, edgecolor=RULE, fontsize=6.6, loc="upper left", bbox_to_anchor=(0.01, 0.99))

    # ---- Panel B: Closed-sheet memory rescue (mem_int vs mem0) ----
    ax2 = fig.add_subplot(gs[0, 1], facecolor=PAPER)
    labels = ["Link ret.\n(N=48)", "Link ret.\n(N=64)", r"$\rho_S(D_1,D_2)$" + "\n(N=48)", r"$\rho_S(D_1,D_2)$" + "\n(N=64)"]
    x = np.arange(len(labels))
    w = 0.34

    def _safe(v: float) -> float:
        return 0.0 if (v is None or np.isnan(v)) else float(v)

    v_m0 = [
        _safe(aggs["mem0_N48"]["closed_ret_mean"]),
        _safe(aggs["mem0_N64"]["closed_ret_mean"]),
        _safe(aggs["mem0_N48"]["closed_rho_S_mean"]),
        _safe(aggs["mem0_N64"]["closed_rho_S_mean"]),
    ]
    v_int = [
        _safe(aggs["mem_int_N48"]["closed_ret_mean"]),
        _safe(aggs["mem_int_N64"]["closed_ret_mean"]),
        _safe(aggs["mem_int_N48"]["closed_rho_S_mean"]),
        _safe(aggs["mem_int_N64"]["closed_rho_S_mean"]),
    ]
    ax2.bar(x - w / 2, v_m0, width=w, color=SLATE, alpha=0.78, label=r"Closed $\mu=0$ (erasure wall)")
    ax2.bar(x + w / 2, v_int, width=w, color=BLUE, alpha=0.92, label=r"Closed $\mu=6.5$ (inertia)")
    # Random bipartite floor markers on retention bars
    ax2.plot([0 - w, 0 + w], [8.0 / 48.0, 8.0 / 48.0], color=RED, ls="--", lw=1.2, label="Random bipartite floor (8/N)")
    ax2.plot([1 - w, 1 + w], [8.0 / 64.0, 8.0 / 64.0], color=RED, ls="--", lw=1.2)
    ax2.axhline(0.0, color=INK, lw=0.7)
    for i in range(len(labels)):
        ax2.text(i - w / 2, v_m0[i] + 0.012, f"{v_m0[i]:.2f}", ha="center", fontsize=7.4, color=SOFT, family="monospace")
        ax2.text(i + w / 2, v_int[i] + 0.012, f"{v_int[i]:.2f}", ha="center", fontsize=7.4, color=INK, family="monospace")
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=8.0)
    ax2.set_ylim(-0.04, max(0.46, max(v_int) + 0.09))
    ax2.set_ylabel("Mean on exact closed flat 2D sheets", fontsize=9.0)
    ax2.set_title("B. Closed-sheet geometric memory", fontsize=10.3, fontweight="bold", loc="left", pad=8)
    ax2.legend(frameon=True, facecolor=PAPER, edgecolor=RULE, fontsize=7.0, loc="upper right")
    ax2.grid(axis="y", color=RULE, lw=0.5, alpha=0.5)

    # ---- Panel C: Mechanistic separation (all 24 paired seeds across all 5 arms) ----
    ax3 = fig.add_subplot(gs[0, 2], facecolor=PAPER)
    arm_meta = [
        ("mem0", r"$\mu=0$" + "\n(mem0)", SLATE),
        ("mem_int", r"$\mu=6.5$" + "\n(mem_int)", BLUE),
        ("shuf_mem_int", r"$\mu=6.5$" + "\n(shuf)", TEAL),
        ("ablate_b0_mem_int", r"$\mu=6.5$" + "\n(no $P_3$)", OCHRE),
        ("mem_over", r"$\mu=22$" + "\n(over)", RED),
    ]
    for idx, (aname, lbl, col) in enumerate(arm_meta):
        sub = df[df["arm"] == aname]
        x_w0 = sub["w0_diff_bip"].to_numpy()
        y_rho = sub["rho_S"].to_numpy()
        cl_m = sub["is_closed"].to_numpy()
        if np.any(~cl_m):
            ax3.scatter(x_w0[~cl_m], y_rho[~cl_m], s=22, facecolors="none", edgecolors=col, lw=1.0, alpha=0.65)
        if np.any(cl_m):
            ax3.scatter(x_w0[cl_m], y_rho[cl_m], s=28, color=col, alpha=0.88, edgecolor=PAPER, lw=0.4)
        mx, my = float(np.mean(x_w0)), float(np.mean(y_rho))
        ax3.scatter([mx], [my], s=95, marker="D", color=col, edgecolor=INK, lw=0.9, zorder=5,
                    label=f"{lbl.replace(chr(10), ' ')} ({int(np.sum(cl_m))}/24)")

    ax3.axvline(0.0, color=RULE, lw=0.8)
    ax3.axhline(0.0, color=RULE, lw=0.8)
    ax3.set_xlabel(r"Within-bipartition $W^{(0)}$ contrast $\Delta W^{(0)}_{\mathrm{bip}}$", fontsize=8.8)
    ax3.set_ylabel(r"Mesoscopic distance memory $\rho_S(D_{A_1}, D_A)$", fontsize=8.8)
    ax3.set_title("C. Anchoring vs. $P_3$ pre-wiring (filled = closed)", fontsize=10.0, fontweight="bold", loc="left", pad=8)
    ax3.legend(frameon=True, facecolor=PAPER, edgecolor=RULE, fontsize=6.7, loc="upper left")
    ax3.grid(color=RULE, lw=0.5, alpha=0.5)

    fig.text(
        0.04, 0.03,
        "Aleksandr Safronov, in collaboration with AI  ·  EXP-066d (SeedSequence [660665, 443]; 100% strictly-local Phase 2; 100% closed sheets HiGHS LP + A01 verified)",
        fontsize=7.7, color=SOFT,
    )

    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=200, facecolor=PAPER)
    plt.close(fig)
    return out_png


if __name__ == "__main__":
    p = build_figure()
    print(f"Saved {p}", flush=True)
