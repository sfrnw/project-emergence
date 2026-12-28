"""Generate the 4-panel editorial print figure for EXP-019 (exact vs sampled low-energy surfaces)."""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "results" / "EXP-019"
OUT = ROOT / "visualizations" / "figures" / "exp019_sphere_vs_sheet.png"
BETAS = np.exp(np.linspace(np.log(0.8), np.log(4.0), 10))


def main() -> None:
    exact = pd.read_csv(DATA / "exact.csv").set_index("n")
    est = pd.read_csv(DATA / "estimates.csv")
    visits = pd.read_csv(DATA / "visits.csv")

    plt.rcParams.update(
        {
            "figure.facecolor": "#FAF7F0",
            "axes.facecolor": "#FAF7F0",
            "axes.edgecolor": "#B8B0A0",
            "axes.labelcolor": "#1C1A17",
            "text.color": "#1C1A17",
            "xtick.color": "#3E3A34",
            "ytick.color": "#3E3A34",
            "font.family": "serif",
        }
    )

    fig, axes = plt.subplots(2, 2, figsize=(11.5, 8.2), dpi=160)
    fig.suptitle(
        "EXP-019: Exact Multiplicity of Flat Sheets, Projective Planes & Spheres vs. Parallel Tempering",
        fontsize=13,
        fontweight="bold",
        y=0.98,
    )

    # Panel A: Exact multiplicity ratios N=22..36
    ax = axes[0, 0]
    ns = exact.index.to_numpy()
    ax.semilogy(ns, exact["sphere"], "o-", color="#C83E2B", lw=2, label=r"$\Omega(\mathrm{sphere})/\Omega(\mathrm{flat})$")
    proj_mask = exact["projective"] > 0
    ax.semilogy(ns[proj_mask], exact["projective"][proj_mask], "s-", color="#1B4D89", lw=2, label=r"$\Omega(\mathrm{projective})/\Omega(\mathrm{flat})$")
    ax.semilogy(ns, exact["modular"], "^--", color="#C98A1E", lw=1.5, label="Engel–Smillie modular(N)")
    ax.set_title("A. Exact Low-Energy State Weights (N = 22..36)")
    ax.set_xlabel("Vertices N")
    ax.set_ylabel("Ratio / weight (log scale)")
    ax.grid(True, alpha=0.25)
    ax.legend(frameon=False, fontsize=8.5)

    # Panel B: Sampled / Exact ratios (H066a/b) split by start type
    ax = axes[0, 1]
    ax.axhspan(1.0 / 1.35, 1.35, color="#E9E2D2", alpha=0.7, label="Pre-registered [0.74, 1.35]")
    ax.axhline(1.0, color="#1C1A17", ls="--", lw=1)
    x_pos = np.arange(6)
    labels = ["Sph 32", "Sph 34", "Sph 36", "Proj 32", "Proj 34", "Proj 36"]
    keys = [("sphere", 32), ("sphere", 34), ("sphere", 36), ("projective", 32), ("projective", 34), ("projective", 36)]
    for i, (st, n) in enumerate(keys):
        sub = est[(est.state == st) & (est.n == n)]
        ex_v = exact.loc[n, st]
        r_gm = math.exp(np.log(sub[sub.start == "random"].estimate).mean()) / ex_v
        f_gm = math.exp(np.log(sub[sub.start == "flat"].estimate).mean()) / ex_v
        a_gm = math.exp(np.log(sub.estimate).mean()) / ex_v
        ax.scatter(i - 0.14, r_gm, color="#C83E2B", marker="o", s=45, label="Random start" if i == 0 else None)
        ax.scatter(i + 0.14, f_gm, color="#1B4D89", marker="s", s=45, label="Flat start" if i == 0 else None)
        ax.scatter(i, a_gm, color="#1C1A17", marker="D", s=38, zorder=5, label="All 6 ladders GM" if i == 0 else None)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylim(0.65, 1.45)
    ax.set_ylabel("Sampled GM / Exact")
    ax.set_title("B. H066a/b Ratios by Start Type (Pass Band 1.35x)")
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(frameon=False, fontsize=8, loc="lower left")

    # Panel C: Role 6 forensic diagnostic at N=34 across replicas k=4..9
    ax = axes[1, 0]
    v34 = visits[visits.n == 34].pivot_table(index="replica", columns="state", values="visits", aggfunc="sum", fill_value=0)
    ks = [4, 5, 6, 7, 8, 9]
    sph_r = [v34.loc[k, "sphere"] / (v34.loc[k, "flat"] * math.exp(-4 * BETAS[k])) / exact.loc[34, "sphere"] for k in ks]
    prj_r = [v34.loc[k, "projective"] / (v34.loc[k, "flat"] * math.exp(-2 * BETAS[k])) / exact.loc[34, "projective"] for k in ks]
    sp_r = [(v34.loc[k, "sphere"] / v34.loc[k, "projective"]) * math.exp(2 * BETAS[k]) / (exact.loc[34, "sphere"] / exact.loc[34, "projective"]) for k in ks]
    ax.axhline(1.0, color="#1C1A17", ls="--", lw=1)
    ax.plot(BETAS[ks], sph_r, "o-", color="#C83E2B", lw=2, label="Sphere / Flat (vs exact)")
    ax.plot(BETAS[ks], prj_r, "s-", color="#1B4D89", lw=2, label="Proj / Flat (vs exact)")
    ax.plot(BETAS[ks], sp_r, "^-", color="#C98A1E", lw=2, label="Sphere / Proj (flat-cancelling)")
    ax.set_title("C. Role 6 Diagnostic (N=34): Narrow-Doorway Flat Deficit")
    ax.set_xlabel(r"Inverse temperature $\beta_k$ (replicas $k=4\ldots 9$)")
    ax.set_ylabel("Pooled ratio / Exact")
    ax.set_ylim(0.92, 1.32)
    ax.grid(True, alpha=0.25)
    ax.legend(frameon=False, fontsize=8)

    # Panel D: H066c N=36 warm (k=5) vs cold (k=9) crossover
    ax = axes[1, 1]
    v36 = visits[visits.n == 36].pivot_table(index="seed", columns=["replica", "state"], values="visits", aggfunc="sum", fill_value=0)
    seeds = sorted(v36.index.tolist())
    r_warm = [v36.loc[s, (5, "sphere")] / v36.loc[s, (5, "flat")] for s in seeds]
    r_cold = [v36.loc[s, (9, "sphere")] / v36.loc[s, (9, "flat")] for s in seeds]
    idx = np.arange(len(seeds))
    ax.semilogy(idx, r_warm, "o-", color="#C83E2B", lw=2, label=r"Warm $k=5$ ($\beta=1.96$, exact 2.07)")
    ax.semilogy(idx, r_cold, "s-", color="#1B4D89", lw=2, label=r"Cold $k=9$ ($\beta=4.00$, exact 0.00058)")
    ax.axhline(1.0, color="#C98A1E", ls="--", lw=1.5, label="Parity = 1.0")
    ax.set_xticks(idx)
    ax.set_xticklabels([f"{s}\n({'flt' if s % 2 else 'rnd'})" for s in seeds], fontsize=8)
    ax.set_ylabel("Sphere / Flat visit ratio (log scale)")
    ax.set_title("D. H066c Crossover at N = 36 (6/6 Warm, 6/6 Cold)")
    ax.grid(True, alpha=0.25)
    ax.legend(frameon=False, fontsize=8, loc="center right")

    fig.tight_layout(rect=[0, 0, 1, 0.95])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=160)
    plt.close(fig)
    print(f"Saved {OUT} ({OUT.stat().st_size} B)")


if __name__ == "__main__":
    main()
