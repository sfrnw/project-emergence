"""Generate Session 8 figures & interactive Plotly charts for EXP-008g and EXP-007f."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "visualizations" / "figures"
INT_DIR = ROOT / "visualizations" / "interactive"
FIG_DIR.mkdir(parents=True, exist_ok=True)
INT_DIR.mkdir(parents=True, exist_ok=True)


def plot_exp008g() -> None:
    df = pd.read_csv(ROOT / "results" / "EXP-008g" / "summary_table.csv")
    ck = pd.read_csv(ROOT / "results" / "EXP-008g" / "checkpoints_summary.csv")
    meta = json.loads((ROOT / "results" / "EXP-008g" / "summary.json").read_text(encoding="utf-8"))
    fits = meta["scaling_exponents"]

    order = [
        ("fixed_2d_torus_ref", "2D Torus Ref", "#16a34a", "--", "s"),
        ("random_4reg_ctrl", "Random 4-Regular", "#64748b", ":", "o"),
        ("birkhoff_box_cap_mi_ep120", "Box-Cap MI (no spectral)", "#dc2626", "-", "X"),
        ("adaptive_fiedler_mi", "Adaptive Fiedler + Box-MI", "#2563eb", "-", "D"),
        ("const_fiedler_mi", "Const Fiedler + Box-MI", "#7c3aed", "-", "^"),
        ("kirchhoff_reff_mi", "Kirchhoff Reff + Box-MI", "#ea580c", "-", "v"),
    ]

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.8), dpi=160)

    # Panel 1: Converged ep=120 LCC Diameter vs N (log-log)
    ax = axes[0]
    for mode, label, color, ls, mk in order:
        sub = df[df["mode"] == mode].sort_values("N")
        if sub.empty:
            continue
        a = fits[mode]["diam_exponent_alpha"]
        ax.plot(sub["N"], sub["lcc_diameter_active"], label=f"{label} (α={a:.2f})", color=color, linestyle=ls, marker=mk, lw=2.0)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks([36, 64, 100])
    ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax.set_xlabel("System Size N")
    ax.set_ylabel("Active LCC Diameter (ep=120)")
    ax.set_title("A. LCC diameter (fit uses N ≤ 100)")
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=7.5, loc="upper left")

    # Panel 2: Connectivity & K5-Clique Fraction at N=100 across ep=40, 80, 120
    ax = axes[1]
    ck100 = ck[ck["N"] == 100]
    for mode, label, color, ls, mk in order[2:]:
        sub = ck100[ck100["mode"] == mode].sort_values("epoch")
        if sub.empty:
            continue
        ax.plot(sub["epoch"], sub["lcc_fraction_active"], label=f"{label} (LCC)", color=color, linestyle="-", marker=mk, lw=2.0)
        ax.plot(sub["epoch"], sub["frac_nodes_in_k5"], color=color, linestyle="--", marker=mk, lw=1.4, alpha=0.7)
    ax.set_xticks([40, 80, 120])
    ax.set_ylim(-0.04, 1.08)
    ax.set_xlabel("Plasticity Epoch (N=100)")
    ax.set_ylabel("Fraction (Solid = LCC, Dashed = in K5)")
    ax.set_title("B. Coarsening Stability vs K5 membership (N=100)")
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=7.5, loc="center left")

    # Panel 3: Structural Phase Space at N=100, ep=120 (Clustering vs ASPL)
    ax = axes[2]
    df100 = df[df["N"] == 100]
    for mode, label, color, ls, mk in order:
        sub = df100[df100["mode"] == mode]
        if sub.empty:
            continue
        row = sub.iloc[0]
        ax.scatter(row["lcc_aspl_active"], row["avg_clustering_active"], s=120, color=color, marker=mk, edgecolor="black", zorder=4, label=label)
        ax.annotate(f"dS={row['spectral_dim_mid']:.2f}", (row["lcc_aspl_active"], row["avg_clustering_active"]), textcoords="offset points", xytext=(6, 4), fontsize=7.5)
    ax.set_xlabel("Active LCC ASPL (N=100, ep=120)")
    ax.set_ylabel("Active Clustering Coefficient")
    ax.set_title("C. Path length vs clustering (N=100)")
    ax.set_ylim(-0.05, 1.05)
    ax.grid(True, alpha=0.25)

    fig.suptitle("EXP-008g (H031): Spectral Fiedler & Kirchhoff Effective-Resistance Plasticity at ep=120", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp008g_spectral_plasticity_ep120.png")
    plt.close(fig)

    # Interactive Plotly HTML
    pfig = make_subplots(rows=1, cols=2, subplot_titles=("LCC Diameter Scaling at ep=120", "LCC vs K5-Clique Fraction Trajectory (N=100)"))
    for mode, label, color, _, _ in order:
        sub = df[df["mode"] == mode].sort_values("N")
        if not sub.empty:
            pfig.add_trace(
                go.Scatter(
                    x=sub["N"],
                    y=sub["lcc_diameter_active"],
                    mode="lines+markers",
                    name=f"{label} (α={fits[mode]['diam_exponent_alpha']:.2f})",
                    line=dict(color=color, width=2.5),
                ),
                row=1,
                col=1,
            )
    for mode, label, color, _, _ in order[2:]:
        sub = ck100[ck100["mode"] == mode].sort_values("epoch")
        if not sub.empty:
            pfig.add_trace(
                go.Scatter(x=sub["epoch"], y=sub["lcc_fraction_active"], mode="lines+markers", name=f"{label} LCC", line=dict(color=color)),
                row=1,
                col=2,
            )
            pfig.add_trace(
                go.Scatter(x=sub["epoch"], y=sub["frac_nodes_in_k5"], mode="lines+markers", name=f"{label} K5 frac", line=dict(color=color, dash="dash")),
                row=1,
                col=2,
            )
    pfig.update_layout(template="plotly_dark", title="EXP-008g: Spectral priors at epoch 120 (fits use N ≤ 100)", height=460)
    pfig.write_html(str(INT_DIR / "exp008g_spectral_plasticity_ep120.html"), include_plotlyjs="cdn")


def plot_exp007f() -> None:
    df = pd.read_csv(ROOT / "results" / "EXP-007f" / "census28" / "summary_table.csv")
    rules = ["margolus_critters", "conway_life", "highlife", "margolus_gas", "random_bs_null", "iid_white_noise_null"]
    labels = ["Critters\n(Reversible)", "Conway\nLife", "HighLife", "Margolus\nGas", "Random B/S\nNull", "IID Noise\nNull"]

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.8), dpi=160)
    for idx, (regime, title) in enumerate([("vacuum_droplet", "A. Vacuum Droplet Regime (64×64)"), ("uniform_soup_d12", "B. Uniform Soup Regime (48×48, 12%)")]):
        ax = axes[idx]
        sub = df[df["regime"] == regime].set_index("rule").reindex(rules)
        x = np.arange(len(rules))
        w = 0.26
        ax.bar(x - w, sub["n_gliders"].fillna(0), width=w, label="Glider candidates", color="#2563eb")
        ax.bar(x, sub["n_active_oscillators"].fillna(0), width=w, label="Local activity candidates", color="#16a34a")
        ax.bar(x + w, sub["n_frozen_static"].fillna(0), width=w, label="Frozen Static Blobs (excluded)", color="#94a3b8", hatch="//")
        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=8.5)
        ax.set_ylabel("Mean Coherent Objects per Run (fg ≤ 0.25)")
        ax.set_title(title)
        ax.grid(True, axis="y", alpha=0.25)
        ax.legend(fontsize=8, loc="upper right")

    fig.suptitle("EXP-007f (H032): Active and static track candidates", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp007f_active_coherent_objects.png")
    plt.close(fig)


def main() -> None:
    plot_exp008g()
    plot_exp007f()
    print("Generated Session 8 figures successfully!")


if __name__ == "__main__":
    main()
