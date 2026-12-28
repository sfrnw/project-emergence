"""Warm-paper 4-panel scientific summary figure for EXP-062.

Generates assets/exp062-emergent-gravity.png directly from results/EXP-062/runs.csv
and results/EXP-062/summary.json:
  - Panel A: Direction 1 (M -> G) Single-Mass Radial Scalar Curvature Halo R(r)
             plus 2-particle matter vs bulk curvature contrast (N=36 & N=48).
  - Panel B: Direction 2 (G -> M) One-Way Curved-Well Capture (10 paired seeds)
             and Frozen-Flat Zero-Force Control (g=6.5 ON, R_v == 0).
  - Panel C: Closed Loop (M <-> G) Equilibrium Two-Particle Separation d_G(phi_1, phi_2)
             for coupled_2p vs null_g0_2p vs frozen_flat_g65_2p (N=36 & N=48).
  - Panel D: Curvature-Mediated Gravitational Binding P(d_G = 1) & P(d_G <= 2)
             against dynamic g=0 null and frozen-flat g=6.5 control.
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
RES_DIR = ROOT / "results" / "EXP-062"
OUT_PNG = ROOT / "assets" / "exp062-emergent-gravity.png"

BG = "#FAF7F0"
PANEL = "#F3EEE4"
INK = "#1E222A"
MUTED = "#5A6270"
GRID = "#DFD8CA"
TEAL = "#1C7C7D"
CORAL = "#C85A32"
OCHRE = "#C68B2C"
INDIGO = "#4B5FA6"
CRIMSON = "#A62B4E"


def _style_ax(ax: plt.Axes) -> None:
    ax.set_facecolor(PANEL)
    ax.grid(True, color=GRID, linestyle="--", linewidth=0.7, alpha=0.85, zorder=0)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color("#B8B0A0")
    ax.tick_params(colors=INK, labelsize=8.8)


def main() -> None:
    df = pd.read_csv(RES_DIR / "runs.csv")
    summary = json.loads((RES_DIR / "summary.json").read_text(encoding="utf-8"))
    gates = summary["gates"]

    fig, axes = plt.subplots(2, 2, figsize=(13.2, 9.2), dpi=160)
    fig.patch.set_facecolor(BG)

    # ------------------------------------------------------------------
    # Panel A: Direction 1 (M -> G) Radial Scalar Curvature Halo R(r)
    # ------------------------------------------------------------------
    ax = axes[0, 0]
    _style_ax(ax)
    c1 = df[df["arm"] == "coupled_1p_halo"].sort_values("seed_idx")
    n0_36 = df[(df["arm"] == "null_g0_2p") & (df["n"] == 36)].sort_values("seed_idx")
    xs = np.array([0, 1, 2, 3])
    cols_r = ["R_r0", "R_r1", "R_r2", "R_r3plus"]
    y_c1 = np.array([c1[c].mean() for c in cols_r])
    se_c1 = np.array([c1[c].std(ddof=1) / np.sqrt(len(c1)) for c in cols_r])
    y_n0 = np.array([n0_36[c].mean() for c in cols_r])
    se_n0 = np.array([n0_36[c].std(ddof=1) / np.sqrt(len(n0_36)) for c in cols_r])

    for _, r in c1.iterrows():
        ax.plot(xs, [r[c] for c in cols_r], color=TEAL, alpha=0.18, linewidth=1.0, zorder=2)
    ax.axhline(0.0, color=MUTED, linestyle=":", linewidth=1.1, zorder=1)
    ax.axhline(1.0, color=OCHRE, linestyle="--", linewidth=1.0, alpha=0.85, zorder=1)
    ax.text(3.04, 0.99, "4-reg TF cap (+1.0)", color=OCHRE, fontsize=7.8, ha="right", va="bottom", fontweight="bold")

    ax.errorbar(xs, y_c1, yerr=1.96 * se_c1, color=TEAL, marker="o", markersize=6.5, linewidth=2.3, capsize=4, label="Coupled M=1 (g=6.5)", zorder=4)
    ax.errorbar(xs, y_n0, yerr=1.96 * se_n0, color=CORAL, marker="s", markersize=5.8, linewidth=2.0, capsize=4, linestyle="--", label="Dynamic Null (g=0.0)", zorder=3)
    for x_i, y_i in zip(xs, y_c1):
        if x_i == 0:
            ax.text(x_i + 0.14, y_i + 0.03, f"{y_i:+.2f}", ha="left", va="bottom", fontsize=8.3, fontweight="bold", color=TEAL)
        elif x_i == 2:
            ax.text(x_i, y_i - 0.15, f"{y_i:+.2f}", ha="center", va="top", fontsize=8.3, fontweight="bold", color=TEAL)
        else:
            ax.text(x_i, y_i + 0.08, f"{y_i:+.2f}", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=TEAL)

    ax.set_xticks(xs)
    ax.set_xticklabels(["r = 0\n(Mass)", "r = 1\n(Halo)", "r = 2\n(Collar)", "r >= 3\n(Bulk)"])
    ax.set_ylabel("Mean Scalar Ollivier-Ricci Curvature R(r)", color=INK, fontsize=9.5, fontweight="bold")
    ax.set_ylim(-0.48, 1.18)
    ax.set_xlim(-0.35, 3.35)
    ax.set_title("A. Direction 1 (M -> G): Local Positive Curvature Well & Collar (N=36)", fontsize=10.3, fontweight="bold", color=INK, pad=8)
    ax.legend(frameon=True, facecolor=BG, edgecolor=GRID, fontsize=8.3, loc="upper right", bbox_to_anchor=(0.98, 0.88))

    # ------------------------------------------------------------------
    # Panel B: Direction 2 (G -> M) Curved-Well Capture vs Null
    # ------------------------------------------------------------------
    ax = axes[0, 1]
    _style_ax(ax)
    fw = df[df["arm"] == "fixed_curved_well_probe"].sort_values("seed_idx")
    fg = df[df["arm"] == "fixed_curved_g0_probe"].sort_values("seed_idx")
    for rw, rg in zip(fw.itertuples(), fg.itertuples()):
        ax.plot([0, 1], [rg.d_well, rw.d_well], color=INDIGO, alpha=0.35, linewidth=1.2, zorder=2)
    ax.scatter(np.zeros(len(fg)), fg["d_well"], color=CORAL, s=46, edgecolor=INK, linewidth=0.6, zorder=4, label="Uncoupled Probe (g=0.0)")
    ax.scatter(np.ones(len(fw)), fw["d_well"], color=TEAL, s=52, edgecolor=INK, linewidth=0.6, zorder=4, label="Coupled Probe (g=6.5)")

    m_fg, m_fw = float(fg["d_well"].mean()), float(fw["d_well"].mean())
    n_wins_dir2 = int(gates["H093b"]["stats"]["wins_dir2_both"])
    n_curved = int((fw["R_probe"] > 0.0).sum())
    ax.plot(
        [0, 1], [m_fg, m_fw], color=INK, linewidth=2.6, marker="D", markersize=6.5, zorder=5,
        label=f"Paired Mean ({n_wins_dir2}/{len(fw)}; {n_wins_dir2}/{n_curved} curved)",
    )
    ax.text(-0.08, m_fg, f"{m_fg:.2f}", ha="right", va="center", fontsize=9.0, fontweight="bold", color=CORAL)
    ax.text(1.08, m_fw, f"{m_fw:.2f}", ha="left", va="center", fontsize=9.0, fontweight="bold", color=TEAL)

    # Inset text summarizing R_probe
    m_rfg, m_rfw = float(fg["R_probe"].mean()), float(fw["R_probe"].mean())
    ax.text(
        0.50, 0.94,
        f"Mean R(probe): {m_rfw:+.3f} (g=6.5) vs {m_rfg:+.3f} (g=0.0)\nLaunched from max distance far_v on frozen curved G",
        transform=ax.transAxes, ha="center", va="top", fontsize=8.1, color=INK,
        bbox=dict(boxstyle="round,pad=0.35", facecolor=BG, edgecolor=GRID),
    )
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Frozen Curved G\ng = 0.0 (Diffusion)", "Frozen Curved G\ng = 6.5 (Gravity Well)"])
    ax.set_xlim(-0.42, 1.42)
    ax.set_ylim(-0.15, max(4.2, float(fg["d_well"].max()) + 0.85))
    ax.set_ylabel("Mean Graph Distance to Curvature Peak d(probe, v*)", color=INK, fontsize=9.5, fontweight="bold")
    ax.set_title("B. Direction 2 (G -> M): Mobile Matter Capture by Curvature Well", fontsize=10.3, fontweight="bold", color=INK, pad=8)
    ax.legend(frameon=True, facecolor=BG, edgecolor=GRID, fontsize=8.0, loc="lower left")

    # ------------------------------------------------------------------
    # Panel C: Closed Loop (M <-> G) Mean Pair Separation d_G(phi_1, phi_2)
    # ------------------------------------------------------------------
    ax = axes[1, 0]
    _style_ax(ax)
    arms_c = [
        ("coupled_2p", "Coupled Dynamic\n(g=6.5)", TEAL),
        ("null_g0_2p", "Dynamic Null\n(g=0.0)", CORAL),
        ("frozen_flat_g65_2p", "Frozen Flat\n(g=6.5 ON)", OCHRE),
    ]
    x_pos = np.array([0.0, 1.0])
    width = 0.24
    for idx_a, (arm, lbl, col) in enumerate(arms_c):
        vals, errs = [], []
        for sz in (36, 48):
            sub = df[(df["arm"] == arm) & (df["n"] == sz)]["mean_d12"].to_numpy()
            vals.append(float(sub.mean()))
            errs.append(1.96 * float(sub.std(ddof=1)) / np.sqrt(len(sub)))
        offs = x_pos + (idx_a - 1) * width
        bars = ax.bar(offs, vals, width=width * 0.90, yerr=errs, capsize=3.5, color=col, edgecolor=INK, linewidth=0.7, alpha=0.90, label=lbl, zorder=3)
        for bx, bv, be in zip(offs, vals, errs):
            ax.text(bx, bv + be + 0.09, f"{bv:.2f}", ha="center", va="bottom", fontsize=8.1, fontweight="bold", color=INK)
        # Overlay per-seed dots
        for si, sz in enumerate((36, 48)):
            sub = df[(df["arm"] == arm) & (df["n"] == sz)]["mean_d12"].to_numpy()
            jitter = np.linspace(-0.04, 0.04, len(sub))
            ax.scatter(np.full(len(sub), offs[si]) + jitter, sub, color=INK, s=14, alpha=0.55, zorder=4)

    # Exact uniform torus reference dashes
    ax.hlines(108.0 / 35.0, -0.38, 0.38, colors=MUTED, linestyles=":", linewidth=1.2, zorder=2)
    ax.hlines(168.0 / 47.0, 0.62, 1.38, colors=MUTED, linestyles=":", linewidth=1.2, zorder=2)
    ax.text(0.40, 108.0 / 35.0, "unif=3.09", fontsize=7.5, color=MUTED, ha="left", va="center")
    ax.text(1.40, 168.0 / 47.0, "unif=3.57", fontsize=7.5, color=MUTED, ha="left", va="center")

    ax.set_xticks(x_pos)
    ax.set_xticklabels(["N = 36 (10 paired seeds)", "N = 48 (6 paired seeds)"])
    ax.set_ylabel("Equilibrium Mean Separation <d_G(phi_1, phi_2)>", color=INK, fontsize=9.5, fontweight="bold")
    ax.set_xlim(-0.46, 1.66)
    ax.set_ylim(0.0, 4.95)
    ax.set_title("C. Bidirectional Loop (M <-> G): Curvature-Mediated Attraction", fontsize=10.3, fontweight="bold", color=INK, pad=8)
    ax.legend(frameon=True, facecolor=BG, edgecolor=GRID, fontsize=8.0, loc="upper left", ncol=3)

    # ------------------------------------------------------------------
    # Panel D: Gravitational Binding Probability P(d_G = 1) & P(d_G <= 2)
    # ------------------------------------------------------------------
    ax = axes[1, 1]
    _style_ax(ax)
    cats = ["N=36\nP(d=1)", "N=36\nP(d<=2)", "N=48\nP(d=1)", "N=48\nP(d<=2)"]
    xp = np.arange(len(cats), dtype=np.float64)
    w = 0.25
    for idx_a, (arm, lbl, col) in enumerate(arms_c):
        vals, errs = [], []
        for sz, mcol in ((36, "mean_P1"), (36, "mean_Ple2"), (48, "mean_P1"), (48, "mean_Ple2")):
            sub = df[(df["arm"] == arm) & (df["n"] == sz)][mcol].to_numpy()
            vals.append(float(sub.mean()))
            errs.append(1.96 * float(sub.std(ddof=1)) / np.sqrt(len(sub)))
        offs = xp + (idx_a - 1) * w
        ax.bar(offs, vals, width=w * 0.90, yerr=errs, capsize=3.0, color=col, edgecolor=INK, linewidth=0.7, alpha=0.90, label=lbl, zorder=3)
        for bx, bv, be in zip(offs, vals, errs):
            ax.text(bx, bv + be + 0.025, f"{bv*100:.0f}%", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=INK)

    ax.set_xticks(xp)
    ax.set_xticklabels(cats)
    ax.set_ylabel("Equilibrium Pair Binding Probability", color=INK, fontsize=9.5, fontweight="bold")
    ax.set_ylim(0.0, 1.32)
    ax.set_title("D. Contact & Short-Range Binding vs Dynamic & Frozen-Flat Controls", fontsize=10.3, fontweight="bold", color=INK, pad=8)
    ax.legend(frameon=True, facecolor=BG, edgecolor=GRID, fontsize=8.0, loc="upper right", ncol=3)

    g_str = " | ".join(
        f"{g}: {'PASS' if gates[g]['pass'] else 'FAIL'}" for g in ("H093a", "H093b", "H093c")
    )
    fig.suptitle(
        f"EXP-062: Strictly Local Discrete Einstein-Hilbert Matter-Curvature Back-Reaction ({g_str})",
        fontsize=12.2, fontweight="bold", color=INK, y=0.985,
    )
    fig.text(
        0.5, 0.008,
        "Single radius<=3 law (L2+L3+LS + heat-bath + 1-hop Kawasaki; zero Tarjan/Wolff/global-|E|/direct phi_u*phi_v). Error bars: 95% CI across paired seeds.",
        ha="center", va="bottom", fontsize=8.3, color=MUTED,
    )
    fig.tight_layout(rect=[0.0, 0.025, 1.0, 0.955])
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=160, facecolor=BG)
    plt.close(fig)
    print(f"Saved {OUT_PNG} ({OUT_PNG.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
