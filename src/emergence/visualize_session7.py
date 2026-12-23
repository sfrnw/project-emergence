"""Generate Session 7 scientific figures (PNG + interactive Plotly HTML) for EXP-007e, EXP-008f, EXP-009c."""

from __future__ import annotations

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

plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.alpha": 0.25, "figure.dpi": 160})


def plot_exp008f() -> None:
    df = pd.read_csv(ROOT / "results" / "EXP-008f" / "summary_table.csv")
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
    styles = {
        "fixed_2d_torus_ref": ("#2ca02c", "--s", "2D Torus Reference (alpha=0.500)"),
        "birkhoff_box_cap_mi": ("#1f77b4", "-o", "Scale-Inv Box-Birkhoff MI (alpha_diam=0.506, ASPL=0.434!)"),
        "random_4reg_ctrl": ("#ff7f0e", ":^", "Random 4-Regular Expander (alpha=0.224)"),
        "plaquette_4cycle_mild": ("#9467bd", "-.v", "Plaquette 4-Cycle Mild (fragments at N>=64)"),
        "plaquette_4cycle_strong": ("#d62728", "-.x", "Plaquette 4-Cycle Strong (K_4,4 cubes!)"),
    }
    for mode, (col, fmt, lbl) in styles.items():
        sub = df[df["mode"] == mode].sort_values("N")
        axes[0].plot(sub["N"], sub["lcc_diameter_active"], fmt, color=col, lw=2.3, label=lbl)
        axes[1].plot(sub["N"], sub["lcc_aspl_active"], fmt, color=col, lw=2.3, label=lbl)

    axes[0].set_xscale("log")
    axes[0].set_yscale("log")
    axes[0].set_xticks([36, 64, 100])
    axes[0].get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    axes[0].set_xlabel("System Size N (log scale)")
    axes[0].set_ylabel("Active Backbone Diameter (log scale)")
    axes[0].set_title("EXP-008f: Scale-Invariant Box-Birkhoff MI Tracks 2D Torus Diameter vs Plaquette Failure")
    axes[0].legend(fontsize=7.6)

    axes[1].set_xscale("log")
    axes[1].set_yscale("log")
    axes[1].set_xticks([36, 64, 100])
    axes[1].get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    axes[1].set_xlabel("System Size N (log scale)")
    axes[1].set_ylabel("Average Shortest Path Length ASPL (log scale)")
    axes[1].set_title("EXP-008f: ASPL Scaling (Box-Birkhoff MI alpha=0.434 vs Torus 0.482 vs Expander 0.288)")
    axes[1].legend(fontsize=7.6)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp008f_plaquette_vs_scaleinv_birkhoff.png", dpi=180)
    plt.close(fig)

    pfig = make_subplots(rows=1, cols=2, subplot_titles=("Diameter Scaling vs N", "ASPL Scaling vs N"))
    for mode, (col, _, lbl) in styles.items():
        sub = df[df["mode"] == mode].sort_values("N")
        pfig.add_trace(go.Scatter(x=sub["N"], y=sub["lcc_diameter_active"], mode="lines+markers", name=lbl, line=dict(color=col, width=2.5)), row=1, col=1)
        pfig.add_trace(go.Scatter(x=sub["N"], y=sub["lcc_aspl_active"], mode="lines+markers", name=lbl, line=dict(color=col, width=2.5), showlegend=False), row=1, col=2)
    pfig.update_layout(height=470, width=1080, title_text="EXP-008f: Scale-Invariant Box-Birkhoff MI vs 4-Cycle Plaquette Plasticity")
    pfig.write_html(INT_DIR / "exp008f_scaleinv_birkhoff.html")


def plot_exp009c() -> None:
    df = pd.read_csv(ROOT / "results" / "EXP-009c" / "kesten_stigum_bp.csv")
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
    # Left: matched beta = 0.78 across depth h = 2..6 (p=3 above KS vs p=2 below KS vs 1-leaf pairwise!)
    sub78 = df[np.isclose(df["beta"], 0.78)]
    for p, col, lbl in [(3, "#2ca02c", "p=3 Tree BP (beta=0.78 > KS=0.659 -> Plateau!)"), (2, "#1f77b4", "p=2 Tree BP (beta=0.78 < KS=0.881 -> Decays!)")]:
        sp = sub78[sub78["p"] == p].sort_values("depth")
        axes[0].plot(sp["depth"], sp["bp_root_mi_bits"], "-o", color=col, lw=2.5, label=lbl)
    sp1 = sub78[sub78["p"] == 3].sort_values("depth")
    axes[0].plot(sp1["depth"], sp1["single_leaf_mi_bits"], "--s", color="#d62728", lw=2.0, label="Single-Leaf Pairwise MI Bound (0.004 bits at h=6)")
    axes[0].set_xlabel("Tree Depth h")
    axes[0].set_ylabel("Root-Boundary Mutual Information I(root; leaves) [bits]")
    axes[0].set_title("EXP-009c (H029): Exact Kesten-Stigum Separation at Matched beta = 0.78")
    axes[0].legend(fontsize=7.8)

    # Right: h = 6 root MI vs beta for p=2 vs p=3
    sub6 = df[df["depth"] == 6]
    for p, col, bc in [(2, "#1f77b4", 0.8814), (3, "#2ca02c", 0.6585)]:
        sp = sub6[sub6["p"] == p].sort_values("beta")
        axes[1].plot(sp["beta"], sp["bp_root_mi_bits"], "-o", color=col, lw=2.5, label=f"p={p} Exact BP (h=6, beta_KS={bc:.3f})")
        axes[1].axvline(bc, color=col, ls=":", lw=1.4)
    axes[1].set_xlabel("Ising Coupling beta")
    axes[1].set_ylabel("Global BP Root Mutual Information at h=6 [bits]")
    axes[1].set_title("EXP-009c: True Asymptotic Kesten-Stigum Curves (p=2 vs p=3)")
    axes[1].legend(fontsize=8.2)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp009c_true_kesten_stigum_bp.png", dpi=180)
    plt.close(fig)

    pfig = make_subplots(rows=1, cols=2, subplot_titles=("Matched beta=0.78: I_BP(h=2..6) vs 1-Leaf", "h=6 Global BP Root MI vs beta"))
    for p, col in [(3, "#2ca02c"), (2, "#1f77b4")]:
        sp = sub78[sub78["p"] == p].sort_values("depth")
        pfig.add_trace(go.Scatter(x=sp["depth"], y=sp["bp_root_mi_bits"], mode="lines+markers", name=f"p={p} BP (b=0.78)", line=dict(color=col, width=2.5)), row=1, col=1)
        sp6 = sub6[sub6["p"] == p].sort_values("beta")
        pfig.add_trace(go.Scatter(x=sp6["beta"], y=sp6["bp_root_mi_bits"], mode="lines+markers", name=f"p={p} h=6", line=dict(color=col, width=2.5)), row=1, col=2)
    pfig.add_trace(go.Scatter(x=sp1["depth"], y=sp1["single_leaf_mi_bits"], mode="lines+markers", name="1-Leaf Pairwise", line=dict(color="#d62728", dash="dash")), row=1, col=1)
    pfig.update_layout(height=470, width=1080, title_text="EXP-009c (RQ07): Exact Global Tree BP Kesten-Stigum Phase Transition")
    pfig.write_html(INT_DIR / "exp009c_kesten_stigum_bp.html")


def plot_exp007e() -> None:
    df = pd.read_csv(ROOT / "results" / "EXP-007e" / "summary_table.csv")
    drop = df[df["regime"] == "vacuum_droplet"].set_index("rule")
    soup = df[df["regime"] == "uniform_soup_d12"].set_index("rule")

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))
    g_rules = ["margolus_critters", "conway_life", "highlife"]
    x = np.arange(len(g_rules))
    w = 0.35
    axes[0].bar(x - w / 2, [drop.loc[r, "near_field_r3_glider_surv"] for r in g_rules], width=w, color="#2ca02c", label="Near-Field (r=3) Glider Survival")
    axes[0].bar(x + w / 2, [drop.loc[r, "near_field_r3_null"] for r in g_rules], width=w, color="#7f7f7f", label="Empty-Point IoU Null (Exact 0.000!)")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(g_rules)
    axes[0].set_ylim(0.0, 1.12)
    axes[0].set_ylabel("Strict IoU >= 0.50 Survival")
    axes[0].set_title("EXP-007e (H030): Near-Field (r=3) Mobile Glider Stability vs 0.000 Null")
    axes[0].legend()

    s_rules = ["conway_life", "highlife", "margolus_critters", "random_bs_null"]
    xs = np.arange(len(s_rules))
    axes[1].bar(xs - w / 2, [soup.loc[r, "internal_1bit_static_surv"] for r in s_rules], width=w, color="#1f77b4", label="Internal 1-Bit Static Survival (fg<=0.25)")
    axes[1].bar(xs + w / 2, [soup.loc[r, "internal_1bit_null"] for r in s_rules], width=w, color="#7f7f7f", label="Empty-Point IoU Null (Exact 0.000!)")
    axes[1].set_xticks(xs)
    axes[1].set_xticklabels(s_rules, rotation=14, ha="right")
    axes[1].set_ylim(0.0, 0.65)
    axes[1].set_ylabel("Strict IoU >= 0.50 Survival")
    axes[1].set_title("EXP-007e: Explicit B/S Replay Static Survival vs Exact 0.000 Null")
    axes[1].legend()

    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp007e_objects_settled_survival.png", dpi=180)
    plt.close(fig)


def main() -> None:
    plot_exp008f()
    plot_exp009c()
    plot_exp007e()
    print("Session 7 visualizations generated (3 PNG + 2 interactive Plotly HTML)!", flush=True)


if __name__ == "__main__":
    main()
