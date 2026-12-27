"""Generate 4-panel high-DPI figure for EXP-020b (H068a / H068b / H068c)."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "visualizations" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    res_dir = ROOT / "results" / "EXP-020b"
    summary = json.loads((res_dir / "summary.json").read_text(encoding="utf-8"))
    traces = pd.read_csv(res_dir / "disk_entropy_traces.csv")
    curves = pd.read_csv(res_dir / "otoc_192_curves.csv")

    order = ["critters", "c4comp_1_1_0_3", "c4comp_1_0_0_3", "margolus_gas", "free_shift_null"]
    short = {
        "critters": "Critters\n(T-scrambler)",
        "c4comp_1_1_0_3": "1_1_0_3\n(r2d=1)",
        "c4comp_1_0_0_3": "1_0_0_3\n(r2d=0)",
        "margolus_gas": "Margolus Gas\n(2L-invar)",
        "free_shift_null": "Free Shift\n(Null)",
    }
    colors = {
        "critters": "#2563eb",
        "c4comp_1_1_0_3": "#dc2626",
        "c4comp_1_0_0_3": "#f97316",
        "margolus_gas": "#059669",
        "free_shift_null": "#64748b",
    }

    fig, axes = plt.subplots(2, 2, figsize=(15.4, 10.4), dpi=160)

    # Panel A: Non-Cartesian Disk Multi-Time Entropy Traces over [0, 2L] at L=96
    ax = axes[0, 0]
    t96 = traces[traces["L"] == 96]
    ax.axvspan(48, 192, color="#f1f5f9", alpha=0.6, label="Late Window [L/2, 2L]")
    for rid in order:
        sub = t96[t96["rule_id"] == rid].sort_values("t")
        ax.plot(sub["t"], sub["mean_dS_fwd"], lw=2.0, color=colors[rid], label=f"{rid} (+t)")
        ax.plot(sub["t"], sub["mean_dS_bwd"], lw=1.2, ls="--", color=colors[rid], alpha=0.65)
    ax.axvline(96, color="#94a3b8", ls=":", lw=1.0)
    ax.axvline(192, color="#94a3b8", ls=":", lw=1.0)
    ax.set_xlim(0, 192)
    ax.set_ylim(-0.03, 0.56)
    ax.set_xlabel("Time step t across [0, 2L] (solid=+t, dashed=-t)")
    ax.set_ylabel("Disk Coarse Entropy Change dS_B4 (bits/site)")
    ax.set_title("A. Non-Cartesian Disk Thermalization vs Periodic Revivals (L=96)")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=7.3, loc="lower right", ncol=2)

    # Panel B: L=192 Delayed-Onset 2D Ballistic Cone Linearity sqrt(M(t)) = s*(t - t0) at p=0.50
    ax = axes[0, 1]
    c50 = curves[curves["density"] == 0.50]
    for rid in order:
        sub = c50[c50["rule_id"] == rid].sort_values("t")
        rec = summary["otoc_192"]["p50"]["rules"][rid]
        lbl = f"{rid}: v_B={rec['v_B_40_80']:.2f}, R2_sqrt={rec['sqrt_m_r2_20_80']:.4f}"
        ax.plot(sub["t"], np.sqrt(sub["mean_mass"]), lw=2.0, color=colors[rid], label=lbl)
    ax.axvspan(40, 80, color="#fef3c7", alpha=0.35, label="Asymptotic Fit [40, 80]")
    ax.set_xlim(0, 80)
    ax.set_xlabel("Time step t (wrap-free on L=192, R_LC <= 80 < 96)")
    ax.set_ylabel("sqrt(Mean Damaged Sites M(t))")
    ax.set_title("B. L=192 Delayed-Onset 2D Ballistic Cones & r2d Multiplier (p=0.50)")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=7.3, loc="upper left")

    # Panel C: 2L Line-Momentum Breaking vs Macroscopic Echo Irreversibility (L=96, T=120)
    ax = axes[1, 0]
    th96 = summary["disk_suite"]["thermalization"]["L96"]
    ec96 = summary["disk_suite"]["echo"]["L96_T120"]
    for rid in order:
        x_val = th96[rid]["l1_line_mom_err_mean"]
        y_val = ec96[rid]["dS_echo_mean"]
        ax.scatter([x_val], [y_val], s=140, color=colors[rid], edgecolor="#0f172a", lw=1.2, zorder=4)
        dx = 0.06 if x_val < 0.5 else -0.62
        dy = 0.012 if rid != "free_shift_null" else -0.025
        ax.text(x_val + dx, y_val + dy, f"{rid}\n(dP={x_val:.2f}, dS_e={y_val:.3f})", fontsize=7.6, fontweight="bold", color=colors[rid])
    ax.axvline(0.0, color="#0f172a", ls="--", lw=0.9, alpha=0.6)
    ax.set_xlim(-0.25, max(th96[r]["l1_line_mom_err_mean"] for r in order) * 1.18)
    ax.set_ylim(-0.04, max(ec96[r]["dS_echo_mean"] for r in order) * 1.22)
    ax.set_xlabel("2L Diagonal Line-Momentum Violation L1_dP (Theorem 1: exact 0 vs >0)")
    ax.set_ylabel("Non-Cartesian Disk 1-Bit Echo Gap dS_echo (bits/site)")
    sep = summary["line_breaking_separation_L96_T120"]
    ax.set_title(f"C. Line-Momentum Breaking Governs Echo Irreversibility ({sep['dS_echo_ratio_minT_over_maxC']:.1f}x gap)")
    ax.grid(alpha=0.25)

    # Panel D: Multi-Horizon Echo Entropy Gap & Exterior Escape Fraction (L=64 & L=96, T=5L/4 & 3L/2)
    ax = axes[1, 1]
    x = np.arange(len(order))
    cells = [("L64_T80", "L64 T=80", "#93c5fd"), ("L64_T96", "L64 T=96", "#3b82f6"), ("L96_T120", "L96 T=120", "#f97316"), ("L96_T144", "L96 T=144", "#dc2626")]
    w = 0.19
    for ci, (ck, clbl, col) in enumerate(cells):
        vals = [summary["disk_suite"]["echo"][ck][r]["dS_echo_mean"] for r in order]
        ax.bar(x + (ci - 1.5) * w, vals, width=w, color=col, edgecolor="#1e293b", lw=0.5, label=clbl)
    ax.set_xticks(x)
    ax.set_xticklabels([short[r] for r in order], fontsize=8.0)
    ax.set_ylim(-0.01, max(summary["disk_suite"]["echo"][ck][r]["dS_echo_mean"] for ck, _, _ in cells for r in order) * 1.22)
    ax.set_ylabel("1-Bit Echo Entropy Gap dS_echo (bits/site)")
    ax.set_title("D. Multi-Scale, Multi-Horizon Disk Echo Irreversibility (All 4 Cells)")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=7.8, loc="upper right", ncol=2)

    g = summary["gates"]
    fig.suptitle(
        f"EXP-020b (H068a={'PASS' if g['H068a_pass'] else 'FAIL'}, H068b={'PASS' if g['H068b_pass'] else 'FAIL'}, H068c={'PASS' if g['H068c_pass'] else 'FAIL'}): Non-Cartesian Disk Thermalization, 2L Line Invariants & L=192 Cones",
        fontsize=10.6,
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp020b_noncartesian_time_law.png")
    plt.close(fig)
    print("Generated EXP-020b figure successfully!")


if __name__ == "__main__":
    main()
