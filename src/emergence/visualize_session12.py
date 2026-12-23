"""Generate Session 12 summary figure for EXP-008j (H036a/H036b)."""

from __future__ import annotations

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
    df = pd.read_csv(ROOT / "results" / "EXP-008j" / "decisions.csv")
    agg = df.groupby(["mode", "N"]).mean(numeric_only=True).reset_index()
    Ns = [36, 64, 100]
    c = agg[agg["mode"] == "const_fiedler_mi"].set_index("N").reindex(Ns)
    b = agg[agg["mode"] == "birkhoff_box_cap_mi_ep120"].set_index("N").reindex(Ns)

    fig, axes = plt.subplots(1, 3, figsize=(15.0, 4.6), dpi=160)
    x = np.arange(len(Ns))
    w = 0.25

    # Panel A: 5-Checkpoint Persistent Edge Count vs Nulls (const_fiedler_mi)
    ax = axes[0]
    ax.bar(x - w, c["n_edges_cap"], width=w, label="Const Fiedler |E_cap|", color="#2563eb")
    ax.bar(x, b["n_edges_cap"], width=w, label="Baseline Box-MI |E_cap|", color="#64748b")
    ax.bar(x + w, c["null_er_cap_edges_mean"], width=w, label="ER 5-Snap Null", color="#dc2626")
    ax.set_xticks(x)
    ax.set_xticklabels([f"N={n}" for n in Ns])
    ax.set_ylabel("Mean 5-Epoch Persistent Edges")
    ax.set_title("A. Persistent Core Size (ep 80..120)")
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(fontsize=8)

    # Panel B: Single-Snapshot LCC (ep=120) vs 5-Epoch Intersection LCC (G_cap)
    ax = axes[1]
    ax.plot(Ns, c["lcc_120"], "o-", lw=2.2, color="#16a34a", label="Const Fiedler LCC (ep=120)")
    ax.plot(Ns, c["lcc_cap"], "s--", lw=2.2, color="#2563eb", label="Const Fiedler LCC (5-ep ∩)")
    ax.plot(Ns, b["lcc_cap"], "^:", lw=2.0, color="#64748b", label="Baseline Box-MI LCC (5-ep ∩)")
    ax.axhline(0.90, color="#dc2626", linestyle=":", lw=1.2, label="H036b gate (0.90)")
    ax.set_xticks(Ns)
    ax.set_ylim(-0.04, 1.08)
    ax.set_xlabel("System Size N")
    ax.set_ylabel("Largest Connected Component Fraction")
    ax.set_title("B. Snapshot vs Continuous Connectivity")
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=7.8, loc="lower left")

    # Panel C: Held-out Next-Step CE Gain — Persistent Core vs Transient Links (const_fiedler_mi)
    ax = axes[2]
    ax.bar(x - w / 2, c["ce_gain_pers"], width=w, label="Persistent Core E_cap", color="#2563eb")
    ax.bar(x + w / 2, c["ce_gain_trans"], width=w, label="Transient Links E_120 \\ E_cap", color="#ea580c")
    ax.axhline(0.010, color="#16a34a", linestyle=":", lw=1.2, label="H036a gate (0.010 bits)")
    ax.set_xticks(x)
    ax.set_xticklabels([f"N={n}" for n in Ns])
    ax.set_ylabel("Held-Out Conditional CE Gain (bits)")
    ax.set_title("C. Predictive Dominance (Const Fiedler)")
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(fontsize=8)

    fig.suptitle("EXP-008j (H036a/H036b): 5-Checkpoint Edge Persistence & Core-vs-Transient Prediction", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp008j_persistence_vs_transient.png")
    plt.close(fig)
    print("Generated Session 12 figure successfully!")


if __name__ == "__main__":
    main()
