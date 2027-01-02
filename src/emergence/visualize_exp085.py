"""Warm-paper editorial 3-panel figure for EXP-085 (Unselected Multi-Size Scaling N=64..256).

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
RESULTS_DIR = ROOT / "results" / "EXP-085"
OUT_PNG = ROOT / "assets" / "exp085-scale-256-shortcut-wall.png"

PAPER = "#FAF7F0"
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

    fig.lines.append(matplotlib.lines.Line2D([0.04, 0.96], [0.955, 0.955], transform=fig.transFigure, color=RED, lw=2.2))
    fig.text(0.04, 0.915, "PROJECT EMERGENCE  /  LARGE-SCALE GEOMETRY", fontsize=9.5, fontweight="bold", color=RED, family="sans-serif")
    fig.text(0.96, 0.915, "N = 64, 100, 144, 256  ·  120 GROWN + 120 RIVALS  ·  UNSELECTED", fontsize=8.8, color=SOFT, ha="right", family="monospace")
    gl_slope = summary["distance_slopes"]["grown_long"]["ols"]["point"]
    st_slope = summary["distance_slopes"]["shortcut_torus"]["ols"]["point"]
    fig.text(
        0.04, 0.855,
        f"Unselected distance scaling through 256 dots: grown slope {gl_slope:.2f} vs. shortcut tori {st_slope:.2f}",
        fontsize=15.0, fontweight="bold", color=INK,
    )

    # ---- Panel A: Log-log mean graph distance vs N ----
    ax1 = fig.add_subplot(gs[0, 0], facecolor=PAPER)
    sizes_4 = [64, 100, 144, 256]
    sizes_3 = [64, 144, 256]

    def get_means(fam, szs):
        return [summary["family_size_summary"][fam][str(n)]["mean_dist"] for n in szs]

    ax1.plot(sizes_4, get_means("flat_torus", sizes_4), "--o", color=INK, lw=1.4, ms=4.5,
             label=f"Flat tori (slope {summary['lattice_distance_slopes']['flat_torus']['ols']:.2f})")
    lean_floor = [238.0 / 63.0, 469.0 / 99.0, 808.0 / 143.0, 1925.0 / 255.0]
    ax1.plot(sizes_4, lean_floor, "-", color="#8B3A2B", lw=1.5, alpha=0.85,
             label="Flat-2D floor (Lean 4, any aspect)")
    ax1.fill_between(sizes_4, [3.15] * 4, lean_floor, color="#F3E5DC", alpha=0.40, zorder=0)
    ax1.plot(sizes_3, get_means("slab_2d", sizes_3), ":s", color=TEAL, lw=1.5, ms=4.5,
             label=f"2D slabs ({summary['lattice_distance_slopes']['slab_2d']['ols']:.2f})")
    ax1.plot(sizes_4, get_means("grown_long", sizes_4), "-D", color=BLUE, lw=2.2, ms=6.0,
             label=f"Grown 4× Long ({gl_slope:.2f})")
    ax1.plot(sizes_4, get_means("grown_short", sizes_4), "-.^", color=OCHRE, lw=1.6, ms=5.0,
             label=f"Grown 1× Short ({summary['distance_slopes']['grown_short']['ols']['point']:.2f})")
    ax1.plot(sizes_4, get_means("shortcut_torus", sizes_4), "--v", color=RED, lw=1.7, ms=5.2,
             label=f"Shortcut tori ({st_slope:.2f})")
    ax1.plot(sizes_3, get_means("diamond_3d", sizes_3), ":x", color=SOFT, lw=1.5, ms=5.5,
             label=f"3D diamond ({summary['lattice_distance_slopes']['diamond_3d']['ols']:.2f})")

    ax1.set_xscale("log")
    ax1.set_yscale("log")
    ax1.set_xticks(sizes_4)
    ax1.xaxis.set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax1.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax1.set_yticks([3.5, 4.0, 5.0, 6.0, 7.0, 8.0])
    ax1.yaxis.set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax1.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax1.set_xlabel("Network size  N  (log scale)", fontsize=9.5)
    ax1.set_ylabel(r"Mean shortest-path distance  $\langle \ell \rangle$", fontsize=9.5)
    ax1.set_title("A. Distance scaling vs. rivals", fontsize=10.5, fontweight="bold", loc="left", pad=8)
    ax1.legend(frameon=True, facecolor=PAPER, edgecolor=RULE, fontsize=7.0, loc="upper left")
    ax1.grid(color=RULE, lw=0.5, alpha=0.5)

    # ---- Panel B: Flat-link share vs N (Short vs 4x Long) ----
    ax2 = fig.add_subplot(gs[0, 1], facecolor=PAPER)
    x = np.arange(len(sizes_4))
    w = 0.34
    fl_s = [summary["family_size_summary"]["grown_short"][str(n)]["flat_frac"] for n in sizes_4]
    fl_l = [summary["family_size_summary"]["grown_long"][str(n)]["flat_frac"] for n in sizes_4]
    cl_l = [summary["family_size_summary"]["grown_long"][str(n)]["closed_count"] for n in sizes_4]
    cnt_l = [summary["family_size_summary"]["grown_long"][str(n)]["count"] for n in sizes_4]
    ax2.bar(x - w / 2, fl_s, width=w, color=OCHRE, alpha=0.88, label="1× Short (20k·N)")
    ax2.bar(x + w / 2, fl_l, width=w, color=BLUE, alpha=0.92, label="4× Long (80k·N)")
    ax2.axhline(0.90, color=RED, ls="--", lw=1.1, label="H121c gate (0.90)")
    for i in range(len(sizes_4)):
        ax2.text(i - w / 2, fl_s[i] + 0.012, f"{fl_s[i]:.2f}", ha="center", fontsize=7.5, color=SOFT, family="monospace")
        ax2.text(i + w / 2, fl_l[i] + 0.012, f"{fl_l[i]:.2f}\n({cl_l[i]}/{cnt_l[i]})", ha="center", fontsize=7.2, color=INK, family="monospace")
    ax2.set_xticks(x)
    ax2.set_xticklabels([str(n) for n in sizes_4], fontsize=9.0)
    ax2.set_ylim(0.50, 1.13)
    ax2.set_xlabel("Network size  N", fontsize=9.5)
    ax2.set_ylabel("Share of flat (zero-curvature) links", fontsize=9.5)
    ax2.set_title("B. Flatness drift & closures (closed/runs)", fontsize=10.5, fontweight="bold", loc="left", pad=8)
    ax2.legend(frameon=True, facecolor=PAPER, edgecolor=RULE, fontsize=7.5, loc="lower left")
    ax2.grid(axis="y", color=RULE, lw=0.5, alpha=0.5)

    # ---- Panel C: 3-Rule Susceptibility Exponent y on 64->144 & 144->256 ----
    ax3 = fig.add_subplot(gs[0, 2], facecolor=PAPER)
    ax3.axhspan(0.875 - 0.06, 0.875 + 0.06, color="#E9EFF6", alpha=0.85, label="2D Ising band (0.875±0.06)")
    ax3.axhline(0.875, color=BLUE, ls=":", lw=1.0)
    ax3.axhline(0.655, color=SOFT, ls="--", lw=1.0, label="3D Ising (0.655)")

    rules = ("ising", "majority", "three_state")
    r_labels = ("Ising", "Majority", "3-State")
    xr = np.arange(len(rules))
    for offset, fam, pair_lbl, col, mk, lbl in [
        (-0.22, "grown_long",     "64_144",  BLUE,  "D", "Grown 64→144"),
        (-0.07, "grown_long",     "144_256", TEAL,  "o", "Grown 144→256"),
        ( 0.08, "shortcut_torus", "144_256", RED,   "v", "Shortcut 144→256"),
        ( 0.22, "diamond_3d",     "64_144",  SOFT,  "x", "3D diamond 64→144"),
    ]:
        ys = []
        yerr_lo, yerr_hi = [], []
        for r in rules:
            d = summary["spin_universality"][fam][pair_lbl][r]
            yv = d["y"]
            ys.append(yv)
            if "y_ci95" in d and not np.isnan(yv):
                yerr_lo.append(max(0.0, yv - d["y_ci95"][0]))
                yerr_hi.append(max(0.0, d["y_ci95"][1] - yv))
            else:
                yerr_lo.append(0.0)
                yerr_hi.append(0.0)
        if any(e > 0 for e in yerr_lo + yerr_hi):
            ax3.errorbar(xr + offset, ys, yerr=[yerr_lo, yerr_hi], fmt=mk, color=col, ms=5.5, lw=1.3, capsize=2.5, label=lbl)
        else:
            ax3.plot(xr + offset, ys, mk, color=col, ms=6.0, label=lbl)

    ax3.set_xticks(xr)
    ax3.set_xticklabels(r_labels, fontsize=9.0)
    ax3.set_ylim(0.52, 1.00)
    ax3.set_ylabel("Susceptibility exponent  y", fontsize=9.5)
    ax3.set_title("C. Three-rule scaling exponents", fontsize=10.5, fontweight="bold", loc="left", pad=8)
    ax3.legend(frameon=True, facecolor=PAPER, edgecolor=RULE, fontsize=6.8, loc="lower left")
    ax3.grid(axis="y", color=RULE, lw=0.5, alpha=0.5)

    fig.text(
        0.04, 0.035,
        "Unselected fixed-deadline runs under EXP-048/075 fixed-sign law (zero winner picking). Shaded band in A lies strictly below the Lean 4 universal flat-2D floor (all aspect ratios/twists).",
        fontsize=8.1, style="italic", color=SOFT,
    )

    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=200, facecolor=PAPER)
    plt.close(fig)
    print(f"Saved figure: {out_png} ({out_png.stat().st_size} bytes)")
    return out_png


if __name__ == "__main__":
    build_figure()
