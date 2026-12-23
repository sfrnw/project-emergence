"""Generate Session 13 figure for EXP-001e (H037a/H037b)."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "visualizations" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    data = json.loads((ROOT / "results" / "EXP-001e" / "summary.json").read_text(encoding="utf-8"))
    gates = data["gates"]
    methods = ["bartlett_precision_bonf", "ising_logistic_wald_bonf", "exp001d_mst_legacy"]
    labels = ["Bartlett Precision\n(Bonferroni)", "Ising Logistic Wald\n(Bonferroni AND)", "Legacy MST\n(EXP-001d)"]

    fig, axes = plt.subplots(1, 3, figsize=(15.0, 4.6), dpi=160)
    x = np.arange(len(methods))
    w = 0.25

    # Panel A: Empirical FWER across Global Nulls & Connected Partial Alternatives
    ax = axes[0]
    ax.bar(x - w, [gates[m]["null_iid_fwer"] for m in methods], width=w, label="IID Global Null", color="#2563eb")
    ax.bar(x, [gates[m]["null_ar1_fwer"] for m in methods], width=w, label="AR(1) φ=0.70 Null", color="#ea580c")
    ax.bar(x + w, [gates[m]["connected_strong_fwer"] for m in methods], width=w, label="Connected Strong FWER", color="#7c3aed")
    ax.axhline(0.05, color="#16a34a", linestyle="--", lw=1.2, label="Nominal α=0.05")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("Empirical FWER (Frac. Runs ≥1 FP)")
    ax.set_title("A. Familywise Error Rate Calibration")
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(fontsize=7.5)

    # Panel B: Disconnected Multi-Component Exact Recovery
    ax = axes[1]
    d2 = [gates[m]["disconnected"]["disjoint_2x_grid6x6"]["exact_comp_runs"] / 10.0 for m in methods]
    d4 = [gates[m]["disconnected"]["disjoint_4x_grid4x4"]["exact_comp_runs"] / 10.0 for m in methods]
    ax.bar(x - w / 2, d2, width=w, label="2 × (6×6 Grid)", color="#16a34a")
    ax.bar(x + w / 2, d4, width=w, label="4 × (4×4 Grid)", color="#0284c7")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("Exact Component-Count Recovery Rate")
    ax.set_title("B. Disconnected Component Fidelity")
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(fontsize=8)

    # Panel C: Connected Ising Worst-Cell Edge F1 & Geodesic Spearman
    ax = axes[2]
    ax.bar(x - w / 2, [gates[m]["connected_min_cell_f1"] for m in methods], width=w, label="Min-Cell Edge F1", color="#2563eb")
    ax.bar(x + w / 2, [gates[m]["connected_min_cell_rho"] for m in methods], width=w, label="Min-Cell Geodesic ρ_S", color="#16a34a")
    ax.axhline(0.95, color="#dc2626", linestyle=":", lw=1.2, label="H037b gate (0.95)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylim(0.80, 1.02)
    ax.set_ylabel("Worst-Cell Mean Score (N=64, 100)")
    ax.set_title("C. Connected Ising Recovery (Zero MST)")
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(fontsize=8, loc="lower left")

    fig.suptitle("EXP-001e (H037a/H037b): Abstention-Capable FWER Calibration vs Legacy Forced-MST Stitching", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp001e_calibrated_fwer_recovery.png")
    plt.close(fig)
    print("Generated Session 13 figure successfully!")


if __name__ == "__main__":
    main()
