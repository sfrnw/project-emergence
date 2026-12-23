"""Generate interactive Plotly HTML and static high-DPI PNG visualizations for Session 2 (EXP-001b..EXP-008)."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parents[2]


def viz_exp001b() -> None:
    res = ROOT / "results" / "EXP-001b"
    out = ROOT / "visualizations" / "EXP-001b"
    out.mkdir(parents=True, exist_ok=True)

    df6 = pd.read_csv(res / "h006_wolff_vs_glauber.csv")
    agg6 = df6.groupby(["family", "sampler", "beta"], as_index=False)[["d_NVI_spearman", "mean_entropy", "mean_abs_rho", "T_eff_mag"]].mean()
    fig = px.line(
        agg6,
        x="beta",
        y="d_NVI_spearman",
        color="family",
        line_dash="sampler",
        markers=True,
        title="EXP-001b (H006): Wolff Cluster vs Glauber MCMC — Separating Thermodynamic Saturation from MCMC Trapping",
        labels={"beta": "Coupling β", "d_NVI_spearman": "Spearman ρ(d_NVI, d_G)"},
    )
    fig.write_html(out / "exp001b_wolff_vs_glauber.html")

    # Static PNG
    fig_m, axes = plt.subplots(1, 2, figsize=(12, 4.5), dpi=160)
    for fam in ["lattice_2d", "regular", "scale_free", "tree"]:
        for smp, ls in [("glauber", "--"), ("wolff", "-")]:
            sub = agg6[(agg6["family"] == fam) & (agg6["sampler"] == smp)]
            axes[0].plot(sub["beta"], sub["d_NVI_spearman"], ls=ls, marker="o", ms=4, label=f"{fam} ({smp})")
    axes[0].set_title("Geodesic Recovery: Wolff (solid) vs Glauber (dashed)")
    axes[0].set_xlabel("Coupling β")
    axes[0].set_ylabel("Spearman ρ(d_NVI, d_G)")
    axes[0].grid(alpha=0.3)
    axes[0].legend(fontsize=7, ncol=2)

    df7 = pd.read_csv(res / "h007_matched_rho_nn.csv")
    agg7 = df7.groupby(["target_rho_nn", "family"], as_index=False)["d_NVI_spearman"].mean()
    for fam in sorted(agg7["family"].unique()):
        sub = agg7[agg7["family"] == fam]
        axes[1].plot(sub["target_rho_nn"], sub["d_NVI_spearman"], marker="s", lw=2, label=fam)
    axes[1].set_title("H007: Matched Nearest-Neighbor Correlation ρ_nn")
    axes[1].set_xlabel("Matched Target ρ_nn")
    axes[1].set_ylabel("Spearman ρ(d_NVI, d_G)")
    axes[1].grid(alpha=0.3)
    axes[1].legend(fontsize=8)
    plt.tight_layout()
    fig_m.savefig(out / "exp001b_wolff_and_matched_rho.png")
    plt.close(fig_m)

    df8 = pd.read_csv(res / "h008_geodesic_stitching.csv")
    agg8 = df8.groupby(["family", "n"], as_index=False)[["d_NVI_spearman", "d_JSD_spearman", "d_stitch_spearman"]].mean()
    fig8 = px.line(
        agg8.melt(id_vars=["family", "n"], var_name="method", value_name="spearman"),
        x="n",
        y="spearman",
        color="method",
        facet_col="family",
        markers=True,
        title="EXP-001b (H008 Refuted): Permutation-Thresholded Stitching vs Direct d_NVI & d_JSD_prof across N",
    )
    fig8.write_html(out / "exp001b_geodesic_stitching.html")


def viz_exp002b() -> None:
    res = ROOT / "results" / "EXP-002b"
    out = ROOT / "visualizations" / "EXP-002b"
    out.mkdir(parents=True, exist_ok=True)

    df_sc = pd.read_csv(res / "asymptotic_scaling.csv")
    agg = df_sc.groupby(["rule", "target_n"], as_index=False)[["d_V_est", "d_S_est", "est_diameter"]].mean()
    fig = make_subplots(rows=1, cols=2, subplot_titles=("Volume Dim d_V(N) up to N=1024", "Spectral Dim d_S(N) up to N=1024"))
    for rule in sorted(agg["rule"].unique()):
        s = agg[agg["rule"] == rule]
        fig.add_trace(go.Scatter(x=s["target_n"], y=s["d_V_est"], mode="lines+markers", name=rule, legendgroup=rule), row=1, col=1)
        fig.add_trace(go.Scatter(x=s["target_n"], y=s["d_S_est"], mode="lines+markers", name=rule, legendgroup=rule, showlegend=False), row=1, col=2)
    fig.update_layout(title="EXP-002b (H010): Asymptotic Scaling up to N=1024 — 0/10 Rules Pass Strict Manifold Criteria", height=500, width=1100)
    fig.write_html(out / "exp002b_asymptotic_scaling.html")

    df_ord = pd.read_csv(res / "update_order_invariance.csv")
    agg_o = df_ord.groupby(["rule", "schedule"], as_index=False)[["d_V_est", "d_S_est"]].mean()
    fig_o = px.bar(
        agg_o,
        x="rule",
        y="d_S_est",
        color="schedule",
        barmode="group",
        title="EXP-002b: Massive Causal-Invariance Failure — Same Local Rule Under 3 Update Schedules (N=256)",
        labels={"d_S_est": "Spectral Dimension d_S"},
    )
    fig_o.write_html(out / "exp002b_update_order_failure.html")

    # Static PNG
    fig_m, axes = plt.subplots(1, 2, figsize=(12.5, 4.8), dpi=160)
    piv_o = agg_o.pivot(index="rule", columns="schedule", values="d_S_est")
    piv_o.plot(kind="bar", ax=axes[0])
    axes[0].set_title("Update-Order Sensitivity of d_S (N=256)")
    axes[0].set_ylabel("Spectral Dimension d_S")
    axes[0].tick_params(axis="x", rotation=25, labelsize=8)
    axes[0].grid(axis="y", alpha=0.3)

    df_m = pd.read_csv(res / "manifold_discrimination.csv")
    axes[1].scatter(df_m["d_V_1024"], df_m["d_S_1024"], s=df_m["cv_degree_1024"] * 120 + 30, alpha=0.8)
    for _, row in df_m.iterrows():
        axes[1].annotate(row["rule"].split("_")[0], (row["d_V_1024"], row["d_S_1024"]), fontsize=8, xytext=(4, 3), textcoords="offset points")
    axes[1].plot([0.8, 4.0], [0.8, 4.0], "--", color="gray")
    axes[1].set_xlabel("d_V (N=1024)")
    axes[1].set_ylabel("d_S (N=1024)")
    axes[1].set_title("N=1024: d_V vs d_S (Marker Size = Degree CV)")
    axes[1].grid(alpha=0.3)
    plt.tight_layout()
    fig_m.savefig(out / "exp002b_manifold_and_schedule.png")
    plt.close(fig_m)


def viz_exp003() -> None:
    res = ROOT / "results" / "EXP-003"
    out = ROOT / "visualizations" / "EXP-003"
    out.mkdir(parents=True, exist_ok=True)

    df_tr = pd.read_csv(res / "entropy_trajectories.csv")
    agg_tr = df_tr.groupby(["rule", "mode", "t"], as_index=False)[["S_B_b4", "H_2x2", "MI_adj_2x2"]].mean()
    fig = px.line(
        agg_tr,
        x="t",
        y="S_B_b4",
        color="rule",
        line_dash="mode",
        title="EXP-003 (H011): Emergent Arrow of Time — Coarse-Grained Boltzmann Entropy S_B(t) (30 seeds, 0 Reversal Bit Errors)",
        labels={"t": "Time Step t", "S_B_b4": "Coarse-Grained Boltzmann Entropy S_B4 (bits/site)"},
    )
    fig.write_html(out / "exp003_arrow_of_time.html")

    df_echo = pd.read_csv(res / "loschmidt_echo.csv")
    agg_e = df_echo.groupby(["rule", "t_total"], as_index=False)[["S_B4_exact", "S_B4_perturbed", "hamming_from_exact"]].mean()

    fig_m, axes = plt.subplots(1, 2, figsize=(12, 4.5), dpi=160)
    for rule in ["margolus_gas", "margolus_critters"]:
        for mode, ls in [("low_entropy_quadrant", "-"), ("equilibrium_control", "--")]:
            s = agg_tr[(agg_tr["rule"] == rule) & (agg_tr["mode"] == mode)]
            axes[0].plot(s["t"], s["S_B_b4"], ls=ls, lw=2, label=f"{rule} ({mode.split('_')[0]})")
    axes[0].set_title("Coarse-Grained Entropy Growth (L=32, 30 seeds)")
    axes[0].set_xlabel("Step t")
    axes[0].set_ylabel("S_B4 (bits/site)")
    axes[0].grid(alpha=0.3)
    axes[0].legend(fontsize=8)

    for rule in ["margolus_gas", "margolus_critters"]:
        s = agg_e[agg_e["rule"] == rule]
        axes[1].plot(s["t_total"], s["S_B4_exact"], lw=2, label=f"{rule} exact echo")
        axes[1].plot(s["t_total"], s["S_B4_perturbed"], ls=":", lw=2, label=f"{rule} 1-bit pert echo")
    axes[1].axvline(100, color="crimson", ls="--", alpha=0.7, label="Time Reversal (t=100)")
    axes[1].set_title("Loschmidt Echo: Exact vs 1-Bit Perturbed Reversal")
    axes[1].set_xlabel("Total Steps (0..100 fwd, 100..200 bwd)")
    axes[1].set_ylabel("S_B4 (bits/site)")
    axes[1].grid(alpha=0.3)
    axes[1].legend(fontsize=8)
    plt.tight_layout()
    fig_m.savefig(out / "exp003_arrow_and_loschmidt.png")
    plt.close(fig_m)


def viz_exp004() -> None:
    res = ROOT / "results" / "EXP-004"
    out = ROOT / "visualizations" / "EXP-004"
    out.mkdir(parents=True, exist_ok=True)
    if not (res / "ising_observers.csv").exists():
        return

    df_i = pd.read_csv(res / "ising_observers.csv")
    agg = df_i.groupby(["beta", "observer"], as_index=False)[["test_accuracy", "test_cross_entropy_bits", "inferred_geo_spearman"]].mean()
    fig = px.line(
        agg,
        x="beta",
        y="test_accuracy",
        color="observer",
        markers=True,
        title="EXP-004 (RQ06/RQ13): Out-of-Sample Predictive Accuracy Across 5 Bounded Observers on Same 2D Ising Lattice",
    )
    fig.write_html(out / "exp004_observer_predictability.html")

    fig_m, axes = plt.subplots(1, 2, figsize=(12, 4.5), dpi=160)
    for obs in sorted(agg["observer"].unique()):
        s = agg[agg["observer"] == obs]
        axes[0].plot(s["beta"], s["test_accuracy"], marker="o", lw=2, label=obs)
        if obs != "Obs_MeanField_Budget":
            axes[1].plot(s["beta"], s["inferred_geo_spearman"], marker="s", lw=2, label=obs)
    axes[0].set_title("Out-of-Sample Predictive Accuracy vs β")
    axes[0].set_xlabel("Coupling β")
    axes[0].set_ylabel("Unseen Test Accuracy")
    axes[0].grid(alpha=0.3)
    axes[0].legend(fontsize=8)
    axes[1].set_title("Observer-Inferred Effective Geometry ρ_S vs β")
    axes[1].set_xlabel("Coupling β")
    axes[1].set_ylabel("Spearman ρ(d_NVI, d_G)")
    axes[1].grid(alpha=0.3)
    axes[1].legend(fontsize=8)
    plt.tight_layout()
    fig_m.savefig(out / "exp004_observers_ising.png")
    plt.close(fig_m)


def viz_exp005() -> None:
    res = ROOT / "results" / "EXP-005"
    out = ROOT / "visualizations" / "EXP-005"
    out.mkdir(parents=True, exist_ok=True)
    if not (res / "summary_table.csv").exists():
        return

    df = pd.read_csv(res / "summary_table.csv")
    fig = px.bar(
        df,
        x="family",
        y="r_part_deg_ollivier_ricci_vs_edge_MI",
        color="condition",
        barmode="group",
        title="EXP-005 (RQ08): Degree-Controlled Partial Correlation r(Ollivier-Ricci, Edge MI) — Real vs Maslov-Sneppen Null",
    )
    fig.write_html(out / "exp005_curvature_vs_mi_controlled.html")

    df_e = pd.read_csv(res / "exemplar_edges.csv")
    fig_s = px.scatter(
        df_e,
        x="ollivier_ricci",
        y="edge_MI",
        color="family",
        size="n_triangles",
        hover_data=["forman_ricci", "effective_resistance", "edge_TE"],
        title="EXP-005: Edge Ollivier-Ricci Curvature vs Equilibrium Mutual Information (Exemplar Graphs)",
    )
    fig_s.write_html(out / "exp005_edge_scatter.html")

    fig_m, axes = plt.subplots(1, 2, figsize=(12, 4.5), dpi=160)
    piv1 = df.pivot(index="family", columns="condition", values="r_part_deg_ollivier_ricci_vs_edge_MI")
    piv1.plot(kind="bar", ax=axes[0])
    axes[0].set_title("Degree-Controlled r_part(κ_OR, Edge MI)")
    axes[0].set_ylabel("Partial Pearson r")
    axes[0].tick_params(axis="x", rotation=20, labelsize=8)
    axes[0].grid(axis="y", alpha=0.3)

    piv2 = df.pivot(index="family", columns="condition", values="r_part_deg_ollivier_ricci_vs_effective_resistance")
    piv2.plot(kind="bar", ax=axes[1])
    axes[1].set_title("Degree-Controlled r_part(κ_OR, Effective Resistance)")
    axes[1].set_ylabel("Partial Pearson r")
    axes[1].tick_params(axis="x", rotation=20, labelsize=8)
    axes[1].grid(axis="y", alpha=0.3)
    plt.tight_layout()
    fig_m.savefig(out / "exp005_curvature_controlled.png")
    plt.close(fig_m)


def viz_exp008() -> None:
    res = ROOT / "results" / "EXP-008"
    out = ROOT / "visualizations" / "EXP-008"
    out.mkdir(parents=True, exist_ok=True)
    if not (res / "locality_evolution.csv").exists():
        return

    df = pd.read_csv(res / "locality_evolution.csv")
    agg = df.groupby(["mode", "epoch"], as_index=False)[["edge_jaccard_stability", "mi_locality_ratio", "weighted_spectral_gap", "k_eff"]].mean()
    fig = make_subplots(rows=1, cols=2, subplot_titles=("Neighborhood Stability (Edge Jaccard)", "MI Locality Ratio (In/Out Backbone)"))
    for mode in sorted(agg["mode"].unique()):
        s = agg[agg["mode"] == mode]
        fig.add_trace(go.Scatter(x=s["epoch"], y=s["edge_jaccard_stability"], mode="lines+markers", name=mode, legendgroup=mode), row=1, col=1)
        fig.add_trace(go.Scatter(x=s["epoch"], y=s["mi_locality_ratio"], mode="lines+markers", name=mode, legendgroup=mode, showlegend=False), row=1, col=2)
    fig.update_layout(title="EXP-008: Spontaneous Symmetry Breaking vs Failure to Form Sparse Extended Space", height=480, width=1100)
    fig.write_html(out / "exp008_locality_evolution.html")

    fig_m, axes = plt.subplots(1, 3, figsize=(13.5, 4.2), dpi=160)
    for mode in sorted(agg["mode"].unique()):
        s = agg[agg["mode"] == mode]
        axes[0].plot(s["epoch"], s["edge_jaccard_stability"], marker="o", ms=3, label=mode)
        axes[1].plot(s["epoch"], s["mi_locality_ratio"], marker="s", ms=3, label=mode)
        axes[2].plot(s["epoch"], s["weighted_spectral_gap"], marker="^", ms=3, label=mode)
    axes[0].set_title("Neighborhood Stability (Jaccard)")
    axes[0].set_xlabel("Epoch")
    axes[0].grid(alpha=0.3)
    axes[0].legend(fontsize=7)
    axes[1].set_title("MI Locality Ratio (In / Out)")
    axes[1].set_xlabel("Epoch")
    axes[1].grid(alpha=0.3)
    axes[2].set_title("Weighted Laplacian Spectral Gap")
    axes[2].set_xlabel("Epoch")
    axes[2].grid(alpha=0.3)
    plt.tight_layout()
    fig_m.savefig(out / "exp008_spontaneous_locality.png")
    plt.close(fig_m)


if __name__ == "__main__":
    viz_exp001b()
    viz_exp002b()
    viz_exp003()
    viz_exp004()
    viz_exp005()
    viz_exp008()
    print("Generated all available Session 2 visualizations!")
