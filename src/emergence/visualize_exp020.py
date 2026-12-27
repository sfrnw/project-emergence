"""Generate 4-panel high-DPI figure for EXP-020 (H067a / H067b / H067c)."""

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
    res_dir = ROOT / "results" / "EXP-020"
    summary = json.loads((res_dir / "summary.json").read_text(encoding="utf-8"))
    curves = pd.read_csv(res_dir / "part_b_otoc_curves.csv")

    order = ["critters", "c4comp_1_1_0_3", "c4comp_1_0_0_3", "margolus_gas", "free_shift_null"]
    short = {
        "critters": "Critters\n(Closed 1c)",
        "c4comp_1_1_0_3": "c4comp 1_1_0_3\n(Open 1c, r2d=1)",
        "c4comp_1_0_0_3": "c4comp 1_0_0_3\n(Open 1c, r2d=0)",
        "margolus_gas": "Margolus Gas\n(Elastic)",
        "free_shift_null": "Free Shift\n(Null)",
    }
    colors = {
        "critters": "#2563eb",
        "c4comp_1_1_0_3": "#dc2626",
        "c4comp_1_0_0_3": "#f97316",
        "margolus_gas": "#059669",
        "free_shift_null": "#64748b",
    }

    fig, axes = plt.subplots(2, 2, figsize=(15.2, 10.2), dpi=160)
    x = np.arange(len(order))

    # Panel A: T-Symmetric Droplet Entropy Growth (+T vs -T vs Eq) at L=96, T=120
    ax = axes[0, 0]
    w = 0.26
    s96 = summary["part_a_reversibility_and_echo"]["L96_T120"]
    dfwd = [s96[r]["dS_fwd_mean"] for r in order]
    dbwd = [s96[r]["dS_bwd_mean"] for r in order]
    deq = [s96[r]["dS_eq_mean"] for r in order]
    ax.bar(x - w, dfwd, width=w, color="#2563eb", edgecolor="#1e293b", lw=0.6, label="Forward +T (dS+)")
    ax.bar(x, dbwd, width=w, color="#7c3aed", edgecolor="#1e293b", lw=0.6, label="Backward -T (dS-)")
    ax.bar(x + w, deq, width=w, color="#94a3b8", edgecolor="#1e293b", lw=0.6, label="Equilibrium Control")
    ax.axhline(0.0, color="#0f172a", lw=0.8)
    ax.set_ylim(-0.03, 0.56)
    ax.set_xticks(x)
    ax.set_xticklabels([short[r] for r in order], fontsize=8.0)
    ax.set_ylabel("Coarse Boltzmann Entropy Change dS_B4 (bits/site)")
    ax.set_title("A. Exact T-Symmetry of Past-Hypothesis Entropy Growth (L=96, T=120)")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=8.0, loc="upper right")

    # Panel B: Classical OTOC Butterfly Front R_theta(t) inside Strict Light Cone c=1 (p=0.50, L=128)
    ax = axes[0, 1]
    c50 = curves[curves["density"] == 0.50]
    ts = np.arange(0, 49)
    ax.plot(ts, ts, "--", color="#0f172a", lw=1.2, label="Strict Causal Light Cone (c = 1.00)")
    for rid in order:
        sub = c50[c50["rule_id"] == rid].sort_values("t")
        vb = summary["part_b_butterfly_otoc"]["p50"]["rules"][rid]["v_B"]
        ax.plot(sub["t"], sub["front_r_theta"], lw=2.0, color=colors[rid], label=f"{rid} (v_B={vb:.2f})")
    ax.set_xlim(0, 48)
    ax.set_ylim(0, 52)
    ax.set_xlabel("Time step t (wrap-free on L=128, R_LC <= 48 < 64)")
    ax.set_ylabel("Decorrelator Front Radius R_0.10(t) (Chebyshev)")
    ax.set_title("B. Classical OTOC Butterfly Fronts Inside Light Cone (p=0.50)")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=7.6, loc="upper left")

    # Panel C: Dilute (p=0.20) Damage Mass M(t) Growth (Log-Log) — r2d=1 vs r2d=0 & Chaos Hierarchy
    ax = axes[1, 0]
    c20 = curves[(curves["density"] == 0.20) & (curves["t"] >= 1)]
    for rid in order:
        sub = c20[c20["rule_id"] == rid].sort_values("t")
        alpha = summary["part_b_butterfly_otoc"]["p20"]["rules"][rid]["mass_alpha"]
        m48 = summary["part_b_butterfly_otoc"]["p20"]["rules"][rid]["mass_t48_mean"]
        ax.plot(sub["t"], sub["mean_mass"], lw=2.1, color=colors[rid], label=f"{rid} (alpha={alpha:.2f}, M48={m48:.0f})")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Time step t (log scale)")
    ax.set_ylabel("Mean Damaged Sites M(t) (log scale)")
    ax.set_title("C. Dilute (p=0.20) 2D Damage-Cone Mass Scaling M(t) ~ t^alpha")
    ax.grid(True, which="both", alpha=0.22)
    ax.legend(fontsize=7.6, loc="upper left")

    # Panel D: 1-Bit Loschmidt Echo Irreversibility (H_echo & dS_echo) at L=96, T=120
    ax = axes[1, 1]
    w2 = 0.36
    he = [s96[r]["echo_hamming_mean"] for r in order]
    he_lo = [s96[r]["echo_hamming_mean"] - s96[r]["echo_hamming_ci95"][0] for r in order]
    he_hi = [s96[r]["echo_hamming_ci95"][1] - s96[r]["echo_hamming_mean"] for r in order]
    dse = [s96[r]["dS_echo_mean"] for r in order]
    dse_lo = [s96[r]["dS_echo_mean"] - s96[r]["dS_echo_ci95"][0] for r in order]
    dse_hi = [s96[r]["dS_echo_ci95"][1] - s96[r]["dS_echo_mean"] for r in order]

    b1 = ax.bar(x - w2 / 2, he, width=w2, yerr=[he_lo, he_hi], capsize=3, color="#dc2626", edgecolor="#1e293b", lw=0.6, label="Echo Hamming H_echo")
    b2 = ax.bar(x + w2 / 2, dse, width=w2, yerr=[dse_lo, dse_hi], capsize=3, color="#f59e0b", edgecolor="#1e293b", lw=0.6, label="Echo Entropy Gap dS_echo")
    for b, v in zip(b1, he):
        ax.text(b.get_x() + b.get_width() / 2, max(v, 0.0) + 0.015, f"{v:.3f}", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color="#991b1b")
    for b, v in zip(b2, dse):
        ax.text(b.get_x() + b.get_width() / 2, max(v, 0.0) + 0.015, f"{v:.3f}", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color="#b45309")
    ax.set_xticks(x)
    ax.set_xticklabels([short[r] for r in order], fontsize=8.0)
    ax.set_ylim(-0.02, max(max(he), max(dse)) * 1.25 + 0.05)
    ax.set_ylabel("1-Bit Echo Divergence / Entropy Irreversibility")
    rho_s = summary["cross_rule_spearman_m20_vs_echo96"]
    ax.set_title(f"D. 1-Bit Loschmidt Echo (L=96, T=120; exact rewind=0, rho_S={rho_s:.2f})")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=8.0, loc="upper right")

    g = summary["gates"]
    fig.suptitle(
        f"EXP-020 (H067a={'PASS' if g['H067a_pass'] else 'FAIL'}, H067b={'PASS' if g['H067b_pass'] else 'FAIL'}, H067c={'PASS' if g['H067c_pass'] else 'FAIL'}): Reversible Light Cones, Butterfly Velocity & Loschmidt Echo",
        fontsize=11.0,
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp020_time_arrow_butterfly.png")
    plt.close(fig)
    print("Generated EXP-020 figure successfully!")


if __name__ == "__main__":
    main()
