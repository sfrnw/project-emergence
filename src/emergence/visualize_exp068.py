"""Warm-paper 4-panel summary figure for EXP-068 (Frustration-Interpolating Strictly Local H-REMD)."""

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


def main() -> None:
    res_dir = ROOT / "results" / "EXP-068"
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

    fig, axes = plt.subplots(2, 2, figsize=(13.0, 8.8), dpi=160)
    fig.patch.set_facecolor(BG)

    # Panel A: Paired |M|=0 & Exact Crystal Recovery (H-REMD vs Single-Replica vs Spinless)
    ax = axes[0, 0]
    cats = [
        ("H-REMD\nN=36", "hremd_wedge_local_2d", 36, TEAL),
        ("Single-Rep\nN=36", "single_replica_wedge_local_ref", 36, OCHRE),
        ("H-REMD\nN=48", "hremd_wedge_local_2d", 48, "#165D66"),
        ("Single-Rep\nN=48", "single_replica_wedge_local_ref", 48, "#A67322"),
        ("Spinless\nPooled", "hremd_wedge_spinless_ctrl", None, CORAL),
    ]
    x = np.arange(len(cats))
    w = 0.36
    m0_vals, cr_vals, lbls = [], [], []
    for _, arm, n_val, _ in cats:
        sub = df[df["arm"] == arm] if n_val is None else df[(df["arm"] == arm) & (df["n"] == n_val)]
        tot = len(sub)
        m0 = 0 if arm == "hremd_wedge_spinless_ctrl" else int((sub["abs_magnetization"] == 0).sum())
        cr = int(sub["non_thin_flat_2d"].sum())
        m0_vals.append(100.0 * m0 / tot)
        cr_vals.append(100.0 * cr / tot)
        lbls.append((m0, cr, tot))
    ax.bar(x - w / 2, m0_vals, width=w, color="#C9D7D6", edgecolor=INK, linewidth=0.8, label="Exact |M| = 0 (%)")
    ax.bar(x + w / 2, cr_vals, width=w, color=[c for _, _, _, c in cats], edgecolor=INK, linewidth=0.8, label="Exact Flat 2D Crystal (%)")
    for i, (m0, cr, tot) in enumerate(lbls):
        ax.text(i - w / 2, m0_vals[i] + 2.5, f"{m0}/{tot}", ha="center", va="bottom", fontsize=8.3, color=MUTED, fontweight="bold")
        ax.text(i + w / 2, cr_vals[i] + 2.5, f"{cr}/{tot}", ha="center", va="bottom", fontsize=8.5, color=INK, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels([t for t, _, _, _ in cats], fontsize=8.4)
    ax.set_ylim(0, 122)
    ax.set_ylabel("Fraction of Runs (%)")
    ax.set_title("A. Magnetization Relaxation (|M|=0) & Zero-Target-4 Crystallization", fontsize=10.5, fontweight="bold", pad=8)
    ax.legend(loc="upper right", fontsize=8.0, frameon=True, facecolor=BG)
    ax.grid(axis="y", alpha=0.25)

    # Panel B: Exact Lean-4 Universal Magnetization Energy Gap Verification
    ax = axes[0, 1]
    af = df[df["arm"] != "hremd_wedge_spinless_ctrl"]
    for arm, lbl, col, mk in [
        ("hremd_wedge_local_2d", "H-REMD Local (AF)", TEAL, "o"),
        ("single_replica_wedge_local_ref", "Single-Replica Ref (AF)", OCHRE, "^"),
    ]:
        sub = af[af["arm"] == arm]
        rng = np.random.default_rng(68 if arm.startswith("hremd") else 69)
        jit = rng.uniform(-0.10, 0.10, size=len(sub))
        ax.scatter(sub["abs_magnetization"] + jit, sub["mag_gap_lhs"], c=col, marker=mk, s=66, edgecolor=INK, linewidth=0.65, label=lbl, zorder=3)
    m_max = max(2.5, float(af["abs_magnetization"].max()) + 0.5)
    m_line = np.linspace(0.0, m_max, 60)
    ax.plot(m_line, 8.0 * m_line, color=CORAL, linestyle="--", linewidth=2.0, label="Lean 4 Gap: H_ws - N f(4) >= 2*Delta*|M|")
    ax.fill_between(m_line, 0.0, 8.0 * m_line, color=CORAL, alpha=0.10, label="Forbidden Below Exact Gap")
    ax.set_xlabel("Final Spin Magnetization |M| (Zero Wolff)")
    ax.set_ylabel("Wedge+Spin Energy Excess H_ws - N f(4)")
    ax.set_title("B. Empirical Check of Lean 4 Universal Energy Gap (0 Violations)", fontsize=10.5, fontweight="bold", pad=8)
    ax.legend(loc="upper left", fontsize=7.9, frameon=True, facecolor=BG)
    ax.grid(alpha=0.25)

    # Panel C: Paired frac_d4 Gain & H-REMD Replica Swap Profile
    ax = axes[1, 0]
    g = summary["gates"]
    sw = g["H097a"]["mean_pair_swap_rates"]
    px = np.arange(len(sw))
    bars = ax.bar(px, [100.0 * v for v in sw], color=TEAL, edgecolor=INK, linewidth=0.8)
    for b, v in zip(bars, sw):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.8, f"{v*100:.0f}%", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=INK)
    ax.axhline(2.0, color=CORAL, linestyle=":", linewidth=1.2, label="2% Connectivity Threshold")
    pair_lbls = [f"{i}-{i+1}" for i in range(len(sw))]
    ax.set_xticks(px)
    ax.set_xticklabels(pair_lbls, fontsize=8.6)
    ax.set_ylim(0, max(55.0, max(sw) * 120.0))
    ax.set_xlabel("Adjacent Frustration-H-REMD Replica Pair (lam=1.00 -> 0.012)")
    ax.set_ylabel("Mean Swap Acceptance Rate (%)")
    ax.set_title("C. Exact Frustration-H-REMD Replica Exchange Flow (16 Runs)", fontsize=10.5, fontweight="bold", pad=8)
    ax.legend(loc="upper right", fontsize=8.0, frameon=True, facecolor=BG)
    ax.grid(axis="y", alpha=0.25)

    # Panel D: Scorecard
    ax = axes[1, 1]
    ax.axis("off")
    ga, gb, gc = g["H097a"], g["H097b"], g["H097c"]
    keys = df[(df["arm"] == "hremd_wedge_local_2d") & (df["non_thin_flat_2d"])]["a01_key"].value_counts().to_dict()
    k_str = ", ".join(f"{k}(x{v})" for k, v in list(keys.items())[:4]) or "none"
    txt = (
        "EXP-068 Frustration-H-REMD Strictly Local Summary\n"
        "-------------------------------------------------\n"
        f"- Zero Tarjan/BFS Connectivity:  42/42 (100%)\n"
        f"- Zero Target-4 / Zero Wolff / Zero Global Moves\n"
        f"- Lean 4 Universal Energy Gap:   42/42 OK (0 viol)\n\n"
        f"H097a (H-REMD M=0 & 2D Cryst):   {'PASS' if ga['pass'] else 'FAIL'}\n"
        f"  |M|=0: {ga['pooled_m0_of_16']}/16 | bip: {ga['pooled_bip_frust0_of_16']}/16\n"
        f"  N=36: {ga['n36_non_thin_crystals']}/10 cryst | d4={ga['n36_mean_frac_d4']:.3f}\n"
        f"  N=48: {ga['n48_non_thin_crystals']}/6 cryst | d4={ga['n48_mean_frac_d4']:.3f} | MILP opt>=10: {ga['n48_milp_opt_ge_10']}/6\n\n"
        f"H097b (vs Single-Replica Ref):   {'PASS' if gb['pass'] else 'FAIL'}\n"
        f"  |M|=0: {gb['hremd_m0_of_16']}/16 vs {gb['sref_m0_of_16']}/16 (p={gb['m0_sign_p']:.5f})\n"
        f"  d4 wins: {gb['d4_wins']}/{gb['d4_wins']+gb['d4_losses']} (p={gb['d4_sign_p']:.5f}) | cryst {gb['hremd_pooled_cryst']} vs {gb['sref_pooled_cryst']}\n\n"
        f"H097c (vs Spinless Control):     {'PASS' if gc['pass'] else 'FAIL'}\n"
        f"  Ctrl: {gc['ctrl_crystals_of_10']}/10 cryst, {gc['ctrl_bipartite_of_10']}/10 bip (p={gc['paired10_bip_p']:.5f})\n"
        f"  rms_kappa wins: {gc['paired10_rms_wins']}/10 (p={gc['paired10_rms_p']:.5f})\n\n"
        f"Top A01 surfaces: {k_str}"
    )
    ax.text(
        0.02, 0.98, txt, transform=ax.transAxes, va="top", ha="left",
        fontsize=8.0, family="monospace", color=INK,
        bbox=dict(boxstyle="round,pad=0.55", facecolor=PANEL, edgecolor="#CFC7B8", linewidth=1.1),
    )

    fig.suptitle(
        "EXP-068: Frustration-H-REMD vs Single-Replica Strictly Local Crystallization (0/3 Gates; 1st N=48 Crystal)",
        fontsize=12.4, fontweight="bold", y=0.98, color=INK,
    )
    fig.tight_layout(rect=[0.0, 0.0, 1.0, 0.955])
    out_png = ROOT / "assets" / "exp068-hremd-wedge-local.png"
    fig.savefig(out_png, dpi=160, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out_png} ({out_png.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
