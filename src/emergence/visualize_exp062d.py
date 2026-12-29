"""Warm-paper 4-panel publication figure for EXP-062d:
Positive-Curvature Stabilized Discrete Einstein-Hilbert Gravity & 1-Ball Back-Reaction.

Author: Aleksandr Safronov, in collaboration with AI.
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
RES_DIR = ROOT / "results" / "EXP-062d"
OUT_PNG = ROOT / "assets" / "exp062d-stabilized-emergent-gravity.png"

BG = "#FAF7F0"
INK = "#1E1D1B"
TEAL = "#1F6E6C"
CORAL = "#C85A32"
GOLD = "#C9932B"
SLATE = "#5B6C7D"
MUTED = "#9B9A94"


def _boot_ci_bounded(vals: np.ndarray, lo_bound: float = 0.0, hi_bound: float = 1e9) -> tuple[float, float]:
    rng = np.random.default_rng(62064)
    idx = rng.integers(0, len(vals), size=(5000, len(vals)))
    m = np.mean(vals[idx], axis=1)
    lo = max(lo_bound, float(np.percentile(m, 2.5)))
    hi = min(hi_bound, float(np.percentile(m, 97.5)))
    return lo, hi


def main() -> None:
    df = pd.read_csv(RES_DIR / "runs.csv")
    with open(RES_DIR / "summary.json", "r", encoding="utf-8") as f:
        summary = json.load(f)

    plt.rcParams.update({
        "figure.facecolor": BG,
        "axes.facecolor": BG,
        "axes.edgecolor": INK,
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "font.family": "DejaVu Sans",
        "font.size": 9.5,
    })

    fig, axes = plt.subplots(2, 2, figsize=(13.2, 9.2), dpi=220)
    fig.patch.set_facecolor(BG)

    # Panel A: Single-mass radial curvature halo R(r)
    ax = axes[0, 0]
    h1p = df[df["arm"] == "coupled_1p_halo"]
    shells = ["r = 0\n(mass)", "r = 1\n(1-hop)", "r = 2\n(2-hop)", "r >= 2\n(bulk)"]
    cols = ["R_r0", "R_r1", "R_r2", "R_rge2"]
    means = [float(h1p[c].mean()) for c in cols]
    stds = [float(h1p[c].std(ddof=1)) for c in cols]
    xs = np.arange(len(shells))
    for _, row in h1p.iterrows():
        ax.plot(xs, [row[c] for c in cols], color=TEAL, alpha=0.22, lw=1.0)
    ax.errorbar(xs, means, yerr=stds, color=TEAL, marker="o", lw=2.4, markersize=7, capsize=4, label="Mean +/- SD (10 seeds)")
    ax.axhline(0.0, color=MUTED, ls="--", lw=1.0)
    ax.set_xticks(xs)
    ax.set_xticklabels(shells)
    ax.set_ylabel("Vertex scalar curvature R(v)")
    ax.set_title("A. Direction 1 (M -> G): Single-Mass Radial Halo (N = 36, M = 1)", fontweight="bold", pad=8)
    ax.legend(frameon=False, loc="upper right", fontsize=8.5)
    ax.grid(axis="y", alpha=0.25)

    # Panel B: Two-particle equilibrium graph separation d12 across all 5 arms
    ax = axes[0, 1]
    arm_order = [
        ("coupled_2p", "Stabilized\n1-ball (t=2/3)", TEAL),
        ("ctrl_pt_B8_2p", "Point ctrl\n(B=8, t=0)", GOLD),
        ("ctrl_pt_B16_2p", "Point ctrl\n(B=16, t=0)", CORAL),
        ("null_B0_2p", "Null\n(B=0)", SLATE),
        ("frozen_flat_2p", "Frozen flat\n(R == 0)", MUTED),
    ]
    x = np.arange(len(arm_order))
    w = 0.36
    for i, (arm_key, _, col) in enumerate(arm_order):
        for j, (n, off, hatch) in enumerate([(36, -w / 2, ""), (48, w / 2, "//")]):
            vals = df[(df["arm"] == arm_key) & (df["n"] == n)]["mean_d12"].to_numpy()
            mu = float(np.mean(vals))
            lo, hi = _boot_ci_bounded(vals, 1.0, 10.0)
            ax.bar(
                x[i] + off, mu, width=w, color=col, alpha=0.92 if n == 36 else 0.62,
                edgecolor=INK, lw=0.8, hatch=hatch,
                yerr=[[mu - lo], [hi - mu]], capsize=3,
                label=f"N = {n}" if i == 0 else None,
            )
    ax.axhline(1.0, color=TEAL, ls=":", lw=1.0, alpha=0.7)
    ax.set_xticks(x)
    ax.set_xticklabels([a[1] for a in arm_order], fontsize=8.3)
    ax.set_ylabel("Mean two-particle graph distance <d12>")
    ax.set_title("B. Bidirectional Attraction: Stabilized 1-Ball vs. All Controls", fontweight="bold", pad=8)
    ax.legend(frameon=False, loc="upper left", fontsize=8.5)
    ax.grid(axis="y", alpha=0.25)

    # Panel C: Adjacent dimer binding probability P(d12 = 1)
    ax = axes[1, 0]
    for i, (arm_key, _, col) in enumerate(arm_order):
        for j, (n, off, hatch) in enumerate([(36, -w / 2, ""), (48, w / 2, "//")]):
            vals = df[(df["arm"] == arm_key) & (df["n"] == n)]["mean_P1"].to_numpy()
            mu = float(np.mean(vals))
            lo, hi = _boot_ci_bounded(vals, 0.0, 1.0)
            ax.bar(
                x[i] + off, mu, width=w, color=col, alpha=0.92 if n == 36 else 0.62,
                edgecolor=INK, lw=0.8, hatch=hatch,
                yerr=[[mu - lo], [hi - mu]], capsize=3,
                label=f"N = {n}" if i == 0 else None,
            )
    ax.set_ylim(0.0, 1.08)
    ax.set_xticks(x)
    ax.set_xticklabels([a[1] for a in arm_order], fontsize=8.3)
    ax.set_ylabel("Adjacent contact probability P(d12 = 1)")
    ax.set_title("C. Gravitational Dimer Binding (95% Bounded Bootstrap CIs)", fontweight="bold", pad=8)
    ax.legend(frameon=False, loc="upper right", fontsize=8.5)
    ax.grid(axis="y", alpha=0.25)

    # Panel D: Direction 2 frozen-well capture & Q4 pinch-off stabilization window
    ax = axes[1, 1]
    fw = df[df["arm"] == "fixed_curved_well_probe"].sort_values("seed_idx")
    f0 = df[df["arm"] == "fixed_curved_B0_probe"].sort_values("seed_idx")
    seeds = np.arange(len(fw))
    for s_i in seeds:
        ax.plot([0, 1], [f0.iloc[s_i]["d_well"], fw.iloc[s_i]["d_well"]], color=SLATE, alpha=0.45, lw=1.2)
    ax.scatter(np.zeros(len(f0)), f0["d_well"], color=CORAL, s=55, zorder=4, label=f"Uncoupled B=0 (mean {f0['d_well'].mean():.2f})")
    ax.scatter(np.ones(len(fw)), fw["d_well"], color=TEAL, s=55, zorder=4, label=f"Coupled B=16 (mean {fw['d_well'].mean():.2f})")
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Frozen curved well\n(B = 0 null)", "Frozen curved well\n(B = 16, t = 2/3)"])
    ax.set_xlim(-0.35, 1.35)
    ax.set_ylabel("Mean distance to curvature peak <d_well>")
    ax.set_title("D. Direction 2 (G -> M): Frozen-Geometry Capture (10/10 Paired)", fontweight="bold", pad=8)
    ax.legend(frameon=False, loc="upper right", fontsize=8.5)
    ax.grid(axis="y", alpha=0.25)

    # Subtle summary footer
    gates = summary["gates"]
    g_txt = (
        f"EXP-062d (120 trajectories, K=14 g-H-REMD, gamma=5, alpha_+=3, B=16, t=2/3)  |  "
        f"H102a: {'PASS' if gates['H102a']['pass'] else 'FAIL'}  |  "
        f"H102b: {'PASS' if gates['H102b']['pass'] else 'FAIL'}  |  "
        f"H102c: {'PASS' if gates['H102c']['pass'] else 'FAIL'}  |  "
        f"Q4 pinch-off forbidden (E_Q4 = +2.00 > 0)"
    )
    fig.suptitle(
        "Stabilized Discrete Einstein-Hilbert Gravity: Bidirectional Back-Reaction & Gravitational Binding",
        fontsize=13.5, fontweight="bold", y=0.985,
    )
    fig.text(0.5, 0.012, g_txt, ha="center", fontsize=8.8, color=SLATE)
    plt.tight_layout(rect=[0.0, 0.03, 1.0, 0.955])
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=220, facecolor=BG)
    plt.close(fig)
    print(f"Saved {OUT_PNG}")


if __name__ == "__main__":
    main()
