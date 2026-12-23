"""Generate interactive Plotly HTML and static PNG visualizations for Session 3 (EXP-001c, 002c, 006, 007, 008b)."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px

ROOT = Path(__file__).resolve().parents[2]


def viz_session3() -> None:
    # 1. EXP-001c: Precision-matrix stitching vs direct d_NVI
    r1c = ROOT / "results" / "EXP-001c"
    o1c = ROOT / "visualizations" / "EXP-001c"
    o1c.mkdir(parents=True, exist_ok=True)
    df15 = pd.read_csv(r1c / "h015_cmi_stitching.csv")
    a15 = df15.groupby(["family", "n"], as_index=False)[["d_NVI_spearman", "d_cmi_stitch_spearman", "cmi_edge_f1"]].mean()
    px.line(
        a15.melt(id_vars=["family", "n"], value_vars=["d_NVI_spearman", "d_cmi_stitch_spearman"], var_name="method", value_name="spearman"),
        x="n", y="spearman", color="method", facet_col="family", markers=True,
        title="EXP-001c (H015): Precision-Matrix Geodesic Stitching vs Direct d_NVI (Wormhole Fragility on High-Diameter Graphs)",
    ).write_html(o1c / "exp001c_cmi_stitching.html")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.4), dpi=160)
    for fam in sorted(a15["family"].unique()):
        s = a15[a15["family"] == fam]
        axes[0].plot(s["n"], s["d_cmi_stitch_spearman"], marker="o", lw=2, label=f"{fam} (CMI stitch)")
        axes[0].plot(s["n"], s["d_NVI_spearman"], ls="--", alpha=0.6, label=f"{fam} (d_NVI)")
        axes[1].plot(s["n"], s["cmi_edge_f1"], marker="s", lw=2, label=fam)
    axes[0].set_title("Geodesic Recovery vs N (CMI Stitch vs Direct d_NVI)")
    axes[0].set_xlabel("Nodes N")
    axes[0].set_ylabel("Spearman ρ")
    axes[0].grid(alpha=0.3)
    axes[0].legend(fontsize=7, ncol=2)
    axes[1].set_title("Precision-Matrix Edge F1 vs N")
    axes[1].set_xlabel("Nodes N")
    axes[1].set_ylabel("Edge F1")
    axes[1].grid(alpha=0.3)
    axes[1].legend(fontsize=8)
    plt.tight_layout()
    fig.savefig(o1c / "exp001c_cmi_stitching.png")
    plt.close(fig)

    # 2. EXP-002c: GPU N=4096 Confluent vs Controls
    r2c = ROOT / "results" / "EXP-002c"
    o2c = ROOT / "visualizations" / "EXP-002c"
    o2c.mkdir(parents=True, exist_ok=True)
    dc = pd.read_csv(r2c / "large_n_controls_4096.csv")
    dl = pd.read_csv(r2c / "confluent_large_n.csv")
    comb = pd.concat(
        [
            dc[["control", "d_S_rw_hutch", "d_V_est", "cv_degree"]].rename(columns={"control": "name"}).assign(kind="Control"),
            dl[["rule", "d_S_rw_hutch", "d_V_est", "cv_degree"]].rename(columns={"rule": "name"}).assign(kind="Confluent Rule"),
        ],
        ignore_index=True,
    )
    px.bar(comb, x="name", y="d_S_rw_hutch", color="kind", title="EXP-002c (RTX A500 GPU, N=1024..6146): Confluent Rewriting vs Large-N Controls").write_html(o2c / "exp002c_gpu_confluent_4096.html")

    fig, ax = plt.subplots(figsize=(10.5, 4.5), dpi=160)
    colors = ["#2b6cb0" if k == "Control" else "#dd6b20" for k in comb["kind"]]
    ax.bar(comb["name"], comb["d_S_rw_hutch"], color=colors)
    ax.axhline(1.0, ls=":", color="gray", alpha=0.6)
    ax.axhline(2.0, ls=":", color="gray", alpha=0.6)
    ax.axhline(3.0, ls=":", color="gray", alpha=0.6)
    ax.set_ylabel("GPU Hutchinson Spectral Dimension d_S_rw")
    ax.set_title("EXP-002c (RTX A500 GPU, N=1024..6146): Exact Control Calibration, Fixed ER-1024 & Confluent Rules")
    ax.tick_params(axis="x", rotation=25, labelsize=8)
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    fig.savefig(o2c / "exp002c_gpu_confluent_4096.png")
    plt.close(fig)

    # 3. EXP-006: Cross-Substrate Universality
    r6 = ROOT / "results" / "EXP-006"
    o6 = ROOT / "visualizations" / "EXP-006"
    o6.mkdir(parents=True, exist_ok=True)
    dz2 = pd.read_csv(r6 / "z2_ising_vs_majority.csv")
    ddyn = pd.read_csv(r6 / "rbn_and_life_scaling.csv")
    px.bar(ddyn, x="substrate", y="derrida_sensitivity", error_y="derrida_sd", color="powerlaw_alpha", title="EXP-006: Kauffman RBN Criticality (K=2: λ_D=0.987, α=1.502) vs Conway Life").write_html(o6 / "exp006_universality_rbn.html")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.4), dpi=160)
    for sub in ["ising_2d_wolff", "noisy_majority_2d"]:
        d = dz2[dz2["substrate"] == sub]
        axes[0].plot(d["mean_abs_order"], d["susceptibility_chi"], marker="o", lw=2, label=sub)
    axes[0].set_title("2D Z2 Universality: Susceptibility χ vs Order Parameter <|M|>")
    axes[0].set_xlabel("<|M|>")
    axes[0].set_ylabel("Susceptibility χ")
    axes[0].grid(alpha=0.3)
    axes[0].legend()
    axes[1].bar(ddyn["substrate"], ddyn["derrida_sensitivity"], color=["#4299e1", "#48bb78", "#f56565", "#ed8936"])
    axes[1].axhline(1.0, ls="--", color="black", label="Critical λ_D = 1")
    axes[1].set_title("Derrida Sensitivity Across RBN (K=1,2,3) & Conway Life")
    axes[1].set_ylabel("Derrida λ_D")
    axes[1].tick_params(axis="x", rotation=18, labelsize=8)
    axes[1].grid(axis="y", alpha=0.3)
    axes[1].legend()
    plt.tight_layout()
    fig.savefig(o6 / "exp006_universality.png")
    plt.close(fig)

    # 4. EXP-007: Persistent Objects
    r7 = ROOT / "results" / "EXP-007"
    o7 = ROOT / "visualizations" / "EXP-007"
    o7.mkdir(parents=True, exist_ok=True)
    df7 = pd.read_csv(r7 / "summary_table.csv")
    px.scatter(
        df7, x="max_lifetime_steps", y="max_displacement_persistent", size="n_persistent_ge15",
        color="rule", symbol=df7["init_density"].astype(str),
        title="EXP-007: Persistent Object Lifetime vs Coherent Displacement (Separating Gliders from Random CA Noise)",
    ).write_html(o7 / "exp007_persistent_objects.html")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.4), dpi=160)
    p1 = df7.pivot(index="rule", columns="init_density", values="max_displacement_persistent")
    p1.plot(kind="bar", ax=axes[0])
    axes[0].set_title("Max Coherent Displacement of Persistent Objects")
    axes[0].set_ylabel("Cells")
    axes[0].tick_params(axis="x", rotation=20, labelsize=8)
    axes[0].grid(axis="y", alpha=0.3)

    p2 = df7.pivot(index="rule", columns="init_density", values="max_lifetime_steps")
    p2.plot(kind="bar", ax=axes[1])
    axes[1].set_title("Max Object Lifetime (steps, cap=182)")
    axes[1].set_ylabel("Steps")
    axes[1].tick_params(axis="x", rotation=20, labelsize=8)
    axes[1].grid(axis="y", alpha=0.3)
    plt.tight_layout()
    fig.savefig(o7 / "exp007_persistent_objects.png")
    plt.close(fig)

    # 5. EXP-008b: Out-of-sample Sparsity-Connectivity Dilemma
    r8b = ROOT / "results" / "EXP-008b"
    o8b = ROOT / "visualizations" / "EXP-008b"
    o8b.mkdir(parents=True, exist_ok=True)
    df8b = pd.read_csv(r8b / "summary_table.csv")
    px.scatter(
        df8b, x="k_eff", y="oos_mi_locality_ratio", size="lcc_diameter_top2N", color="mode",
        hover_data=["thr_n_components", "avg_clustering_top2N", "edge_jaccard_stability"],
        title="EXP-008b: Out-of-Sample Sparsity vs Locality (Sparsity-Connectivity-Clustering Dilemma)",
    ).write_html(o8b / "exp008b_sparsity_connectivity_dilemma.html")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), dpi=160)
    axes[0].barh(df8b["mode"], df8b["k_eff"], color="#3182ce")
    axes[0].set_title("Effective Neighbor Count k_eff (Lower = Sparser)")
    axes[0].grid(axis="x", alpha=0.3)
    axes[1].barh(df8b["mode"], df8b["oos_mi_locality_ratio"], color="#38a169")
    axes[1].set_title("Out-of-Sample Held-Out MI Locality Ratio")
    axes[1].grid(axis="x", alpha=0.3)
    plt.tight_layout()
    fig.savefig(o8b / "exp008b_out_of_sample_locality.png")
    plt.close(fig)
    print("Generated all Session 3 visualizations!")


if __name__ == "__main__":
    viz_session3()
