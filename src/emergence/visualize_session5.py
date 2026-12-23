"""Generate Session 5 scientific figures (PNG + interactive Plotly HTML) for EXP-003b, EXP-006c, EXP-007c, EXP-008d, EXP-009."""

from __future__ import annotations

import json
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


def plot_exp003b() -> None:
    df_tr = pd.read_csv(ROOT / "results" / "EXP-003b" / "loschmidt_echo_trajectories.csv")
    agg = df_tr.groupby(["rule", "t_total"]).mean(numeric_only=True).reset_index()
    df_sum = pd.read_csv(ROOT / "results" / "EXP-003b" / "summary_table.csv")

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))
    for rule, col in [("margolus_critters", "#d62728"), ("margolus_gas", "#1f77b4")]:
        sub = agg[agg["rule"] == rule].sort_values("t_total")
        axes[0].plot(sub["t_total"], sub["S_B4_exact"], "--", color=col, lw=1.8, label=f"{rule} (Exact Rewind)")
        axes[0].plot(sub["t_total"], sub["S_B4_pert"], "-", color=col, lw=2.5, label=f"{rule} (1-Bit Perturbed Echo)")
    axes[0].axvline(100, color="black", ls=":", lw=1.3, label="Time Reversal + 1-Bit Flip (t=100)")
    axes[0].set_xlabel("Total Step (0..100 Forward, 100..200 Backward)")
    axes[0].set_ylabel("Boltzmann Coarse Entropy S_B4 (bits/site)")
    axes[0].set_title("EXP-003b: True Toffoli-Margolus Critters Chaotic Loschmidt Echo")
    axes[0].legend(fontsize=8.0)

    x = np.arange(len(df_sum))
    w = 0.35
    axes[1].bar(x - w / 2, df_sum["loschmidt_1bit_hamming_t200"], width=w, color="#ff7f0e", label="1-Bit Echo Hamming Error (t=200)")
    axes[1].bar(x + w / 2, df_sum["echo_entropy_irreversibility"], width=w, color="#d62728", label="Echo Entropy Irreversibility (bits/site)")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(df_sum["rule"])
    axes[1].set_ylabel("Magnitude")
    axes[1].set_title("EXP-003b: 108x Stronger Irreversibility in True Critters vs Gas")
    axes[1].legend()

    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp003b_true_critters_loschmidt_echo.png", dpi=180)
    plt.close(fig)

    pfig = make_subplots(rows=1, cols=2, subplot_titles=("Loschmidt Echo S_B4(t)", "Echo Breakdown: Critters vs Gas"))
    for rule, col in [("margolus_critters", "#d62728"), ("margolus_gas", "#1f77b4")]:
        sub = agg[agg["rule"] == rule].sort_values("t_total")
        pfig.add_trace(go.Scatter(x=sub["t_total"], y=sub["S_B4_pert"], name=f"{rule} 1-bit pert", line=dict(color=col, width=2.5)), row=1, col=1)
        pfig.add_trace(go.Scatter(x=sub["t_total"], y=sub["S_B4_exact"], name=f"{rule} exact", line=dict(color=col, dash="dash")), row=1, col=1)
    pfig.add_trace(go.Bar(x=df_sum["rule"], y=df_sum["echo_entropy_irreversibility"], name="Echo Irrev (bits/site)", marker_color=["#d62728", "#1f77b4"]), row=1, col=2)
    pfig.update_layout(height=460, width=1080, title_text="EXP-003b: True Toffoli-Margolus Critters Chaotic Loschmidt Echo")
    pfig.write_html(INT_DIR / "exp003b_true_critters_echo.html")


def plot_exp006c() -> None:
    df_m = pd.read_csv(ROOT / "results" / "EXP-006c" / "noisy_majority_fss.csv")
    df_fk = pd.read_csv(ROOT / "results" / "EXP-006c" / "discrete_fk_audit.csv")
    crit = df_m[df_m["substrate"] == "noisy_majority_2d_L2_equil"].sort_values("L")

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))
    axes[0].errorbar(crit["L"], crit["binder_U4"], yerr=crit["binder_sd"], fmt="-o", color="#1f77b4", lw=2.3, label="L^2-Equilibrated 2D Noisy Majority (p_c=0.075)")
    axes[0].axhline(0.6107, color="#2ca02c", ls="--", lw=1.6, label="Exact 2D Ising Torus Binder U4* = 0.6107")
    axes[0].axhline(0.0656, color="#d62728", ls=":", lw=1.4, label="Disordered Control (p=0.25, U4=0.066)")
    axes[0].set_ylim(0.0, 0.72)
    axes[0].set_xlabel("Lattice Size L (all T_eff >= 49.2)")
    axes[0].set_ylabel("Binder Cumulant U4")
    axes[0].set_title("EXP-006c: Exact 2D Ising Binder Plateau in Non-Equilibrium Majority CA")
    axes[0].legend(fontsize=8.2)

    cols = ["#2ca02c" if v > 0 else "#d62728" for v in df_fk["llr_disc_pow_minus_geom"]]
    axes[1].bar(df_fk["condition"], df_fk["ks_disc"], color=cols)
    axes[1].axhline(0.1435, color="black", ls="--", lw=1.2, label="EXP-006b Continuous-CDF Bias (KS=0.144)")
    axes[1].set_xticklabels(df_fk["condition"], rotation=18, ha="right")
    axes[1].set_ylabel("Exact Discrete Hurwitz-Zeta KS Distance")
    axes[1].set_title("EXP-006c: 16x KS Reduction via Exact Discrete FK Cluster MLE")
    axes[1].legend(fontsize=8.2)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp006c_equilibrated_majority_and_discrete_fk.png", dpi=180)
    plt.close(fig)

    pfig = make_subplots(rows=1, cols=2, subplot_titles=("2D Noisy Majority Binder U4 vs Exact 0.6107", "Discrete Hurwitz-Zeta FK KS"))
    pfig.add_trace(go.Scatter(x=crit["L"], y=crit["binder_U4"], mode="lines+markers", name="Noisy Majority U4"), row=1, col=1)
    pfig.add_trace(go.Bar(x=df_fk["condition"], y=df_fk["ks_disc"], marker_color=cols, name="Discrete KS"), row=1, col=2)
    pfig.update_layout(height=460, width=1080, title_text="EXP-006c: L^2-Equilibrated 2D Majority Universality & Discrete FK Audit")
    pfig.write_html(INT_DIR / "exp006c_majority_fss.html")


def plot_exp007c() -> None:
    df = pd.read_csv(ROOT / "results" / "EXP-007c" / "summary_table.csv")
    d12 = df[df["init_density"] == 0.12].set_index("rule")
    d25 = df[df["init_density"] == 0.25].set_index("rule")
    rules = ["conway_life", "highlife", "margolus_critters", "random_bs_null", "margolus_gas", "iid_white_noise_null"]

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))
    x = np.arange(len(rules))
    w = 0.35
    axes[0].bar(x - w / 2, [d12.loc[r, "n_coherent_mobile_gliders"] for r in rules], width=w, color="#1f77b4", label="dens=0.12")
    axes[0].bar(x + w / 2, [d25.loc[r, "n_coherent_mobile_gliders"] for r in rules], width=w, color="#ff7f0e", label="dens=0.25")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(rules, rotation=20, ha="right")
    axes[0].set_ylabel("Coherent Ballistic Gliders / Soup")
    axes[0].set_title("EXP-007c: Spontaneous Gliders (Dissipative vs Reversible Equilibrium)")
    axes[0].legend()

    surv_rules = ["conway_life", "highlife", "margolus_critters", "random_bs_null"]
    xs = np.arange(len(surv_rules))
    axes[1].bar(xs - w / 2, [d12.loc[r, "strict_overlap_survival"] for r in surv_rules], width=w, color="#2ca02c", label="Real >=50% Overlap Survival (d=0.12)")
    axes[1].bar(xs + w / 2, [d12.loc[r, "empty_point_null_survival"] for r in surv_rules], width=w, color="#7f7f7f", label="Random Empty-Point Null (d=0.12)")
    axes[1].set_xticks(xs)
    axes[1].set_xticklabels(surv_rules, rotation=15, ha="right")
    axes[1].set_ylim(0.0, 1.0)
    axes[1].set_ylabel("Survival Rate (20 steps after 1-bit flip)")
    axes[1].set_title("EXP-007c: Strict >=50% Cell-Overlap Survival vs Empty-Point Null")
    axes[1].legend(fontsize=8.2)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp007c_true_critters_and_overlap_survival.png", dpi=180)
    plt.close(fig)


def plot_exp008d() -> None:
    df = pd.read_csv(ROOT / "results" / "EXP-008d" / "summary_table.csv")
    order = ["fixed_2d_torus_ref", "random_4reg_ctrl", "entropy_homeo_mi_concave", "entropy_homeo_pcorr_concave", "entropy_homeo_pcorr_inhib", "fixed_uniform_ctrl"]
    df = df.set_index("mode").loc[order].reset_index()

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))
    cols = ["#2ca02c", "#1f77b4", "#d62728", "#d62728", "#d62728", "#7f7f7f"]
    axes[0].barh(df["mode"], df["lcc_fraction_active"], color=cols)
    axes[0].axvline(0.95, color="black", ls="--", lw=1.2, label="Connectivity Gate (0.95)")
    axes[0].set_xlabel("Active Backbone LCC Fraction (k_eff=4.1–5.0, J=0.96–1.00)")
    axes[0].set_title("EXP-008d: Concave Entropy Homeostasis STILL Fractures Into Islands")
    axes[0].legend(fontsize=8.2)

    axes[1].barh(df["mode"], df["oos_ce_gain_bits"], color=cols)
    axes[1].axvline(0.014, color="black", ls="--", lw=1.2, label="H024 CE Gain Gate (0.014 bits)")
    axes[1].set_xlabel("Out-of-Sample Conditional Cross-Entropy Gain (bits/step, n_te=2000)")
    axes[1].set_title("EXP-008d: Out-of-Sample Predictive Power vs Static Degree-4 Benchmarks")
    axes[1].legend(fontsize=8.2)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp008d_entropy_homeostasis_fragmentation.png", dpi=180)
    plt.close(fig)

    pfig = make_subplots(rows=1, cols=2, subplot_titles=("Active LCC Fraction (Modular Fragmentation)", "OOS CE Gain (bits/step)"))
    pfig.add_trace(go.Bar(y=df["mode"], x=df["lcc_fraction_active"], orientation="h", marker_color=cols, showlegend=False), row=1, col=1)
    pfig.add_trace(go.Bar(y=df["mode"], x=df["oos_ce_gain_bits"], orientation="h", marker_color=cols, showlegend=False), row=1, col=2)
    pfig.update_layout(height=460, width=1080, title_text="EXP-008d (H024 Refuted): Modular Fragmentation Despite k_eff=4 Homeostasis")
    pfig.write_html(INT_DIR / "exp008d_concave_plasticity.html")


def plot_exp009() -> None:
    df = pd.read_csv(ROOT / "results" / "EXP-009" / "summary_table.csv")
    trees = ["padic_tree_p2_h5", "padic_tree_p2_h6", "padic_tree_p3_h3", "padic_tree_p3_h4"]
    all_sys = trees + ["ctrl_1d_ring_32", "ctrl_2d_grid_boundary_32", "ctrl_random_regular_32"]

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))
    sub_nvi = df[df["metric"] == "d_NVI"].set_index("system")
    sub_log = df[df["metric"] == "d_neglog_corr"].set_index("system")
    x = np.arange(len(all_sys))
    w = 0.35
    axes[0].bar(x - w / 2, [sub_nvi.loc[s, "ultra_frac_10pct"] for s in all_sys], width=w, color="#1f77b4", label="d_NVI (Saturates -> Spurious 100% Ultra!)")
    axes[0].bar(x + w / 2, [sub_log.loc[s, "ultra_frac_10pct"] for s in all_sys], width=w, color="#ff7f0e", label="-log|rho| (Noise Floor -> ~30% Ultra!)")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(all_sys, rotation=24, ha="right", fontsize=8.5)
    axes[0].set_ylabel("Boundary Ultrametricity Fraction (10% tol)")
    axes[0].set_title("EXP-009 (RQ07): Spurious-Ultrametricity vs Noise-Floor Obstruction")
    axes[0].legend(fontsize=7.8)

    sub_t = sub_nvi.loc[trees]
    xt = np.arange(len(trees))
    axes[1].bar(xt - w / 2, sub_t["bulk_clade_f1"], width=w, color="#2ca02c", label="UPGMA Hidden Bulk Clade F1 (p=3 cap=0.649/0.661!)")
    axes[1].bar(xt + w / 2, sub_t["upgma_coph_spearman"], width=w, color="#9467bd", label="Cophenetic Spearman vs Bulk Tree")
    axes[1].set_xticks(xt)
    axes[1].set_xticklabels(trees, rotation=16, ha="right")
    axes[1].set_ylim(0.0, 1.05)
    axes[1].set_ylabel("Score")
    axes[1].set_title("EXP-009 (RQ07): Hidden Bulk Tree Reconstruction From Boundary Spins Only")
    axes[1].legend(fontsize=8.0)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp009_padic_bruhat_tits_ultrametric.png", dpi=180)
    plt.close(fig)

    pfig = make_subplots(rows=1, cols=2, subplot_titles=("Ultrametricity Trap: d_NVI vs -log|rho|", "Hidden Bulk Tree Reconstruction (Boundary Only)"))
    pfig.add_trace(go.Bar(x=all_sys, y=[sub_nvi.loc[s, "ultra_frac_10pct"] for s in all_sys], name="d_NVI (saturated)"), row=1, col=1)
    pfig.add_trace(go.Bar(x=all_sys, y=[sub_log.loc[s, "ultra_frac_10pct"] for s in all_sys], name="-log|rho| (noise floor)"), row=1, col=1)
    pfig.add_trace(go.Bar(x=trees, y=sub_t["bulk_clade_f1"], name="Bulk Clade F1"), row=1, col=2)
    pfig.add_trace(go.Bar(x=trees, y=sub_t["upgma_coph_spearman"], name="Cophenetic rho_S"), row=1, col=2)
    pfig.update_layout(height=460, width=1080, barmode="group", title_text="EXP-009 (RQ07): p-Adic Bruhat-Tits Boundary Geometry & Bulk Reconstruction")
    pfig.write_html(INT_DIR / "exp009_padic_bruhat_tits.html")


def main() -> None:
    plot_exp003b()
    plot_exp006c()
    plot_exp007c()
    plot_exp008d()
    plot_exp009()
    print("Session 5 visualizations generated (5 PNG + 4 interactive Plotly HTML)!", flush=True)


if __name__ == "__main__":
    main()
