"""Generate Session 4 scientific figures (PNG + interactive Plotly HTML) for EXP-001d, EXP-002d, EXP-006b, EXP-007b, EXP-008c."""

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


def plot_exp001d() -> None:
    with (ROOT / "results" / "EXP-001d" / "summary.json").open("r", encoding="utf-8") as f:
        s1d = json.load(f)
    agg = pd.DataFrame(s1d["h015_remediated"])
    df_and = pd.DataFrame(s1d["biased_and_summary"]).sort_values("triangle_max_rel_excess", ascending=True)

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
    colors = {"lattice_2d": "#1f77b4", "regular": "#2ca02c", "erdos_renyi": "#ff7f0e", "tree": "#d62728"}
    for fam in ["lattice_2d", "regular", "erdos_renyi", "tree"]:
        sub = agg[agg["family"] == fam].sort_values("n")
        axes[0].plot(sub["n"], sub["d_cmi_stitch_spearman"], "-o", color=colors[fam], lw=2.2, label=f"{fam} (FWER Precision Stitch)")
        axes[0].plot(sub["n"], sub["d_NVI_spearman"], "--s", color=colors[fam], alpha=0.55, lw=1.5, label=f"{fam} (Marginal d_NVI)")
    axes[0].axhline(0.85, color="black", ls=":", lw=1.2, label="H015 Threshold (0.85)")
    axes[0].set_xscale("log", base=2)
    axes[0].set_xticks([16, 36, 64, 144, 256])
    axes[0].get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    axes[0].set_ylim(0.0, 1.05)
    axes[0].set_xlabel("Graph Size N (N-Scaled Wolff, beta=0.30)")
    axes[0].set_ylabel("Spearman Correlation with True Geodesics")
    axes[0].set_title("EXP-001d (H015 Remediated): FWER Precision Stitching vs Marginal d_NVI")
    axes[0].legend(fontsize=7.5, ncol=2, loc="lower left")

    bar_cols = ["#2ca02c" if m == 1.0 else "#d62728" for m in df_and["is_pseudometric"]]
    axes[1].barh(df_and["metric"], df_and["triangle_max_rel_excess"] * 100.0, color=bar_cols)
    axes[1].axvline(18.52, color="#8c564b", ls="--", lw=1.3, label="Exact Theory d_TV_ind = 5/27 (18.52%)")
    axes[1].set_xlabel("Max Relative Triangle Inequality Excess (%)")
    axes[1].set_title("EXP-001d Part 2: Bern(2/3) Asymmetric AND-Collider Counterexample")
    axes[1].legend(fontsize=8.5, loc="lower right")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp001d_h015_remediated_and_counterexample.png", dpi=180)
    plt.close(fig)

    pfig = make_subplots(rows=1, cols=2, subplot_titles=("H015 Remediated: Precision Stitching vs Marginal d_NVI", "Bern(2/3) Asymmetric Collider Violations (%)"))
    for fam in ["lattice_2d", "regular", "erdos_renyi", "tree"]:
        sub = agg[agg["family"] == fam].sort_values("n")
        pfig.add_trace(go.Scatter(x=sub["n"], y=sub["d_cmi_stitch_spearman"], mode="lines+markers", name=f"{fam} FWER-Stitch", line=dict(color=colors[fam], width=2.5)), row=1, col=1)
        pfig.add_trace(go.Scatter(x=sub["n"], y=sub["d_NVI_spearman"], mode="lines+markers", name=f"{fam} d_NVI", line=dict(color=colors[fam], dash="dash")), row=1, col=1)
    pfig.add_trace(go.Bar(y=df_and["metric"], x=df_and["triangle_max_rel_excess"] * 100.0, orientation="h", marker_color=bar_cols, showlegend=False), row=1, col=2)
    pfig.update_layout(height=480, width=1080, title_text="EXP-001d: N-Scaled Wolff Precision Geodesic Stitching & Bern(2/3) Counterexample")
    pfig.write_html(INT_DIR / "exp001d_h015_remediated.html")


def plot_exp002d() -> None:
    df_conf = pd.read_csv(ROOT / "results" / "EXP-002d" / "pure_confluent_scaling.csv")
    df_multi = pd.read_csv(ROOT / "results" / "EXP-002d" / "multi_edge_schedule_comparison.csv")

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
    ccols = {"C01_pure_edge_bisect": "#1f77b4", "C04_pure_diamond": "#ff7f0e", "C05_pure_edge_triangle": "#d62728"}
    for rule in ["C01_pure_edge_bisect", "C04_pure_diamond", "C05_pure_edge_triangle"]:
        sub = df_conf[df_conf["rule"] == rule].sort_values("generation")
        axes[0].plot(sub["generation"], sub["max_degree"], "-o", color=ccols[rule], lw=2.2, label=f"{rule} (final d_S={sub['d_S_rw_hutch'].iloc[-1]:.2f}, CV={sub['cv_degree'].iloc[-1]:.2f})")
    axes[0].set_yscale("log", base=2)
    axes[0].set_xlabel("Generation g")
    axes[0].set_ylabel("Max Vertex Degree (log2 scale)")
    axes[0].set_title("EXP-002d Part 1: Pure 1-Edge Confluent No-Go (2*2^g Hub Blowup)")
    axes[0].legend(fontsize=8.2)

    rules_m = ["R05_wedge_closure", "R07_tri_barycentric", "W01_wolfram_2edge"]
    scheds = ["newest_first", "random_async", "oldest_first"]
    scols = {"newest_first": "#1f77b4", "random_async": "#2ca02c", "oldest_first": "#d62728"}
    x = np.arange(len(rules_m))
    w = 0.25
    for idx, sc in enumerate(scheds):
        vals = [float(df_multi[(df_multi["rule"] == r) & (df_multi["schedule"] == sc)]["d_S_rw_hutch"].iloc[0]) for r in rules_m]
        axes[1].bar(x + (idx - 1) * w, vals, width=w, color=scols[sc], label=sc)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(rules_m, rotation=10)
    axes[1].set_ylabel("Spectral Dimension d_S (RTX A500 GPU, 512 probes)")
    axes[1].set_title("EXP-002d Part 2: Non-Circular Multi-Edge Rules Schedule Instability (N=1024)")
    axes[1].legend()

    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp002d_noncircular_rewriting_nogo.png", dpi=180)
    plt.close(fig)

    pfig = make_subplots(rows=1, cols=2, subplot_titles=("Pure 1-Edge Confluent Max-Degree Blowup", "Multi-Edge Schedule Instability (N=1024, GPU)"))
    for rule in ["C01_pure_edge_bisect", "C04_pure_diamond", "C05_pure_edge_triangle"]:
        sub = df_conf[df_conf["rule"] == rule].sort_values("generation")
        pfig.add_trace(go.Scatter(x=sub["generation"], y=sub["max_degree"], mode="lines+markers", name=rule, line=dict(color=ccols[rule], width=2.5)), row=1, col=1)
    for sc in scheds:
        vals = [float(df_multi[(df_multi["rule"] == r) & (df_multi["schedule"] == sc)]["d_S_rw_hutch"].iloc[0]) for r in rules_m]
        pfig.add_trace(go.Bar(x=rules_m, y=vals, name=sc, marker_color=scols[sc]), row=1, col=2)
    pfig.update_yaxes(type="log", row=1, col=1)
    pfig.update_layout(height=480, width=1080, barmode="group", title_text="EXP-002d: Pure-Graph Confluent No-Go & Multi-Edge Schedule Instability")
    pfig.write_html(INT_DIR / "exp002d_noncircular_rewriting.html")


def plot_exp006b() -> None:
    df = pd.read_csv(ROOT / "results" / "EXP-006b" / "fss_2d_universality.csv")
    with (ROOT / "results" / "EXP-006b" / "summary.json").open("r", encoding="utf-8") as f:
        s6 = json.load(f)

    isi = df[df["substrate"] == "ising_2d_wolff_critical"].sort_values("L")
    maj = df[df["substrate"] == "noisy_majority_2d_peak"].sort_values("L")
    ctrl = df[df["substrate"] == "ising_2d_disordered_ctrl"].iloc[0]

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
    axes[0].errorbar(isi["L"], isi["chi_mean"], yerr=isi["chi_sd"], fmt="-o", color="#1f77b4", lw=2.2,
                     label=f"2D Wolff Ising (gamma/nu={s6['fss_exponents']['ising_2d_wolff_critical']['gamma_over_nu_est']:.3f} +/- {s6['fss_exponents']['ising_2d_wolff_critical']['se']:.3f})")
    axes[0].errorbar(maj["L"], maj["chi_mean"], yerr=maj["chi_sd"], fmt="-s", color="#ff7f0e", lw=2.2,
                     label=f"2D Noisy Majority 1k sweeps (apparent={s6['fss_exponents']['noisy_majority_2d_peak']['gamma_over_nu_est']:.3f})")
    L_ref = np.array([16, 48], dtype=float)
    axes[0].plot(L_ref, 9.8 * (L_ref / 16.0) ** 1.75, "k--", lw=1.4, label="Exact 2D Ising Slope gamma/nu = 7/4 = 1.750")
    axes[0].set_xscale("log")
    axes[0].set_yscale("log")
    axes[0].set_xticks([16, 24, 32, 48])
    axes[0].get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    axes[0].set_xlabel("Lattice Linear Size L (Periodic Torus)")
    axes[0].set_ylabel("Susceptibility chi = N Var(|M|)")
    axes[0].set_title("EXP-006b: Multi-L Finite-Size Scaling (Cluster vs Local Sweeps)")
    axes[0].legend(fontsize=8.0)

    labels = [f"Ising crit\nL={int(r.L)}" for _, r in isi.iterrows()] + ["Disordered\nCtrl L=32"]
    llrs = isi["llr_pow_minus_exp"].tolist() + [float(ctrl["llr_pow_minus_exp"])]
    bcols = ["#2ca02c" if v > 0 else "#d62728" for v in llrs]
    axes[1].bar(labels, llrs, color=bcols)
    axes[1].axhline(0.0, color="black", lw=1.2)
    axes[1].set_ylabel("Truncated LLR (Power-Law minus Exponential, per cluster)")
    axes[1].set_title("EXP-006b: Periodic FK Cluster Criticality vs Disordered Control")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp006b_multi_l_fss_and_fk_clusters.png", dpi=180)
    plt.close(fig)

    pfig = make_subplots(rows=1, cols=2, subplot_titles=("Multi-L Susceptibility FSS (log-log)", "Periodic FK Cluster Truncated LLR"))
    pfig.add_trace(go.Scatter(x=isi["L"], y=isi["chi_mean"], mode="lines+markers", name="2D Wolff Ising (1.776)", line=dict(color="#1f77b4", width=2.5)), row=1, col=1)
    pfig.add_trace(go.Scatter(x=maj["L"], y=maj["chi_mean"], mode="lines+markers", name="2D Noisy Majority (0.876, slowing down)", line=dict(color="#ff7f0e", width=2.5)), row=1, col=1)
    pfig.add_trace(go.Bar(x=[l.replace("\n", " ") for l in labels], y=llrs, marker_color=bcols, showlegend=False), row=1, col=2)
    pfig.update_xaxes(type="log", row=1, col=1)
    pfig.update_yaxes(type="log", row=1, col=1)
    pfig.update_layout(height=480, width=1080, title_text="EXP-006b: 2D Ising FSS & Periodic FK Cluster Verification")
    pfig.write_html(INT_DIR / "exp006b_fss_universality.html")


def plot_exp007b() -> None:
    df = pd.read_csv(ROOT / "results" / "EXP-007b" / "summary_table.csv")
    rules = ["conway_life", "highlife", "margolus_critters", "random_bs_null", "margolus_gas", "iid_white_noise_null"]

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
    x = np.arange(len(rules))
    w = 0.35
    for idx, dens in enumerate([0.12, 0.25]):
        sub = df[df["init_density"] == dens].set_index("rule")
        axes[0].bar(x + (idx - 0.5) * w, [sub.loc[r, "n_coherent_mobile_gliders"] for r in rules], width=w,
                    label=f"init_density={dens}", color="#1f77b4" if idx == 0 else "#ff7f0e")
        axes[1].bar(x + (idx - 0.5) * w, [sub.loc[r, "n_coherent_persistent"] for r in rules], width=w,
                    label=f"init_density={dens}", color="#2ca02c" if idx == 0 else "#9467bd")
    for ax in axes:
        ax.set_xticks(x)
        ax.set_xticklabels(rules, rotation=22, ha="right")
        ax.legend()
    axes[0].set_ylabel("Mean Coherent Mobile Gliders / Soup")
    axes[0].set_title("EXP-007b: Coherent Ballistic Gliders (0.00 on ALL Nulls!)")
    axes[1].set_ylabel("Mean Coherent Persistent Objects / Soup")
    axes[1].set_title("EXP-007b: Total Rigid Coherent Persistent Objects (life>=24)")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp007b_white_noise_immune_gliders.png", dpi=180)
    plt.close(fig)

    pfig = make_subplots(rows=1, cols=2, subplot_titles=("Coherent Ballistic Gliders (0.00 on Nulls)", "Total Coherent Persistent Objects"))
    for idx, dens in enumerate([0.12, 0.25]):
        sub = df[df["init_density"] == dens].set_index("rule")
        pfig.add_trace(go.Bar(x=rules, y=[sub.loc[r, "n_coherent_mobile_gliders"] for r in rules], name=f"Gliders dens={dens}"), row=1, col=1)
        pfig.add_trace(go.Bar(x=rules, y=[sub.loc[r, "n_coherent_persistent"] for r in rules], name=f"Persistent dens={dens}"), row=1, col=2)
    pfig.update_layout(height=480, width=1080, barmode="group", title_text="EXP-007b: White-Noise-Immune Coherent Object & Glider Audit")
    pfig.write_html(INT_DIR / "exp007b_coherent_gliders.html")


def plot_exp008c() -> None:
    df = pd.read_csv(ROOT / "results" / "EXP-008c" / "summary_table.csv")
    order = ["fixed_2d_torus_ref", "random_rewiring_ctrl", "hebbian_l1_sparse", "lateral_inhib_strong",
             "pcorr_cond_plasticity", "pcorr_cond_floor", "fixed_uniform_ctrl"]
    df = df.set_index("mode").loc[order].reset_index()

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
    cols = ["#2ca02c", "#1f77b4", "#d62728", "#d62728", "#d62728", "#ff7f0e", "#7f7f7f"]
    axes[0].barh(df["mode"], df["lcc_fraction_active"], color=cols)
    axes[0].axvline(0.95, color="black", ls="--", lw=1.2, label="H020 Connectivity Gate (0.95)")
    axes[0].set_xlabel("Active Largest Connected Component Fraction")
    axes[0].set_title("EXP-008c: Subcritical Dimerization Collapse of All Plasticity Rules")
    axes[0].legend(fontsize=8.2)

    axes[1].barh(df["mode"], df["oos_ce_gain_bits"], color=cols)
    axes[1].axvline(0.015, color="black", ls="--", lw=1.2, label="H020 CE Gain Gate (0.015 bits)")
    axes[1].set_xlabel("Out-of-Sample Conditional Cross-Entropy Gain (bits/step)")
    axes[1].set_title("EXP-008c: Out-of-Sample Local Predictive Gain (Top-4 vs Rand-4)")
    axes[1].legend(fontsize=8.2)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "exp008c_subcritical_dimerization_collapse.png", dpi=180)
    plt.close(fig)

    pfig = make_subplots(rows=1, cols=2, subplot_titles=("Active LCC Fraction (Dimerization Collapse)", "Out-of-Sample Cross-Entropy Gain (bits/step)"))
    pfig.add_trace(go.Bar(y=df["mode"], x=df["lcc_fraction_active"], orientation="h", marker_color=cols, showlegend=False), row=1, col=1)
    pfig.add_trace(go.Bar(y=df["mode"], x=df["oos_ce_gain_bits"], orientation="h", marker_color=cols, showlegend=False), row=1, col=2)
    pfig.update_layout(height=480, width=1080, title_text="EXP-008c (H020 Refuted): Subcritical Dimerization & Out-of-Sample CE Gain")
    pfig.write_html(INT_DIR / "exp008c_subcritical_plasticity.html")


def main() -> None:
    plot_exp001d()
    plot_exp002d()
    plot_exp006b()
    plot_exp007b()
    plot_exp008c()
    print("Session 4 visualizations generated (5 PNG + 5 interactive Plotly HTML)!", flush=True)


if __name__ == "__main__":
    main()
