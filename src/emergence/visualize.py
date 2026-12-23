"""Generate interactive Plotly HTML and static high-DPI PNG visualizations for EXP-001 and EXP-002."""

from __future__ import annotations

import json
import sys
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


def generate_exp001_visuals() -> None:
    res_dir = ROOT / "results" / "EXP-001"
    viz_dir = ROOT / "visualizations" / "EXP-001"
    viz_dir.mkdir(parents=True, exist_ok=True)

    df_sum = pd.read_csv(res_dir / "main_summary.csv")
    df_beta = pd.read_csv(res_dir / "beta_sweep.csv")
    df_T = pd.read_csv(res_dir / "T_sweep.csv")
    df_N = pd.read_csv(res_dir / "N_sweep.csv")
    exemplars = json.loads((res_dir / "exemplars.json").read_text(encoding="utf-8"))

    # 1. Interactive Heatmap: Spearman(D_obs, d_G) across 7 topologies x 9 metrics
    piv = df_sum.pivot(index="family", columns="metric", values="spearman_geo_mean")
    fig_hm = px.imshow(
        piv.round(3),
        text_auto=".2f",
        aspect="auto",
        color_continuous_scale="Viridis",
        zmin=0.0,
        zmax=1.0,
        title="EXP-001: Geodesic Distance Recovery — Spearman ρ(D_obs, d_G) across Topologies & Metrics (30 seeds)",
        labels={"x": "Observer Distance Candidate", "y": "Hidden Graph Family", "color": "Spearman ρ"},
    )
    fig_hm.update_layout(height=500, width=950)
    fig_hm.write_html(viz_dir / "exp001_topology_metric_heatmap.html")

    # Static PNG heatmap
    fig, ax = plt.subplots(figsize=(11, 5.2), dpi=160)
    im = ax.imshow(piv.values, cmap="viridis", vmin=0.0, vmax=1.0, aspect="auto")
    ax.set_xticks(range(len(piv.columns)))
    ax.set_xticklabels(piv.columns, rotation=32, ha="right", fontsize=9)
    ax.set_yticks(range(len(piv.index)))
    ax.set_yticklabels(piv.index, fontsize=9)
    for i in range(piv.shape[0]):
        for j in range(piv.shape[1]):
            val = piv.values[i, j]
            ax.text(j, i, f"{val:.2f}", ha="center", va="center", color="white" if val < 0.6 else "black", fontsize=8)
    plt.colorbar(im, ax=ax, label="Spearman ρ(D_obs, d_G)")
    ax.set_title("EXP-001: Geodesic Geometry Recovery by Topology & Distance Metric (N=36, β=0.30, 30 seeds)")
    plt.tight_layout()
    fig.savefig(viz_dir / "exp001_topology_metric_heatmap.png")
    plt.close(fig)

    # 2. Interactive Scatter: Metricity (Triangle Violations) vs Geodesic Pearson Linearity on Lattice & Tree
    sub_lt = df_sum[df_sum["family"].isin(["lattice_2d", "tree", "regular", "scale_free"])].copy()
    sub_lt["metric_class"] = np.where(sub_lt["theoretically_metric"], "Proven Metric", "Non-Metric Proxy")
    fig_trade = px.scatter(
        sub_lt,
        x="triangle_violation_rate_mean",
        y="pearson_geo_mean",
        color="family",
        symbol="metric_class",
        text="metric",
        hover_data=["spearman_geo_mean", "edge_auroc_mean", "triangle_violation_rate_max"],
        title="EXP-001: Metricity (Triangle Inequality Violations) vs. Linear Geodesic Recovery",
        labels={
            "triangle_violation_rate_mean": "Mean Triangle Inequality Violation Rate (fraction of triples)",
            "pearson_geo_mean": "Mean Pearson r(D_obs, d_G)",
        },
    )
    fig_trade.update_traces(textposition="top center", textfont_size=9)
    fig_trade.update_layout(height=560, width=960)
    fig_trade.write_html(viz_dir / "exp001_metricity_vs_linearity.html")

    # 3. Coupling Strength Phase Collapse (beta sweep)
    sub_b = df_beta[df_beta["metric"] == "d_NVI"].groupby(["family", "beta"], as_index=False).agg(
        sp_mean=("spearman_geo", "mean"),
        sp_sd=("spearman_geo", "std"),
        auc_mean=("edge_auroc", "mean"),
        auc_sd=("edge_auroc", "std"),
        ent_mean=("mean_entropy", "mean"),
        froz_mean=("frozen_fraction", "mean"),
    )
    fig_beta = make_subplots(
        rows=1,
        cols=3,
        subplot_titles=(
            "Geodesic Recovery ρ(d_NVI, d_G) vs β",
            "Edge Recovery AUROC vs β",
            "Mean Node Entropy H(X) & Freezing vs β",
        ),
    )
    colors = px.colors.qualitative.Set2
    for idx, fam in enumerate(sorted(sub_b["family"].unique())):
        d = sub_b[sub_b["family"] == fam]
        c = colors[idx % len(colors)]
        fig_beta.add_trace(
            go.Scatter(
                x=d["beta"],
                y=d["sp_mean"],
                error_y=dict(type="data", array=d["sp_sd"], visible=True),
                name=fam,
                legendgroup=fam,
                line=dict(color=c, width=2.5),
            ),
            row=1,
            col=1,
        )
        fig_beta.add_trace(
            go.Scatter(
                x=d["beta"],
                y=d["auc_mean"],
                error_y=dict(type="data", array=d["auc_sd"], visible=True),
                name=fam,
                legendgroup=fam,
                showlegend=False,
                line=dict(color=c, width=2.5),
            ),
            row=1,
            col=2,
        )
        fig_beta.add_trace(
            go.Scatter(
                x=d["beta"],
                y=d["ent_mean"],
                name=f"{fam} H(X)",
                legendgroup=fam,
                showlegend=False,
                line=dict(color=c, width=2.5),
            ),
            row=1,
            col=3,
        )
    fig_beta.update_xaxes(title_text="Coupling β")
    fig_beta.update_yaxes(title_text="Spearman ρ", row=1, col=1)
    fig_beta.update_yaxes(title_text="Edge AUROC", row=1, col=2)
    fig_beta.update_yaxes(title_text="Mean Entropy (bits)", row=1, col=3)
    fig_beta.update_layout(
        title="EXP-001 (H4 / RQ15): Two-Sided Phase Collapse of Emergent Information Geometry",
        height=460,
        width=1200,
    )
    fig_beta.write_html(viz_dir / "exp001_phase_collapse_beta.html")

    # Static PNG of beta sweep
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.2), dpi=160)
    for idx, fam in enumerate(sorted(sub_b["family"].unique())):
        d = sub_b[sub_b["family"] == fam]
        axes[0].errorbar(d["beta"], d["sp_mean"], yerr=d["sp_sd"], marker="o", capsize=3, label=fam)
        axes[1].errorbar(d["beta"], d["auc_mean"], yerr=d["auc_sd"], marker="o", capsize=3, label=fam)
        axes[2].plot(d["beta"], d["ent_mean"], marker="s", label=fam)
    axes[0].set_title("Geodesic Spearman ρ(d_NVI, d_G)")
    axes[0].set_xlabel("Coupling β")
    axes[0].set_ylabel("Spearman ρ")
    axes[0].grid(alpha=0.3)
    axes[0].legend(fontsize=8)
    axes[1].set_title("Edge Recovery AUROC")
    axes[1].set_xlabel("Coupling β")
    axes[1].set_ylabel("AUROC")
    axes[1].grid(alpha=0.3)
    axes[2].set_title("Mean Marginal Entropy H(X)")
    axes[2].set_xlabel("Coupling β")
    axes[2].set_ylabel("Entropy (bits)")
    axes[2].grid(alpha=0.3)
    fig.suptitle("EXP-001: Two-Sided Phase Collapse — High-Noise (β→0) & Frozen-Ordered (β→1)", fontsize=12)
    plt.tight_layout()
    fig.savefig(viz_dir / "exp001_phase_collapse_beta.png")
    plt.close(fig)

    # 4. Scaling with T and N
    sub_T = df_T[df_T["metric"] == "d_NVI"].groupby(["family", "n_samples"], as_index=False)["spearman_geo"].agg(["mean", "std"]).reset_index()
    sub_N = df_N[df_N["metric"] == "d_NVI"].groupby(["family", "n"], as_index=False)["spearman_geo"].agg(["mean", "std"]).reset_index()
    fig_sc = make_subplots(rows=1, cols=2, subplot_titles=("Sample Length Scaling (T)", "System Size Scaling (N)"))
    for fam in sorted(sub_T["family"].unique()):
        d = sub_T[sub_T["family"] == fam]
        fig_sc.add_trace(
            go.Scatter(x=d["n_samples"], y=d["mean"], error_y=dict(type="data", array=d["std"]), name=fam, legendgroup=fam),
            row=1,
            col=1,
        )
    for fam in sorted(sub_N["family"].unique()):
        d = sub_N[sub_N["family"] == fam]
        fig_sc.add_trace(
            go.Scatter(x=d["n"], y=d["mean"], error_y=dict(type="data", array=d["std"]), name=fam, legendgroup=fam, showlegend=False),
            row=1,
            col=2,
        )
    fig_sc.update_xaxes(type="log", title_text="Sample Length T", row=1, col=1)
    fig_sc.update_xaxes(title_text="Number of Agents N", row=1, col=2)
    fig_sc.update_yaxes(title_text="Spearman ρ(d_NVI, d_G)")
    fig_sc.update_layout(title="EXP-001: Sensitivity to Observation Horizon T and System Size N", height=460, width=1050)
    fig_sc.write_html(viz_dir / "exp001_scaling_T_N.html")

    # 5. Interactive MDS Geometry Reconstruction Showcase (2D embeddings, with hidden edges overlaid)
    showcase_fams = ["lattice_2d", "tree", "regular", "scale_free"]
    fig_mds = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=[
            f"{f} — Observer MDS (d_neglog_corr, Stress-1={exemplars[f]['mds2_neglog_corr_stress1']:.2f})"
            for f in showcase_fams
        ],
    )
    for idx, fam in enumerate(showcase_fams):
        r, c = idx // 2 + 1, idx % 2 + 1
        ex = exemplars[fam]
        coords = np.array(ex["mds2_neglog_corr"])
        edges = ex["edges"]
        ex_x, ex_y = [], []
        for u, v in edges:
            ex_x.extend([coords[u, 0], coords[v, 0], None])
            ex_y.extend([coords[u, 1], coords[v, 1], None])
        fig_mds.add_trace(
            go.Scatter(x=ex_x, y=ex_y, mode="lines", line=dict(color="rgba(120,120,160,0.45)", width=1.2), showlegend=False),
            row=r,
            col=c,
        )
        fig_mds.add_trace(
            go.Scatter(
                x=coords[:, 0],
                y=coords[:, 1],
                mode="markers",
                marker=dict(size=8, color=np.arange(len(coords)), colorscale="Plasma"),
                text=[f"Node {i}" for i in range(len(coords))],
                showlegend=False,
            ),
            row=r,
            col=c,
        )
    fig_mds.update_layout(
        title="EXP-001: 2D MDS Reconstructions from State Histories Alone (Hidden Edges Overlaid for Inspection Only — Visual Embedding != Intrinsic Geometry)",
        height=760,
        width=1000,
    )
    fig_mds.write_html(viz_dir / "exp001_mds_reconstruction.html")
    print(f"Generated EXP-001 visualizations in {viz_dir}")


def generate_exp002_visuals() -> None:
    res_dir = ROOT / "results" / "EXP-002"
    viz_dir = ROOT / "visualizations" / "EXP-002"
    viz_dir.mkdir(parents=True, exist_ok=True)

    df_ctrl = pd.read_csv(res_dir / "controls.csv")
    df_main = pd.read_csv(res_dir / "main_trials.csv")
    df_size = pd.read_csv(res_dir / "size_scaling.csv")
    exemplars = json.loads((res_dir / "exemplars.json").read_text(encoding="utf-8"))

    valid = df_main[~df_main["halted_early"]].copy()

    # 1. Full unbiased (d_V, d_S) distribution scatter + controls
    fig_dist = go.Figure()
    for rule in sorted(valid["rule"].unique()):
        sub = valid[valid["rule"] == rule]
        fig_dist.add_trace(
            go.Scatter(
                x=sub["d_V_est"],
                y=sub["d_S_est"],
                mode="markers",
                name=rule,
                opacity=0.75,
                marker=dict(size=8),
                text=[f"{r} | init={ig} | exp={ex}" for r, ig, ex in zip(sub["rule"], sub["init_graph"], sub["is_exponential_growth"])],
            )
        )
    ctrl_agg = df_ctrl.groupby("control", as_index=False)[["d_V_est", "d_S_est"]].mean()
    fig_dist.add_trace(
        go.Scatter(
            x=ctrl_agg["d_V_est"],
            y=ctrl_agg["d_S_est"],
            mode="markers+text",
            name="Analytical Controls",
            text=ctrl_agg["control"],
            textposition="top center",
            marker=dict(size=13, symbol="diamond", color="black"),
        )
    )
    max_ax = max(4.5, float(np.nanpercentile(valid["d_V_est"], 98)) + 0.5)
    fig_dist.add_trace(
        go.Scatter(x=[0.5, max_ax], y=[0.5, max_ax], mode="lines", name="d_V = d_S (Manifold Consistency)", line=dict(dash="dash", color="gray"))
    )
    fig_dist.add_hline(y=3.0, line_dash="dot", line_color="red", annotation_text="d_S = 3 (no preferential selection)")
    fig_dist.update_layout(
        title="EXP-002: Full Unbiased Distribution of Volume-Growth (d_V) vs. Spectral Dimension (d_S) Across 10 Local Rewriting Rules",
        xaxis_title="Volume-Growth Dimension d_V",
        yaxis_title="Spectral Dimension d_S",
        height=600,
        width=1020,
    )
    fig_dist.write_html(viz_dir / "exp002_dimension_distribution.html")

    # Static PNG of (d_V, d_S) distribution
    fig, ax = plt.subplots(figsize=(9.5, 6.0), dpi=160)
    cmap = plt.get_cmap("tab10")
    rules_sorted = sorted(valid["rule"].unique())
    for idx, rule in enumerate(rules_sorted):
        sub = valid[valid["rule"] == rule]
        ax.scatter(sub["d_V_est"], sub["d_S_est"], alpha=0.65, s=28, color=cmap(idx), label=rule)
    ax.scatter(ctrl_agg["d_V_est"], ctrl_agg["d_S_est"], marker="D", s=70, color="black", zorder=10, label="Controls")
    for _, row in ctrl_agg.iterrows():
        ax.annotate(row["control"].replace("ctrl_", ""), (row["d_V_est"], row["d_S_est"]), fontsize=8, xytext=(4, 4), textcoords="offset points")
    ax.plot([0.5, max_ax], [0.5, max_ax], "--", color="gray", lw=1.2, label="d_V = d_S")
    ax.axhline(3.0, ls=":", color="crimson", lw=1.2, alpha=0.8)
    ax.set_xlabel("Volume-Growth Dimension d_V")
    ax.set_ylabel("Spectral Dimension d_S")
    ax.set_title("EXP-002: Full Distribution of (d_V, d_S) Across 10 Coordinate-Free Rewriting Rules & Controls")
    ax.grid(alpha=0.25)
    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", fontsize=8)
    plt.tight_layout()
    fig.savefig(viz_dir / "exp002_dimension_distribution.png")
    plt.close(fig)

    # 2. Scale-dependent spectral dimension flow curves d_S(t)
    fig_flow = go.Figure()
    keys_to_plot = [
        "ctrl_1d_ring",
        "ctrl_2d_torus",
        "ctrl_3d_torus",
        "ctrl_binary_tree",
        "R01_edge_subdiv",
        "R02_edge_diamond",
        "R03_edge_tri_split",
        "R05_wedge_closure",
        "R07_tri_barycentric",
        "R08_tri_extrude",
        "R09_local_triad_attach",
        "R10_local_2hop_chord",
    ]
    for k in keys_to_plot:
        if k not in exemplars:
            continue
        prof = exemplars[k]["profiles"]
        is_ctrl = k.startswith("ctrl_")
        fig_flow.add_trace(
            go.Scatter(
                x=prof["t_grid"],
                y=prof["d_S_curve"],
                mode="lines",
                name=k,
                line=dict(width=2.8 if is_ctrl else 1.8, dash="dash" if is_ctrl else "solid"),
            )
        )
    fig_flow.update_xaxes(type="log", title_text="Diffusion Time t (log scale)")
    fig_flow.update_yaxes(title_text="Effective Spectral Dimension d_S(t)")
    fig_flow.update_layout(
        title="EXP-002: Scale-Dependent Spectral Dimension Flow d_S(t) — Controls vs. Local Rewriting Rules",
        height=560,
        width=1050,
    )
    fig_flow.write_html(viz_dir / "exp002_spectral_flow_curves.html")

    # Static PNG of spectral flow curves
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=160)
    for k in keys_to_plot:
        if k not in exemplars:
            continue
        prof = exemplars[k]["profiles"]
        is_ctrl = k.startswith("ctrl_")
        ax.plot(prof["t_grid"], prof["d_S_curve"], ls="--" if is_ctrl else "-", lw=2.0 if is_ctrl else 1.5, label=k)
    ax.set_xscale("log")
    ax.set_xlabel("Diffusion Time t")
    ax.set_ylabel("Spectral Dimension d_S(t)")
    ax.set_title("EXP-002: Scale-Dependent Spectral Dimension Flow d_S(t)")
    ax.grid(alpha=0.3)
    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", fontsize=8)
    plt.tight_layout()
    fig.savefig(viz_dir / "exp002_spectral_flow_curves.png")
    plt.close(fig)

    # 3. Size Scaling Drift N in [80, 180, 320]
    sz_agg = df_size.groupby(["rule", "target_n"], as_index=False).agg(
        d_V_mean=("d_V_est", "mean"),
        d_V_sd=("d_V_est", "std"),
        d_S_mean=("d_S_est", "mean"),
        d_S_sd=("d_S_est", "std"),
    )
    fig_sz = make_subplots(rows=1, cols=2, subplot_titles=("Volume-Growth d_V vs System Size N", "Spectral Dimension d_S vs System Size N"))
    for rule in sorted(sz_agg["rule"].unique()):
        d = sz_agg[sz_agg["rule"] == rule]
        fig_sz.add_trace(
            go.Scatter(x=d["target_n"], y=d["d_V_mean"], error_y=dict(type="data", array=d["d_V_sd"]), name=rule, legendgroup=rule),
            row=1,
            col=1,
        )
        fig_sz.add_trace(
            go.Scatter(x=d["target_n"], y=d["d_S_mean"], error_y=dict(type="data", array=d["d_S_sd"]), name=rule, legendgroup=rule, showlegend=False),
            row=1,
            col=2,
        )
    fig_sz.update_xaxes(title_text="Target Node Count N")
    fig_sz.update_yaxes(title_text="Estimated Dimension")
    fig_sz.update_layout(title="EXP-002: System-Size Scaling & Drift Analysis (N = 80, 180, 320)", height=480, width=1100)
    fig_sz.write_html(viz_dir / "exp002_size_scaling_drift.html")
    print(f"Generated EXP-002 visualizations in {viz_dir}")


if __name__ == "__main__":
    if (ROOT / "results" / "EXP-001" / "main_summary.csv").exists():
        generate_exp001_visuals()
    if (ROOT / "results" / "EXP-002" / "main_trials.csv").exists():
        generate_exp002_visuals()
