"""Warm-paper editorial 3-panel figure for EXP-086 (L1 vs L2 Ricci Flatness Scaling N=64..256).

Author: Aleksandr Safronov, in collaboration with AI.
Follows Project Emergence print-magazine light-paper aesthetic (#FAF7F0, zero dark backgrounds).
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = ROOT / "results" / "EXP-086"
OUT_PNG = ROOT / "assets" / "exp086-l1-ricci-scaling-256.png"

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
    summary = json.loads((results_dir / "summary.json").read_text(encoding="utf-8"))
    fs = summary["family_size_summary"]
    ds = summary["distance_slopes"]
    ls = summary["lattice_distance_slopes"]
    sp = summary["spin_universality"]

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
    gs = fig.add_gridspec(1, 3, left=0.055, right=0.975, top=0.77, bottom=0.16, wspace=0.31)

    fig.lines.append(matplotlib.lines.Line2D([0.04, 0.96], [0.955, 0.955], transform=fig.transFigure, color=RED, lw=2.2))
    fig.text(0.04, 0.915, "PROJECT EMERGENCE  /  LARGE-SCALE GEOMETRY", fontsize=9.5, fontweight="bold", color=RED, family="sans-serif")
    fig.text(0.96, 0.915, "N = 64, 100, 144, 256  ·  128 NETWORKS  ·  MATCHED 160k·N BUDGET", fontsize=8.6, color=SOFT, ha="right", family="monospace")

    s1 = ds["grown_L1"]["ols"]["point"]
    s2 = ds["grown_L2"]["ols"]["point"]
    fl1 = fs["grown_L1"]["256"]["flat_frac"]
    fl2 = fs["grown_L2"]["256"]["flat_frac"]
    fig.text(
        0.04, 0.855,
        f"L1 Ricci flatness lifts 256-dot flatness to {100*fl1:.1f}% (slope {s1:.2f} vs {s2:.2f}), but weak necks delay spin crossing",
        fontsize=13.2, fontweight="bold", color=INK,
    )

    # ---- Panel A: Log-log mean shortest-path distance vs N ----
    ax1 = fig.add_subplot(gs[0, 0], facecolor=PAPER)
    sz4 = [64, 100, 144, 256]
    sz3 = [64, 144, 256]

    def gmean(fam, szs):
        return [fs[fam][str(n)]["mean_dist"] for n in szs]

    lean_floor = [238.0 / 63.0, 469.0 / 99.0, 808.0 / 143.0, 1925.0 / 255.0]
    ax1.plot(sz4, gmean("flat_torus", sz4), "--o", color=INK, lw=1.3, ms=4.2, label=f"Flat tori ({ls['flat_torus']['ols']:.2f})")
    ax1.plot(sz4, lean_floor, "-", color="#8B3A2B", lw=1.4, alpha=0.85, label="Lean 4 flat-2D floor")
    ax1.fill_between(sz4, [3.15] * 4, lean_floor, color="#F3E5DC", alpha=0.35, zorder=0)
    ax1.plot(sz4, gmean("grown_L1", sz4), "-D", color=BLUE, lw=2.4, ms=6.2, label=f"Grown L1 ({s1:.2f})")
    ax1.plot(sz4, gmean("shortcut_torus_L1", sz4), "--v", color=TEAL, lw=1.6, ms=4.8, label=f"Matched shortcut ({ds['shortcut_torus_L1']['ols']['point']:.2f})")
    ax1.plot(sz3, gmean("diamond_3d", sz3), ":x", color=OCHRE, lw=1.6, ms=5.5, label=f"3D diamond ({ls['diamond_3d']['ols']:.2f})")
    ax1.plot(sz4, gmean("grown_L2", sz4), "-.^", color=RED, lw=1.8, ms=5.2, label=f"Grown L2 ({s2:.2f})")
    ax1.plot(sz4, gmean("shuffled_twin_L1", sz4), ":.", color=SLATE, lw=1.3, ms=4.5, label=f"Shuffled twin ({ds['shuffled_twin_L1']['ols']['point']:.2f})")

    ax1.set_xscale("log")
    ax1.set_yscale("log")
    ax1.set_xticks(sz4)
    ax1.xaxis.set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax1.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax1.set_yticks([3.5, 4.0, 5.0, 6.0, 7.0, 8.0])
    ax1.yaxis.set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax1.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax1.set_xlabel("Network size N (log scale)", fontsize=9.2)
    ax1.set_ylabel(r"Mean shortest-path distance $\langle \ell \rangle$", fontsize=9.2)
    ax1.set_title("A. Unselected distance scaling", fontsize=10.3, fontweight="bold", loc="left", pad=8)
    ax1.legend(frameon=True, facecolor=PAPER, edgecolor=RULE, fontsize=6.7, loc="upper left")
    ax1.grid(color=RULE, lw=0.5, alpha=0.5)

    # ---- Panel B: Flat-link share & hub elimination (L1 vs L2) ----
    ax2 = fig.add_subplot(gs[0, 1], facecolor=PAPER)
    x = np.arange(len(sz4))
    w = 0.34
    fl_l2 = [fs["grown_L2"][str(n)]["flat_frac"] for n in sz4]
    fl_l1 = [fs["grown_L1"][str(n)]["flat_frac"] for n in sz4]
    ax2.bar(x - w / 2, fl_l2, width=w, color=RED, alpha=0.84, label="Grown L2 (quadratic)")
    ax2.bar(x + w / 2, fl_l1, width=w, color=BLUE, alpha=0.92, label="Grown L1 (V-funnel, 0 hubs)")
    ax2.axhline(0.92, color=TEAL, ls="--", lw=1.25, label="H122a N=256 gate (0.92)", zorder=4)
    for i in range(len(sz4)):
        ax2.text(i - w / 2, fl_l2[i] - 0.007, f"{fl_l2[i]:.2f}", ha="center", va="top", fontsize=7.5, fontweight="bold", color=PAPER, family="monospace")
        ax2.text(i + w / 2, fl_l1[i] - 0.007, f"{fl_l1[i]:.2f}", ha="center", va="top", fontsize=7.5, fontweight="bold", color=PAPER, family="monospace")
    ax2.set_xticks(x)
    ax2.set_xticklabels([str(n) for n in sz4], fontsize=9.0)
    ax2.set_ylim(0.65, 1.05)
    ax2.set_xlabel("Network size N", fontsize=9.2)
    ax2.set_ylabel("Share of flat (zero-curvature) links", fontsize=9.2)
    ax2.set_title("B. Flatness cure across 64..256", fontsize=10.3, fontweight="bold", loc="left", pad=8)
    ax2.legend(frameon=True, facecolor=PAPER, edgecolor=RULE, fontsize=7.1, loc="lower left")
    ax2.grid(axis="y", color=RULE, lw=0.5, alpha=0.5)

    # ---- Panel C: Ising Binder cumulant U(t) on N=144 vs N=256 (two-sided failure) ----
    ax3 = fig.add_subplot(gs[0, 2], facecolor=PAPER)
    sm = np.load(results_dir / "spin_moments.npz", allow_pickle=True)
    t_grid = np.array([0.70, 0.76, 0.82, 0.88, 0.94, 1.00, 1.06], dtype=float)

    def _u_curve(fam: str, n: int) -> np.ndarray:
        a = sm[f"{fam}_N{n}"][:, 0, :, :, :]  # Ising rule index 0
        m2 = a[..., 1].mean(axis=2)
        m4 = a[..., 2].mean(axis=2)
        return (1.0 - m4 / (3.0 * m2 * m2)).mean(axis=0)

    ax3.axvline(1.00, color=RULE, ls=":", lw=1.1, zorder=1)
    ax3.plot(t_grid, _u_curve("flat_torus", 144), "--", color=INK, lw=1.2, alpha=0.65, label="Flat torus N=144")
    ax3.plot(t_grid, _u_curve("flat_torus", 256), "-o", color=INK, lw=1.7, ms=3.8, label="Flat torus N=256 (t*=0.99)")
    ax3.plot(t_grid, _u_curve("grown_L2", 144), "--", color=RED, lw=1.3, alpha=0.65, label="Grown L2 N=144")
    ax3.plot(t_grid, _u_curve("grown_L2", 256), "-^", color=RED, lw=1.9, ms=4.5, label="Grown L2 N=256 (early t*=0.90)")
    ax3.plot(t_grid, _u_curve("grown_L1", 144), "--", color=BLUE, lw=1.4, alpha=0.70, label="Grown L1 N=144")
    ax3.plot(t_grid, _u_curve("grown_L1", 256), "-D", color=BLUE, lw=2.2, ms=4.8, label="Grown L1 N=256 (no cross <=1.06)")

    # Highlight the L2 early crossing vs L1 delayed gap at t=1.06
    t_l2 = sp["grown_L2"]["144_256"]["ising"]["t_star"]
    u_l2 = sp["grown_L2"]["144_256"]["ising"]["U_star"]
    ax3.scatter([t_l2], [u_l2], color=RED, edgecolor=PAPER, s=46, zorder=6)
    ax3.annotate(
        "L1 weak necks\n(cut 2..14)\ndelay ordering",
        xy=(1.06, float(_u_curve("grown_L1", 256)[-1])),
        xytext=(0.945, 0.24),
        fontsize=7.3, color=BLUE, fontweight="bold",
        arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.0, connectionstyle="arc3,rad=0.18"),
        bbox=dict(boxstyle="round,pad=0.25", fc=PAPER, ec=BLUE, lw=0.7, alpha=0.92),
    )

    ax3.set_xlim(0.69, 1.075)
    ax3.set_ylim(0.0, 0.69)
    ax3.set_xticks(t_grid)
    ax3.set_xticklabels([f"{t:.2f}" for t in t_grid], fontsize=7.8)
    ax3.set_xlabel(r"Coupling ratio $t = K / K_c^{\mathrm{2D}}$", fontsize=9.2)
    ax3.set_ylabel("Ising Binder cumulant U(t)", fontsize=9.2)
    ax3.set_title("C. Opposite spin failures (144 vs 256)", fontsize=10.3, fontweight="bold", loc="left", pad=8)
    ax3.legend(frameon=True, facecolor=PAPER, edgecolor=RULE, fontsize=6.4, loc="upper left")
    ax3.grid(color=RULE, lw=0.5, alpha=0.5)

    fig.text(
        0.04, 0.03,
        "Aleksandr Safronov, in collaboration with AI  ·  EXP-086 (SeedSequence [86086, 521]; 128 networks, PCHIP 3-rule spin crossings, 16/16 HiGHS LP verified)",
        fontsize=7.7, color=SOFT,
    )

    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=200, facecolor=PAPER)
    plt.close(fig)
    return out_png


if __name__ == "__main__":
    p = build_figure()
    print(f"Saved {p}", flush=True)
