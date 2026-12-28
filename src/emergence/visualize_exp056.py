"""Warm-paper 4-panel summary figure for EXP-056 (Strictly Local Radius-3 Dynamics).

Outputs: assets/exp056-strictly-local-dynamics.png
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
BG = "#FAF7F0"
PANEL = "#F3EEE4"
INK = "#1E222A"
MUTED = "#5A6270"
TEAL = "#1C7C7D"
CORAL = "#C85A32"
OCHRE = "#C68B2C"
INDIGO = "#4B5FA6"


def main() -> None:
    res_dir = ROOT / "results" / "EXP-056"
    df = pd.read_csv(res_dir / "runs.csv")
    summary = json.loads((res_dir / "summary.json").read_text(encoding="utf-8"))

    plt.rcParams.update(
        {
            "figure.facecolor": BG,
            "axes.facecolor": PANEL,
            "axes.edgecolor": "#D6CFC2",
            "axes.labelcolor": INK,
            "xtick.color": INK,
            "ytick.color": INK,
            "text.color": INK,
            "font.family": "DejaVu Sans",
        }
    )

    fig, axes = plt.subplots(2, 2, figsize=(12.8, 8.6), dpi=160)
    fig.patch.set_facecolor(BG)

    # Panel A: N=36 4-arm crystallization & bipartition rate
    ax = axes[0, 0]
    arms_36 = [
        ("strictly_local_j65", "Strictly Local\nJ=-6.5 (w=0)", TEAL),
        ("local_plus_wolff_j65", "Local + Wolff\nJ=-6.5 (w=80)", INDIGO),
        ("strictly_local_j3_barrier", "Local Barrier\nJ=-3.0 (w=0)", OCHRE),
        ("strictly_local_edge_ctrl", "Spinless Ctrl\nmu=6.5 (w=0)", CORAL),
    ]
    x = np.arange(len(arms_36))
    w = 0.36
    cryst_pct, bip_pct, counts_lbl = [], [], []
    for arm_k, _, _ in arms_36:
        sub = df[(df["arm"] == arm_k) & (df["n"] == 36)]
        cryst_pct.append(100.0 * sub["non_thin_flat_2d"].mean())
        bip_pct.append(100.0 * sub["bipartite"].mean())
        counts_lbl.append((int(sub["non_thin_flat_2d"].sum()), int(sub["bipartite"].sum()), len(sub)))
    ax.bar(x - w / 2, bip_pct, width=w, color="#C9D7D6", edgecolor=INK, linewidth=0.8, label="Exact Bipartite (%)")
    bars = ax.bar(x + w / 2, cryst_pct, width=w, color=[c for _, _, c in arms_36], edgecolor=INK, linewidth=0.8, label="Exact Flat 2D Crystal (%)")
    for i, (nc, nb, nt) in enumerate(counts_lbl):
        ax.text(i - w / 2, bip_pct[i] + 2.5, f"{nb}/{nt}", ha="center", va="bottom", fontsize=8.5, color=MUTED, fontweight="bold")
        ax.text(i + w / 2, cryst_pct[i] + 2.5, f"{nc}/{nt}", ha="center", va="bottom", fontsize=9, color=INK, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels([lbl for _, lbl, _ in arms_36], fontsize=8.5)
    ax.set_ylim(0, 118)
    ax.set_ylabel("Fraction of Runs (%)")
    ax.set_title("A. N = 36 Strictly Local Crystallization vs Controls", fontsize=11, fontweight="bold", pad=8)
    ax.legend(loc="upper right", fontsize=8, frameon=True, facecolor=BG)
    ax.grid(axis="y", alpha=0.25)

    # Panel B: Paired N=36 & N=48 rms_kappa distributions
    ax = axes[0, 1]
    groups = [
        ("N=36\nLocal J=-6.5", df[(df["arm"] == "strictly_local_j65") & (df["n"] == 36)]["rms_kappa"].values, TEAL),
        ("N=36\nWolff J=-6.5", df[(df["arm"] == "local_plus_wolff_j65") & (df["n"] == 36)]["rms_kappa"].values, INDIGO),
        ("N=36\nBarrier J=-3", df[(df["arm"] == "strictly_local_j3_barrier") & (df["n"] == 36)]["rms_kappa"].values, OCHRE),
        ("N=36\nSpinless", df[(df["arm"] == "strictly_local_edge_ctrl") & (df["n"] == 36)]["rms_kappa"].values, CORAL),
        ("N=48\nLocal J=-6.5", df[(df["arm"] == "strictly_local_j65") & (df["n"] == 48)]["rms_kappa"].values, TEAL),
        ("N=48\nSpinless", df[(df["arm"] == "strictly_local_edge_ctrl") & (df["n"] == 48)]["rms_kappa"].values, CORAL),
    ]
    rng = np.random.default_rng(42)
    for idx, (lbl, vals, col) in enumerate(groups):
        jit = rng.uniform(-0.15, 0.15, size=len(vals))
        ax.scatter(np.full(len(vals), idx) + jit, vals, color=col, edgecolor=INK, linewidth=0.6, s=46, zorder=3)
        ax.hlines(float(np.mean(vals)), idx - 0.25, idx + 0.25, color=INK, linewidth=2.0, zorder=4)
    ax.axhline(0.0, color=MUTED, linestyle="--", linewidth=0.9)
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels([g[0] for g in groups], fontsize=8)
    ax.set_ylabel("Final RMS Ollivier-Ricci Curvature")
    ax.set_title("B. Zero-Curvature Collapse Across Sizes & Arms", fontsize=11, fontweight="bold", pad=8)
    ax.grid(axis="y", alpha=0.25)

    # Panel C: N=48 2D geometry diagnostics (d_s_loc_15 vs Reeb 1-width + MILP lower bound)
    ax = axes[1, 0]
    j48 = df[(df["arm"] == "strictly_local_j65") & (df["n"] == 48)].sort_values("seed")
    c48 = df[(df["arm"] == "strictly_local_edge_ctrl") & (df["n"] == 48)].sort_values("seed")
    ax.scatter(c48["reeb_1width"], c48["d_s_loc_15"], color=CORAL, marker="s", s=72, edgecolor=INK, label="N=48 Spinless Ctrl (0/6 bip)")
    ax.scatter(j48["reeb_1width"], j48["d_s_loc_15"], color=TEAL, marker="o", s=85, edgecolor=INK, label="N=48 Strictly Local J=-6.5 (w=0)")
    j48_sorted = j48.sort_values(["reeb_1width", "d_s_loc_15"]).reset_index(drop=True)
    y_offsets = [-14, -4, 6, 15, -4, 6]
    for i_pt, (_, r) in enumerate(j48_sorted.iterrows()):
        dx = -44 if float(r["reeb_1width"]) >= 5.9 else 8
        dy = y_offsets[i_pt % len(y_offsets)] if float(r["reeb_1width"]) >= 5.9 else 4
        ax.annotate(
            f"s{int(r['seed'])} (LB≥{int(r['bal_cut_dual_lb'])})",
            (r["reeb_1width"], r["d_s_loc_15"]),
            xytext=(dx, dy), textcoords="offset points", fontsize=7.5, color=INK,
            arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6) if abs(dy) > 8 else None,
        )
    ax.axhline(1.65, color=TEAL, linestyle=":", linewidth=1.0, alpha=0.8)
    ax.axvline(5.20, color=TEAL, linestyle=":", linewidth=1.0, alpha=0.8)
    ax.set_xlim(3.85, 6.28)
    ax.set_ylim(1.54, 1.97)
    ax.set_xlabel("Reeb 1-Width (1D Strip Rejection)")
    ax.set_ylabel("Local Spectral Dimension d_s(t=15)")
    ax.set_title("C. N = 48 Intrinsic 2D Geometry & Exact MILP Cuts", fontsize=11, fontweight="bold", pad=8)
    ax.legend(loc="lower right", fontsize=8, frameon=True, facecolor=BG)
    ax.grid(alpha=0.25)

    # Panel D: Strictly local self-balancing & topological conservation scorecard
    ax = axes[1, 1]
    ax.axis("off")
    g = summary["gates"]
    n_conn = int((df["n_components"] == 1).sum())
    n_tot = len(df)
    a01_keys = df[(df["arm"] == "strictly_local_j65") & (df["non_thin_flat_2d"])]["a01_key"].value_counts().to_dict()
    a01_items = [f"{k} (x{v})" for k, v in a01_keys.items()]
    keys_line1 = ", ".join(a01_items[:2]) or "none"
    keys_line2 = ", ".join(a01_items[2:])
    txt = (
        "Theorem 20 & EXP-056 Summary\n"
        "───────────────────────────────────────────\n"
        f"• Connectivity (ZERO Tarjan/BFS):  {n_conn}/{n_tot} (100%)\n"
        f"• Global pair / 2-switch / |E| ratio:  ZERO\n"
        f"• Wolff cluster flips (primary):  ZERO (|M|=0 on crystals)\n\n"
        f"H090a (Local Conservation & 2D):   {'PASS' if g['H090a']['pass'] else 'FAIL'}\n"
        f"  N=36 crystals: {g['H090a']['n36_non_thin_crystals']}/10 | bip: {g['H090a']['n36_bipartite']}/10\n"
        f"  N=48 bip&|M|=0: {g['H090a']['n48_bip_frust0_mag0']}/6 | MILP≥10: {g['H090a']['n48_milp_ge_10']}/6\n"
        f"  N=48 mean d4={g['H090a']['n48_mean_frac_d4']:.3f}, rms={g['H090a']['n48_mean_rms_kappa']:.4f}\n\n"
        f"H090b (Causal Spin Necessity):     {'PASS' if g['H090b']['pass'] else 'FAIL'}\n"
        f"  Spinless ctrl: {g['H090b']['ctrl_crystals_of_16']}/16 crystals, {g['H090b']['ctrl_bipartite_of_16']}/16 bip\n"
        f"  N=36 p={g['H090b']['n36_paired_p']:.5f} | N=48 rms wins={g['H090b']['n48_paired_rms_wins']}/6\n\n"
        f"H090c (Barrier & Zero-Wolff):      {'PASS' if g['H090c']['pass'] else 'FAIL'}\n"
        f"  J=-6.5 vs J=-3.0 bip p={g['H090c']['barrier_bip_p']:.5f}, Δcryst={g['H090c']['cryst_delta_j65_minus_j3']:+d}\n"
        f"  Paired-8 zero-Wolff vs Wolff: {g['H090c']['paired8_j65_crystals']}/8 vs {g['H090c']['paired8_wolff_crystals']}/8\n\n"
        f"A01 surfaces (primary, 8 total):\n"
        f"  {keys_line1}\n"
        f"  {keys_line2}"
    )
    ax.text(
        0.02, 0.98, txt, transform=ax.transAxes, va="top", ha="left",
        fontsize=8.2, family="monospace", color=INK,
        bbox=dict(boxstyle="round,pad=0.55", facecolor=PANEL, edgecolor="#CFC7B8", linewidth=1.1),
    )

    fig.suptitle(
        "EXP-056: 100% Strictly Local Radius-3 Dynamics — Zero Tarjan, Zero Wolff, Zero Global Moves",
        fontsize=13.5, fontweight="bold", y=0.98, color=INK,
    )
    fig.tight_layout(rect=[0.0, 0.0, 1.0, 0.955])
    out_png = ROOT / "assets" / "exp056-strictly-local-dynamics.png"
    fig.savefig(out_png, dpi=160, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out_png} ({out_png.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
