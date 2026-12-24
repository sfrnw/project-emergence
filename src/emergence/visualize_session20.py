"""Generate Session 20 figure for EXP-006d (H044a / H044b)."""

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
    res_dir = ROOT / "results" / "EXP-006d"
    summary = json.loads((res_dir / "summary.json").read_text(encoding="utf-8"))
    df_sum = pd.read_csv(res_dir / "summary_table.csv")
    fss = summary["fss_fits"]

    fig, axes = plt.subplots(1, 3, figsize=(16.0, 5.0), dpi=160)
    styles = {
        "ising_2d_wolff": ("2D Wolff Ising (beta_c)", "#2563eb", "o", "-"),
        "ising_2d_glauber": ("2D Glauber Ising (beta_c)", "#0891b2", "s", "--"),
        "majority_2d_noisy": ("2D Noisy Majority CA (q_c=0.075)", "#16a34a", "^", "-."),
        "ising_meanfield_cw": ("Mean-Field Curie-Weiss (beta_c=1)", "#f59e0b", "D", ":"),
        "ising_2d_disordered": ("2D Ising Disordered (beta=0.30)", "#dc2626", "x", ":"),
    }
    sizes = [16, 24, 32, 40]

    # Panel A: Binder Cumulant U4(L) Across All 5 Substrates
    ax = axes[0]
    for sname, (lbl, col, mk, ls) in styles.items():
        sub = df_sum[df_sum["substrate"] == sname].sort_values("L")
        ax.errorbar(
            sub["L"], sub["binder_u4_mean"], yerr=sub["binder_u4_sd"] / np.sqrt(8.0),
            color=col, marker=mk, ls=ls, lw=1.8, markersize=5.5, capsize=3, label=lbl,
        )
    ax.axhline(summary["exact_theory"]["2d_ising_binder_u4"], color="#1e3a8a", ls="--", lw=0.9, alpha=0.7, label="Exact 2D Ising U4 (0.6107)")
    ax.axhline(summary["exact_theory"]["meanfield_cw_binder_u4"], color="#b45309", ls="--", lw=0.9, alpha=0.7, label="Exact Mean-Field U4 (0.2705)")
    ax.set_xlabel("Linear Scale L = sqrt(N)")
    ax.set_ylabel("Binder Cumulant U4(L)")
    ax.set_title("A. Universal Binder Cumulant Separation")
    ax.set_xticks(sizes)
    ax.set_ylim(-0.08, 0.72)
    ax.grid(alpha=0.25)
    ax.legend(fontsize=6.8, loc="center right")

    # Panel B: Log-Log Primary Susceptibility Scaling chi_full(L) = L^2 <m^2>
    ax = axes[1]
    for sname, (lbl, col, mk, ls) in styles.items():
        sub = df_sum[df_sum["substrate"] == sname].sort_values("L")
        gn = fss[sname]["gamma_over_nu_full"]
        ax.errorbar(
            sub["L"], sub["chi_full_mean"], yerr=sub["chi_full_sd"] / np.sqrt(8.0),
            color=col, marker=mk, ls=ls, lw=1.8, markersize=5.5, capsize=3,
            label=f"{lbl.split(' (')[0]} (g/nu={gn:.3f})",
        )
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks(sizes)
    ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax.set_xlabel("Linear Scale L = sqrt(N)")
    ax.set_ylabel("Primary Susceptibility chi_full = L^2 <m^2>")
    ax.set_title("B. Finite-Size Scaling: 2D Ising (1.75) vs MF (1.00)")
    ax.grid(True, which="both", alpha=0.22)
    ax.legend(fontsize=7.0, loc="upper left")

    # Panel C: Bootstrap 95% CIs on gamma/nu_full & Minimum Sokal T_eff
    ax = axes[2]
    order = ["ising_2d_wolff", "ising_2d_glauber", "majority_2d_noisy", "ising_meanfield_cw", "ising_2d_disordered"]
    short = ["2D Wolff\nIsing", "2D Glauber\nIsing", "2D Noisy\nMajority", "Mean-Field\nCurie-Weiss", "2D Ising\nDisordered"]
    y_pos = np.arange(len(order))
    for i, sname in enumerate(order):
        gn = fss[sname]["gamma_over_nu_full"]
        lo, hi = fss[sname]["gamma_over_nu_full_ci95"]
        col = styles[sname][1]
        ax.errorbar(gn, i, xerr=[[gn - lo], [hi - gn]], fmt="o", color=col, ecolor=col, elinewidth=2.2, capsize=4, markersize=6.5)
        ax.text(hi + 0.04, i, f"{gn:.3f} (min Teff={fss[sname]['min_T_eff']:.0f})", va="center", fontsize=7.5, fontweight="bold")
    ax.axvline(1.75, color="#1e3a8a", ls="--", lw=1.0, label="Exact 2D Ising (7/4 = 1.75)")
    ax.axvline(1.00, color="#b45309", ls="--", lw=1.0, label="Exact Mean-Field (1.00)")
    ax.axvspan(1.65, 1.85, color="#dbeafe", alpha=0.45, label="Pre-reg 2D Ising window")
    ax.set_yticks(y_pos)
    ax.set_yticklabels(short, fontsize=8.0)
    ax.set_xlim(-0.20, 2.78)
    ax.set_xlabel("Susceptibility Scaling Exponent gamma/nu (95% Bootstrap CI)")
    ax.set_title("C. Bootstrap CIs & 100% T_eff >= 80 Certification")
    ax.grid(axis="x", alpha=0.25)
    ax.legend(fontsize=6.8, loc="center left")

    fig.suptitle(
        f"EXP-006d (H044a={'PASS' if summary['gates']['H044a_pass'] else 'FAIL'}, H044b={'PASS' if summary['gates']['H044b_pass'] else 'FAIL'}): Cross-Substrate 2D Ising Universality Collapse & Mean-Field Separation",
        fontsize=10.5,
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp006d_universality_fss.png")
    plt.close(fig)
    print("Generated Session 20 figure successfully!")


if __name__ == "__main__":
    main()
