"""Generate Session 6 scientific figures (PNG + interactive Plotly HTML) for EXP-007d, EXP-008e, EXP-009b."""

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


def plot_exp009b() -> None:
    df = pd.read_csv(ROOT / "results" / "EXP-009b" / "summary_table.csv")
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
    styles = {
        "padic_tree_p2_h5": ("#1f77b4", "-o", "p-Adic Tree p=2, h=5 (beta_KS=0.881)"),
        "padic_tree_p3_h3": ("#2ca02c", "-s", "p-Adic Tree p=3, h=3 (beta_KS=0.659)"),
        "ctrl_1d_ring_32": ("#d62728", "--^", "Euclidean 1D Ring Control"),
        "ctrl_2d_grid_boundary_32": ("#ff7f0e", ":D", "Euclidean 2D Grid Boundary Control"),
    }
    for sys_name, (col, fmt, lbl) in styles.items():
        sub = df[df["system"] == sys_name].sort_values("beta")
        axes[0].plot(sub["beta"], sub["ultra_frac_10pct"], fmt, color=col, lw=2.3, label=lbl)
        axes[1].plot(sub["beta"], sub["delta_mean_rel"], fmt, color=col, lw=2.3, label=lbl)

    axes[0].axvline(0.6585, color="#2ca02c", ls=":", lw=1.3, alpha=0.8)
    axes[0].axvline(0.8814, color="#1f77b4", ls=":", lw=1.3, alpha=0.8)
    axes[1].axvline(0.6585, color="#2ca02c", ls=":", lw=1.3, alpha=0.8)
    axes[1].axvline(0.8814, color="#1f77b4", ls=":", lw=1.3, alpha=0.8)
    axes[0].set_xlabel("Ising Coupling beta")
    axes[0].set_ylabel("Boundary Ultrametricity Fraction (-log|rho|, 10% tol)")
    axes[0].set_title("EXP-009b (H025): Kesten-Stigum Phase Transition of p-Adic Ultrametricity")
    axes[0].legend(fontsize=7.8)

    axes[1].set_xlabel("Ising Coupling beta")
    axes[1].set_ylabel("Gromov delta-Hyperbolicity (2*delta_mean / diam)")
    axes[1].set_title("EXP-009b: Hyperbolic Separation Above beta_c^KS vs Euclidean Rings")
    axes[1].legend(fontsize=7.8)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp009b_kesten_stigum_padic_transition.png", dpi=180)
    plt.close(fig)

    pfig = make_subplots(rows=1, cols=2, subplot_titles=("Ultrametricity vs beta (-log|rho|)", "Gromov delta_rel vs beta"))
    for sys_name, (col, _, lbl) in styles.items():
        sub = df[df["system"] == sys_name].sort_values("beta")
        pfig.add_trace(go.Scatter(x=sub["beta"], y=sub["ultra_frac_10pct"], mode="lines+markers", name=lbl, line=dict(color=col, width=2.5)), row=1, col=1)
        pfig.add_trace(go.Scatter(x=sub["beta"], y=sub["delta_mean_rel"], mode="lines+markers", name=lbl, line=dict(color=col, width=2.5), showlegend=False), row=1, col=2)
    pfig.update_layout(height=470, width=1080, title_text="EXP-009b (RQ07): Kesten-Stigum Phase Transition of p-Adic Boundary Geometry")
    pfig.write_html(INT_DIR / "exp009b_kesten_stigum_padic.html")


def plot_exp008e() -> None:
    df = pd.read_csv(ROOT / "results" / "EXP-008e" / "summary_table.csv")
    order = [
        "birkhoff_box_cap_mi", "birkhoff_box_cap_pcorr", "birkhoff_box_cap_pcorr_inhib",
        "renyi2_homeo_pcorr", "fixed_2d_torus_ref", "random_4reg_ctrl", "fixed_uniform_ctrl",
    ]
    df = df.set_index("mode").loc[order].reset_index()

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
    cols = ["#2ca02c", "#1f77b4", "#17becf", "#d62728", "#9467bd", "#ff7f0e", "#7f7f7f"]
    axes[0].barh(df["mode"], df["lcc_diameter_active"], color=cols)
    axes[0].axvline(6.0, color="black", ls="--", lw=1.2, label="2D Torus Diameter (6.0)")
    axes[0].axvline(4.73, color="#ff7f0e", ls=":", lw=1.3, label="Random 4-Regular Expander (4.73)")
    axes[0].set_xlabel("Active Backbone Diameter (all Birkhoff rules lcc >= 0.969!)")
    axes[0].set_title("EXP-008e (H026): Box-Capped Birkhoff Breaks Dimerization -> Extended vs Expander")
    axes[0].legend(fontsize=8.0)

    axes[1].barh(df["mode"], df["oos_ce_gain_bits"], color=cols)
    axes[1].axvline(0.0151, color="#9467bd", ls="--", lw=1.2, label="2D Torus Reference (+0.0151 bits)")
    axes[1].set_xlabel("Out-of-Sample Cross-Entropy Gain (bits/step, n_te=3000)")
    axes[1].set_title("EXP-008e: birkhoff_box_cap_mi (+0.0222 bits, 12/15 Pass!)")
    axes[1].legend(fontsize=8.0)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp008e_birkhoff_box_locality_breakthrough.png", dpi=180)
    plt.close(fig)

    pfig = make_subplots(rows=1, cols=2, subplot_titles=("Active Backbone Diameter", "Out-of-Sample Cross-Entropy Gain (bits/step)"))
    pfig.add_trace(go.Bar(y=df["mode"], x=df["lcc_diameter_active"], orientation="h", marker_color=cols, showlegend=False), row=1, col=1)
    pfig.add_trace(go.Bar(y=df["mode"], x=df["oos_ce_gain_bits"], orientation="h", marker_color=cols, showlegend=False), row=1, col=2)
    pfig.update_layout(height=470, width=1080, title_text="EXP-008e (H026): Box-Constrained Birkhoff Plasticity Breakthrough")
    pfig.write_html(INT_DIR / "exp008e_birkhoff_locality.html")


def plot_exp007d() -> None:
    df = pd.read_csv(ROOT / "results" / "EXP-007d" / "summary_table.csv")
    rules = ["margolus_critters", "conway_life", "highlife", "margolus_gas", "random_bs_null", "iid_white_noise_null"]
    drop = df[df["regime"] == "vacuum_droplet"].set_index("rule")
    soup = df[df["regime"] == "uniform_soup_d12"].set_index("rule")

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
    x = np.arange(len(rules))
    w = 0.35
    axes[0].bar(x - w / 2, [drop.loc[r, "n_coherent_mobile_gliders"] for r in rules], width=w, color="#d62728", label="Non-Equilibrium Vacuum Droplet")
    axes[0].bar(x + w / 2, [soup.loc[r, "n_coherent_mobile_gliders"] for r in rules], width=w, color="#1f77b4", label="Uniform Equilibrium Soup (d=0.12)")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(rules, rotation=20, ha="right")
    axes[0].set_ylabel("Coherent Ballistic Gliders / Run (stride=4)")
    axes[0].set_title("EXP-007d (H027): Liouville Past-Hypothesis Law for Reversible Particles")
    axes[0].legend()

    iou_rules = ["conway_life", "highlife", "margolus_critters", "random_bs_null"]
    xi = np.arange(len(iou_rules))
    axes[1].bar(xi - w / 2, [soup.loc[r, "strict_iou_survival"] for r in iou_rules], width=w, color="#2ca02c", label="Strict IoU >= 0.50 Survival (Soup)")
    axes[1].bar(xi + w / 2, [soup.loc[r, "empty_point_iou_null"] for r in iou_rules], width=w, color="#7f7f7f", label="Empty-Point IoU Null (Exact 0.000!)")
    axes[1].set_xticks(xi)
    axes[1].set_xticklabels(iou_rules, rotation=16, ha="right")
    axes[1].set_ylim(0.0, 0.6)
    axes[1].set_ylabel("Survival Rate (20 steps after 1-bit flip)")
    axes[1].set_title("EXP-007d: Velocity-Matched Strict IoU Survival vs Exact 0.000 Null")
    axes[1].legend()

    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp007d_liouville_past_hypothesis_gliders.png", dpi=180)
    plt.close(fig)

    pfig = make_subplots(rows=1, cols=2, subplot_titles=("Gliders: Vacuum Droplet vs Equilibrium Soup", "Strict IoU Survival vs 0.000 Null"))
    pfig.add_trace(go.Bar(x=rules, y=[drop.loc[r, "n_coherent_mobile_gliders"] for r in rules], name="Vacuum Droplet"), row=1, col=1)
    pfig.add_trace(go.Bar(x=rules, y=[soup.loc[r, "n_coherent_mobile_gliders"] for r in rules], name="Uniform Soup"), row=1, col=1)
    pfig.add_trace(go.Bar(x=iou_rules, y=[soup.loc[r, "strict_iou_survival"] for r in iou_rules], name="Real IoU>=0.50"), row=1, col=2)
    pfig.add_trace(go.Bar(x=iou_rules, y=[soup.loc[r, "empty_point_iou_null"] for r in iou_rules], name="Empty-Point Null"), row=1, col=2)
    pfig.update_layout(height=470, width=1080, barmode="group", title_text="EXP-007d (H027): Dual-Phase stride=4 Tracker & Liouville Past-Hypothesis Law")
    pfig.write_html(INT_DIR / "exp007d_liouville_gliders.html")


def main() -> None:
    plot_exp009b()
    plot_exp008e()
    plot_exp007d()
    print("Session 6 visualizations generated (3 PNG + 3 interactive Plotly HTML)!", flush=True)


if __name__ == "__main__":
    main()
