"""Warm-paper editorial 3-panel figure for EXP-086 (L1 vs L2 Ricci Flatness Scaling N=64..256).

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
        f"L1 Ricci flatness lifts 256-dot flatness from {100*fl2:.1f}% to {100*fl1:.1f}% and distance slope from {s2:.2f} to {s1:.2f}",
        fontsize=14.0, fontweight="bold", color=INK,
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
    ax2.bar(x - w / 2, fl_l2, width=w, color=RED, alpha=0.80, label="Grown L2 (quadratic)")
    ax2.bar(x + w / 2, fl_l1, width=w, color=BLUE, alpha=0.92, label="Grown L1 (V-funnel)")
    ax2.axhline(0.92, color=TEAL, ls="--", lw=1.2, label="H122a N=256 gate (0.92)")
    for i in range(len(sz4)):
        ax2.text(i - w / 2, fl_l2[i] + 0.012, f"{fl_l2[i]:.2f}", ha="center", fontsize=7.6, color=SOFT, family="monospace")
        ax2.text(i + w / 2, fl_l1[i] + 0.012, f"{fl_l1[i]:.2f}", ha="center", fontsize=7.6, color=INK, family="monospace")
    ax2.set_xticks(x)
    ax2.set_xticklabels([str(n) for n in sz4], fontsize=9.0)
    ax2.set_ylim(0.65, 1.07)
    ax2.set_xlabel("Network size N", fontsize=9.2)
    ax2.set_ylabel("Share of flat (zero-curvature) links", fontsize=9.2)
    ax2.set_title("B. Flatness cure across 64..256", fontsize=10.3, fontweight="bold", loc="left", pad=8)
    ax2.legend(frameon=True, facecolor=PAPER, edgecolor=RULE, fontsize=7.2, loc="lower left")
    ax2.grid(axis="y", color=RULE, lw=0.5, alpha=0.5)

    # ---- Panel C: Three-rule spin universality on 144 -> 256 ----
    ax3 = fig.add_subplot(gs[0, 2], facecolor=PAPER)
    rules = [("ising", "Ising"), ("majority", "Noisy\nMajority"), ("three_state", "Three-\nState")]
    xr = np.arange(len(rules))
    ax3.axhspan(0.875 - 0.06, 0.875 + 0.06, color="#E4EEF7", alpha=0.65, zorder=0, label="2D Ising band (0.875 ± 0.06)")
    ax3.axhline(0.875, color=BLUE, ls="--", lw=1.0, alpha=0.8)

    def _y_ci(fam, rkey):
        d = sp[fam]["144_256"][rkey]
        y = d["y"]
        ci = d.get("y_ci95", [y, y])
        return y, max(0.0, y - ci[0]), max(0.0, ci[1] - y)

    for off, fam, lbl, col, mk in [
        (-0.22, "grown_L1", "Grown L1", BLUE, "D"),
        (0.00, "grown_L2", "Grown L2", RED, "^"),
        (0.22, "diamond_3d", "3D diamond", OCHRE, "s"),
    ]:
        ys, loe, hie = [], [], []
        for rk, _ in rules:
            yv, lo, hi = _y_ci(fam, rk)
            ys.append(yv); loe.append(lo); hie.append(hi)
        if fam == "diamond_3d":
            ax3.plot(xr + off, ys, mk, color=col, ms=6.2, label=lbl, zorder=4)
        else:
            ax3.errorbar(xr + off, ys, yerr=[loe, hie], fmt=mk, color=col, ms=6.2, capsize=3.0, lw=1.3, label=lbl, zorder=5)

    ax3.set_xticks(xr)
    ax3.set_xticklabels([rl for _, rl in rules], fontsize=8.5)
    ax3.set_ylim(0.55, 1.02)
    ax3.set_ylabel("Susceptibility exponent y (144 → 256)", fontsize=9.0)
    ax3.set_title("C. Three-rule 2D spin universality", fontsize=10.3, fontweight="bold", loc="left", pad=8)
    ax3.legend(frameon=True, facecolor=PAPER, edgecolor=RULE, fontsize=7.0, loc="lower left")
    ax3.grid(axis="y", color=RULE, lw=0.5, alpha=0.5)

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
