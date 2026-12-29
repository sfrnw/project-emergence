"""Warm-paper 4-panel editorial figure for EXP-070 (Curvature-Canceling lambda-Scale H-REMD)."""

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
PANEL = "#F3EEE1"
INK = "#1C1A17"
MUTED = "#5A6270"
TEAL = "#1C7C7D"
DEEP_TEAL = "#145963"
SLATE_BLUE = "#1B4D89"
CORAL = "#C83E2B"
OCHRE = "#C98A1E"


def main() -> None:
    res_dir = ROOT / "results" / "EXP-070"
    df = pd.read_csv(res_dir / "runs.csv")
    summary = json.loads((res_dir / "summary.json").read_text(encoding="utf-8"))
    g = summary["gates"]
    ga, gb, gc = g["H099a"], g["H099b"], g["H099c"]
    n_pass = sum(int(bool(x["pass"])) for x in (ga, gb, gc))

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

    fig, axes = plt.subplots(2, 2, figsize=(13.6, 9.0), dpi=160)
    fig.patch.set_facecolor(BG)

    # Panel A: |M|=0 Pumping & Exact Flat 2D Crystal Recovery across N=36, 48, 64
    ax = axes[0, 0]
    cats = [
        ("lam-HREMD\nN=36", "lambda_hremd_local_2d", 36, TEAL),
        ("Single-Rep\nN=36", "single_replica_local_ref", 36, OCHRE),
        ("lam-HREMD\nN=48", "lambda_hremd_local_2d", 48, DEEP_TEAL),
        ("Single-Rep\nN=48", "single_replica_local_ref", 48, "#A67322"),
        ("lam-HREMD\nN=64", "lambda_hremd_local_2d", 64, SLATE_BLUE),
    ]
    x = np.arange(len(cats))
    w = 0.36
    m0_vals, cr_vals, lbls = [], [], []
    for _, arm, n_val, _ in cats:
        sub = df[(df["arm"] == arm) & (df["n"] == n_val)]
        tot = len(sub)
        assert tot > 0
        m0 = int((sub["abs_magnetization"] == 0).sum())
        cr = int(sub["non_thin_flat_2d"].sum())
        m0_vals.append(100.0 * m0 / tot)
        cr_vals.append(100.0 * cr / tot)
        lbls.append((m0, cr, tot))
    ax.bar(x - w / 2, m0_vals, width=w, color="#C8DBD9", edgecolor=INK, linewidth=0.8, label="Exact |M| = 0 (%)")
    ax.bar(x + w / 2, cr_vals, width=w, color=[c for _, _, _, c in cats], edgecolor=INK, linewidth=0.8, label="Flat crystal (systole >= 6)")
    for i, (m0, cr, tot) in enumerate(lbls):
        ax.text(i - w / 2, m0_vals[i] + 2.2, f"{m0}/{tot}", ha="center", va="bottom", fontsize=7.8, color=MUTED, fontweight="bold")
        ax.text(i + w / 2, cr_vals[i] + 2.2, f"{cr}/{tot}", ha="center", va="bottom", fontsize=8.0, color=INK, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels([t for t, _, _, _ in cats], fontsize=8.0)
    ax.set_ylim(0, 112)
    ax.set_ylabel("Fraction of Runs (%)")
    ax.set_title("A. Balanced spins and flat crystals at the end of cooling", fontsize=10.3, fontweight="bold", pad=8)
    ax.legend(loc="upper right", ncol=2, fontsize=7.8, frameon=True, facecolor=BG)
    ax.grid(axis="y", alpha=0.25)

    # Panel B: Lean 4 Universal Energy Gap & Pumping Verification
    ax = axes[0, 1]
    af = df[df["arm"] != "lambda_hremd_spinless_ctrl"]
    for arm, lbl, col, mk in [
        ("lambda_hremd_local_2d", "lam-Scale H-REMD (N=36,48,64)", TEAL, "o"),
        ("single_replica_local_ref", "Single-Replica Ref (N=36,48)", OCHRE, "^"),
    ]:
        sub = af[af["arm"] == arm]
        ax.scatter(
            sub["abs_magnetization"],
            sub["mag_gap_lhs"],
            c=col,
            marker=mk,
            s=64,
            edgecolor=INK,
            linewidth=0.65,
            label=lbl,
            zorder=3,
        )
    m_max = max(2.5, float(af["abs_magnetization"].max()) + 0.5)
    m_line = np.linspace(0.0, m_max, 60)
    ax.plot(m_line, 8.0 * m_line, color=CORAL, linestyle="--", linewidth=2.0, label="Lean 4 Gap: H_ws - N f(4) >= 2*Delta*|M|")
    ax.fill_between(m_line, 0.0, 8.0 * m_line, color=CORAL, alpha=0.10, label="Below the theoretical bound")
    ax.set_xlabel("Spin imbalance |M|")
    ax.set_ylabel("Wedge+Spin Energy Excess H_ws - N f(4)")
    ax.set_title("B. Energy above the theoretical minimum in 36 runs with spins", fontsize=10.3, fontweight="bold", pad=8)
    ax.legend(loc="best", fontsize=7.8, frameon=True, facecolor=BG)
    ax.grid(alpha=0.25)

    # Panel C: Curvature-Canceling lambda-Scale H-REMD Replica Swap Profiles
    ax = axes[1, 0]
    for lbl, sw, col, mk in [
        ("N=36 (K=7, 10 runs)", ga["mean_swap_rates_n36"], TEAL, "o"),
        ("N=48 (K=8, 6 runs)", ga["mean_swap_rates_n48"], DEEP_TEAL, "s"),
        ("N=64 (K=9, 4 runs)", ga["mean_swap_rates_n64"], SLATE_BLUE, "^"),
    ]:
        px = np.arange(len(sw))
        ax.plot(px, [100.0 * v for v in sw], marker=mk, linewidth=2.0, markersize=6.5, color=col, label=lbl)
    ax.axhline(10.0, color=CORAL, linestyle=":", linewidth=1.4, label="10% floor for N=36 and 48")
    max_pairs = max(len(ga["mean_swap_rates_n36"]), len(ga["mean_swap_rates_n48"]), len(ga["mean_swap_rates_n64"]))
    ax.set_xticks(np.arange(max_pairs))
    ax.set_xticklabels([f"{i}-{i+1}" for i in range(max_pairs)], fontsize=8.4)
    ax.set_ylim(0, 39)
    ax.set_xlabel("Pair of copies   ·   strongest coupling on the left")
    ax.set_ylabel("Mean Swap Acceptance Rate (%)")
    ax.set_title("C. How often did neighboring copies trade graphs?", fontsize=10.3, fontweight="bold", pad=8)
    ax.legend(loc="upper right", ncol=2, fontsize=7.8, frameon=True, facecolor=BG)
    ax.grid(alpha=0.25)

    # Panel D: Pre-Registered Scorecard
    ax = axes[1, 1]
    ax.axis("off")
    rows = [
        ("Spin balance in 16 paired runs", f"{gb['hremd_m0_of_16']} vs {gb['sref_m0_of_16']}"),
        ("Exchange wins / losses / ties", f"{gb['m0_wins']} / {gb['m0_losses']} / {16-gb['m0_wins']-gb['m0_losses']}"),
        ("One-sided paired sign test", f"p = {gb['m0_sign_p']:.4f}"),
        ("Flat crystals in the same pairs", f"{gb['hremd_pooled_cryst']} vs {gb['sref_pooled_cryst']}"),
        ("Bipartite graphs without spins", f"{gc['ctrl_bipartite_of_10']} of 10"),
        ("Lower curvature with spins", f"{gc['paired10_rms_wins']} of 10"),
        ("Connected final graphs", f"{int((df.n_components == 1).sum())} of 46"),
    ]
    ax.set_title("D. Exchange versus single-copy cooling and spinless controls", fontsize=10.3, fontweight="bold", pad=8)
    for i, (name, value) in enumerate(rows):
        y = 0.91 - 0.12*i
        ax.text(.03, y, name, transform=ax.transAxes, fontsize=10, va="center")
        ax.text(.97, y, value, transform=ax.transAxes, fontsize=10, va="center", ha="right", color=SLATE_BLUE, fontweight="bold")
        ax.plot([.03,.97], [y-.06]*2, transform=ax.transAxes, color="#CFC7B8", linewidth=.7)
    ax.text(.03, .04, "Paired runs share their initial graph. Identical outcomes overlap in B.", transform=ax.transAxes, fontsize=8.5, color=MUTED)
    fig.suptitle(
        f"Balanced spins do not guarantee a flat surface   ·   {n_pass} of 3 pre-registered tests passed",
        fontsize=15, fontweight="bold", family="serif", y=0.98, color=INK,
    )
    fig.tight_layout(rect=[0.0, 0.0, 1.0, 0.955])
    out_png = ROOT / "assets" / "exp070-lambda-hremd-space.png"
    fig.savefig(out_png, dpi=160, facecolor=BG)
    plt.close(fig)
    print(f"Saved {out_png} ({out_png.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
