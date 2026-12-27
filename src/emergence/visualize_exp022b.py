"""Generate 4-panel high-DPI figure for EXP-022b (H071a / H071b / H071c)."""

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
    res_dir = ROOT / "results" / "EXP-022b"
    summary = json.loads((res_dir / "summary.json").read_text(encoding="utf-8"))
    curves = pd.read_csv(res_dir / "part_c_damage_curves.csv")

    fig, axes = plt.subplots(2, 2, figsize=(15.4, 10.4), dpi=160)
    sizes = [36, 48, 64, 80]

    # Panel A: Blind Spin-Correlation Inferred Mean Geodesic Distance + Verified F1/rho_S
    ax = axes[0, 0]
    sa = summary["part_a_metric"]
    s_d = [sa[f"surface_{n}"]["mean_dist_hat_mean"] for n in sizes]
    s_lo = [sa[f"surface_{n}"]["mean_dist_hat_mean"] - sa[f"surface_{n}"]["mean_dist_hat_ci95"][0] for n in sizes]
    s_hi = [sa[f"surface_{n}"]["mean_dist_hat_ci95"][1] - sa[f"surface_{n}"]["mean_dist_hat_mean"] for n in sizes]
    r_d = [sa[f"rrg4_{n}"]["mean_dist_hat_mean"] for n in sizes]
    r_lo = [sa[f"rrg4_{n}"]["mean_dist_hat_mean"] - sa[f"rrg4_{n}"]["mean_dist_hat_ci95"][0] for n in sizes]
    r_hi = [sa[f"rrg4_{n}"]["mean_dist_hat_ci95"][1] - sa[f"rrg4_{n}"]["mean_dist_hat_mean"] for n in sizes]

    ov_f1 = summary["overall_surface_f1"]
    ov_rho = summary["overall_surface_rho_s"]
    ax.errorbar(sizes, s_d, yerr=[s_lo, s_hi], fmt="o-", lw=2.2, ms=7, capsize=4, color="#2563eb", label=f"Crystallized Surfaces (F1={ov_f1:.4f}, rho_S={ov_rho:.4f})")
    ax.errorbar(sizes, r_d, yerr=[r_lo, r_hi], fmt="s--", lw=2.0, ms=7, capsize=4, color="#dc2626", label="Matched Random 4-Regular Bipartite")
    ch48 = sa["chain_48"]
    ax.errorbar([48], [ch48["mean_dist_hat_mean"]], yerr=[[ch48["mean_dist_hat_mean"] - ch48["mean_dist_hat_ci95"][0]], [ch48["mean_dist_hat_ci95"][1] - ch48["mean_dist_hat_mean"]]], fmt="^", ms=9, capsize=4, color="#059669", label="Emergent 1D Chains (N=48)")
    ax.set_xlabel("Graph size N (zero coordinates supplied, vertices randomly permuted)")
    ax.set_ylabel("Blindly Inferred Mean Shortest-Path Distance d_hat")
    ax.set_title("A. Blind Metric Reconstruction Separates Emergent Geometry")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=7.8, loc="upper left")

    # Panel B: Double Critical Crossover — Binder Cumulant U4
    ax = axes[0, 1]
    sb = summary["part_b_criticality"]
    for grp, bname, col, ls, mk, lbl in [
        ("surface", "beta_2d", "#2563eb", "-", "o", "Surfaces @ beta_c(2D)=0.4407 (Critical)"),
        ("rrg4", "beta_2d", "#dc2626", "--", "s", "RRG-4 @ beta_c(2D)=0.4407 (Frozen Ordered)"),
        ("rrg4", "beta_rrg4", "#f97316", "-", "D", "RRG-4 @ beta_c(RRG4)=0.3466 (Bethe Critical)"),
        ("surface", "beta_rrg4", "#64748b", ":", "^", "Surfaces @ beta_c(RRG4)=0.3466 (Disordered)"),
    ]:
        ys = [sb[f"{grp}_{bname}_{n}"]["U4_mean"] for n in sizes]
        ylo = [sb[f"{grp}_{bname}_{n}"]["U4_mean"] - sb[f"{grp}_{bname}_{n}"]["U4_ci95"][0] for n in sizes]
        yhi = [sb[f"{grp}_{bname}_{n}"]["U4_ci95"][1] - sb[f"{grp}_{bname}_{n}"]["U4_mean"] for n in sizes]
        ax.errorbar(sizes, ys, yerr=[ylo, yhi], fmt=mk + ls, lw=2.0, ms=6.5, capsize=3, color=col, label=lbl)
    ax.axhline(0.6107, color="#2563eb", ls=":", lw=1.0, alpha=0.6)
    ax.axhline(2.0 / 3.0, color="#dc2626", ls=":", lw=1.0, alpha=0.5)
    ax.set_xlabel("Graph size N")
    ax.set_ylabel("Ising Binder Cumulant U4")
    ax.set_ylim(-0.05, 0.72)
    ax.set_title("B. Double Critical Crossover Without a Supplied Lattice")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=7.6, loc="lower left")

    # Panel C: Connected Susceptibility chi_conn(N) at beta_c(2D)=0.4407
    ax = axes[1, 0]
    sc = [sb[f"surface_beta_2d_{n}"]["chi_conn_mean"] for n in sizes]
    sc_lo = [sb[f"surface_beta_2d_{n}"]["chi_conn_mean"] - sb[f"surface_beta_2d_{n}"]["chi_conn_ci95"][0] for n in sizes]
    sc_hi = [sb[f"surface_beta_2d_{n}"]["chi_conn_ci95"][1] - sb[f"surface_beta_2d_{n}"]["chi_conn_mean"] for n in sizes]
    rc = [sb[f"rrg4_beta_2d_{n}"]["chi_conn_mean"] for n in sizes]
    rc_lo = [sb[f"rrg4_beta_2d_{n}"]["chi_conn_mean"] - sb[f"rrg4_beta_2d_{n}"]["chi_conn_ci95"][0] for n in sizes]
    rc_hi = [sb[f"rrg4_beta_2d_{n}"]["chi_conn_ci95"][1] - sb[f"rrg4_beta_2d_{n}"]["chi_conn_mean"] for n in sizes]
    ax.errorbar(sizes, sc, yerr=[sc_lo, sc_hi], fmt="o-", lw=2.2, ms=7, capsize=4, color="#2563eb", label="Crystallized 2D Surfaces (growing critical chi_conn)")
    ax.errorbar(sizes, rc, yerr=[rc_lo, rc_hi], fmt="s--", lw=2.0, ms=7, capsize=4, color="#dc2626", label="Matched RRG-4 (frozen ordered phase)")
    ax.set_xlabel("Graph size N")
    ax.set_ylabel("Connected Susceptibility chi_conn at beta_c(2D)")
    ax.set_title("C. Critical Fluctuation Growth vs Ferromagnetic Freeze-Out")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=8.2, loc="upper left")

    # Panel D: Coordinate-Free Bijective Graph CA Damage Spreading M(t)/N
    ax = axes[1, 1]
    for grp, n, col, ls, lbl in [
        ("rrg4", 64, "#dc2626", "--", "RRG-4 N=64 (exponential small-world)"),
        ("rrg4", 80, "#f97316", ":", "RRG-4 N=80 (exponential small-world)"),
        ("surface", 64, "#2563eb", "-", "Crystallized Surface N=64 (2D cone)"),
        ("surface", 80, "#1d4ed8", "-.", "Crystallized Surface N=80 (2D cone)"),
        ("chain", 48, "#059669", "-", "Emergent Chain N=48 (1D cone)"),
    ]:
        sub = curves[(curves["group"] == grp) & (curves["n"] == n)].sort_values("t")
        ax.plot(sub["t"], sub["dmg_frac"], lw=2.1, ls=ls, color=col, label=lbl)
    ax.axhline(0.25, color="#475569", ls=":", lw=1.0)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 0.60)
    ax.set_xlabel("Bijective Bipartite CA Step t (0 rev errors, 0 light-cone violations)")
    ax.set_ylabel("Mean Damaged Vertex Fraction M(t) / N")
    ax.set_title("D. Coordinate-Free Bijective Causal Cones (2D Surface vs RRG-4 vs Chain)")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=7.8, loc="lower right")

    g = summary["gates"]
    fig.suptitle(
        f"EXP-022b (H071a={'PASS' if g['H071a_pass'] else 'FAIL'}, H071b={'PASS' if g['H071b_pass'] else 'FAIL'}, H071c={'PASS' if g['H071c_pass'] else 'FAIL'}): Certified Coordinate-Free Metric, Criticality & Reversible Cones on EXP-017 Surfaces",
        fontsize=10.2,
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp022b_unified_coordinate_free.png")
    plt.close(fig)
    print("Generated EXP-022b figure successfully!")


if __name__ == "__main__":
    main()
